"""Platform-side engine systems that never run a Core.

The Lab engine still closes ticks, delivers platform events and applies card commands. New sessions use
NoCore: it never produces a card. Sessions created with a retired system (v1, im_lang, tu_khoa) are rebuilt
with RecordedSystem: it feeds back the commands that the retired system recorded in the saved trace so the
card history stays as it was, without constructing or calling the retired system. Events that have no saved
row get no command.
"""

from collections import deque
from dataclasses import dataclass


NO_CORE = "khong_core"
RETIRED_NOTE = "core_cu_da_tat"


@dataclass
class Output:
    commands: list
    trace: dict


class NoCore:
    """Engine system for new Lab sessions. Core runs live in core_runs, outside the engine."""

    name = NO_CORE
    wakes = False

    def handle(self, event: dict, now: int) -> Output:
        return Output([], {"he": NO_CORE, "su_kien": event["id"], "loai": event["loai"],
                           "hoi_thoai": event.get("hoi_thoai"), "gio_giao": now, "quyet_dinh": []})

    def wake(self, now: int) -> list:
        return []

    def feedback(self, command, want, response, now):   # Never called: NoCore sends no command.
        return {"trang_thai": "khong_gui"}


class RecordedSystem:
    """Replay saved trace rows of a retired system. Never imports or runs that system."""

    def __init__(self, name: str, rows: list[dict]):
        self.name = name
        self.now = -1
        self.by_event: dict[tuple, deque] = {}
        self.timers: dict[int, list[dict]] = {}
        for row in rows:
            if row.get("su_kien") is None:
                self.timers.setdefault(row.get("gio_giao"), []).append(row)
            else:
                self.by_event.setdefault((row["su_kien"], row.get("gio_giao")), deque()).append(row)
        self.states: deque = deque()

    def _output(self, row: dict) -> Output:
        if "loi" in row:
            kind, _, message = row["loi"].partition(": ")
            raise type(kind or "RecordedError", (Exception,), {})(message)
        sends = row.get("gui", [])
        self.states.extend(dict(send.get("he_ghi") or {"trang_thai": "da_ap_dung"}) for send in sends)
        trace = {k: v for k, v in row.items() if k not in ("gui", "do")}
        return Output([(dict(send["lenh"]), None) for send in sends], trace)

    def handle(self, event: dict, now: int) -> Output:
        self.now = now
        queue = self.by_event.get((event["id"], now))
        if queue:
            return self._output(queue.popleft())
        return Output([], {"he": RETIRED_NOTE, "su_kien": event["id"], "loai": event["loai"],
                           "hoi_thoai": event.get("hoi_thoai"), "gio_giao": now, "quyet_dinh": [],
                           "ghi_chu": "Core cũ đã tắt. Sự kiện mới không được xử lý."})

    @property
    def wakes(self) -> bool:
        return any(tick is not None and tick > self.now and rows for tick, rows in self.timers.items())

    def wake(self, now: int) -> list[Output]:
        self.now = now
        return [self._output(row) for row in self.timers.pop(now, [])]

    def feedback(self, command, want, response, now) -> dict:
        return self.states.popleft() if self.states else {"trang_thai": "da_ap_dung" if response.get("chap_nhan")
                                                          else "tu_choi"}
