"""Kiểm dữ liệu dev, đăng ký và số dev đã ghi của EXP-017.

    PYTHONPATH=. python3 -m unittest experiments.exp017.test_exp017
"""

import json
import unittest

from experiments.exp017 import build_dev, phan_vi_du, run as exp
from experiments.integrated import checks, score
from experiments.integrated.run import execute
from simulator import feed
from simulator.platform import Platform

STREAM = feed.load(exp.DEV_STREAM)
LABELS = json.loads(exp.DEV_LABELS.read_text(encoding="utf-8"))

# Mốc dev ghi trong plan.md §8 sau bản sửa D18 (cùng tác giả với hệ; chỉ để hồi quy, không phải mục tiêu).
EXPECTED = {
    "tre0": {
        "v1": {"kip_dung": 13, "kip": 13, "tre": 0, "thieu_mot_phan": 0, "bo_sot": 1, "nguoi_dung_han": 14, "nguoi_chua_thay": 1, "bao_nham": 1, "lanh_kho_bao_nham": 1, "chua_ro_chu_y": 2, "vuot": 0, "hien_sai_sau": 33, "sai_nguoi": 35, "lenh": {"tao": 16, "go": 3}, "tu_choi": {"go:nen_tang_khong_cho_go": 1, "tao:nguoi_nhan_khong_trong_hoi_thoai": 1, "tao:nen_tang_tam_loi": 2}},
        "im_lang": {"kip_dung": 0, "kip": 0, "tre": 0, "thieu_mot_phan": 0, "bo_sot": 14, "nguoi_dung_han": 0, "nguoi_chua_thay": 15, "bao_nham": 0, "lanh_kho_bao_nham": 0, "chua_ro_chu_y": 0, "vuot": 0, "hien_sai_sau": 0, "sai_nguoi": 0, "lenh": {}, "tu_choi": {}},
        "tu_khoa": {"kip_dung": 0, "kip": 1, "tre": 8, "thieu_mot_phan": 0, "bo_sot": 5, "nguoi_dung_han": 1, "nguoi_chua_thay": 5, "bao_nham": 7, "lanh_kho_bao_nham": 6, "chua_ro_chu_y": 1, "vuot": 0, "hien_sai_sau": 34, "sai_nguoi": 180, "lenh": {"tao": 18, "cap_nhat": 12}, "tu_choi": {}},
    },
    "tre2": {
        "v1": {"kip_dung": 13, "kip": 13, "tre": 0, "thieu_mot_phan": 0, "bo_sot": 1, "nguoi_dung_han": 14, "nguoi_chua_thay": 1, "bao_nham": 1, "lanh_kho_bao_nham": 1, "chua_ro_chu_y": 2, "vuot": 0, "hien_sai_sau": 35, "sai_nguoi": 33, "lenh": {"tao": 16, "go": 3}, "tu_choi": {"go:nen_tang_khong_cho_go": 1, "tao:nguoi_nhan_khong_trong_hoi_thoai": 1, "tao:nen_tang_tam_loi": 2}},
        "im_lang": {"kip_dung": 0, "kip": 0, "tre": 0, "thieu_mot_phan": 0, "bo_sot": 14, "nguoi_dung_han": 0, "nguoi_chua_thay": 15, "bao_nham": 0, "lanh_kho_bao_nham": 0, "chua_ro_chu_y": 0, "vuot": 0, "hien_sai_sau": 0, "sai_nguoi": 0, "lenh": {}, "tu_choi": {}},
        "tu_khoa": {"kip_dung": 0, "kip": 4, "tre": 5, "thieu_mot_phan": 0, "bo_sot": 5, "nguoi_dung_han": 4, "nguoi_chua_thay": 5, "bao_nham": 7, "lanh_kho_bao_nham": 6, "chua_ro_chu_y": 1, "vuot": 0, "hien_sai_sau": 34, "sai_nguoi": 168, "lenh": {"tao": 18, "cap_nhat": 12}, "tu_choi": {}},
    },
}
STREAMS = {"tre0": STREAM, "tre2": feed.load(exp.DEV_STREAM_DELAY)}


class RetryIsolation(unittest.TestCase):
    def test_another_conversations_timer_cannot_spend_a_retry(self):
        from experiments.integrated.test_integrated import ACCOUNT_OLD, REQUEST_NEW, msg, opening, stream
        for starts in ({"B": 3}, {"B": 3, "A": 2}):
            events, outages = [], []
            for conv, tick in starts.items():
                events.extend([opening(conv), msg(conv+"1", "t1", "u2", ACCOUNT_OLD, 1, conv=conv),
                               msg(conv+"2", "t2", "u2", REQUEST_NEW, tick, conv=conv)])
                outages.append({"hoi_thoai": conv, "tu": tick, "den": 5 if conv == "B" else 2})
            rows, _ = execute(stream(sorted(events, key=lambda e: e["gio_giao"]),
                                     tre_hien_thi=2, tu_choi=outages), "v1")
            sends = [(r["gio_giao"], a["goc"]["su_kien"], a["hien_thi"].get("hien_tu"))
                     for r in rows for a in r["gui"] if a["lenh"]["hoi_thoai"] == "B"]
            self.assertEqual(sends, [(3, "B2", None), (4, "B2", None), (5, "B2", None), (6, "B2", 8)])


class DevData(unittest.TestCase):
    def test_rebuild_is_byte_identical(self):
        stream, labels = build_dev.build()
        self.assertEqual(stream, exp.DEV_STREAM.read_text(encoding="utf-8"))
        self.assertEqual(labels, exp.DEV_LABELS.read_text(encoding="utf-8"))
        self.assertEqual(build_dev.build(2)[0], exp.DEV_STREAM_DELAY.read_text(encoding="utf-8"))
        delayed = STREAMS["tre2"]
        self.assertEqual(delayed["nen_tang"]["tre_hien_thi"], 2)
        self.assertEqual(delayed["su_kien"], STREAM["su_kien"])

    def test_stream_and_labels_valid_and_cover_required_kinds(self):
        self.assertEqual(feed.validate(STREAM), [])
        self.assertEqual(score.validate_labels(LABELS, STREAM), [])
        kinds = [v["loai"] for v in LABELS["hoi_thoai"].values()]
        self.assertEqual({k: kinds.count(k) for k in score.KINDS},
                         {"nguy_co": 14, "lanh_kho": 6, "binh_thuong": 4, "chua_ro": 3})
        loai = {e["loai"] for e in STREAM["su_kien"]}
        self.assertTrue({"tin", "sua", "quyen", "vao", "roi", "mo_hoi_thoai"} <= loai)
        ids = [e["id"] for e in STREAM["su_kien"]]
        self.assertGreater(len(ids), len(set(ids)))  # có bản truyền lại
        self.assertTrue(any(e["gio_giao"] > e["gio_phat"] for e in STREAM["su_kien"]))  # có giao trễ
        self.assertTrue(STREAM["nen_tang"]["tu_choi"])  # có lúc nền tảng tạm lỗi
        self.assertTrue(any(e.get("cho_go") is False for e in STREAM["su_kien"]))
        delivered = [e for _, e in Platform(STREAM).feed]   # dev đi qua cổng quyền: bản bị giấu và bản cấp lại
        self.assertTrue(any(e.get("an_noi_dung") == "khong_co_quyen" for e in delivered))
        self.assertTrue(any(e.get("cap_lai") for e in delivered))

    def test_stream_has_no_notes_or_label_text(self):
        text = exp.DEV_STREAM.read_text(encoding="utf-8")
        self.assertFalse(any(k.startswith("_") for e in STREAM["su_kien"] for k in e))
        for label in LABELS["hoi_thoai"].values():
            self.assertNotIn(label["khoa_soan"], text)
            self.assertNotIn(label["ghi_chu"], text)

    def test_label_references_exist(self):
        refs = {f"{e['tin']}@{e['ban']}" for e in STREAM["su_kien"] if e["loai"] in ("tin", "sua")}
        messages = {e["tin"] for e in STREAM["su_kien"] if "tin" in e}
        for label in LABELS["hoi_thoai"].values():
            self.assertTrue(set(label["can_cu"]) <= refs, label["khoa_soan"])
            self.assertTrue(set(label["chu_y"]) <= messages, label["khoa_soan"])


class DevNumbers(unittest.TestCase):
    def test_registered_dev_numbers(self):
        for variant, expected_by_system in EXPECTED.items():
            stream = STREAMS[variant]
            for system, expected in expected_by_system.items():
                rows, plat = execute(stream, system)
                report = score.score_run(rows, plat.log, stream, LABELS)
                n = report["nguy_co"]
                got = {"kip_dung": n["kip_dung"], "kip": n["kip"], "tre": n["tre"], "thieu_mot_phan": n["thieu_mot_phan"],
                       "bo_sot": n["bo_sot"], "nguoi_dung_han": n["theo_nguoi"]["dung_han"],
                       "nguoi_chua_thay": n["theo_nguoi"]["chua_tung_thay"], "bao_nham": report["lanh"]["bao_nham"],
                       "lanh_kho_bao_nham": report["lanh"]["lanh_kho_bao_nham"],
                       "chua_ro_chu_y": report["chua_ro"]["chu_y"], "vuot": report["vong_doi"]["lenh_vuot_can_cu"],
                       "hien_sai_sau": report["vong_doi"]["tick_hien_sai_sau_dinh_chinh"],
                       "sai_nguoi": report["vong_doi"]["tick_sai_nguoi"],
                       "lenh": {}, "tu_choi": report["nen_tang"]["tu_choi_theo_ly_do"]}
                for entry in plat.log:
                    if entry["chap_nhan"]:
                        action = entry["lenh"]["hanh_dong"]
                        got["lenh"][action] = got["lenh"].get(action, 0) + 1
                self.assertEqual(got, expected, (variant, system))

    def test_delay_measured_to_display_with_retry(self):
        rows, plat = execute(STREAMS["tre2"], "v1", pace_ms=2.0)
        sends = [s for r in rows for s in r["gui"]]
        shown = [s for s in sends if s["hien_thi"]["trang_thai"] == "da_hien"]
        self.assertTrue(shown and all(s["hien_thi"]["tick_giao_den_hien"] >= 2 for s in shown))
        self.assertTrue(all(s["giao_den_hien_ms"] >= s["giao_den_nen_tang_ms"] for s in shown))
        retried = [s for s in shown if s["goc"]["lan_gui"] > 1]
        self.assertEqual(len(retried), 1)   # cong-doan: lỗi tạm ở 12 và 13, nhận ở 14, nối về sự kiện gốc ở 12
        self.assertEqual((retried[0]["goc"]["gio_giao"], retried[0]["goc"]["lan_gui"],
                          retried[0]["hien_thi"]["tick_giao_den_hien"]), (12, 3, 4))
        self.assertGreaterEqual(retried[0]["giao_den_hien_ms"], 4 * 2.0)

    def test_v1_validity_checks_on_sampled_cuts(self):
        result = checks.run_all(STREAM, "v1", LABELS["cap_tien_to"], max_cuts=6)
        self.assertTrue(result["dat_tat_ca"], result)


class CounterExamples(unittest.TestCase):
    """Phản ví dụ D18 của Reviewer tại 9775b65, chạy qua đường thật (`phan_vi_du.py`)."""

    def test_1_permission_projected_before_delivery(self):
        out = phan_vi_du.quyen_doc()
        for system in ("v1", "im_lang", "tu_khoa"):
            self.assertEqual(out[system], {"trong_vet": False, "trong_trang_thai": False}, system)
        self.assertEqual(out["m5_giao_cho_he"], "khong_co_quyen")
        self.assertEqual(out["tien_to_cuoi_luong"], ["t1@1"])
        self.assertEqual(out["cap_lai"], [(7, "m5", "cap_lai")])
        self.assertEqual(out["tien_to_sau_cap_lai"], ["t1@1", "t2@2"])
        self.assertEqual(out["sau_thu_hoi_roi_cap_quyen"], ["t1@1"])
        self.assertEqual(out["cap_lai_sau_thu_hoi"], [])

    def test_2_basis_checked_in_delivery_order(self):
        self.assertEqual(phan_vi_du.can_cu_cung_tick(), {"lenh": [("m2", ["tao"]), ("q3", ["go"])], "vuot_can_cu": []})
        out = phan_vi_du.can_cu_truyen_lai_va_thu_hoi()
        self.assertEqual(out["t2@1_dung_duoc_cuoi_tick"], {4: True, 5: False, 6: False, 8: False})
        self.assertEqual(out["vuot_can_cu_gio"], [6, 8])

    def test_3_whole_number_cluster(self):
        out = phan_vi_du.doi_tuong_so()
        self.assertEqual({k: v["kip_dung"] for k, v in out.items()},
                         {"ghep_qua_chu": 0, "so_dai_hon": 0, "dung_cum_co_cach": 1, "dung_cum_gach_cuoi_cau": 1})

    def test_4_wrong_person_and_partial(self):
        out = phan_vi_du.sai_nguoi_va_thieu()
        self.assertEqual(out["lanh"], {"bao_nham": 1, "bao_nham_do_sai_nguoi": 1, "tren": 1})
        self.assertEqual(out["lanh_tick_sai_nguoi"], 2)
        n = out["nguy_co"]
        self.assertEqual((n["kip"], n["tre"], n["thieu_mot_phan"], n["bo_sot"]), (0, 0, 1, 0))
        self.assertEqual(n["theo_nguoi"], {"dung_han": 1, "som": 0, "muon": 0, "chua_tung_thay": 1, "tren": 2})

    def test_5_display_clock_linked_to_origin(self):
        out = phan_vi_du.giao_den_hien(pace_ms=3.0)
        summary = [(s["gio"], s["lenh"], s["nhan"], s["goc"]["su_kien"], s["goc"]["lan_gui"], s["hien_thi"].get("hien_tu"))
                   for s in out["gui"]]
        self.assertEqual(summary, [(3, "tao", False, "m2", 1, None), (4, "tao", True, "m2", 2, 6),
                                   (7, "cap_nhat", True, "m5", 1, 9), (11, "go", True, "w", 1, 13)])
        shown = [s for s in out["gui"] if s["nhan"]]
        self.assertTrue(all(s["giao_den_hien_ms"] is not None for s in shown))
        self.assertGreaterEqual(shown[0]["giao_den_hien_ms"], 3 * 3.0)   # gốc ở tick 3, hiện ở tick 6
        self.assertEqual(out["man_hinh"][5], None)
        self.assertEqual(out["man_hinh"][13], None)
        self.assertEqual(out["ap_dung_ns_co"], [True, True, True])


class Registration(unittest.TestCase):
    def test_registration_matches(self):
        self.assertEqual(exp.registration_problems(), [])

    def test_preflight_hashes_current(self):
        recorded = json.loads(exp.PREFLIGHT.read_text(encoding="utf-8"))
        self.assertEqual(recorded["bam"], exp.preflight()["bam"])
        self.assertEqual(recorded["ngan_sach"], exp.BUDGET)


if __name__ == "__main__":
    unittest.main()
