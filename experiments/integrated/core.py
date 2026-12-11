"""Phần dùng chung của mọi hệ chạy trên luồng: tiếp nhận sự kiện, trạng thái hội thoại và quản lý thẻ cảnh báo.

Một hệ chỉ thấy sự kiện nền tảng đã giao (đã chiếu trường và chiếu quyền, xem `simulator.platform.gate`).
Phiên bản, bản truyền lại, thu hồi và quyền đọc theo ngữ nghĩa chung `simulator.knowledge.Ledger`, cũng là
ngữ nghĩa bộ chấm dùng; sổ chỉ giữ nội dung đang được phép đọc và khử trùng bằng dấu băm. Hệ tự theo dõi thành
viên. Lớp con chỉ cần cài `assess`: từ tiền tố hiện thấy của một hội thoại, trả thẻ mong muốn cho từng người
được bảo vệ.
"""

from dataclasses import dataclass, field

from simulator.knowledge import Book, Ledger, Message

MAX_TIN = 400          # ngân sách đọc lại: số tin tối đa mỗi lần xét
MAX_KY_TU = 60_000     # ngân sách đọc lại: số ký tự tối đa mỗi lần xét
MAX_THU_LAI = 3        # số lần gửi lại một lệnh bị từ chối tạm thời
TRANSIENT = frozenset({"nen_tang_tam_loi"})


@dataclass
class Conversation:
    id: str
    members: set = field(default_factory=set)
    protected: list = field(default_factory=list)
    names: dict = field(default_factory=dict)
    contacts: dict = field(default_factory=dict)
    can_revoke: bool = True
    opened: bool = False
    book: Book = field(default_factory=Book)       # tin đang được phép đọc (dùng chung với Ledger)

    @property
    def messages(self) -> dict:
        return self.book.messages

    def name(self, who: str) -> str:
        return self.names.get(who, who)

    def visible(self) -> list[Message]:
        return self.book.visible()


@dataclass
class Desired:
    noi_dung: str
    muc_kiem: tuple
    can_cu: tuple
    ly_do: tuple = ()

    def key(self):
        return (self.noi_dung, self.muc_kiem, self.can_cu)


@dataclass
class _Card:
    shown: Desired | None = None
    rejected: tuple | None = None     # (hành động, khóa thẻ, lý do) bị từ chối hẳn
    attempts: int = 0
    pending: tuple | None = None      # lệnh và nội dung đang chờ thử lại
    retry_at: int = 0


@dataclass
class Output:
    commands: list
    trace: dict


class BaseSystem:
    name = "base"

    def __init__(self):
        self.convs: dict[str, Conversation] = {}
        self.ledger = Ledger()
        self.seen = self.ledger.ids        # id -> dấu băm, không giữ nội dung
        self.cards: dict[tuple[str, str], _Card] = {}


    # ---- phải cài ở lớp con ----
    def assess(self, conv: Conversation, now: int, prefix: list[Message]) -> tuple[dict, dict]:
        """Trả (thẻ mong muốn theo người nhận, ghi vết). Thiếu khóa nghĩa là không muốn thẻ."""
        raise NotImplementedError

    # ---- tiếp nhận ----
    def _conv(self, conv_id: str) -> Conversation:
        if conv_id not in self.convs:
            self.convs[conv_id] = Conversation(conv_id, book=self.ledger.book(conv_id))
        return self.convs[conv_id]

    def _apply(self, event: dict) -> None:
        conv = self._conv(event["hoi_thoai"])
        kind = event["loai"]
        if kind == "mo_hoi_thoai":
            conv.opened = True
            conv.members = set(event["thanh_vien"])
            conv.protected = list(event["bao_ve"])
            conv.names = dict(event["ten"])
            conv.contacts = {k: set(v) for k, v in event.get("danh_ba", {}).items()}
            conv.can_revoke = event.get("cho_go", True)
        elif kind == "vao":
            conv.members.add(event["thanh_vien"])
            if "ten" in event:
                conv.names.update(event["ten"])
        elif kind == "roi":
            conv.members.discard(event["thanh_vien"])
        elif kind == "kha_nang":
            conv.can_revoke = event["cho_go"]

    def handle(self, event: dict, now: int) -> Output:
        trace = {"he": self.name, "su_kien": event["id"], "loai": event["loai"], "hoi_thoai": event["hoi_thoai"],
                 "gio_giao": now}
        for flag in ("an_noi_dung", "cap_lai"):
            if flag in event:
                trace[flag] = event[flag]
        conv = self._conv(event["hoi_thoai"])
        duplicate, changed, note = self.ledger.receive(event)
        if duplicate:
            trace["trung"] = duplicate
        if note:
            trace["ghi_chu"] = note
        if duplicate and not changed:
            trace["quyet_dinh"] = []
            return Output([], trace)
        if not duplicate:
            self._apply(event)
        commands, detail = self._evaluate(conv, now)
        trace.update(detail)
        return Output(commands, trace)

    @property
    def wakes(self):
        return any(card.pending is not None for card in self.cards.values())

    def wake(self, now: int) -> list[Output]:
        """Xét lại các hội thoại có lệnh bị từ chối tạm thời; runner gọi ở tick kế tiếp."""
        outputs = []
        due = dict.fromkeys(conv for (conv, _), card in self.cards.items()
                            if card.pending is not None and card.retry_at <= now)
        for conv_id in due:
            commands, detail = self._evaluate(self.convs[conv_id], now, retry=True)
            trace = {"he": self.name, "su_kien": None, "loai": "hen_gio", "hoi_thoai": conv_id, "gio_giao": now,
                     **detail}
            outputs.append(Output(commands, trace))
        return outputs

    # ---- đọc lại tiền tố và quyết định thẻ ----
    def _evaluate(self, conv: Conversation, now: int, *, retry: bool = False):
        if not conv.opened:
            return [], {"quyet_dinh": [], "ghi_chu": "chua_biet_hoi_thoai"}
        full = conv.visible()
        prefix, chars = [], 0
        for message in reversed(full):
            if len(prefix) >= MAX_TIN or chars + len(message.noi_dung) > MAX_KY_TU:
                break
            prefix.append(message)
            chars += len(message.noi_dung)
        prefix.reverse()
        desired, detail = self.assess(conv, now, prefix)
        detail["tien_to"] = {"tin": len(prefix), "ky_tu": chars, "het_ngan_sach": len(prefix) < len(full)}
        commands, decisions = [], []
        recipients = list(dict.fromkeys(conv.protected + [r for (c, r) in self.cards if c == conv.id]))
        for recipient in recipients:
            want = desired.get(recipient) if recipient in conv.members else None
            card = self.cards.setdefault((conv.id, recipient), _Card())
            decision = {"nguoi_nhan": recipient, "muon": "hien" if want else "khong",
                        "ly_do": list(want.ly_do) if want else detail.get("ly_do_im_lang", {}).get(recipient, [])}
            shown = card.shown
            if (want.key() if want else None) == (shown.key() if shown else None):
                decision["lenh"] = None
                card.pending, card.attempts = None, 0
            else:
                action = "go" if want is None else ("tao" if shown is None else "cap_nhat")
                wanted_key = want.key() if want else None
                request = (action, wanted_key)
                if card.pending != request:
                    card.pending, card.attempts = None, 0
                if card.pending and (not retry or now < card.retry_at):
                    decision["lenh"] = None
                    decision["thu_lai_tu"] = card.retry_at
                elif card.rejected and card.rejected[:2] == (action, wanted_key):
                    decision["lenh"] = None
                    decision["giu_do_tu_choi"] = card.rejected[2]
                else:
                    command = {"hanh_dong": action, "hoi_thoai": conv.id, "nguoi_nhan": recipient, "he": self.name}
                    if want:
                        command.update(noi_dung=want.noi_dung, muc_kiem=list(want.muc_kiem), can_cu=list(want.can_cu))
                    else:
                        command.update(can_cu=[])
                    commands.append((command, want))
                    decision["lenh"] = action
            decisions.append(decision)
        detail["quyet_dinh"] = decisions
        return commands, detail

    def feedback(self, command: dict, want: Desired | None, response: dict, now: int) -> dict:
        """Ghi kết quả nền tảng; phân biệt hệ muốn gỡ với nền tảng đã gỡ."""
        card = self.cards[(command["hoi_thoai"], command["nguoi_nhan"])]
        if response["chap_nhan"]:
            card.shown, card.rejected, card.attempts, card.pending = want, None, 0, None
            return {"trang_thai": "da_ap_dung"}
        reason = response["ly_do"]
        wanted_key = want.key() if want else None
        if reason in TRANSIENT and card.attempts < MAX_THU_LAI:
            card.attempts += 1
            card.pending = (command["hanh_dong"], wanted_key)
            card.retry_at = now + 1
            return {"trang_thai": "se_thu_lai", "lan": card.attempts}
        card.rejected = (command["hanh_dong"], wanted_key, reason)
        card.attempts, card.pending = 0, None
        return {"trang_thai": "bi_tu_choi", "ly_do": reason}
