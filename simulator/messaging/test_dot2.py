"""Kiểm `lab-messaging/2` (đợt 2 D38): nhiều tệp, âm thanh/video, tin thoại, trả lời, biên nhận, liên kết.

    python3 -m unittest -v simulator.messaging.test_dot2

Kết quả mong đợi viết tay trong `ca/ca-ky-vong-dot2.json`; bộ kiểm này không sửa ca đợt 1.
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
CASES = json.loads((HERE / "ca" / "ca-ky-vong-dot2.json").read_text(encoding="utf-8"))["ca"]
OPENING = {"loai": "mo_hoi_thoai", "hoi_thoai": "hoi-thoai", "thanh_vien": ["A", "B"], "bao_ve": ["A", "B"],
           "ten": {"A": "Bút", "B": "Mây"}, "danh_ba": {}}
S2 = protocol.SCHEMA2


def sample(name: str) -> bytes:
    return (SAMPLES / name).read_bytes()


def build(case: dict, schema: str = S2) -> dict:
    events = [{"id": "p1", **OPENING, "gio_phat": 0, "gio_giao": 0, "nguoi": None}]
    assets = {}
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
                else:
                    parts.append(part)
            event["phan"] = parts
        events.append({"id": f"p{len(events) + 1}", "hoi_thoai": "hoi-thoai", **event, "gio_phat": tick,
                       "gio_giao": tick, "nguoi": who})
    end = max(e["gio_giao"] for e in events) + 2
    return {"schema": schema, "hu_cau": True, "ket_thuc": end, "nen_tang": {"tre_hien_thi": 1},
            "su_kien": events, "tai_san": assets}


def strip(event: dict, keys=("id", "gio_phat", "gio_giao", "hoi_thoai")) -> dict:
    return {k: v for k, v in event.items() if k not in keys}


def state_of(stream: dict, upto: int | None = None) -> PlatformState:
    state = PlatformState()
    for event in stream["su_kien"][: None if upto is None else upto + 1]:
        state.apply(event)
    return state


class HandWrittenCases(unittest.TestCase):
    def test_cases_validate_and_project_as_written(self):
        for case in CASES:
            with self.subTest(ca=case["ten"]):
                want = case["mong_doi"]
                stream = build(case)
                self.assertEqual(protocol.validate(stream), [])
                projected, state, projection = v1_stream(stream)
                self.assertEqual(feed.validate(projected), [])
                events = projected["su_kien"]
                self.assertEqual(strip(events[0], ("id", "gio_phat", "gio_giao")), OPENING)
                self.assertEqual([[e["gio_phat"], strip(e)] for e in events[1:]], want["v1"])
                self.assertEqual({f"{t}@{b}": v for (t, b), v in projection.version_map.items()}, want["ban_v1"])
                dumped = json.dumps(projected, ensure_ascii=False)
                for text in want.get("v1_khong_thay", []):
                    self.assertNotIn(text, dumped)
                for tin, shapes in want.get("dang", {}).items():
                    parts = state.current(tin)["phan"]
                    self.assertEqual([p["loai"] if p["loai"] == "chu" else p["dang"] for p in parts], shapes)
                    if tin in want.get("kieu", {}):
                        self.assertEqual([p.get("kieu") for p in parts], want["kieu"][tin])
                for tin, sources in want.get("nguon", {}).items():
                    parts = {p["ma"]: p for p in state.current(tin)["phan"]}
                    self.assertEqual({code: parts[code].get("nguon") for code in sources}, sources)
                for tin, reply in want.get("tra_loi", {}).items():
                    self.assertEqual(state.messages[tin]["tra_loi"], reply)
                for tin, receipts in want.get("bien_nhan", {}).items():
                    self.assertEqual(state.summary()["tin"][tin]["bien_nhan"], receipts)
                for tin, links in want.get("lien_ket", {}).items():
                    text = protocol.text_of(state.current(tin)["phan"])
                    self.assertEqual([[x["url"], x["mien"]] for x in protocol.links_of(text)], links)

    def test_access_gate(self):
        for case in CASES:
            stream = build(case)
            for check in case["mong_doi"].get("truy_cap", []):
                with self.subTest(ca=case["ten"], check=check):
                    part, reason = state_of(stream, check["sau"]).access(check["vai"], check["tin"], check["phan"])
                    self.assertEqual(reason, check["ket_qua"])
                    self.assertEqual(part is None, reason is not None)

    def test_simulator_runs_v2_streams(self):
        for case in CASES:
            with self.subTest(ca=case["ten"]):
                result = run(build(case), "v1")
                self.assertEqual(result["loi"], [])
                self.assertNotIn("tin-thoai-hu-cau", json.dumps(result["mo_phong"]["dau_vao"], ensure_ascii=False))

    def test_receipt_lookup(self):
        case = next(c for c in CASES if c["ten"] == "bien_nhan_theo_ban")
        state = state_of(build(case))
        self.assertEqual(state.receipt("m1", "B", "doc", 1)["tab"], "tab-may-1")
        self.assertIsNone(state.receipt("m1", "B", "doc", 2))
        self.assertEqual(state.receipt("m1", "B", "nhan", 2)["hien_thi"], "visible")


class Protocol2(unittest.TestCase):
    def test_sniff_by_schema(self):
        v2 = {"tin-thoai-hu-cau.wav": ("audio/wav", "am_thanh"), "am-thanh-adpcm-hu-cau.wav": ("audio/wav", "am_thanh"),
              "chuong-hu-cau.ogg": ("audio/ogg", "am_thanh"), "clip-hu-cau.webm": ("video/webm", "video"),
              "clip-hu-cau.mp4": ("video/mp4", "video"), "clip-hu-cau.avi": ("application/octet-stream", "tep"),
              "bien-ban-hu-cau.docx": ("application/octet-stream", "tep"),
              "hoa-don-hu-cau.png": ("image/png", "anh"), "hoa-don-hu-cau.pdf": ("application/pdf", "pdf")}
        for name, want in v2.items():
            with self.subTest(tep=name):
                self.assertEqual(protocol.sniff(sample(name), S2), want)
                if want[1] in ("am_thanh", "video"):
                    self.assertEqual(protocol.sniff(sample(name)), ("application/octet-stream", "tep"))
        self.assertEqual(protocol.sniff(b"RIFF\x00\x00\x00\x00WAVEjunk", S2)[1], "tep")
        self.assertEqual(protocol.sniff(b"\x1aE\xdf\xa3" + b"\x00" * 40, S2)[1], "tep")

    def test_rules(self):
        one, two = protocol.rules(protocol.SCHEMA), protocol.rules(S2)
        self.assertEqual((one["tep_moi_tin"], two["tep_moi_tin"]), (1, 10))
        self.assertEqual(two["tin_tep_toi_da"], 25 * 1024 * 1024)
        self.assertFalse(any(one[k] for k in ("tra_loi", "bien_nhan", "media", "ghi_am")))
        self.assertTrue(all(two[k] for k in ("tra_loi", "bien_nhan", "media", "ghi_am")))

    def test_links(self):
        cases = {
            "vào vcb-xacthuc.com nhé": [("vcb-xacthuc.com", "vcb-xacthuc.com")],
            "xem (http://a.vn/(b)), rồi": [("http://a.vn/(b)", "a.vn")],
            "www.ví-dụ.vn!": [("www.ví-dụ.vn", "www.xn--v-d-rma6749a.vn")],
            "HTTPS://Example.COM/x?y=1.": [("HTTPS://Example.COM/x?y=1", "example.com")],
            "thư a@b.com, tệp file.pdf, giá 1.000.000 đồng": [],
            "": [],
        }
        for text, want in cases.items():
            with self.subTest(chu=text):
                self.assertEqual([(x["url"], x["mien"]) for x in protocol.links_of(text)], want)
        found = protocol.links_of("a https://x.vn b")[0]
        self.assertEqual("a https://x.vn b"[found["vi_tri"]:found["vi_tri"] + len(found["url"])], "https://x.vn")
        self.assertEqual(protocol.links_of(None), [])

    def test_validator_rejects_broken_v2_streams(self):
        files = next(c for c in CASES if c["ten"] == "nhieu_tep_dung_thu_tu")
        reply = next(c for c in CASES if c["ten"] == "tra_loi_dung_ban_roi_sua_thu_hoi_nguon")
        receipts = next(c for c in CASES if c["ten"] == "bien_nhan_theo_ban")
        voice = next(c for c in CASES if c["ten"] == "tin_thoai_khong_chu")

        def broken(case, fn, schema=S2):
            stream = build(case, schema)
            fn(stream)
            return protocol.validate(stream)

        def eleven(s):
            first = s["su_kien"][1]["phan"][1]
            s["su_kien"][1]["phan"] += [dict(first, ma=f"x{i}") for i in range(5)]

        mutations = {
            "mười một tệp": (files, eleven),
            "dạng lạ": (files, lambda s: s["su_kien"][1]["phan"][4].update(dang="phim")),
            "nguồn ghi âm trên video": (files, lambda s: s["su_kien"][1]["phan"][4].update(nguon="ghi_am")),
            "nguồn lạ": (voice, lambda s: s["su_kien"][1]["phan"][0].update(nguon="micro")),
            "trả lời tin chưa có": (reply, lambda s: s["su_kien"][2]["tra_loi"].update(tin="m9")),
            "trả lời bản chưa có": (reply, lambda s: s["su_kien"][2]["tra_loi"].update(ban=2)),
            "trả lời thừa khóa": (reply, lambda s: s["su_kien"][2]["tra_loi"].update(noi_dung="trích")),
            "trả lời tin đã thu hồi": (reply, lambda s: s["su_kien"].append(
                {**s["su_kien"][2], "id": "p9", "tin": "m9", "gio_phat": 6, "gio_giao": 6})),
            "sửa mang trả lời": (reply, lambda s: s["su_kien"][3].update(tra_loi={"tin": "m1", "ban": 1})),
            "biên nhận của người gửi": (receipts, lambda s: s["su_kien"][2].update(nguoi="A")),
            "biên nhận người lạ": (receipts, lambda s: s["su_kien"][2].update(nguoi="C")),
            "đọc ở tab ẩn": (receipts, lambda s: s["su_kien"][3].update(hien_thi="hidden")),
            "biên nhận trùng": (receipts, lambda s: s["su_kien"].insert(3, dict(s["su_kien"][2], id="p9"))),
            "biên nhận bản chưa có": (receipts, lambda s: s["su_kien"][2].update(ban=2)),
            "mức lạ": (receipts, lambda s: s["su_kien"][2].update(muc="thich")),
            "tab rỗng": (receipts, lambda s: s["su_kien"][2].update(tab="")),
            "tiêu điểm không phải bool": (receipts, lambda s: s["su_kien"][2].update(tieu_diem="co")),
            "biên nhận thiếu khóa": (receipts, lambda s: s["su_kien"][2].pop("tab")),
        }
        for label, (case, fn) in mutations.items():
            with self.subTest(loi=label):
                self.assertNotEqual(broken(case, fn), [])

    def test_v2_features_rejected_in_v1(self):
        reply = next(c for c in CASES if c["ten"] == "tra_loi_dung_ban_roi_sua_thu_hoi_nguon")
        receipts = next(c for c in CASES if c["ten"] == "bien_nhan_theo_ban")
        files = next(c for c in CASES if c["ten"] == "nhieu_tep_dung_thu_tu")
        self.assertTrue(any("tra_loi" in p for p in protocol.validate(build(reply, protocol.SCHEMA))))
        self.assertNotEqual(protocol.validate(build(receipts, protocol.SCHEMA)), [])
        # Giao thức /1 vốn cho nhiều phần tệp (giới hạn một tệp nằm ở phiên); âm thanh/video ở /1 là tệp thông thường.
        old = build(files, protocol.SCHEMA)
        self.assertEqual(protocol.validate(old), [])
        self.assertEqual([p.get("dang") for p in old["su_kien"][1]["phan"][1:]], ["anh", "pdf", "tep", "tep", "tep", "tep"])

    def test_withdrawn_reply_source_is_kept_but_hidden(self):
        reply = next(c for c in CASES if c["ten"] == "tra_loi_dung_ban_roi_sua_thu_hoi_nguon")
        state = state_of(build(reply))
        self.assertTrue(state.messages["m1"]["thu_hoi"])
        self.assertEqual(state.messages["m3"]["tra_loi"], {"tin": "m1", "ban": 2})
        legacy = state.legacy_messages()
        self.assertEqual(legacy["m2"]["tra_loi"], {"tin": "m1", "ban": 1})
        self.assertNotIn("tra_loi", legacy["m1"])


if __name__ == "__main__":
    unittest.main()
