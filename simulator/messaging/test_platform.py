"""Exercise the event stream and card rules independently of any Core."""

import unittest

from simulator import feed
from simulator.platform import DisplayChange, Platform


def event(key, kind, tick, **fields):
    return {"id": key, "loai": kind, "hoi_thoai": "hA", "gio_phat": tick, "gio_giao": tick, **fields}


def stream(*events, **config):
    opening = event("open", "mo_hoi_thoai", 0, thanh_vien=["u1", "u2"], bao_ve=["u1"],
                    ten={"u1": "A", "u2": "B"})
    return {"schema": feed.SCHEMA, "hu_cau": True, "ket_thuc": 20,
            "nen_tang": config, "su_kien": [opening, *events]}


class Feed(unittest.TestCase):
    def setUp(self):
        self.message = event("m2", "tin", 3, tin="t2", ban=1, nguoi_gui="u2", noi_dung="text")

    def test_valid_and_projection_drops_notes(self):
        data = stream({**self.message, "_note": "private"})
        self.assertEqual(feed.validate(data), [])
        self.assertEqual(feed.deliveries(data), [(0, data["su_kien"][0]), (3, self.message)])

    def test_rejects_unknown_field_and_clock_order(self):
        data = stream({**self.message, "nguy_co": True, "gio_giao": 1})
        problems = "\n".join(feed.validate(data))
        self.assertIn("trường không cho phép", problems)
        self.assertIn("gio_phat <= gio_giao", problems)

    def test_retransmission_must_match_and_edit_needs_original(self):
        retry = {**self.message, "gio_giao": 5, "noi_dung": "different"}
        edit = event("m9", "sua", 6, tin="t9", ban=2, nguoi_gui="u2", noi_dung="edit")
        problems = "\n".join(feed.validate(stream(self.message, retry, edit)))
        self.assertIn("truyền lại id m2 khác nội dung", problems)
        self.assertIn("không có bản gốc", problems)

    def test_allowed_fields_exclude_label_like_names(self):
        labels = {"nguy_co", "nhan", "dich", "target_id", "marked_signal", "candidate_signal", "case_id", "han"}
        self.assertFalse(labels & feed.ALLOWED)


class PlatformRules(unittest.TestCase):
    def test_membership_revocability_outage_and_delay(self):
        def command(action, recipient="u1"):
            return {"hanh_dong": action, "hoi_thoai": "hA", "nguoi_nhan": recipient,
                    "noi_dung": "x", "can_cu": ["t1@1"]}

        data = stream(event("r1", "roi", 5, gio_giao=9, thanh_vien="u1"),
                      event("k1", "kha_nang", 3, cho_go=False), tre_hien_thi=2,
                      tu_choi=[{"hoi_thoai": "hA", "tu": 1, "den": 1}])
        plat = Platform(data)
        self.assertEqual(plat.command(command("tao"), 1)["ly_do"], "nen_tang_tam_loi")
        accepted = plat.command(command("tao"), 2)
        self.assertEqual((accepted["chap_nhan"], accepted["hien_tu"]), (True, 4))
        self.assertEqual(plat.changes["hA", "u1"], [DisplayChange(3, "create", ("t1@1",), False),
                                                  DisplayChange(4, "create", ("t1@1",), True)])
        self.assertIsNone(plat.screen("hA", "u1", 3))
        self.assertEqual(plat.screen("hA", "u1", 4).noi_dung, "x")
        self.assertEqual(plat.command(command("tao"), 2)["ly_do"], "da_co_the")
        self.assertEqual(plat.command(command("go"), 4)["ly_do"], "nen_tang_khong_cho_go")
        self.assertEqual(plat.command(command("cap_nhat"), 6)["ly_do"], "nguoi_nhan_khong_trong_hoi_thoai")
        self.assertEqual(plat.command(command("go", "u2"), 6)["ly_do"], "khong_co_the")
