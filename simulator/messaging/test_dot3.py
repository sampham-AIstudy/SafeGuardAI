"""Kiểm `lab-messaging/3` (đợt 3 D38): ba danh tính, hai hội thoại hai người, chuyển tiếp giữa hội thoại.

    python3 -m unittest -v simulator.messaging.test_dot3

Kết quả mong đợi viết tay trong `ca/ca-ky-vong-dot3.json`; bộ kiểm này không sửa ca đợt 1–2.
"""

import base64
import copy
import json
import unittest
from pathlib import Path

from simulator import feed
from simulator.messaging import protocol
from simulator.messaging.replay import run, v1_stream
from simulator.messaging.state import PlatformState

HERE = Path(__file__).resolve().parent
SAMPLES = HERE / "mau"
CASES = json.loads((HERE / "ca" / "ca-ky-vong-dot3.json").read_text(encoding="utf-8"))["ca"]
S3 = protocol.SCHEMA3
NAMES = {"A": "Mây", "B": "Sỏi", "C": "Bút"}
OPENINGS = [{"loai": "mo_hoi_thoai", "hoi_thoai": "hoi-thoai-1", "thanh_vien": ["A", "B"], "bao_ve": ["A"],
             "ten": {"A": "Mây", "B": "Sỏi"}, "danh_ba": {}},
            {"loai": "mo_hoi_thoai", "hoi_thoai": "hoi-thoai-2", "thanh_vien": ["A", "C"], "bao_ve": ["A", "C"],
             "ten": {"A": "Mây", "C": "Bút"}, "danh_ba": {}}]


def sample(name: str) -> bytes:
    return (SAMPLES / name).read_bytes()


def build(case: dict, schema: str = S3) -> dict:
    events = [{"id": f"p{i + 1}", **o, "gio_phat": 0, "gio_giao": 0, "nguoi": None} for i, o in enumerate(OPENINGS)]
    assets, versions = {}, {}
    for tick, who, raw in case["thao_tac"]:
        event = copy.deepcopy(raw)
        if isinstance(event.get("phan"), list):
            parts = []
            for part in event["phan"]:
                if "mau" in part:
                    data = sample(part["mau"])
                    full = protocol.file_part(part["ma"], data, part["mau"], schema, part.get("nguon"))
                    assets[full["tai_san"]] = {"kich_thuoc": len(data), "kieu": full["kieu"],
                                               "base64": base64.b64encode(data).decode("ascii")}
                    parts.append(full)
                elif "sao" in part:
                    source = versions[tuple(part["sao"])]
                    parts.append(copy.deepcopy(next(p for p in source if p["ma"] == part["ma"])))
                else:
                    parts.append(part)
            event["phan"] = parts
            versions[(event["tin"], event["ban"])] = parts
        events.append({"id": f"p{len(events) + 1}", **event, "gio_phat": tick, "gio_giao": tick, "nguoi": who})
    end = max(e["gio_giao"] for e in events) + 2
    return {"schema": schema, "hu_cau": True, "ket_thuc": end, "nen_tang": {"tre_hien_thi": 1},
            "su_kien": events, "tai_san": assets}


def strip(event: dict, keys=("id", "gio_phat", "gio_giao")) -> dict:
    return {k: v for k, v in event.items() if k not in keys}


def state_of(stream: dict, upto: int | None = None) -> PlatformState:
    """Trạng thái sau `upto` sự kiện thao tác (không tính hai sự kiện mở hội thoại); None là cả luồng."""
    state = PlatformState()
    for event in stream["su_kien"][: None if upto is None else len(OPENINGS) + upto]:
        state.apply(event)
    return state


def case(name: str) -> dict:
    return next(c for c in CASES if c["ten"] == name)


class HandWrittenCases(unittest.TestCase):
    def test_cases_validate_and_project_as_written(self):
        for item in CASES:
            with self.subTest(ca=item["ten"]):
                want = item["mong_doi"]
                stream = build(item)
                self.assertEqual(protocol.validate(stream), [])
                projected, state, projection = v1_stream(stream)
                self.assertEqual(feed.validate(projected), [])
                events = projected["su_kien"]
                self.assertEqual([strip(e) for e in events[:2]], OPENINGS)
                self.assertEqual([[e["gio_phat"], strip(e)] for e in events[2:]], want["v1"])
                self.assertEqual({f"{t}@{b}": v for (t, b), v in projection.version_map.items()}, want["ban_v1"])
                dumped = json.dumps(projected, ensure_ascii=False)
                for text in want.get("v1_khong_thay", []):
                    self.assertNotIn(text, dumped)
                for tin, shapes in want.get("dang", {}).items():
                    parts = state.current(tin)["phan"]
                    self.assertEqual([p["loai"] if p["loai"] == "chu" else p["dang"] for p in parts], shapes)
                for tin, text in want.get("chu", {}).items():
                    self.assertEqual(protocol.text_of(state.current(tin)["phan"]), text)
                for tin, sources in want.get("nguon", {}).items():
                    parts = {p["ma"]: p for p in state.current(tin)["phan"]}
                    self.assertEqual({code: parts[code].get("nguon") for code in sources}, sources)
                for tin, ref in want.get("chuyen_tiep", {}).items():
                    self.assertEqual(state.messages[tin]["chuyen_tiep"], ref)
                    self.assertEqual(state.summary()["tin"][tin]["chuyen_tiep"], ref)
                for tin, reply in want.get("tra_loi", {}).items():
                    self.assertEqual(state.messages[tin]["tra_loi"], reply)
                for tin, gone in want.get("thu_hoi", {}).items():
                    self.assertEqual(bool(state.messages[tin]["thu_hoi"]), gone)
                for tin, conv in want.get("hoi_thoai", {}).items():
                    self.assertEqual(state.summary()["tin"][tin]["hoi_thoai"], conv)

    def test_access_gate(self):
        for item in CASES:
            stream = build(item)
            for check in item["mong_doi"].get("truy_cap", []):
                with self.subTest(ca=item["ten"], check=check):
                    part, reason = state_of(stream, check["sau"]).access(check["vai"], check["tin"], check["phan"])
                    self.assertEqual(reason, check["ket_qua"])
                    self.assertEqual(part is None, reason is not None)

    def test_simulator_runs_v3_streams_with_v1_isolated_by_conversation(self):
        for item in CASES:
            with self.subTest(ca=item["ten"]):
                result = run(build(item), "v1")
                self.assertEqual(result["loi"], [])
                self.assertEqual(result["tep"]["thieu"], [])
                sim = result["mo_phong"]
                # mỗi lệnh V1 gửi gắn đúng một hội thoại; người nhận là thành viên của chính hội thoại đó
                members = {o["hoi_thoai"]: set(o["thanh_vien"]) for o in OPENINGS}
                for send in sim["lenh"]:
                    command = send["lenh"]
                    self.assertIn(command["nguoi_nhan"], members[command["hoi_thoai"]])

    def test_copy_survives_source_edit_and_withdraw(self):
        stream = build(case("chuyen_tiep_chu_va_mot_tep_roi_nguon_sua_thu_hoi"))
        before, after = state_of(stream, 2), state_of(stream)
        self.assertEqual(before.messages["m2"]["ban"], after.messages["m2"]["ban"])
        self.assertEqual(len(after.messages["m1"]["ban"]), 2)
        # cùng byte: bản sao dùng lại đúng tài sản của nguồn, không thêm tài sản mới
        self.assertEqual(len(after.assets()), 2)
        self.assertEqual(after.current("m2")["phan"][1]["tai_san"], before.current("m1")["phan"][1]["tai_san"])

    def test_conversation_lookup(self):
        state = state_of(build(case("quyen_doc_lap_o_dich")))
        self.assertEqual([c["hoi_thoai"] for c in state.conversations_of("A")], ["hoi-thoai-1", "hoi-thoai-2"])
        self.assertEqual([c["hoi_thoai"] for c in state.conversations_of("C")], ["hoi-thoai-2"])
        self.assertEqual(state.conversation_of("m2")["thanh_vien"], ["A", "C"])
        self.assertTrue(state.multi)
        self.assertEqual(state.legacy_messages()["m1"]["hoi_thoai"], "hoi-thoai-1")
        self.assertEqual([v["hoi_thoai"] for v in state.safeguard_view()], ["hoi-thoai-1", "hoi-thoai-2"])
        self.assertEqual(set(state.summary()["cac_hoi_thoai"]), {"hoi-thoai-1", "hoi-thoai-2"})


class Protocol3(unittest.TestCase):
    def test_rules(self):
        three = protocol.rules(S3)
        self.assertTrue(three["chuyen_tiep"] and three["nhieu_hoi_thoai"] and three["tra_loi"] and three["ghi_am"])
        self.assertNotIn("chuyen_tiep", protocol.rules(protocol.SCHEMA2))
        self.assertEqual(protocol.sniff(sample("clip-hu-cau.webm"), S3), ("video/webm", "video"))

    def test_validator_rejects_broken_v3_streams(self):
        forward = case("chuyen_tiep_chu_va_mot_tep_roi_nguon_sua_thu_hoi")
        voice = case("chuyen_tiep_tin_thoai_roi_tra_loi")
        alone = case("thu_hoi_rieng_ban_sao")
        F = 3    # vị trí sự kiện chuyển tiếp m2 (sau hai sự kiện mở và tin m1)

        def broken(item, fn, schema=S3):
            stream = build(item, schema)
            fn(stream)
            return protocol.validate(stream)

        def edit_copy(s):
            copy_ = s["su_kien"][F]
            s["su_kien"].insert(F + 1, {**copy_, "id": "p99", "loai": "sua", "ban": 2,
                                        "phan": [{"ma": "c1", "loai": "chu", "noi_dung": "đổi chữ bản sao"}, copy_["phan"][1]]})
            s["su_kien"][F + 1].pop("chuyen_tiep")

        def late_forward(s):          # chuyển tiếp bản 1 sau khi nguồn đã sửa thành bản 2
            moved = s["su_kien"].pop(F)
            moved.update(gio_phat=3, gio_giao=3)
            s["su_kien"].insert(F + 1, moved)

        def after_withdraw(s):
            moved = s["su_kien"].pop(F)
            moved.update(gio_phat=4, gio_giao=4)
            s["su_kien"].append(moved)

        mutations = {
            "chuyển tiếp trong cùng hội thoại": (forward, lambda s: s["su_kien"][F]["chuyen_tiep"].update(hoi_thoai="hoi-thoai-2")),
            "người chuyển không thuộc nguồn": (forward, lambda s: s["su_kien"][F].update(nguoi_gui="C", nguoi="C")),
            "chữ bản sao bị đổi": (forward, lambda s: s["su_kien"][F]["phan"][0].update(noi_dung="khác nguồn")),
            "tệp bản sao khác tệp nguồn": (forward, lambda s: s["su_kien"][F]["phan"][1].update(ten="khac.pdf")),
            "phần không có ở nguồn": (forward, lambda s: s["su_kien"][F]["phan"][1].update(ma="f9")),
            "bản nguồn cũ": (forward, late_forward),
            "nguồn đã thu hồi": (forward, after_withdraw),
            "sai tác giả": (forward, lambda s: s["su_kien"][F]["chuyen_tiep"].update(tac_gia="A")),
            "thiếu khóa chuyển tiếp": (forward, lambda s: s["su_kien"][F]["chuyen_tiep"].pop("ban")),
            "tin nguồn không có": (forward, lambda s: s["su_kien"][F]["chuyen_tiep"].update(tin="m9")),
            "chuyển tiếp kèm trả lời": (forward, lambda s: s["su_kien"][F].update(tra_loi={"tin": "m1", "ban": 1})),
            "sửa bản sao": (forward, edit_copy),
            "sửa với hội thoại khác của tin": (forward, lambda s: s["su_kien"][F + 1].update(hoi_thoai="hoi-thoai-2")),
            "người gửi không thuộc hội thoại": (alone, lambda s: s["su_kien"][-1].update(nguoi_gui="B", nguoi="B")),
            "trả lời tin của hội thoại khác": (voice, lambda s: s["su_kien"][F + 1]["tra_loi"].update(tin="m1")),
            "biên nhận của người ngoài hội thoại": (voice, lambda s: s["su_kien"][-1].update(nguoi="B")),
            "hội thoại ba người": (alone, lambda s: s["su_kien"][1].update(thanh_vien=["A", "B", "C"],
                                                                         ten={"A": "Mây", "B": "Sỏi", "C": "Bút"})),
            "mở lại hội thoại": (alone, lambda s: s["su_kien"][1].update(hoi_thoai="hoi-thoai-1")),
            "quyền khác hội thoại của tin": (alone, lambda s: s["su_kien"].insert(
                F + 1, {"id": "p98", "loai": "quyen", "hoi_thoai": "hoi-thoai-1", "tin": "m2", "phan": "c1",
                        "doc_duoc": False, "gio_phat": 2, "gio_giao": 2, "nguoi": "A"})),
            "chuyển tiếp ở định dạng /2": (forward, None),
        }
        for label, (item, fn) in mutations.items():
            with self.subTest(loi=label):
                if fn is None:
                    stream = build(item, protocol.SCHEMA2)
                    stream["su_kien"] = [stream["su_kien"][0]] + [dict(e, hoi_thoai="hoi-thoai-1")
                                                                  for e in stream["su_kien"][2:]]
                    self.assertTrue(any("chuyen_tiep" in p for p in protocol.validate(stream)))
                else:
                    self.assertNotEqual(broken(item, fn), [])

    def test_v2_stream_rules_unchanged(self):
        """Luồng /2 hai hội thoại vẫn bị từ chối như trước; luồng /3 hai hội thoại thì hợp lệ."""
        item = case("thu_hoi_rieng_ban_sao")
        stream = build(item, protocol.SCHEMA2)
        for event in stream["su_kien"]:
            event.pop("chuyen_tiep", None)
        self.assertTrue(any("một hội thoại" in p for p in protocol.validate(stream)))


if __name__ == "__main__":
    unittest.main()
