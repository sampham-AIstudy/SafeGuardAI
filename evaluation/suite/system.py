"""The eval-io/1 boundary: a measured system as a JSON-lines subprocess.

The system never imports evaluation code. The runner writes one task line to
stdin and waits for one prediction line on stdout until the deadline. On a
deadline the process group is killed and restarted for the next item.
"""

from __future__ import annotations

import json
import os
import selectors
import shutil
import signal
import subprocess
import time
from pathlib import Path

from .contract import IO_SCHEMA, strict_json

CLK_TCK = os.sysconf("SC_CLK_TCK")
PAGE = os.sysconf("SC_PAGE_SIZE")


# ---- process tree resources -------------------------------------------------

def _children_map() -> dict[int, list[int]]:
    kids: dict[int, list[int]] = {}
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            stat = Path(f"/proc/{d}/stat").read_text()
        except OSError:
            continue
        ppid = int(stat.rsplit(")", 1)[1].split()[1])
        kids.setdefault(ppid, []).append(int(d))
    return kids


def tree(pid: int) -> list[int]:
    kids, out, todo = _children_map(), [], [pid]
    while todo:
        p = todo.pop()
        out.append(p)
        todo += kids.get(p, [])
    return out


def tree_usage(pid: int) -> dict:
    """CPU seconds (incl. reaped children) and resident bytes of a live process tree."""
    cpu, rss, n = 0.0, 0, 0
    for p in tree(pid):
        try:
            f = Path(f"/proc/{p}/stat").read_text().rsplit(")", 1)[1].split()
        except OSError:
            continue
        # fields after ')' start at index 0 == state (field 3)
        cpu += (int(f[11]) + int(f[12]) + int(f[13]) + int(f[14])) / CLK_TCK
        rss += int(f[21]) * PAGE
        n += 1
    return {"cpu_s": cpu, "rss_bytes": rss, "processes": n}


class Gpu:
    """Device-wide GPU memory and utilisation via nvidia-smi, if present.

    The value covers every process on the device, not only the measured system.
    """

    CANDIDATES = ("nvidia-smi", "/usr/lib/wsl/lib/nvidia-smi")

    def __init__(self):
        self.exe = next((c for c in self.CANDIDATES if shutil.which(c) or Path(c).exists()), None)

    def sample(self) -> dict | None:
        if not self.exe:
            return None
        try:
            r = subprocess.run([self.exe, "--query-gpu=memory.used,utilization.gpu", "--format=csv,noheader,nounits"],
                               capture_output=True, text=True, timeout=5)
            used, util = r.stdout.strip().splitlines()[0].split(",")
            return {"mem_used_mib": int(used), "util_pct": int(util)}
        except Exception:
            return None


# ---- worker -----------------------------------------------------------------

class Worker:
    def __init__(self, cmd: list[str], *, cwd: Path | None, env: dict | None, stderr_path: Path,
                 stdout_log: Path, gpu: Gpu | None = None, sample_interval: float = 0.2):
        self.cmd, self.cwd, self.env = cmd, cwd, env
        self.stderr_path, self.stdout_log = stderr_path, stdout_log
        self.gpu, self.interval = gpu, sample_interval
        self.proc: subprocess.Popen | None = None
        self.buf = b""
        self.starts = 0
        self.reaped_cpu = 0.0  # CPU of worker trees that ended

    def start(self):
        self.errf = self.stderr_path.open("ab")
        self.proc = subprocess.Popen(self.cmd, cwd=self.cwd, env=self.env, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=self.errf, start_new_session=True)
        os.set_blocking(self.proc.stdin.fileno(), False)
        self.buf = b""
        self.starts += 1
        self.last_usage = {"cpu_s": 0.0}

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def kill(self):
        if self.proc is None:
            return
        if self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.proc.wait()
        self.reaped_cpu += self.last_usage.get("cpu_s", 0.0)
        for s in (self.proc.stdin, self.proc.stdout):
            try:
                s.close()
            except Exception:
                pass
        self.errf.close()
        self.proc = None

    def stop(self, grace: float = 5.0):
        if self.proc is None:
            return
        try:
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.wait(grace)
        except subprocess.TimeoutExpired:
            pass
        self.kill()

    def _log_stdout(self, line: bytes):
        with self.stdout_log.open("ab") as f:
            f.write(line + b"\n")

    def _write_all(self, data: bytes, deadline: float) -> str | None:
        """Write without blocking past the monotonic deadline; None on success, else a status."""
        fd = self.proc.stdin.fileno()
        with selectors.DefaultSelector() as sel:
            sel.register(fd, selectors.EVENT_WRITE)
            while data:
                left = deadline - time.monotonic()
                if left <= 0:
                    return "timeout"
                if not sel.select(left):
                    continue
                try:
                    data = data[os.write(fd, data[:1 << 16]):]
                except BlockingIOError:
                    continue
                except OSError:
                    return "error"
        return None

    def send(self, line: str, timeout: float = 60.0) -> bool:
        """Write one line that expects no reply (replayed events). A dead process is not restarted."""
        if self.proc is None:
            self.start()
        elif not self.alive():
            return False
        return self._write_all(line.encode() + b"\n", time.monotonic() + timeout) is None

    def ask(self, task_line: str, task_key: str, deadline_s: float, *, restart: bool = True) -> dict:
        """Send one task and wait for its prediction. The deadline covers writing the
        input and reading the reply; stdout is drained while stdin is written."""
        if not self.alive():
            if not restart:  # Never ask a fresh process about events it did not receive.
                return {"status": "error", "prediction": None, "error": "system exited during replay",
                        "resources": {"wall_ms": None}, "worker_start": self.starts}
            if self.proc is not None:
                self.kill()
            self.start()
        before = tree_usage(self.proc.pid)
        gpu0 = self.gpu.sample() if self.gpu else None
        peak_rss, peak_gpu = before["rss_bytes"], (gpu0 or {}).get("mem_used_mib")
        t0 = time.monotonic()
        pending = task_line.encode() + b"\n"
        rfd, wfd = self.proc.stdout.fileno(), self.proc.stdin.fileno()
        sel = selectors.DefaultSelector()
        sel.register(rfd, selectors.EVENT_READ)
        sel.register(wfd, selectors.EVENT_WRITE)
        result = None
        try:
            while result is None:
                left = deadline_s - (time.monotonic() - t0)
                if left <= 0:
                    result = ("timeout", None, f"no prediction within {deadline_s:g} s"
                              + (" (input not fully written)" if pending else ""))
                    break
                for key, _ in sel.select(min(left, self.interval)):
                    if key.fd == wfd:
                        try:
                            pending = pending[os.write(wfd, pending[:1 << 16]):]
                        except BlockingIOError:
                            pass
                        except OSError:
                            result = ("error", None, "system closed stdin")
                            break
                        if not pending:
                            sel.unregister(wfd)
                        continue
                    chunk = os.read(rfd, 1 << 16)
                    if not chunk:
                        result = ("error", None, f"system exited (code {self.proc.poll()})")
                        break
                    self.buf += chunk
                while result is None and b"\n" in self.buf:
                    line, self.buf = self.buf.split(b"\n", 1)
                    result = self._parse(line, task_key)
                if result is None and self.alive():
                    u = tree_usage(self.proc.pid)
                    self.last_usage = u
                    peak_rss = max(peak_rss, u["rss_bytes"])
                # A dead process is detected by EOF on stdout, after its last lines are parsed.
        finally:
            sel.close()
        status, pred, err = result
        out = self._finish(status, pred, t0, before, peak_rss, gpu0, peak_gpu, err)
        if status in ("timeout", "error"):  # protocol state is unknown: restart for the next item
            self.kill()
        return out

    def _parse(self, line: bytes, task_key: str):
        line = line.strip()
        if not line:
            return None
        try:
            obj = json.loads(line)
        except ValueError:
            self._log_stdout(line)
            return None
        if not isinstance(obj, dict) or obj.get("type") != "prediction":
            self._log_stdout(line)
            return None
        if obj.get("task_key") != task_key:
            return ("error", obj, f"prediction for task_key {obj.get('task_key')!r} while waiting for {task_key}")
        try:
            strict_json(line)
        except ValueError as e:
            return ("invalid_output", None, f"malformed prediction: {e}")
        if obj.get("schema", IO_SCHEMA) != IO_SCHEMA:
            return ("invalid_output", None, f"prediction schema is not {IO_SCHEMA}")
        return ("received", obj, None)

    def _finish(self, status, pred, t0, before, peak_rss, gpu0, peak_gpu, err):
        wall_ms = round((time.monotonic() - t0) * 1000, 1)
        after = tree_usage(self.proc.pid) if self.alive() else None
        if after:
            self.last_usage = after
            peak_rss = max(peak_rss, after["rss_bytes"])
        gpu1 = self.gpu.sample() if self.gpu else None
        res = {"wall_ms": wall_ms,
               "cpu_s": round(after["cpu_s"] - before["cpu_s"], 3) if after else None,
               "rss_peak_sampled_bytes": peak_rss,
               "rss_sample_interval_s": self.interval,
               "processes": after["processes"] if after else None}
        if self.gpu and self.gpu.exe:
            res["gpu_device_mem_used_mib"] = {"start": (gpu0 or {}).get("mem_used_mib"),
                                              "end": (gpu1 or {}).get("mem_used_mib")}
        return {"status": status, "prediction": pred, "error": err, "resources": res,
                "worker_start": self.starts}
