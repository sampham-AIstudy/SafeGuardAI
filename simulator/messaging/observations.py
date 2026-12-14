"""Giao từng phần có quyền theo nhịp trong bản xuất của Lab.

    python3 -m simulator.messaging.observations luong.json

JSONL mô tả phần được giao, phần bị che và tham chiếu vừa mất hiệu lực.
Trình đọc chạy trong cùng tiến trình dùng read() để lấy chữ hoặc byte theo
tham chiếu của lượt hiện hành. Nhật ký nền tảng đầy đủ ở phía bộ điều phối.
"""

import argparse
import copy
import json
import sys

from simulator.messaging import protocol
from simulator.messaging.state import SAFEGUARD, PlatformState


class ObservationGate:
    """Duy trì tham chiếu theo các sự kiện nền tảng đã đến hạn giao."""

    def __init__(self, session: str):
        self._session = session
        self._state = PlatformState()
        self._active = {}

    def deliver(self, event: dict) -> dict | None:
        self._state.apply(event)
        return self._observe(event)

    def _observe(self, event: dict) -> dict | None:
        kind = event["loai"]
        frame = {"su_kien": event["id"], "nhip": event["gio_giao"], "loai": kind,
                 "hoi_thoai": event["hoi_thoai"]}
        if kind == "mo_hoi_thoai":
            return {**frame, **{key: copy.deepcopy(event[key]) for key in ("thanh_vien", "bao_ve", "ten")}}
        if kind == "kha_nang":
            return {**frame, "cho_go": event["cho_go"]}
        if kind == "bien_nhan":
            return None
        tin = event["tin"]
        version = self._state.current(tin)
        if version is None:
            # Quyền đặt trong thao tác gửi được áp trước khi giao bản đầu tiên.
            return None
        frame.update(tin=tin, ban=version["ban"], nhan=[], mat=[], bi_che=[])
        active = self._active.setdefault(tin, {})
        codes = [event["phan"]] if kind == "quyen" else list(dict.fromkeys(
            [*active, *(part["ma"] for part in version["phan"])]))
        for code in codes:
            part, reason = self._state.access(SAFEGUARD, tin, code)
            previous = active.get(code)
            if part is not None and previous is not None and previous["tham_chieu"]["ban"] == version["ban"]:
                continue
            if previous is not None:
                del active[code]
                frame["mat"].append({"tham_chieu": dict(previous["tham_chieu"]), "ly_do": reason or "doi_ban"})
            if reason == "khong_co_quyen":
                frame["bi_che"].append(code)
            if part is not None:
                ref = {"phien": self._session, "hoi_thoai": event["hoi_thoai"], "tin": tin,
                       "ban": version["ban"], "phan": code, "lan_giao": event["id"]}
                delivery = {"tham_chieu": ref, "nguoi_gui": self._state.messages[tin]["nguoi_gui"],
                            "du_lieu": dict(part)}
                active[code] = delivery
                frame["nhan"].append(copy.deepcopy(delivery))
        return frame

    def _delivery(self, ref: dict) -> dict | None:
        if not isinstance(ref, dict) or not all(isinstance(ref.get(key), str) for key in ("tin", "phan")):
            return None
        delivery = self._active.get(ref["tin"], {}).get(ref["phan"])
        return delivery if delivery and delivery["tham_chieu"] == ref else None

    def is_current(self, ref: dict) -> bool:
        """Kiểm lại quyền, bản và lượt cấp trước khi dùng kết quả đã tính."""
        return self._delivery(ref) is not None


class ObservationReplay(ObservationGate):
    """Phát lại Lab theo thứ tự sự kiện, giữ hiệu lực đến hết lượt hiện tại."""

    def __init__(self, stream: dict):
        problems = protocol.validate(stream)
        if problems:
            raise ValueError("Luồng Lab không hợp lệ: " + "; ".join(problems[:5]))
        if any(event["gio_phat"] != event["gio_giao"] for event in stream["su_kien"]):
            raise ValueError("Phát lại theo phần hiện chỉ hỗ trợ bản xuất Lab giao ngay trong nhịp phát.")
        events = stream["su_kien"]
        super().__init__(stream.get("phien") or protocol.sha256(
            json.dumps(events, sort_keys=True, ensure_ascii=False).encode("utf-8")))
        self._events = iter(copy.deepcopy(events))
        self._assets, _ = protocol.decode_assets(stream)

    def __iter__(self):
        return self

    def __next__(self) -> dict:
        for event in self._events:
            frame = self.deliver(event)
            if frame is not None:
                return frame
        raise StopIteration

    def read(self, ref: dict) -> str | bytes:
        """Chỉ mở được đúng lần giao còn hiệu lực. Byte hỏng hoặc thiếu báo lỗi."""
        delivery = self._delivery(ref)
        if delivery is None:
            raise PermissionError("Phần không thuộc lượt giao còn hiệu lực.")
        part = delivery["du_lieu"]
        if part["loai"] == "chu":
            return part["noi_dung"]
        try:
            return self._assets[part["tai_san"]]
        except KeyError:
            raise FileNotFoundError("Tệp thiếu byte hoặc không qua kiểm tra toàn vẹn.") from None


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stream", help="Bản xuất luồng nền tảng của Lab")
    args = parser.parse_args(argv)
    with open(args.stream, encoding="utf-8") as handle:
        replay = ObservationReplay(json.load(handle))
    for frame in replay:
        json.dump(frame, sys.stdout, ensure_ascii=False)
        print()


if __name__ == "__main__":
    main()
