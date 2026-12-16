"""Chặn chạy nối ngầm và giữ giới hạn cộng dồn cho một thư mục chạy M4.

- Tệp dừng cấp thí nghiệm: còn tệp thì không khởi động, đang chạy thì dừng trước lượt kế.
- SIGTERM/SIGINT/SIGHUP, hai lỗi dịch vụ liên tiếp hoặc lần chạy trước kết thúc không sạch đều ghi tệp dừng.
- Thư mục đã có tiến độ chỉ chạy nối với ``resume``. Gỡ dừng cần ``clear_stop`` kèm căn cứ, được ghi lại.
- ``guard.json`` giữ thời gian, số yêu cầu đã gửi và chi phí qua mọi lần chạy. Mỗi yêu cầu được đếm
  trước khi gửi, nên lượt bị ngắt giữa chừng, không có dòng vết, vẫn bị tính.

Dừng êm từ ngoài: ``python3 -B -m experiments.m4.run_guard stop <tệp-dừng> "lý do"``.
Xem trạng thái: ``python3 -B -m experiments.m4.run_guard status <thư-mục-chạy>``.
"""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import sys
import time

from experiments.exp008.budget import atomic_json, exclusive

SCHEMA = 1
SIGNALS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
LIMIT_KEYS = ("seconds", "requests", "cost_usd", "call_seconds", "call_cost_usd")


class Refused(Exception):
    """Không khởi động. Không có yêu cầu nào được gửi trong lần gọi này."""
    exit_code = 4


class Stopped(BaseException):
    """Đã dừng theo tín hiệu hoặc tệp dừng. BaseException để không bị bắt nhầm như lỗi thường."""
    exit_code = 3


def iso(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="seconds")


def read_stop(path):
    path = Path(path)
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"reason": "Tệp dừng không đọc được, vẫn coi là đang dừng."}


def write_stop(path, reason, clock=time.time):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(path, {"at": iso(clock()), "reason": reason, "pid": os.getpid()})


def alive(child):
    try:
        return Path(f"/proc/{child['pid']}/cmdline").read_bytes().split(b"\0")[0].decode() == child["cmd"]
    except OSError:
        return False


class Guard:
    def __init__(self, output, limits, stop_path, *, resume=False, clear_stop=None, legacy=None, clock=time.time):
        missing = set(LIMIT_KEYS) - set(limits)
        if missing:
            raise ValueError(f"Thiếu giới hạn: {sorted(missing)}")
        self.output, self.stop_path, self.clock = Path(output), Path(stop_path), clock
        self.limits = {key: limits[key] for key in LIMIT_KEYS}
        self.resume, self.clear_stop, self.legacy = resume, clear_stop, legacy
        self.path = self.output / "guard.json"
        self.state, self.run, self.end = None, None, None
        self._stack, self._handlers = ExitStack(), {}

    # ------------------------------------------------------------ khởi động

    def __enter__(self):
        try:
            self._open()
        except BaseException:
            self._stack.close()
            raise
        return self

    def _open(self):
        if read_stop(self.stop_path) and not self.clear_stop:
            self._refuse_stop(read_stop(self.stop_path))  # chưa chạm vào thư mục chạy
        try:
            self._stack.enter_context(exclusive(self.output))
        except BlockingIOError:
            raise Refused("Một bộ chạy khác đang giữ thư mục này.") from None
        has_trace = (self.output / "trace.jsonl").exists()
        if self.path.exists():
            self.state = json.loads(self.path.read_text(encoding="utf-8"))
            if self.state["limits"] != self.limits:
                raise Refused(f"Giới hạn khác bản đã ghi {self.state['limits']}. Không nâng giới hạn khi chạy nối.")
            self._recover_unclean()
        elif has_trace:
            if not self.legacy:
                raise Refused("Thư mục có vết nhưng chưa có guard.json. Cần nhập số đã dùng đã đối chiếu "
                              "(legacy: seconds, requests, cost_usd, source).")
            if not self.clear_stop:
                raise Refused("Vết cũ chưa có guard, không rõ cách đã dừng. Cần clear_stop kèm căn cứ.")
            self.state = self._new_state()
            self.state["legacy"] = dict(self.legacy)
            self.state["sent"] = int(self.legacy["requests"])
            self.state["cost_usd"] = float(self.legacy.get("cost_usd", 0.0))
        else:
            self.state = self._new_state()
        if (self.state["sent"] or has_trace) and not self.resume:
            raise Refused("Thư mục đã có tiến độ. Chỉ chạy nối khi có resume, sau khi kiểm thẩm quyền.")
        stop = read_stop(self.stop_path)
        if stop:
            if not self.clear_stop:
                self._refuse_stop(stop)
            self.state["stop_clears"].append({"at": iso(self.clock()), "stop": stop, "reference": self.clear_stop})
            self.stop_path.unlink()
        reason = self.blocked()
        if reason:
            self._save()
            raise Refused(reason)
        now = self.clock()
        self.run = {"started_at": now, "last_seen": now, "ended_at": None, "end": "running", "pid": os.getpid(),
                    "children": []}
        self.state["runs"].append(self.run)
        self._save()
        for number in SIGNALS:
            self._handlers[number] = signal.signal(number, self._on_signal)

    def _new_state(self):
        return {"schema": SCHEMA, "limits": self.limits, "runs": [], "sent": 0, "unrecorded": [],
                "in_flight": None, "cost_usd": 0.0, "legacy": None, "stop_clears": []}

    def _recover_unclean(self):
        """Khóa đã nhả mà lần chạy cuối vẫn 'running': tiến trình đã chết không sạch (SIGKILL, mất điện)."""
        last = self.state["runs"][-1] if self.state["runs"] else None
        if not last or last["end"] != "running":
            return
        flight = self.state["in_flight"]
        last["ended_at"] = last["last_seen"] + (self.limits["call_seconds"] if flight else 0)
        last["end"] = "unclean"
        if flight:
            self.state["unrecorded"].append(flight)
            self.state["in_flight"] = None
        survivors = [child for child in last.get("children", []) if alive(child)]
        self._save()
        if not read_stop(self.stop_path):
            write_stop(self.stop_path, f"Lần chạy trước (pid {last['pid']}) kết thúc không sạch.", self.clock)
        if survivors:
            raise Refused(f"Tiến trình con của lần trước vẫn chạy: {survivors}. Dừng và xác minh trước.")

    def _refuse_stop(self, stop):
        raise Refused(f"Thí nghiệm đang dừng từ {stop.get('at')}: {str(stop.get('reason')).rstrip('.')}. "
                      "Chỉ chạy nối khi có resume và clear_stop kèm căn cứ cho phép.")

    # ------------------------------------------------------------ trong khi chạy

    def elapsed(self):
        legacy = float((self.state.get("legacy") or {}).get("seconds", 0))
        now = self.clock()
        return legacy + sum((run["ended_at"] if run["ended_at"] is not None else now) - run["started_at"]
                            for run in self.state["runs"])

    def blocked(self):
        """Lý do không được gửi yêu cầu kế, hoặc None. Kiểm tệp dừng trước."""
        stop = read_stop(self.stop_path)
        if stop and self.run is not None:
            self.end = f"stopped: {stop.get('reason')}"
            raise Stopped(stop.get("reason"))
        if self.elapsed() >= self.limits["seconds"]:
            return "Hết ngân sách thời gian cộng dồn."
        if self.state["sent"] >= self.limits["requests"]:
            return "Đã chạm trần số yêu cầu cộng dồn, kể cả lượt không ghi được."
        if self.state["cost_usd"] + self.limits["call_cost_usd"] > self.limits["cost_usd"]:
            return "Không đủ ngân sách chi phí cho lượt kế."
        return None

    def remaining(self):
        return min(self.limits["call_seconds"], self.limits["seconds"] - self.elapsed())

    def before_send(self, key):
        self.state["sent"] += 1
        self.state["in_flight"] = {"key": key, "at": iso(self.clock()), "run": len(self.state["runs"])}
        self._touch()
        return self.state["sent"]

    def after_result(self, cost_usd=0.0):
        self.state["in_flight"] = None
        self.state["cost_usd"] += float(cost_usd or 0.0)
        self._touch()

    def note_child(self, pid, cmd):
        child = {"pid": pid, "cmd": cmd}
        if self.run is not None and child not in self.run["children"]:
            self.run["children"].append(child)
            self._touch()

    def stop(self, reason):
        """Điều kiện dừng của giao thức: ghi tệp dừng để lần sau không tự nối."""
        write_stop(self.stop_path, reason, self.clock)
        self.end = f"stopped: {reason}"

    def _on_signal(self, number, _frame):
        for sig, previous in self._handlers.items():
            signal.signal(sig, previous)  # tín hiệu thứ hai thoát ngay theo mặc định
        self._handlers = {}
        name = signal.Signals(number).name
        write_stop(self.stop_path, f"Nhận {name} khi đang chạy.", self.clock)
        self.end = f"stopped: {name}"
        raise Stopped(name)

    # ------------------------------------------------------------ kết thúc

    def __exit__(self, kind, error, _trace):
        try:
            for sig, previous in self._handlers.items():
                signal.signal(sig, previous)
            self._handlers = {}
            if self.run is not None:
                if self.state["in_flight"]:
                    self.state["unrecorded"].append(self.state["in_flight"])
                    self.state["in_flight"] = None
                if kind is not None and not self.end:
                    self.end = f"error: {kind.__name__}: {error}"
                self.run["ended_at"] = self.clock()
                self.run["end"] = self.end or "completed"
                self._save()
        finally:
            self._stack.close()
        return False

    def _touch(self):
        self.run["last_seen"] = self.clock()
        self._save()

    def _save(self):
        atomic_json(self.path, self.state)

    def summary(self):
        unrecorded = len(self.state["unrecorded"]) + bool(self.state["in_flight"])
        return {"sent": self.state["sent"], "unrecorded": unrecorded,
                "elapsed_seconds": round(self.elapsed(), 1), "cost_usd": round(self.state["cost_usd"], 6),
                "limits": self.limits, "end": self.end or "completed", "runs": len(self.state["runs"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    stop = sub.add_parser("stop", help="Ghi tệp dừng. Bộ chạy dừng trước lượt kế và không tự khởi động lại.")
    stop.add_argument("stop_file", type=Path)
    stop.add_argument("reason")
    status = sub.add_parser("status", help="In guard.json của một thư mục chạy")
    status.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "stop":
        write_stop(args.stop_file, args.reason)
        print(json.dumps(read_stop(args.stop_file), ensure_ascii=False))
    else:
        path = args.output / "guard.json"
        if not path.exists():
            sys.exit("Chưa có guard.json.")
        print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
