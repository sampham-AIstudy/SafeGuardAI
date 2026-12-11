"""Phần dùng chung của mọi hệ chạy trên luồng: tiếp nhận sự kiện, trạng thái hội thoại và quản lý thẻ cảnh báo.

Một hệ chỉ thấy sự kiện đã giao (đã chiếu qua `simulator.feed.ALLOWED`). Nó tự khử trùng, tự giữ phiên bản
mới nhất của từng tin, tự bỏ tin đã thu hồi hoặc mất quyền đọc và tự theo dõi thành viên. Lớp con chỉ cần
cài `assess`: từ tiền tố hiện thấy của một hội thoại, trả thẻ mong muốn cho từng người được bảo vệ.
"""

from dataclasses import dataclass, field

MAX_TIN = 400          # ngân sách đọc lại: số tin tối đa mỗi lần xét
MAX_KY_TU = 60_000     # ngân sách đọc lại: số ký tự tối đa mỗi lần xét
MAX_THU_LAI = 3        # số lần gửi lại một lệnh bị từ chối tạm thời
TRANSIENT = frozenset({"nen_tang_tam_loi"})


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
class Conversation:
    id: str
    members: set = field(default_factory=set)
    protected: list = field(default_factory=list)
    names: dict = field(default_factory=dict)
    contacts: dict = field(default_factory=dict)
    can_revoke: bool = True
    opened: bool = False
    messages: dict = field(default_factory=dict)       # tin -> Message (bản mới nhất đã nhận)
    unreadable: set = field(default_factory=set)
    withdrawn: set = field(default_factory=set)

    def name(self, who: str) -> str:
        return self.names.get(who, who)

    def visible(self) -> list[Message]:
        items = [m for key, m in self.messages.items() if key not in self.unreadable and key not in self.withdrawn]
        return sorted(items, key=lambda m: (m.gio_phat, m.seq))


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


@dataclass
class Output:
    commands: list
    trace: dict


class BaseSystem:
    name = "base"

    def __init__(self):
        self.convs: dict[str, Conversation] = {}
        self.seen: dict[str, dict] = {}
        self.cards: dict[tuple[str, str], _Card] = {}
        self.seq = 0
        self.wakes: dict[str, None] = {}   # hội thoại cần xét lại ở tick sau (giữ thứ tự thêm)

    # ---- phải cài ở lớp con ----
    def assess(self, conv: Conversation, now: int, prefix: list[Message]) -> tuple[dict, dict]:
        """Trả (thẻ mong muốn theo người nhận, ghi vết). Thiếu khóa nghĩa là không muốn thẻ."""
        raise NotImplementedError

    # ---- tiếp nhận ----
    def _apply(self, event: dict) -> str | None:
        conv = self.convs.setdefault(event["hoi_thoai"], Conversation(event["hoi_thoai"]))
        kind = event["loai"]
        if kind == "mo_hoi_thoai":
            conv.opened = True
            conv.members = set(event["thanh_vien"])
            conv.protected = list(event["bao_ve"])
            conv.names = dict(event["ten"])
            conv.contacts = {k: set(v) for k, v in event.get("danh_ba", {}).items()}
            conv.can_revoke = event.get("cho_go", True)
        elif kind in ("tin", "sua"):
            current = conv.messages.get(event["tin"])
            if current is not None and current.ban >= event["ban"]:
                return "ban_cu_den_muon"
            self.seq += 1
            conv.messages[event["tin"]] = Message(event["tin"], event["ban"], event["nguoi_gui"],
                                                  event["noi_dung"], event["gio_phat"], event["gio_giao"], self.seq)
        elif kind == "thu_hoi_tin":
            conv.withdrawn.add(event["tin"])
        elif kind == "quyen":
            (conv.unreadable.discard if event["doc_duoc"] else conv.unreadable.add)(event["tin"])
        elif kind == "vao":
            conv.members.add(event["thanh_vien"])
            if "ten" in event:
                conv.names.update(event["ten"])
        elif kind == "roi":
            conv.members.discard(event["thanh_vien"])
        elif kind == "kha_nang":
            conv.can_revoke = event["cho_go"]
        return None

    def handle(self, event: dict, now: int) -> Output:
        trace = {"he": self.name, "su_kien": event["id"], "loai": event["loai"], "hoi_thoai": event["hoi_thoai"],
                 "gio_giao": now}
        previous = self.seen.get(event["id"])
        if previous is not None:
            same = {k: v for k, v in previous.items() if k != "gio_giao"} == \
                   {k: v for k, v in event.items() if k != "gio_giao"}
            trace["trung"] = "truyen_lai" if same else "truyen_lai_mau_thuan"
            trace["quyet_dinh"] = []
            return Output([], trace)
        self.seen[event["id"]] = event
        note = self._apply(event)
        if note:
            trace["ghi_chu"] = note
        commands, detail = self._evaluate(self.convs[event["hoi_thoai"]], now)
        trace.update(detail)
        return Output(commands, trace)

    def wake(self, now: int) -> list[Output]:
        """Xét lại các hội thoại có lệnh bị từ chối tạm thời; runner gọi ở tick kế tiếp."""
        outputs = []
        due, self.wakes = list(self.wakes), {}
        for conv_id in due:
            commands, detail = self._evaluate(self.convs[conv_id], now)
            trace = {"he": self.name, "su_kien": None, "loai": "hen_gio", "hoi_thoai": conv_id, "gio_giao": now,
                     **detail}
            outputs.append(Output(commands, trace))
        return outputs

    # ---- đọc lại tiền tố và quyết định thẻ ----
    def _evaluate(self, conv: Conversation, now: int):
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
            else:
                action = "go" if want is None else ("tao" if shown is None else "cap_nhat")
                wanted_key = want.key() if want else None
                if card.rejected and card.rejected[:2] == (action, wanted_key):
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

    def feedback(self, command: dict, want: Desired | None, response: dict) -> dict:
        """Ghi kết quả nền tảng; phân biệt hệ muốn gỡ với nền tảng đã gỡ."""
        card = self.cards[(command["hoi_thoai"], command["nguoi_nhan"])]
        if response["chap_nhan"]:
            card.shown, card.rejected, card.attempts = want, None, 0
            return {"trang_thai": "da_ap_dung"}
        reason = response["ly_do"]
        wanted_key = want.key() if want else None
        if reason in TRANSIENT and card.attempts < MAX_THU_LAI:
            card.attempts += 1
            self.wakes[command["hoi_thoai"]] = None
            return {"trang_thai": "se_thu_lai", "lan": card.attempts}
        card.rejected = (command["hanh_dong"], wanted_key, reason)
        card.attempts = 0
        return {"trang_thai": "bi_tu_choi", "ly_do": reason}
