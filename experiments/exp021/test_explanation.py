"""Regression checks for the explanation text actually displayed, using open development data."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from experiments.exp021 import dev
from experiments.exp021.system import BRANCHES
from experiments.integrated import run
from simulator import feed


def replay(stream, branch):
    with patch.dict(run.SYSTEMS, BRANCHES):
        rows, platform = run.execute(stream, branch)
    return rows, run.screens(platform)


class ExplanationDisplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stream = feed.load(dev.DEV)
        cls.rows, cls.screens = replay(cls.stream, "ghi_som")
        cls.case = dev.CASES["dong_phuc"]

    def test_display_and_provenance(self):
        conv, person, _, _, request, tick, *_ = self.case
        for branch in dev.FULL:
            with self.subTest(branch=branch):
                rows, screens = replay(self.stream, branch)
                card = dev.on_screen(screens, conv, person, tick)
                self.assertTrue(dev.uniform_explanation(card)["dat"])
                reading = next(item["yeu_cau"] for row in rows for item in row.get("de_cu_yeu_cau", [])
                               if item["yeu_cau"]["loi"]["ref"] == request)
                explanation = next(item for item in reading["so_nhac"] if item["giai_thich"])
                self.assertEqual(explanation["nguoi"], reading["nguoi"])
                source = next(event["noi_dung"] for event in self.stream["su_kien"]
                              if event.get("tin") == request.split("@")[0])
                span = explanation["giai_thich"]
                self.assertEqual((span["ref"], source[span["tu"]:span["den"]]),
                                 (request, dev.UNIFORM_EXPLANATION))
                advice = next(item["loi_du_kien"] for row in rows for item in row.get("doi_chieu", [])
                              if item["yeu_cau"] == request and item["loi_du_kien"])
                self.assertIn(span, advice["spans"])

    def test_gate_rejects_missing_unattributed_and_duplicate_claim(self):
        conv, person, _, _, _, tick, *_ = self.case
        for edit, bare, verified in (
                ("nhắc một số từng được giới thiệu", False, False),
                (dev.UNIFORM_EXPLANATION, True, False),
                (f"Thủy nói «{dev.UNIFORM_EXPLANATION}»", True, False),
                (f"Hệ đã xác minh {dev.UNIFORM_EXPLANATION}", True, True),
                (f"{dev.UNIFORM_ATTRIBUTION}. Hệ đã xác minh {dev.UNIFORM_EXPLANATION}", True, True),
                (f"{dev.UNIFORM_ATTRIBUTION}. Tình trạng này đã được xác minh", False, True)):
            with self.subTest(edit=edit):
                screens = deepcopy(self.screens)
                card = dev.on_screen(screens, conv, person, tick)
                original = card["noi_dung"]
                card["noi_dung"] = original.replace(dev.UNIFORM_ATTRIBUTION, edit)
                self.assertNotEqual(card["noi_dung"], original)
                result = dev.screen_result(self.rows, screens, "ghi_som")
                case = result["cac_ca"]["dong_phuc"]
                self.assertEqual(case["giai_thich_hien_thi"]["co_loi_khong_quy_nguon"], bare)
                self.assertEqual(case["giai_thich_hien_thi"]["co_khang_dinh_da_xac_minh"], verified)
                self.assertFalse(case["dung_pham_vi"])
                self.assertFalse(result["dat"])

    def test_changed_speaker_and_reason_come_from_events(self):
        conv, person, _, _, request, tick, *_ = self.case
        stream = deepcopy(self.stream)
        for event in stream["su_kien"]:
            if event.get("tin") == request.split("@")[0]:
                speaker = event["nguoi_gui"]
                event["noi_dung"] = (event["noi_dung"].replace("đang bị khóa", "đang bảo trì").rstrip(".")
                                     + ". Tài khoản phụ 8484 9595 1617 bị phong tỏa.")
        opening = next(e for e in stream["su_kien"] if e["hoi_thoai"] == conv and e["loai"] == "mo_hoi_thoai")
        opening["ten"][speaker] = "Minh"
        _, screens = replay(stream, "doc_lai")
        card = dev.on_screen(screens, conv, person, tick)
        self.assertIn("Minh nói «tài khoản quỹ công đoàn 8484 9595 1616 đang bảo trì»", card["noi_dung"])
        self.assertNotIn("phong tỏa", card["noi_dung"])

    def test_visible_card_updates_while_source_remains_readable(self):
        stream = deepcopy(self.stream)
        stream["su_kien"] = [event for event in stream["su_kien"]
                            if (event["hoi_thoai"], event["loai"]) != (dev.TOUR, "quyen")]
        person = dev.CASES["phi_tour"][1]
        for branch in BRANCHES:
            with self.subTest(branch=branch):
                rows, screens = replay(stream, branch)
                before = dev.on_screen(screens, dev.TOUR, person, 8)
                after = dev.on_screen(screens, dev.TOUR, person, 9)
                self.assertIn("t-95257c94@1", before["can_cu"])
                self.assertIn("t-95257c94@2", after["can_cu"])
                self.assertNotIn("6464 2828 1919", after["noi_dung"])
                self.assertIn("6464 2828 7777", after["noi_dung"])
                self.assertTrue(any(item["lenh"]["hanh_dong"] == "cap_nhat"
                                    and item["hien_thi"].get("hien_tu") == 9
                                    for row in rows if row["hoi_thoai"] == dev.TOUR
                                    for item in row["gui"]))


if __name__ == "__main__":
    unittest.main()
