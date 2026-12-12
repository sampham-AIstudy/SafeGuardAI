"""Phép chiếu `chieu-v1/1`: sự kiện nền tảng `lab-messaging/1` -> sự kiện `safeguard-stream/1` cho V1.

V1 chỉ nhận chữ người gửi viết, theo ngữ nghĩa sửa/thu hồi/quyền cũ. Quy tắc và thứ tự phát: xem
docs/project/lab-messaging-protocol.md, mục “Phép chiếu”. Với `lab-messaging/2`, quan hệ trả lời, biên nhận, tệp âm
thanh/video và tin thoại không tạo sự kiện V1 nào; chữ của tin trả lời được chiếu như mọi tin chữ. Với
`lab-messaging/3`, mỗi hội thoại có sự kiện mở riêng và mọi sự kiện V1 mang đúng `hoi_thoai` của tin, nên V1 giữ trạng
thái riêng từng hội thoại; bản sao chuyển tiếp được chiếu như tin chữ của người chuyển trong hội thoại đích, quan hệ
`chuyen_tiep` không thành sự kiện V1.
"""

import copy

from simulator.messaging.protocol import TEXT_PART, text_of
from simulator.messaging.state import PlatformState


class V1Projection:
    def __init__(self):
        self.messages: dict[str, dict] = {}       # tin -> {co, ban, chu, doc, thu_hoi}
        self.version_map: dict[tuple, int | None] = {}   # (tin, bản nền tảng) -> bản V1 mang chữ của bản đó
        self.count = 0                            # số sự kiện V1 đã đánh mã
        self.origin: dict[str, dict] = {}         # mã sự kiện V1 -> {nen_tang, tin, ban_nen_tang}
        self.produced: dict[str, list[str]] = {}  # mã sự kiện nền tảng -> mã sự kiện V1

    def clone(self) -> "V1Projection":
        return copy.deepcopy(self)

    def project(self, event: dict, state: PlatformState) -> list[dict]:
        """Chiếu một sự kiện đã áp vào `state`; trả sự kiện V1 đã đánh mã và giờ."""
        kind = event["loai"]
        out = []
        if kind == "mo_hoi_thoai":
            out.append({k: copy.deepcopy(event[k]) for k in ("loai", "hoi_thoai", "thanh_vien", "bao_ve", "ten", "danh_ba")
                        if k in event})
        elif kind == "kha_nang":
            out.append({"loai": "kha_nang", "hoi_thoai": event["hoi_thoai"], "cho_go": event["cho_go"]})
        elif kind in ("tin", "sua", "thu_hoi_tin", "quyen"):
            out = self._message_events(event, state)
        # bien_nhan (lab-messaging/2): tín hiệu giao diện của người nhận, không phải lời người gửi: không chiếu
        return self._stamp(out, event, state)

    def _message_events(self, event: dict, state: PlatformState) -> list[dict]:
        tin, conv = event["tin"], event["hoi_thoai"]
        message = state.messages.get(tin)
        if message is None or not message["ban"]:
            return []          # quyền đặt trước khi gửi: chờ sự kiện tin
        p = self.messages.setdefault(tin, {"co": False, "ban": 0, "chu": None, "doc": True, "thu_hoi": False})
        version = message["ban"][-1]
        text = text_of(version["phan"])
        readable = text is not None and state.allowed(tin, TEXT_PART)
        sender = message["nguoi_gui"]
        out = []
        if message["thu_hoi"] and p["co"] and not p["thu_hoi"]:
            out.append({"loai": "thu_hoi_tin", "hoi_thoai": conv, "tin": tin, "nguoi_gui": sender})
            p["thu_hoi"] = True
        if not readable and p["doc"] and (p["co"] or text is not None):
            out.append({"loai": "quyen", "hoi_thoai": conv, "tin": tin, "doc_duoc": False})
            p["doc"] = False
        if not message["thu_hoi"] and text is not None:
            if not p["co"]:
                p.update(co=True, ban=1, chu=text)
                out.append({"loai": "tin", "hoi_thoai": conv, "tin": tin, "ban": 1, "nguoi_gui": sender, "noi_dung": text})
            elif text != p["chu"]:
                p.update(ban=p["ban"] + 1, chu=text)
                out.append({"loai": "sua", "hoi_thoai": conv, "tin": tin, "ban": p["ban"], "nguoi_gui": sender,
                            "noi_dung": text})
        if readable and not p["doc"]:
            out.append({"loai": "quyen", "hoi_thoai": conv, "tin": tin, "doc_duoc": True})
            p["doc"] = True
        if event["loai"] in ("tin", "sua"):
            self.version_map[(tin, version["ban"])] = p["ban"] if text is not None and text == p["chu"] else None
        return out

    def _stamp(self, events: list[dict], source: dict, state: PlatformState) -> list[dict]:
        stamped = []
        for item in events:
            self.count += 1
            code = f"e{self.count}"
            stamped.append({"id": code, **item, "gio_phat": source["gio_phat"], "gio_giao": source["gio_giao"]})
            version = state.current(source["tin"]) if "tin" in source else None
            self.origin[code] = {"nen_tang": source["id"], "loai_nen_tang": source["loai"], "tin": source.get("tin"),
                                 "ban_nen_tang": version["ban"] if version else None}
        self.produced[source["id"]] = [e["id"] for e in stamped]
        return stamped


def project_all(events: list[dict]) -> tuple[list[dict], PlatformState, V1Projection]:
    """Chiếu cả nhật ký nền tảng theo thứ tự; trả (sự kiện V1, trạng thái nền tảng, phép chiếu)."""
    state, projection, out = PlatformState(), V1Projection(), []
    for event in events:
        state.apply(event)
        out.extend(projection.project(event, state))
    return out, state, projection
