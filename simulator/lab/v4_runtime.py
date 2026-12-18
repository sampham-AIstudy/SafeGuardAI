"""Local runtime for V4 runs: the same pinned Qwen3-VL-4B Q4 weights and llama.cpp build as V2, on its own
port with one slot and a 16k context.

Why a separate launcher: with `-np 1` this llama.cpp build still logs "setting n_parallel = 4 and kv_unified =
true"; four slots then share one 8192-token KV buffer and a two-image request failed with "failed to find a
memory slot" (.local/v2-model/llama.log, 18/12/2026). Passing -kvu explicitly keeps one slot. V2 keeps its own
launcher and settings unchanged.

  python3 -B -m simulator.lab.v4_runtime start|stop|status
"""
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import monotonic, sleep

from . import v2_model as base

STATE = base.ROOT / ".local/v4-model"
PID, LOG = STATE / "llama.pid", STATE / "llama.log"
PORT, CONTEXT = 8878, 16384


def _pid():
    try:
        pid = int(PID.read_text())
    except (FileNotFoundError, ValueError):
        return None
    return pid if Path(f"/proc/{pid}").exists() else None


def start(wait=180):
    if _pid():
        return _pid()
    for path, expected in (base.MODEL, base.PROJECTOR):
        if base._digest(path) != expected:
            raise SystemExit(f"weights hash differs: {path.name}")
    os.umask(0o077)
    STATE.mkdir(parents=True, exist_ok=True)
    cmd = [str(base.RUNTIME), "-m", str(base.MODEL[0]), "--mmproj", str(base.PROJECTOR[0]), "--host", base.HOST,
           "--port", str(PORT), "-ngl", "999", "-c", str(CONTEXT), "-np", "1", "-kvu", "-t", "8", "-fa", "on",
           "--jinja", "--reasoning-budget", "0", "--no-context-shift", "--no-webui", "--log-colors", "off"]
    with LOG.open("a") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    PID.write_text(str(proc.pid))
    deadline = monotonic() + wait
    while monotonic() < deadline:
        if proc.poll() is not None:
            raise SystemExit(f"llama-server exited {proc.returncode}; see {LOG}")
        try:
            if base._api(PORT, "/health", timeout=2).get("status") == "ok":
                return proc.pid
        except base.ModelError:
            pass
        sleep(1)
    stop()
    raise SystemExit("llama-server not ready")


def stop():
    pid = _pid()
    if pid:
        os.kill(pid, signal.SIGTERM)
        for _ in range(50):
            if not Path(f"/proc/{pid}").exists():
                break
            sleep(0.2)
    PID.unlink(missing_ok=True)
    return pid


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "status"
    if action == "start":
        print(f"V4 local runtime on 127.0.0.1:{PORT}, pid {start()}, {base.MODEL_NAME}, ctx {CONTEXT}, 1 slot")
    elif action == "stop":
        print("stopped", stop())
    else:
        print("running" if _pid() else "stopped", _pid())
