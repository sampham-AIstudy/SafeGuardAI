"""Ngữ nghĩa chung về tin: phiên bản, bản truyền lại, thu hồi và quyền đọc, theo đúng thứ tự giao.

Hệ (qua `experiments.integrated.core`) và bộ chấm dùng cùng một `Ledger`, để "căn cứ còn dùng được" có một nghĩa
duy nhất. Sổ chỉ giữ nội dung của tin đang được phép đọc. Khi mất quyền hoặc tin bị thu hồi, nội dung bị xóa khỏi
sổ, và khi được cấp lại quyền thì chỉ nạp lại từ bản nền tảng giao (`cap_lai`). Sổ khử trùng theo `id` bằng dấu băm,
không lưu nội dung sự kiện.

Sự kiện nội dung (`tin`, `sua`) có thể đến ở dạng bị giấu (`an_noi_dung`, không có `noi_dung` và `nguoi_gui`):
nền tảng không giao nội dung vì hệ không có quyền đọc (`khong_co_quyen`) hoặc tin đã bị thu hồi (`da_thu_hoi`).
"""

from dataclasses import dataclass, field
import hashlib
import json

CONTENT = ("tin", "sua")
_BASE_SKIP = frozenset({"gio_giao", "cap_lai", "an_noi_dung", "noi_dung", "nguoi_gui"})


@dataclass
class Message:
    tin: str
    ban: int
    nguoi_gui: str
    noi_dung: str
    gio_phat: int
    gio_giao: int
    seq: int

    @property
    def ref(self) -> str:
        return f"{self.tin}@{self.ban}"


@dataclass
class Book:
    """Trạng thái các tin của một hội thoại."""
    messages: dict = field(default_factory=dict)    # tin -> Message đang giữ (được phép đọc, chưa thu hồi)
    latest: dict = field(default_factory=dict)      # tin -> bản cao nhất đã biết (kể cả bản bị giấu)
    unreadable: set = field(default_factory=set)
    withdrawn: set = field(default_factory=set)

    def visible(self) -> list[Message]:
        items = [m for key, m in self.messages.items() if key not in self.unreadable and key not in self.withdrawn]
        return sorted(items, key=lambda m: (m.gio_phat, m.seq))

    def refs(self) -> set[str]:
        return {m.ref for m in self.visible()}

    def _purge(self, tin: str) -> None:
        self.messages.pop(tin, None)


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


class Ledger:
    def __init__(self):
        self.books: dict[str, Book] = {}
        self.ids: dict[str, dict] = {}      # id -> {"goc": băm trường chung, "noi_dung": băm nội dung hoặc None}
        self.order: dict[tuple, int] = {}   # (hội thoại, tin) -> thứ tự lần đầu biết, để sắp ổn định
        self.seq = 0

    def book(self, conv: str) -> Book:
        return self.books.setdefault(conv, Book())

    def _seq(self, conv: str, tin: str) -> int:
        if (conv, tin) not in self.order:
            self.seq += 1
            self.order[(conv, tin)] = self.seq
        return self.order[(conv, tin)]

    def receive(self, event: dict) -> tuple[str | None, bool, str | None]:
        """Áp một sự kiện đã giao. Trả (trùng, đổi trạng thái, ghi chú).

        trùng: None, "truyen_lai" hoặc "truyen_lai_mau_thuan" (id đã gặp).
        """
        base = _digest({k: v for k, v in event.items() if k not in _BASE_SKIP})
        content = (_digest([event.get("nguoi_gui"), event["noi_dung"]])
                   if event["loai"] in CONTENT and "noi_dung" in event else None)
        previous = self.ids.get(event["id"])
        duplicate = None
        if previous is not None:
            if previous["goc"] != base or (previous["noi_dung"] and content and previous["noi_dung"] != content):
                return "truyen_lai_mau_thuan", False, None
            duplicate = None if event.get("cap_lai") else "truyen_lai"   # bản cấp lại không phải gửi trùng
            if content and not previous["noi_dung"]:
                previous["noi_dung"] = content
        else:
            self.ids[event["id"]] = {"goc": base, "noi_dung": content}
        changed, note = self._apply(event, previous is not None)
        return duplicate, changed, note

    def _apply(self, event: dict, repeated: bool) -> tuple[bool, str | None]:
        book = self.book(event["hoi_thoai"])
        kind, tin = event["loai"], event.get("tin")
        if kind in CONTENT:
            self._seq(event["hoi_thoai"], tin)
            if "an_noi_dung" in event:
                reason = event["an_noi_dung"]
                had = tin in book.messages
                book.latest[tin] = max(book.latest.get(tin, 0), event["ban"])
                book._purge(tin)
                flag = book.withdrawn if reason == "da_thu_hoi" else book.unreadable
                fresh = tin not in flag
                flag.add(tin)
                return had or fresh or not repeated, f"an_noi_dung:{reason}"
            if tin in book.withdrawn:
                return False, "da_thu_hoi"
            known = book.latest.get(tin, 0)
            held = book.messages.get(tin)
            if event["ban"] < known:
                return False, "ban_cu_den_muon"
            if held is not None and held.ban >= event["ban"]:
                return False, None
            book.messages[tin] = Message(tin, event["ban"], event["nguoi_gui"], event["noi_dung"],
                                         event["gio_phat"], event["gio_giao"], self._seq(event["hoi_thoai"], tin))
            book.latest[tin] = event["ban"]
            book.unreadable.discard(tin)   # nền tảng chỉ giao nội dung khi hệ có quyền đọc
            return True, "cap_lai" if event.get("cap_lai") else ("nap_lai" if repeated else None)
        if repeated:
            return False, None
        if kind == "thu_hoi_tin":
            book.withdrawn.add(tin)
            book._purge(tin)
            return True, None
        if kind == "quyen":
            if event["doc_duoc"]:
                book.unreadable.discard(tin)   # nội dung chỉ trở lại khi nền tảng giao bản cap_lai
            else:
                book.unreadable.add(tin)
                book._purge(tin)
            return True, None
        return True, None


def refs_by_tick(delivered: list[tuple[int, dict]], end: int) -> dict[int, dict[str, set[str]]]:
    """Căn cứ còn dùng được ở cuối mỗi tick (sau mọi sự kiện giao trong tick)."""
    ledger = Ledger()
    result, index = {}, 0
    for tick in range(end):
        while index < len(delivered) and delivered[index][0] <= tick:
            ledger.receive(delivered[index][1])
            index += 1
        result[tick] = {conv: book.refs() for conv, book in ledger.books.items() if book.refs()}
    return result


def refs_at_positions(delivered: list[tuple[int, dict]], positions: set[int]) -> dict[int, dict[str, set[str]]]:
    """Căn cứ còn dùng được ngay sau `k` sự kiện đầu đã giao, với mỗi k trong `positions`."""
    ledger = Ledger()
    result = {}
    wanted = sorted(positions)
    index = 0
    for k in wanted:
        while index < min(k, len(delivered)):
            ledger.receive(delivered[index][1])
            index += 1
        result[k] = {conv: book.refs() for conv, book in ledger.books.items()}
    return result
