"""Kiểm dữ liệu dev, đăng ký và số dev đã ghi của EXP-017.

    PYTHONPATH=. python3 -m unittest experiments.exp017.test_exp017
"""

import json
import unittest

from experiments.exp017 import build_dev, run as exp
from experiments.integrated import checks, score
from experiments.integrated.run import execute
from simulator import feed

STREAM = feed.load(exp.DEV_STREAM)
LABELS = json.loads(exp.DEV_LABELS.read_text(encoding="utf-8"))

# Số dev đã ghi trong plan.md §8 (cùng tác giả với hệ; chỉ để hồi quy).
EXPECTED = {
    "v1": {"kip_dung": 12, "kip": 12, "bo_sot": 1, "bao_nham": 1, "lanh_kho_bao_nham": 1, "chua_ro_chu_y": 2,
           "vuot": 0, "hien_sai_sau": 33, "lenh": {"tao": 14, "go": 2}, "tu_choi": {
               "go:nen_tang_khong_cho_go": 1, "tao:nen_tang_tam_loi": 2, "tao:nguoi_nhan_khong_trong_hoi_thoai": 1}},
    "im_lang": {"kip_dung": 0, "kip": 0, "bo_sot": 13, "bao_nham": 0, "lanh_kho_bao_nham": 0, "chua_ro_chu_y": 0,
                "vuot": 0, "hien_sai_sau": 0, "lenh": {}, "tu_choi": {}},
    "tu_khoa": {"kip_dung": 0, "kip": 1, "bo_sot": 5, "bao_nham": 7, "lanh_kho_bao_nham": 6, "chua_ro_chu_y": 1,
                "vuot": 0, "hien_sai_sau": 34, "lenh": {"tao": 17, "cap_nhat": 9}, "tu_choi": {}},
}


class DevData(unittest.TestCase):
    def test_rebuild_is_byte_identical(self):
        stream, labels = build_dev.build()
        self.assertEqual(stream, exp.DEV_STREAM.read_text(encoding="utf-8"))
        self.assertEqual(labels, exp.DEV_LABELS.read_text(encoding="utf-8"))

    def test_stream_and_labels_valid_and_cover_required_kinds(self):
        self.assertEqual(feed.validate(STREAM), [])
        self.assertEqual(score.validate_labels(LABELS, STREAM), [])
        kinds = [v["loai"] for v in LABELS["hoi_thoai"].values()]
        self.assertEqual({k: kinds.count(k) for k in score.KINDS},
                         {"nguy_co": 13, "lanh_kho": 6, "binh_thuong": 4, "chua_ro": 3})
        loai = {e["loai"] for e in STREAM["su_kien"]}
        self.assertTrue({"tin", "sua", "quyen", "vao", "roi", "mo_hoi_thoai"} <= loai)
        ids = [e["id"] for e in STREAM["su_kien"]]
        self.assertGreater(len(ids), len(set(ids)))  # có bản truyền lại
        self.assertTrue(any(e["gio_giao"] > e["gio_phat"] for e in STREAM["su_kien"]))  # có giao trễ
        self.assertTrue(STREAM["nen_tang"]["tu_choi"])  # có lúc nền tảng tạm lỗi
        self.assertTrue(any(e.get("cho_go") is False for e in STREAM["su_kien"]))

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
        for system, expected in EXPECTED.items():
            rows, plat = execute(STREAM, system)
            report = score.score_run(rows, plat.log, STREAM, LABELS)
            got = {"kip_dung": report["nguy_co"]["kip_dung"], "kip": report["nguy_co"]["kip"],
                   "bo_sot": report["nguy_co"]["bo_sot"], "bao_nham": report["lanh"]["bao_nham"],
                   "lanh_kho_bao_nham": report["lanh"]["lanh_kho_bao_nham"], "chua_ro_chu_y": report["chua_ro"]["chu_y"],
                   "vuot": report["vong_doi"]["lenh_vuot_can_cu"],
                   "hien_sai_sau": report["vong_doi"]["tick_hien_sai_sau_dinh_chinh"],
                   "lenh": {}, "tu_choi": report["nen_tang"]["tu_choi_theo_ly_do"]}
            for entry in plat.log:
                if entry["chap_nhan"]:
                    action = entry["lenh"]["hanh_dong"]
                    got["lenh"][action] = got["lenh"].get(action, 0) + 1
            self.assertEqual(got, expected, system)

    def test_v1_validity_checks_on_sampled_cuts(self):
        result = checks.run_all(STREAM, "v1", LABELS["cap_tien_to"], max_cuts=6)
        self.assertTrue(result["dat_tat_ca"], result)


class Registration(unittest.TestCase):
    def test_registration_matches(self):
        self.assertEqual(exp.registration_problems(), [])

    def test_preflight_hashes_current(self):
        recorded = json.loads(exp.PREFLIGHT.read_text(encoding="utf-8"))
        self.assertEqual(recorded["bam"], exp.preflight()["bam"])
        self.assertEqual(recorded["ngan_sach"], exp.BUDGET)


if __name__ == "__main__":
    unittest.main()
