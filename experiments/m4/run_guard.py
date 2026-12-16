"""Chặn chạy nối ngầm, giữ giới hạn cộng dồn và một hiệu lực dừng chung cho bộ chạy DeReLab M4.

- **Khóa chung.** Thư mục ``<tệp-dừng>.guard/`` có khóa và sổ chung cấp thí nghiệm. Mỗi lần chạy giữ khóa
  suốt thời gian chạy, nên chỉ một lần chạy hoạt động tại một thời điểm, với mọi thư mục chạy. Khóa đã nhả
  mà sổ vẫn ghi một lần chạy đang hoạt động nghĩa là lần ấy chết không sạch: ghi tệp dừng, chặn mọi thư mục.
- **Tệp dừng.** Còn tệp, kể cả rỗng, ``{}`` hay không đọc được, thì không khởi động. Đang chạy thì dừng ở
  lần kiểm sát lúc gửi. Tín hiệu, hai lỗi dịch vụ liên tiếp, lỗi bất thường hoặc còn lượt dở khi kết thúc
  và lần chạy chết không sạch đều ghi tệp này.
- **Gỡ dừng là lệnh riêng.** Lệnh chạy không gỡ được dừng, nên phát lại lệnh chạy cũ không tự nối.
  ``clear`` cần mã của đúng tệp dừng đang có, nên phát lại lệnh gỡ cũ không gỡ được lần dừng mới. Nó cũng
  cần căn cứ không rỗng, không có lần chạy nào đang hoạt động và không còn tiến trình con của lần trước.
- **Sổ thư mục chạy.** ``guard.json`` giữ thời gian, số yêu cầu và chi phí qua mọi lần chạy. Mỗi yêu cầu
  được kiểm lần cuối và giữ chỗ ngay trước khi gửi, kèm chi phí tối đa một lượt. Chỉ thay chi phí giữ chỗ
  bằng số đo thật sau khi dòng vết đã ghi. Khóa đã gửi mà không ghi được kết quả không bao giờ được gửi lại.

Lệnh, chạy từ gốc kho:
  python3 -B -m experiments.m4.run_guard stop <tệp-dừng> "lý do"
  python3 -B -m experiments.m4.run_guard check <tệp-dừng>          # mã dừng, lần chạy đang hoạt động, lần gỡ
  python3 -B -m experiments.m4.run_guard clear <tệp-dừng> <mã-dừng> "căn cứ cho phép"
  python3 -B -m experiments.m4.run_guard status <thư-mục-chạy>
"""

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import secrets
import signal
import sys
import time

from experiments.exp008.budget import atomic_json, exclusive

SCHEMA = 2
SIGNALS = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
LIMIT_KEYS = ("seconds", "requests", "cost_usd", "call_seconds", "call_cost_usd")
CHAT_PATH = "/v1/chat/completions"
CLEAR_HINT = "python3 -B -m experiments.m4.run_guard check|clear <tệp-dừng>"


class Refused(Exception):
    """Không khởi động hoặc không gỡ dừng. Không có yêu cầu nào được gửi trong lần gọi này."""
    exit_code = 4


class Stopped(BaseException):
    """Đã dừng theo tín hiệu hoặc tệp dừng. BaseException để không bị bắt nhầm như lỗi thường."""
    exit_code = 3


class Exhausted(Exception):
    """Không được gửi lượt kế: hết giới hạn hoặc khóa đã gửi trước đó. Lượt này chưa được gửi."""


def iso(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="seconds")


def number(value, minimum=0):
    return (isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
            and value >= minimum)


def shared_dir(stop_path):
    stop_path = Path(stop_path)
    return stop_path.with_name(stop_path.name + ".guard")


def stopped(path):
    return os.path.lexists(path)


def read_stop(path):
    """Nội dung tệp dừng để hiển thị, hoặc None khi không có tệp. Tệp lạ vẫn là dừng."""
    path = Path(path)
    if not stopped(path):
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        value = None
    if not isinstance(value, dict) or not str(value.get("reason") or "").strip():
        return {"reason": "Tệp dừng không có lý do đọc được, vẫn coi là đang dừng.", "content": value}
    return value


def stop_id(path):
    """Mã của đúng tệp dừng đang có: 16 ký tự đầu SHA-256 nội dung."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def write_stop(path, reason, clock=time.time):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(path, {"at": iso(clock()), "reason": reason, "pid": os.getpid(), "nonce": secrets.token_hex(4)})


def alive(child):
    try:
        return Path(f"/proc/{child['pid']}/cmdline").read_bytes().split(b"\0")[0].decode() == child["cmd"]
    except OSError:
        return False


def flush(stream):
    stream.flush()
    os.fsync(stream.fileno())


# ---------------------------------------------------------------- sổ chung cấp thí nghiệm

def _load_shared(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"schema": SCHEMA, "active": None, "runs": [], "clears": [], "clears_seen": 0}


def _close_unclean(state, call_seconds):
    """Đóng lần chạy cuối còn ghi 'running' của một guard.json: tính lượt đang gửi là không ghi được."""
    last = state["runs"][-1] if state["runs"] else None
    if not last or last["end"] != "running":
        return None
    flight = state["in_flight"]
    last["ended_at"] = last["last_seen"] + (call_seconds if flight else 0)
    last["end"] = "unclean"
    if flight:
        state["unrecorded"].append(flight)
        state["in_flight"] = None
    return last


def _recover(shared, shared_path, stop_path, clock):
    """Chỉ gọi khi đang giữ khóa chung. Trả lý do từ chối, hoặc None."""
    active = shared["active"]
    if active is not None:
        shared["runs"].append({**active, "end": "unclean"})
        shared["active"] = None
        atomic_json(shared_path, shared)
        try:
            if not (Path(active["output"]) / "guard.json").is_file():
                raise FileNotFoundError(active["output"])  # không tạo lại thư mục đã bị xóa
            with exclusive(Path(active["output"])):
                path = Path(active["output"]) / "guard.json"
                state = json.loads(path.read_text(encoding="utf-8"))
                if _close_unclean(state, state["limits"]["call_seconds"]):
                    atomic_json(path, state)
        except (OSError, ValueError, KeyError):
            pass  # lần mở thư mục ấy sau này tự đóng lần chạy dở
        if not stopped(stop_path):
            write_stop(stop_path, f"Lần chạy trước (pid {active['pid']}, {active['output']}) kết thúc không sạch.",
                       clock)
    last = shared["runs"][-1] if shared["runs"] else None
    survivors = [child for child in (last or {}).get("children", []) if alive(child)]
    if survivors:
        return f"Tiến trình con của lần chạy trước vẫn sống: {survivors}. Dừng và xác minh trước."
    return None


def clear(stop_path, expected_id, evidence, clock=time.time):
    """Gỡ tệp dừng. Lệnh riêng, không nằm trong lệnh chạy. Trả bản ghi gỡ đã lưu vào sổ chung."""
    stop_path = Path(stop_path)
    evidence = str(evidence or "").strip()
    if not evidence:
        raise Refused("Thiếu căn cứ cho phép gỡ dừng.")
    if not stopped(stop_path):
        raise Refused("Không có tệp dừng để gỡ.")
    with ExitStack() as stack:
        try:
            shared_path = stack.enter_context(exclusive(shared_dir(stop_path)))
        except BlockingIOError:
            raise Refused("Một lần chạy DeReLab đang hoạt động. Không gỡ dừng khi đang chạy.") from None
        shared = _load_shared(shared_path)
        reason = _recover(shared, shared_path, stop_path, clock)
        if reason:
            raise Refused(reason)
        try:
            current = stop_id(stop_path)
        except OSError as error:
            raise Refused(f"Không đọc được tệp dừng để xác định mã: {error}") from None
        if expected_id != current:
            raise Refused(f"Mã dừng {expected_id!r} không khớp tệp dừng hiện có ({current}). "
                          "Lệnh gỡ cũ không dùng lại được. Đọc lại bằng lệnh check rồi quyết định.")
        entry = {"at": iso(clock()), "stop_id": current, "stop": read_stop(stop_path), "evidence": evidence,
                 "pid": os.getpid()}
        shared["clears"].append(entry)
        atomic_json(shared_path, shared)
        stop_path.unlink()
        return entry


# ---------------------------------------------------------------- guard cho một thư mục chạy

class Guard:
    def __init__(self, output, limits, stop_path, *, resume=False, clear_stop=None, legacy=None, clock=time.time):
        missing = set(LIMIT_KEYS) - set(limits)
        if missing:
            raise ValueError(f"Thiếu giới hạn: {sorted(missing)}")
        bad = [key for key in LIMIT_KEYS if not number(limits[key])]
        if bad or not isinstance(limits["requests"], int):
            raise ValueError(f"Giới hạn phải là số hữu hạn không âm, số yêu cầu là số nguyên: {bad}")
        self.output, self.stop_path, self.clock = Path(output), Path(stop_path), clock
        self.limits = {key: limits[key] for key in LIMIT_KEYS}
        self.resume, self.clear_stop, self.legacy = resume, clear_stop, legacy
        self.path = self.output / "guard.json"
        self.state, self.shared, self.shared_path, self.run, self.end = None, None, None, None, None
        self._stack, self._handlers = ExitStack(), {}

    # ------------------------------------------------------------ khởi động

    def __enter__(self):
        try:
            self._open()
        except BaseException:
            self._stack.close()
            raise
        return self

    def _refuse_if_stopped(self):
        stop = read_stop(self.stop_path)
        if stop is not None:
            raise Refused(f"Thí nghiệm đang dừng từ {stop.get('at')}: {str(stop.get('reason')).rstrip('.')}. "
                          f"Lệnh chạy không gỡ dừng. Người có thẩm quyền gỡ bằng lệnh riêng: {CLEAR_HINT}.")

    def _open(self):
        if self.clear_stop is not None:
            raise Refused(f"Lệnh chạy không gỡ dừng, kể cả khi có căn cứ. Gỡ bằng lệnh riêng: {CLEAR_HINT}.")
        self._refuse_if_stopped()  # chưa chạm vào thư mục nào
        try:
            self.shared_path = self._stack.enter_context(exclusive(shared_dir(self.stop_path)))
        except BlockingIOError:
            raise Refused("Một lần chạy DeReLab khác đang hoạt động (khóa chung của thí nghiệm).") from None
        self.shared = _load_shared(self.shared_path)
        reason = _recover(self.shared, self.shared_path, self.stop_path, self.clock)
        if reason:
            raise Refused(reason)
        self._refuse_if_stopped()  # có thể vừa được ghi bởi bước phục hồi hoặc người khác
        try:
            self._stack.enter_context(exclusive(self.output))
        except BlockingIOError:
            raise Refused("Một bộ chạy khác đang giữ thư mục này.") from None
        trace = self.output / "trace.jsonl"
        if self.path.exists():
            self.state = json.loads(self.path.read_text(encoding="utf-8"))
            if self.state.get("schema") != SCHEMA:
                raise Refused(f"guard.json theo khuôn {self.state.get('schema')}, không phải {SCHEMA}. "
                              "Không tự chuyển đổi.")
            if self.state["limits"] != self.limits:
                raise Refused(f"Giới hạn khác bản đã ghi {self.state['limits']}. Không nâng giới hạn khi chạy nối.")
            last = _close_unclean(self.state, self.limits["call_seconds"])
            if last:
                self._save()
                write_stop(self.stop_path, f"Lần chạy trước (pid {last['pid']}) kết thúc không sạch.", self.clock)
                raise Refused(f"Lần chạy trước (pid {last['pid']}) kết thúc không sạch. Đã ghi tệp dừng.")
        elif trace.exists():
            rows = sum(1 for line in trace.read_text(encoding="utf-8").splitlines() if line.strip())
            self.state = self._import_legacy(rows)
        else:
            self.state = self._new_state()
        if (self.state["sent"] or trace.exists()) and not self.resume:
            raise Refused("Thư mục đã có tiến độ. Chỉ chạy nối khi có resume, sau khi kiểm thẩm quyền.")
        reason = self.blocked()
        if reason:
            raise Refused(reason)
        now = self.clock()
        clears = self.shared["clears"][self.shared["clears_seen"]:]
        self.run = {"started_at": now, "last_seen": now, "ended_at": None, "end": "running", "pid": os.getpid(),
                    "children": [], "after_clears": clears}
        self.state["runs"].append(self.run)
        self.shared["clears_seen"] = len(self.shared["clears"])
        self.shared["active"] = {"output": str(self.output.resolve()), "run": len(self.state["runs"]) - 1,
                                 "pid": os.getpid(), "started_at": iso(now), "children": []}
        atomic_json(self.shared_path, self.shared)  # sổ chung trước: chết ngay sau đây vẫn bị phát hiện
        self._save()
        for sig in SIGNALS:
            self._handlers[sig] = signal.signal(sig, self._on_signal)

    def _new_state(self):
        return {"schema": SCHEMA, "limits": self.limits, "runs": [], "sent": 0, "unrecorded": [],
                "in_flight": None, "cost_usd": 0.0, "service_errors": 0, "legacy": None}

    def _import_legacy(self, rows):
        """Vết cũ chưa có guard.json: chỉ nhận số đã dùng đã đối chiếu, đủ bằng chứng."""
        legacy = self.legacy or {}
        source = str(legacy.get("source") or "").strip()
        requests, seconds, cost = legacy.get("requests"), legacy.get("seconds"), legacy.get("cost_usd")
        problems = []
        if not source:
            problems.append("thiếu nguồn đối chiếu")
        if not (isinstance(requests, int) and number(requests, max(rows, 1))):
            problems.append(f"số yêu cầu đã gửi phải là số nguyên, không nhỏ hơn {max(rows, 1)} và số dòng vết")
        if not (number(seconds) and seconds > 0):
            problems.append("thời gian đã dùng phải lớn hơn 0")
        if not number(cost):
            problems.append("chi phí đã đối chiếu phải là số không âm")
        if problems:
            raise Refused("Thư mục có vết nhưng chưa có guard.json. Thiếu bằng chứng số đã dùng: "
                          + "; ".join(problems) + ".")
        state = self._new_state()
        state["legacy"] = {"seconds": seconds, "requests": requests, "cost_usd": cost, "source": source,
                           "trace_rows": rows, "unrecorded_requests": requests - rows}
        state["sent"], state["cost_usd"] = requests, float(cost)
        return state

    # ------------------------------------------------------------ trong khi chạy

    def elapsed(self):
        legacy = float((self.state.get("legacy") or {}).get("seconds", 0))
        now = self.clock()
        return legacy + sum((run["ended_at"] if run["ended_at"] is not None else now) - run["started_at"]
                            for run in self.state["runs"])

    def blocked(self):
        """Lý do không được gửi yêu cầu kế, hoặc None. Đang chạy mà có tệp dừng thì ném Stopped."""
        if stopped(self.stop_path):
            reason = read_stop(self.stop_path)["reason"]
            if self.run is not None:
                self.end = f"stopped: {reason}"
                raise Stopped(reason)
            return f"Thí nghiệm đang dừng: {reason}"
        if self.elapsed() >= self.limits["seconds"]:
            return "Hết ngân sách thời gian cộng dồn."
        if self.state["sent"] >= self.limits["requests"]:
            return "Đã chạm trần số yêu cầu cộng dồn, kể cả lượt không ghi được."
        if self.state["cost_usd"] + self.limits["call_cost_usd"] > self.limits["cost_usd"]:
            return "Không đủ ngân sách chi phí cho lượt kế."
        return None

    def remaining(self):
        return min(self.limits["call_seconds"], self.limits["seconds"] - self.elapsed())

    def lost_keys(self):
        """Khóa đã gửi mà không có kết quả ghi lại. Không gửi lại để không vượt số lượt thật."""
        flights = self.state["unrecorded"] + ([self.state["in_flight"]] if self.state["in_flight"] else [])
        return {flight["key"] for flight in flights if flight.get("key") is not None}

    def before_send(self, key):
        """Kiểm lần cuối rồi giữ chỗ một yêu cầu và chi phí tối đa của nó. Gọi ngay trước khi gửi."""
        reason = self.blocked()
        if reason:
            raise Exhausted(reason)
        if key in self.lost_keys():
            raise Exhausted(f"Khóa {key} đã gửi mà không ghi được kết quả. Không gửi lại.")
        reserved = self.limits["call_cost_usd"]
        self.state["sent"] += 1
        self.state["cost_usd"] += reserved
        self.state["in_flight"] = {"key": key, "at": iso(self.clock()), "run": len(self.state["runs"]),
                                   "reserved_cost_usd": reserved}
        self._touch()
        return self.state["sent"]

    def confirm_send(self):
        """Kiểm lại sau khi nạp mô hình, ngay trước khi yêu cầu rời tiến trình. Bị chặn thì hoàn chỗ đã giữ."""
        flight = self.state["in_flight"]
        if flight is None:
            raise RuntimeError("Gửi yêu cầu khi chưa giữ chỗ trong guard.")
        if stopped(self.stop_path) or self.elapsed() >= self.limits["seconds"]:
            self.state["sent"] -= 1
            self.state["cost_usd"] -= flight["reserved_cost_usd"]
            self.state["in_flight"] = None
            self._touch()
            reason = self.blocked()  # ném Stopped nếu có tệp dừng
            raise Exhausted(f"{reason} Phát hiện sau khi nạp mô hình, chưa gửi.")
        flight["confirmed_at"] = iso(self.clock())
        self._touch()

    def after_result(self, cost_usd=None, service_error=False):
        """Gọi sau khi dòng vết đã ghi. Thiếu số đo chi phí thì giữ nguyên mức tối đa đã giữ chỗ.

        Trả số lỗi dịch vụ liên tiếp, giữ qua các lần chạy.
        """
        flight = self.state["in_flight"]
        if flight is not None:
            if number(cost_usd):
                self.state["cost_usd"] += float(cost_usd) - flight["reserved_cost_usd"]
            self.state["in_flight"] = None
        self.state["service_errors"] = self.state["service_errors"] + 1 if service_error else 0
        self._touch()
        return self.state["service_errors"]

    def note_child(self, pid, cmd):
        child = {"pid": pid, "cmd": cmd}
        if self.run is not None and child not in self.run["children"]:
            self.run["children"].append(child)
            self.shared["active"]["children"].append(child)
            atomic_json(self.shared_path, self.shared)
            self._touch()

    def stop(self, reason):
        """Điều kiện dừng của giao thức: ghi tệp dừng để lần sau không tự nối."""
        write_stop(self.stop_path, reason, self.clock)
        self.end = f"stopped: {reason}"

    def _on_signal(self, number_, _frame):
        for sig, previous in self._handlers.items():
            signal.signal(sig, previous)  # tín hiệu thứ hai thoát ngay theo mặc định
        self._handlers = {}
        name = signal.Signals(number_).name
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
                lost = self.state["in_flight"]
                if lost:
                    self.state["unrecorded"].append(lost)  # giữ nguyên chi phí tối đa đã giữ chỗ
                    self.state["in_flight"] = None
                if kind is not None and not self.end:
                    self.end = f"error: {kind.__name__}: {error}"
                if (kind is not None or lost) and not stopped(self.stop_path):
                    write_stop(self.stop_path, f"Lần chạy kết thúc bất thường ({self.end or 'còn lượt dở'}). "
                               "Kiểm vết trước khi gỡ.", self.clock)
                self.run["ended_at"] = self.clock()
                self.run["end"] = self.end or "completed"
                self._save()
                active = self.shared["active"]
                self.shared["runs"].append({**active, "end": self.run["end"], "ended_at": iso(self.run["ended_at"])})
                self.shared["active"] = None
                atomic_json(self.shared_path, self.shared)
        finally:
            self._stack.close()
        return False

    def _touch(self):
        self.run["last_seen"] = self.clock()
        self._save()

    def _save(self):
        atomic_json(self.path, self.state)

    def summary(self):
        return {"sent": self.state["sent"], "unrecorded": len(self.state["unrecorded"]) + bool(self.state["in_flight"]),
                "legacy_unrecorded": (self.state.get("legacy") or {}).get("unrecorded_requests", 0),
                "elapsed_seconds": round(self.elapsed(), 1), "cost_usd": round(self.state["cost_usd"], 6),
                "service_errors": self.state["service_errors"], "limits": self.limits,
                "end": self.end or "completed", "runs": len(self.state["runs"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    stop = sub.add_parser("stop", help="Ghi tệp dừng. Bộ chạy dừng ở lần kiểm kế và không tự khởi động lại.")
    stop.add_argument("stop_file", type=Path)
    stop.add_argument("reason")
    check = sub.add_parser("check", help="In tệp dừng, mã dừng và sổ chung")
    check.add_argument("stop_file", type=Path)
    remove = sub.add_parser("clear", help="Gỡ đúng tệp dừng đang có, khi không có lần chạy nào hoạt động")
    remove.add_argument("stop_file", type=Path)
    remove.add_argument("stop_id")
    remove.add_argument("evidence")
    status = sub.add_parser("status", help="In guard.json của một thư mục chạy")
    status.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "stop":
        write_stop(args.stop_file, args.reason)
        print(json.dumps({"stop": read_stop(args.stop_file), "stop_id": stop_id(args.stop_file)}, ensure_ascii=False))
    elif args.command == "check":
        path = shared_dir(args.stop_file) / "state.json"
        shared = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        print(json.dumps({"stop": read_stop(args.stop_file),
                          "stop_id": stop_id(args.stop_file) if stopped(args.stop_file) else None,
                          "active": shared.get("active"), "last_run": (shared.get("runs") or [None])[-1],
                          "clears": shared.get("clears", [])}, ensure_ascii=False, indent=1))
    elif args.command == "clear":
        try:
            entry = clear(args.stop_file, args.stop_id, args.evidence)
        except Refused as error:
            print(f"TỪ CHỐI GỠ DỪNG: {error}", file=sys.stderr)
            sys.exit(Refused.exit_code)
        print(json.dumps(entry, ensure_ascii=False))
    else:
        path = args.output / "guard.json"
        if not path.exists():
            sys.exit("Chưa có guard.json.")
        print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
