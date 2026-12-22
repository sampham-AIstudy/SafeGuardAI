"""Nền tảng nhắn tin mô phỏng: chiếu quyền trước khi giao, nhận lệnh cảnh báo, lưu và cho xem nội dung thật.

Nền tảng biết sự thật của chính nó (thành viên, khả năng gỡ, quyền đọc, thu hồi, lúc tạm lỗi) theo giờ phát sinh,
độc lập với lúc hệ được giao sự kiện.

- `gate`: trước khi giao một tin hay bản sửa, nền tảng kiểm quyền đọc và thu hồi tại giờ giao. Không có quyền
  thì chỉ giao siêu dữ liệu (`an_noi_dung`), không có nội dung và người gửi. Khi giao thông báo cấp lại quyền,
  nền tảng giao kèm bản mới nhất đã đến hạn giao của tin đó (`cap_lai`), trừ khi tin đã bị thu hồi.
- Mỗi lệnh được ghi lại cùng kết quả và số sự kiện đã giao trước nó (`sau_giao`). Chỉ lệnh được chấp nhận mới
  đổi thẻ người nhận thấy, sau `tre_hien_thi` tick. Lúc thay đổi thực sự áp lên màn hình được ghi bằng đồng hồ
  thực (`ap_dung_ns`) khi bộ điều khiển chuyển tới tick đó (`advance`).
"""

from dataclasses import dataclass, field
import time
from typing import Literal

from simulator import feed

ACTIONS = {"tao": "create", "cap_nhat": "update", "go": "revoke"}


@dataclass(frozen=True)
class DisplayChange:
    tick: int
    action: Literal["create", "update", "revoke"]
    basis: tuple[str, ...]
    accepted: bool


@dataclass
class Card:
    noi_dung: str
    muc_kiem: tuple[str, ...]
    can_cu: tuple[str, ...]
    phien_ban: int
    hien_tu: int


@dataclass
class _Conversation:
    members: list[tuple[int, str, bool]] = field(default_factory=list)  # (giờ phát, thành viên, có mặt)
    revocable: list[tuple[int, bool]] = field(default_factory=list)

    def member(self, who: str, tick: int) -> bool:
        present = False
        for sent, person, state in self.members:
            if sent <= tick and person == who:
                present = state
        return present

    def can_revoke(self, tick: int) -> bool:
        allowed = True
        for sent, state in self.revocable:
            if sent <= tick:
                allowed = state
        return allowed


def _truth(stream: dict):
    """Quyền đọc và thu hồi theo giờ phát (sự thật của nền tảng); bản truyền lại không đổi sự thật.

    Một thay đổi (giờ phát p, vị trí i trong tệp) đã xảy ra khi giao sự kiện ở vị trí j tại tick t nếu p < t,
    hoặc p == t và i < j: cùng tick thì theo thứ tự xảy ra ghi trong tệp.
    """
    permissions: dict[tuple, list] = {}
    withdrawn: dict[tuple, list] = {}
    seen = set()
    for position, event in enumerate(stream["su_kien"]):
        if event["id"] in seen:
            continue
        seen.add(event["id"])
        key = (event["hoi_thoai"], event.get("tin"))
        if event["loai"] == "quyen":
            permissions.setdefault(key, []).append((event["gio_phat"], position, event["doc_duoc"]))
        elif event["loai"] == "thu_hoi_tin":
            withdrawn.setdefault(key, []).append((event["gio_phat"], position))
    for rows in permissions.values():
        rows.sort()

    def happened(sent, where, tick, position):
        return sent < tick or (sent == tick and where < position)

    def readable(key, tick, position):
        state = True
        for sent, where, allowed in permissions.get(key, ()):
            if happened(sent, where, tick, position):
                state = allowed
        return state

    def gone(key, tick, position):
        return any(happened(sent, where, tick, position) for sent, where in withdrawn.get(key, ()))
    return readable, gone


def redact(event: dict, reason: str) -> dict:
    return {**{k: v for k, v in event.items() if k not in ("noi_dung", "nguoi_gui")}, "an_noi_dung": reason}


def gate(stream: dict) -> list[tuple[int, dict]]:
    """Dãy sự kiện hệ thực sự nhận: đã chiếu trường, chiếu quyền đọc và thu hồi, kèm bản cấp lại."""
    readable, gone = _truth(stream)
    events = stream["su_kien"]
    order = sorted(range(len(events)), key=lambda i: (events[i]["gio_giao"], i))
    delivered: dict[tuple, dict] = {}   # bản mới nhất đã đến hạn giao của mỗi tin (nội dung đầy đủ)
    announced = set()
    out = []
    for position, (tick, event) in zip(order, feed.deliveries(stream)):
        key = (event["hoi_thoai"], event.get("tin"))
        if event["loai"] in ("tin", "sua"):
            if key not in delivered or delivered[key]["ban"] < event["ban"]:
                delivered[key] = event
            reason = ("da_thu_hoi" if gone(key, tick, position)
                      else None if readable(key, tick, position) else "khong_co_quyen")
            out.append((tick, redact(event, reason) if reason else event))
            continue
        out.append((tick, event))
        after = position + 1   # thông báo cấp quyền đã xảy ra
        if (event["loai"] == "quyen" and event["doc_duoc"] and event["id"] not in announced
                and readable(key, tick, after) and not gone(key, tick, after) and key in delivered):
            out.append((tick, {**delivered[key], "gio_giao": tick, "cap_lai": True}))
        announced.add(event["id"])
    return out


class Platform:
    def __init__(self, stream: dict):
        config = stream.get("nen_tang", {})
        self.delay = config.get("tre_hien_thi", 0)
        self.outages = config.get("tu_choi", [])
        self.conversations: dict[str, _Conversation] = {}
        seen = set()
        for event in sorted(stream["su_kien"], key=lambda e: e["gio_phat"]):
            if event["id"] in seen:
                continue
            seen.add(event["id"])
            conv = self.conversations.setdefault(event["hoi_thoai"], _Conversation())
            if event["loai"] == "mo_hoi_thoai":
                conv.members.extend((event["gio_phat"], who, True) for who in event["thanh_vien"])
                conv.revocable.append((event["gio_phat"], event.get("cho_go", True)))
            elif event["loai"] in ("vao", "roi"):
                conv.members.append((event["gio_phat"], event["thanh_vien"], event["loai"] == "vao"))
            elif event["loai"] == "kha_nang":
                conv.revocable.append((event["gio_phat"], event["cho_go"]))
        self.feed = gate(stream)
        self.handed = 0   # số sự kiện của `feed` bộ điều khiển đã giao cho hệ
        self.cards: dict[tuple[str, str], Card] = {}
        self.log: list[dict] = []
        self.changes: dict[tuple[str, str], list[DisplayChange]] = {}
        self.history: dict[tuple[str, str], list[tuple[int, Card | None]]] = {}

    def _reject(self, command: dict, now: int) -> str | None:
        conv = self.conversations.get(command.get("hoi_thoai"))
        action = command.get("hanh_dong")
        if conv is None:
            return "hoi_thoai_khong_ton_tai"
        if action not in ACTIONS:
            return "hanh_dong_khong_hop_le"
        for window in self.outages:
            if (window.get("hoi_thoai") in (None, command["hoi_thoai"]) and window["tu"] <= now <= window["den"]
                    and window.get("hanh_dong") in (None, action)):
                return "nen_tang_tam_loi"
        key = (command["hoi_thoai"], command.get("nguoi_nhan"))
        current = self.cards.get(key)
        if action == "tao" and current is not None:
            return "da_co_the"
        if action in ("cap_nhat", "go") and current is None:
            return "khong_co_the"
        if action in ("tao", "cap_nhat"):
            if not conv.member(command.get("nguoi_nhan"), now):
                return "nguoi_nhan_khong_trong_hoi_thoai"
            if not str(command.get("noi_dung") or "").strip():
                return "noi_dung_rong"
        if action == "go" and not conv.can_revoke(now):
            return "nen_tang_khong_cho_go"
        return None

    def command(self, command: dict, now: int) -> dict:
        """Nhận một lệnh tại tick `now`; trả kết quả cho hệ."""
        reason = self._reject(command, now)
        key = (command.get("hoi_thoai"), command.get("nguoi_nhan"))
        shown = now + self.delay
        result = {"chap_nhan": reason is None, "ly_do": reason, "hien_tu": None if reason else shown}
        current = self.cards.get(key)
        if reason is None:
            if command["hanh_dong"] == "go":
                self.cards.pop(key)
                card = None
            else:
                card = Card(command["noi_dung"], tuple(command.get("muc_kiem", ())),
                            tuple(command.get("can_cu", ())), (current.phien_ban + 1) if current else 1, shown)
                self.cards[key] = card
            result["phien_ban"] = None if card is None else card.phien_ban
            self.history.setdefault(key, []).append((shown, card))
        self.changes.setdefault(key, []).append(DisplayChange(
            shown, ACTIONS.get(command.get("hanh_dong"), "update"), tuple(command.get("can_cu", ())), reason is None))
        clock = time.perf_counter_ns()
        self.log.append({"so": len(self.log), "gio": now, "sau_giao": self.handed, "dong_ho_ns": clock,
                         "lenh": command, **result,
                         "ap_dung_ns": clock if reason is None and self.delay == 0 else None})
        return result

    def due(self, tick: int) -> bool:
        """Có thay đổi đã nhận đang chờ áp lên màn hình ở `tick` không."""
        return any(e["chap_nhan"] and e["ap_dung_ns"] is None and e["hien_tu"] == tick for e in self.log)

    def advance(self, tick: int) -> None:
        """Áp lên màn hình mọi thay đổi đã nhận có tick hiển thị <= `tick`; ghi đồng hồ thực lúc áp."""
        clock = None
        for entry in self.log:
            if entry["chap_nhan"] and entry["ap_dung_ns"] is None and entry["hien_tu"] <= tick:
                clock = clock or time.perf_counter_ns()
                entry["ap_dung_ns"] = clock

    def screen(self, conv: str, recipient: str, tick: int) -> Card | None:
        """Thẻ người nhận thực sự thấy tại tick (sau trễ hiển thị)."""
        card = None
        for shown, state in self.history.get((conv, recipient), []):
            if shown <= tick:
                card = state
        return card
