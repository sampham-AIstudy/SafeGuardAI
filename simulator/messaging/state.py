"""Sự thật nền tảng của `lab-messaging/1`, `/2` và `/3`: tin, phiên bản, phần, quyền Safeguard theo phần, thu hồi, cổng
truy cập; với `/2` thêm quan hệ trả lời và biên nhận theo người và tin; với `/3` thêm nhiều hội thoại hai người (cổng
truy cập theo hội thoại của từng tin) và quan hệ chuyển tiếp của bản sao.

Lab trực tiếp và Simulator dựng trạng thái bằng cùng lớp này, theo thứ tự sự kiện trong nhật ký.
"""

import copy

from simulator.messaging.protocol import TEXT_PART, files_of, text_of

PARTICIPANT_ROLES = ("A", "B", "C")
SAFEGUARD = "safeguard"


class PlatformState:
    def __init__(self):
        self.conversation: dict | None = None          # hội thoại mở đầu tiên (đợt 1–2 chỉ có hội thoại này)
        self.conversations: dict[str, dict] = {}       # mã hội thoại -> hội thoại, theo thứ tự mở
        self.messages: dict[str, dict] = {}
        self.revocable: list[dict] = []

    def clone(self) -> "PlatformState":
        return copy.deepcopy(self)

    # ---- áp sự kiện ----
    def _message(self, tin: str, conv: str | None = None) -> dict:
        if tin not in self.messages:
            self.messages[tin] = {"tin": tin, "nguoi_gui": None, "ban": [], "thu_hoi": None, "quyen": {},
                                  "gio_phat": None, "hoi_thoai": conv}
        return self.messages[tin]

    @property
    def multi(self) -> bool:
        """Luồng nhiều hội thoại (`lab-messaging/3`): dạng tóm tắt và bản xem có thêm trường hội thoại, chuyển tiếp."""
        return len(self.conversations) > 1

    def conversation_of(self, tin: str) -> dict | None:
        """Hội thoại của tin (tin đợt 1–2 thuộc hội thoại duy nhất)."""
        message = self.messages.get(tin)
        conv = message.get("hoi_thoai") if message else None
        return self.conversations.get(conv, self.conversation if conv is None else None)

    def members(self, conv: str) -> list[str]:
        conversation = self.conversations.get(conv)
        return list(conversation["thanh_vien"]) if conversation else []

    def conversations_of(self, person: str) -> list[dict]:
        """Các hội thoại `person` là thành viên, theo thứ tự mở."""
        return [c for c in self.conversations.values() if person in c["thanh_vien"]]

    def apply(self, event: dict) -> None:
        kind = event["loai"]
        if kind == "mo_hoi_thoai":
            conversation = {k: copy.deepcopy(event[k]) for k in ("hoi_thoai", "thanh_vien", "bao_ve", "ten")}
            conversation["danh_ba"] = copy.deepcopy(event.get("danh_ba", {}))
            self.conversations[conversation["hoi_thoai"]] = conversation
            if self.conversation is None or len(self.conversations) == 1:
                self.conversation = conversation
        elif kind == "kha_nang":
            self.revocable.append({"cho_go": event["cho_go"], "nhip": event["gio_phat"], "id": event["id"],
                                   "hoi_thoai": event.get("hoi_thoai")})
        elif kind in ("tin", "sua"):
            message = self._message(event["tin"], event.get("hoi_thoai"))
            if kind == "tin":
                message["nguoi_gui"], message["gio_phat"] = event["nguoi_gui"], event["gio_phat"]
                message["hoi_thoai"] = event.get("hoi_thoai")
                if "tra_loi" in event:
                    message["tra_loi"] = dict(event["tra_loi"])
                if "chuyen_tiep" in event:
                    message["chuyen_tiep"] = dict(event["chuyen_tiep"])
            message["ban"].append({"ban": event["ban"], "phan": copy.deepcopy(event["phan"]), "nhip": event["gio_phat"],
                                   "id": event["id"]})
        elif kind == "thu_hoi_tin":
            self._message(event["tin"])["thu_hoi"] = {"nhip": event["gio_phat"], "id": event["id"]}
        elif kind == "quyen":
            history = self._message(event["tin"], event.get("hoi_thoai"))["quyen"].setdefault(event["phan"], [])
            history.append({"doc_duoc": event["doc_duoc"], "nhip": event["gio_phat"], "id": event["id"],
                            "nguoi": event.get("nguoi")})
        elif kind == "bien_nhan":
            self._message(event["tin"]).setdefault("bien_nhan", []).append(
                {"nguoi": event["nguoi"], "ban": event["ban"], "muc": event["muc"], "nhip": event["gio_phat"],
                 "id": event["id"], "tab": event["tab"], "hien_thi": event["hien_thi"], "tieu_diem": event["tieu_diem"]})
        else:
            raise ValueError(f"loại sự kiện không có: {kind}")

    # ---- đọc ----
    def current(self, tin: str) -> dict | None:
        message = self.messages.get(tin)
        return message["ban"][-1] if message and message["ban"] else None

    def allowed(self, tin: str, code: str, tick: int | None = None) -> bool:
        """Safeguard được tiếp cận phần `code` của tin không (mặc định được), theo mọi sự kiện có giờ <= `tick`."""
        state = True
        for change in self.messages.get(tin, {}).get("quyen", {}).get(code, []):
            if tick is None or change["nhip"] <= tick:
                state = change["doc_duoc"]
        return state

    def readable(self, tin: str) -> bool:
        """Cả tin được đọc: mọi phần của phiên bản hiện hành đều được phép."""
        version = self.current(tin)
        return version is None or all(self.allowed(tin, p["ma"]) for p in version["phan"])

    def access(self, role: str, tin: str, code: str) -> tuple[dict | None, str | None]:
        """Cổng truy cập một phần; trả (phần, None) nếu được, (None, lý do) nếu không."""
        message = self.messages.get(tin)
        if message is None or not message["ban"]:
            return None, "tin_khong_ton_tai"
        conversation = self.conversation_of(tin)
        if role != SAFEGUARD and (conversation is None or role not in conversation["thanh_vien"]):
            return None, "khong_trong_hoi_thoai"
        if message["thu_hoi"]:
            return None, "tin_da_thu_hoi"
        part = next((p for p in message["ban"][-1]["phan"] if p["ma"] == code), None)
        if part is None:
            return None, "phan_khong_thuoc_ban_hien_hanh"
        if role == SAFEGUARD and not self.allowed(tin, code):
            return None, "khong_co_quyen"
        return part, None

    def receipt(self, tin: str, person: str, level: str, version: int) -> dict | None:
        """Biên nhận đầu tiên của `person` ở mức `level` cho đúng bản `version` của tin."""
        for item in self.messages.get(tin, {}).get("bien_nhan", []):
            if (item["nguoi"], item["muc"], item["ban"]) == (person, level, version):
                return item
        return None

    def safeguard_view(self) -> list[dict]:
        """Bản xem của vai Safeguard tại lúc gọi: phần bị chặn chỉ còn mã và loại."""
        out = []
        for tin in sorted(self.messages, key=lambda t: int(t[1:]) if t[1:].isdigit() else 0):
            message = self.messages[tin]
            if not message["ban"]:
                continue
            if message["thu_hoi"]:
                out.append({"tin": tin, "thu_hoi": True})
                continue
            version = message["ban"][-1]
            parts = []
            for part in version["phan"]:
                if self.allowed(tin, part["ma"]):
                    parts.append(copy.deepcopy(part))
                else:
                    parts.append({"ma": part["ma"], "loai": part["loai"], "an": "khong_co_quyen"})
            # như cổng cũ: không phần nào được phép thì cũng che người gửi
            sender = message["nguoi_gui"] if any("an" not in p for p in parts) else None
            out.append({"tin": tin, "ban": version["ban"], "nguoi_gui": sender, "phan": parts})
            if self.multi:
                out[-1]["hoi_thoai"] = message["hoi_thoai"]
        return out

    def legacy_messages(self) -> dict[str, dict]:
        """Dạng `Session.messages()` cũ (chỉ văn bản) cộng các trường phần: dùng chung cho chat và Inspector."""
        out = {}
        for tin, message in self.messages.items():
            versions = [{"ban": v["ban"], "noi_dung": text_of(v["phan"]) or "", "phan": copy.deepcopy(v["phan"]),
                         "nhip": v["nhip"], "id": v["id"]} for v in message["ban"]]
            codes = {p["ma"] for v in message["ban"] for p in v["phan"]} | set(message["quyen"])
            permissions = [{"doc_duoc": c["doc_duoc"], "nhip": c["nhip"], "id": c["id"], "nguoi": c["nguoi"], "phan": code}
                           for code in sorted(message["quyen"]) for c in message["quyen"][code]]
            permissions.sort(key=lambda c: int(c["id"][1:]))
            out[tin] = {"tin": tin, "nguoi_gui": message["nguoi_gui"], "ban": versions, "thu_hoi": message["thu_hoi"],
                        "quyen": permissions, "doc_duoc": self.readable(tin), "gio_phat": message["gio_phat"],
                        "quyen_phan": {code: self.allowed(tin, code) for code in sorted(codes)}}
            for key in ("tra_loi", "bien_nhan", "chuyen_tiep"):   # tra_loi, bien_nhan từ /2; chuyen_tiep ở /3
                if key in message:
                    out[tin][key] = copy.deepcopy(message[key])
            if self.multi:
                out[tin]["hoi_thoai"] = message["hoi_thoai"]
        return out

    def summary(self, until: int | None = None) -> dict:
        """Dạng chuẩn để so Lab với Simulator: tin, phiên bản, phần, quyền, thu hồi (sự kiện có giờ <= until)."""
        def keep(tick):
            return until is None or tick <= until
        messages = {}
        for tin, message in sorted(self.messages.items()):
            versions = [{"ban": v["ban"], "nhip": v["nhip"], "phan": v["phan"]} for v in message["ban"] if keep(v["nhip"])]
            permissions = {code: [[c["nhip"], c["doc_duoc"]] for c in history if keep(c["nhip"])]
                           for code, history in sorted(message["quyen"].items())}
            permissions = {k: v for k, v in permissions.items() if v}
            withdrawn = message["thu_hoi"]["nhip"] if message["thu_hoi"] and keep(message["thu_hoi"]["nhip"]) else None
            if versions or permissions:
                messages[tin] = {"nguoi_gui": message["nguoi_gui"] if versions else None, "ban": versions,
                                 "quyen": permissions, "thu_hoi": withdrawn}
                if "tra_loi" in message and versions:
                    messages[tin]["tra_loi"] = message["tra_loi"]
                if "chuyen_tiep" in message and versions:
                    messages[tin]["chuyen_tiep"] = message["chuyen_tiep"]
                if self.multi:
                    messages[tin]["hoi_thoai"] = message["hoi_thoai"]
                receipts = [[r["nhip"], r["nguoi"], r["ban"], r["muc"], r["hien_thi"]]
                            for r in message.get("bien_nhan", []) if keep(r["nhip"])]
                if receipts:
                    messages[tin]["bien_nhan"] = receipts
        out = {"hoi_thoai": self.conversation, "tin": messages,
               "kha_nang": [[c["nhip"], c["cho_go"]] for c in self.revocable if keep(c["nhip"])]}
        if self.multi:
            out["cac_hoi_thoai"] = copy.deepcopy(self.conversations)
            out["kha_nang"] = [[c["nhip"], c["cho_go"], c["hoi_thoai"]] for c in self.revocable if keep(c["nhip"])]
        return out

    def assets(self) -> dict[str, dict]:
        """Mọi tài sản được tham chiếu: sha256 -> {kich_thuoc, kieu}."""
        out = {}
        for message in self.messages.values():
            for version in message["ban"]:
                for part in files_of(version["phan"]):
                    out[part["tai_san"]] = {"kich_thuoc": part["kich_thuoc"], "kieu": part["kieu"]}
        return out


def text_permission(state: PlatformState, tin: str) -> bool:
    return state.allowed(tin, TEXT_PART)
