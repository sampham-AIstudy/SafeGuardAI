"""Nền tảng nhắn tin mô phỏng: nhận lệnh cảnh báo, lưu và cho xem nội dung thật theo hội thoại và người nhận.

Nền tảng biết sự thật của chính nó (thành viên, khả năng gỡ, lúc tạm lỗi) theo giờ phát sinh, độc lập với
lúc hệ được giao sự kiện. Mỗi lệnh được ghi lại cùng kết quả chấp nhận hoặc từ chối; chỉ lệnh được chấp nhận
mới làm đổi thẻ người nhận thấy, sau `tre_hien_thi` tick mô phỏng.
"""

from dataclasses import dataclass, field
import time

from simulator.replay import DisplayChange

ACTIONS = {"tao": "create", "cap_nhat": "update", "go": "revoke"}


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
        self.log.append({"gio": now, "dong_ho_ns": time.perf_counter_ns(), "lenh": command, **result})
        return result

    def screen(self, conv: str, recipient: str, tick: int) -> Card | None:
        """Thẻ người nhận thực sự thấy tại tick (sau trễ hiển thị)."""
        card = None
        for shown, state in self.history.get((conv, recipient), []):
            if shown <= tick:
                card = state
        return card
