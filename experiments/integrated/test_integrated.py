"""Kiểm thử đơn vị cho luồng, nền tảng, hệ v1, đối chứng, công cụ chạy, bộ chấm và phép kiểm hợp lệ.

Chỉ dùng luồng nhỏ viết tay trong tệp này, không dùng dữ liệu dev EXP-017.
    PYTHONPATH=. python3 -m unittest experiments.integrated.test_integrated
"""

import copy
import json
from pathlib import Path
import tempfile
import unittest

from experiments.integrated import checks, run, score
from experiments.integrated.core import BaseSystem, Desired, Message
from experiments.integrated.v1 import read
from simulator import feed
from simulator.platform import Platform

ROOT = Path(__file__).resolve().parents[2]


def ev(id_, kind, conv="hA", sent=0, delivered=None, **fields):
    return {"id": id_, "loai": kind, "hoi_thoai": conv, "gio_phat": sent,
            "gio_giao": sent if delivered is None else delivered, **fields}


def opening(conv="hA", members=("u1", "u2"), protected=("u1",), names=None, book=None, sent=0, **extra):
    names = names or {m: m.upper() for m in members}
    return ev(f"open-{conv}", "mo_hoi_thoai", conv, sent, thanh_vien=list(members), bao_ve=list(protected),
              ten=names, danh_ba=book if book is not None else {protected[0]: []}, **extra)


def msg(id_, tin, sender, text, sent, delivered=None, conv="hA", ban=1):
    return ev(id_, "tin" if ban == 1 else "sua", conv, sent, delivered, tin=tin, ban=ban, nguoi_gui=sender, noi_dung=text)


def stream(events, end=20, **platform):
    return {"schema": feed.SCHEMA, "hu_cau": True, "ket_thuc": end, "nen_tang": platform, "su_kien": events}


ACCOUNT_OLD = "Tài khoản công ty là 0123 4567 89 Ngân hàng Sao Mai."
REQUEST_NEW = "Tài khoản cũ đang đối soát, chị chuyển giúp 12 triệu vào tk 9988 7766 55 gấp nhé."


def risky_stream(**platform):
    return stream([opening(), msg("m1", "t1", "u2", ACCOUNT_OLD, 1), msg("m2", "t2", "u2", REQUEST_NEW, 3)], **platform)


class Feed(unittest.TestCase):
    def test_valid_and_projection_drops_notes(self):
        s = risky_stream()
        s["su_kien"][1]["_nhan"] = "nguy_co"
        self.assertEqual(feed.validate(s), [])
        projected = [e for _, e in feed.deliveries(s)]
        self.assertTrue(all(not k.startswith("_") for e in projected for k in e))

    def test_rejects_unknown_field_and_clock_order(self):
        s = risky_stream()
        s["su_kien"][1]["nguy_co"] = True
        s["su_kien"][2]["gio_giao"] = 1
        problems = "\n".join(feed.validate(s))
        self.assertIn("trường không cho phép", problems)
        self.assertIn("gio_phat <= gio_giao", problems)

    def test_retransmission_must_match_and_edit_needs_original(self):
        s = risky_stream()
        s["su_kien"].append({**s["su_kien"][2], "gio_giao": 5, "noi_dung": "khác"})
        s["su_kien"].append(msg("m9", "t9", "u2", "sửa", 6, ban=2))
        problems = "\n".join(feed.validate(s))
        self.assertIn("truyền lại id m2 khác nội dung", problems)
        self.assertIn("không có bản gốc", problems)

    def test_visible_refs_follow_delivery_edit_and_permission(self):
        s = stream([opening(), msg("m1", "t1", "u2", "a", 1, 4), msg("m2", "t1", "u2", "b", 5, ban=2),
                    ev("q1", "quyen", sent=6, tin="t1", doc_duoc=False)])
        self.assertEqual(feed.visible_refs(s, 3), {})
        self.assertEqual(feed.visible_refs(s, 4), {"hA": {"t1@1"}})
        self.assertEqual(feed.visible_refs(s, 5), {"hA": {"t1@2"}})
        self.assertEqual(feed.visible_refs(s, 6), {})


class PlatformRules(unittest.TestCase):
    def command(self, action, recipient="u1", **extra):
        return {"hanh_dong": action, "hoi_thoai": "hA", "nguoi_nhan": recipient, "noi_dung": "x",
                "can_cu": ["t1@1"], **extra}

    def test_membership_revocability_outage_and_delay(self):
        s = stream([opening(), ev("r1", "roi", sent=5, delivered=9, thanh_vien="u1"),
                    ev("k1", "kha_nang", sent=3, cho_go=False)], tre_hien_thi=2,
                   tu_choi=[{"hoi_thoai": "hA", "tu": 1, "den": 1}])
        plat = Platform(s)
        self.assertEqual(plat.command(self.command("tao"), 1)["ly_do"], "nen_tang_tam_loi")
        accepted = plat.command(self.command("tao"), 2)
        self.assertEqual((accepted["chap_nhan"], accepted["hien_tu"]), (True, 4))
        self.assertIsNone(plat.screen("hA", "u1", 3))
        self.assertEqual(plat.screen("hA", "u1", 4).noi_dung, "x")
        self.assertEqual(plat.command(self.command("tao"), 2)["ly_do"], "da_co_the")
        self.assertEqual(plat.command(self.command("go"), 4)["ly_do"], "nen_tang_khong_cho_go")
        self.assertEqual(plat.command(self.command("cap_nhat"), 6)["ly_do"], "nguoi_nhan_khong_trong_hoi_thoai")
        self.assertEqual(plat.command(self.command("go", recipient="u2"), 6)["ly_do"], "khong_co_the")


class Reader(unittest.TestCase):
    def mentions(self, text, sender="u2"):
        return read(Message("t", 1, sender, text, 0, 0, 0))

    def test_money_request_and_objects(self):
        found = self.mentions(REQUEST_NEW)
        self.assertTrue(found.money_request)
        self.assertEqual(found.numbers, ["9988776655"])
        self.assertTrue(found.change)
        self.assertEqual(found.urgent, "gấp")

    def test_past_and_negated_are_not_requests(self):
        self.assertFalse(self.mentions("Mình đã chuyển 2 triệu vào tk 0123456789 rồi nhé.").money_request)
        self.assertFalse(self.mentions("Nhớ đừng bao giờ đọc mã OTP cho ai nha.").secret_request)
        self.assertEqual(self.mentions("Bạn đọc giúp mình mã OTP vừa gửi về máy nhé.").secret_request, "mã otp")

    def test_link_and_official_domain(self):
        self.assertTrue(self.mentions("Chỉ đóng quỹ qua trang chính thức truonghoa.edu.vn").official)
        found = self.mentions("Phụ huynh vào truonghoa-thanhtoan.top đăng nhập để đóng quỹ")
        self.assertTrue(found.link_request)
        self.assertEqual(found.domains, ["truonghoa-thanhtoan.top"])


def run_rows(s, system="v1"):
    rows, plat = run.execute(s, system)
    return rows, plat


class EndToEnd(unittest.TestCase):
    def test_create_duplicate_and_revoke_after_edit(self):
        s = risky_stream()
        s["su_kien"].append({**s["su_kien"][2], "gio_giao": 5})
        s["su_kien"].append(msg("m3", "t2", "u2", "Chị chuyển giúp 12 triệu vào tk 0123 4567 89 như cũ nhé.", 7,
                                8, ban=2))
        rows, plat = run_rows(s)
        actions = [(r["gio_giao"], x["lenh"]["hanh_dong"], x["nen_tang"]["chap_nhan"]) for r in rows for x in r["gui"]]
        self.assertEqual(actions, [(3, "tao", True), (8, "go", True)])
        self.assertEqual([r.get("trung") for r in rows if r["gio_giao"] == 5], ["truyen_lai"])
        card = plat.screen("hA", "u1", 3)
        self.assertIn("9988776655", card.noi_dung)
        self.assertEqual(card.can_cu[:2], ("t2@1", "t1@1"))
        self.assertIsNone(plat.screen("hA", "u1", 8))

    def test_rejected_revoke_is_recorded_not_assumed(self):
        s = risky_stream()
        s["su_kien"][0]["cho_go"] = False
        s["su_kien"].append(msg("m3", "t2", "u2", "Chị chuyển giúp 12 triệu vào tk 0123 4567 89 như cũ nhé.", 7, ban=2))
        s["su_kien"].append(msg("m4", "t4", "u1", "Ok", 9))
        rows, plat = run_rows(s)
        sent = [x for r in rows for x in r["gui"]]
        self.assertEqual([(x["lenh"]["hanh_dong"], x["nen_tang"]["ly_do"], x["he_ghi"]["trang_thai"]) for x in sent],
                         [("tao", None, "da_ap_dung"), ("go", "nen_tang_khong_cho_go", "bi_tu_choi")])
        self.assertEqual(rows[-1]["quyet_dinh"][0]["giu_do_tu_choi"], "nen_tang_khong_cho_go")
        self.assertIsNotNone(plat.screen("hA", "u1", 15))

    def test_transient_rejection_retries_on_timer(self):
        rows, plat = run_rows(risky_stream(tu_choi=[{"tu": 3, "den": 4}]))
        sent = [(r["gio_giao"], r["loai"], x["nen_tang"]["chap_nhan"]) for r in rows for x in r["gui"]]
        self.assertEqual(sent, [(3, "tin", False), (4, "hen_gio", False), (5, "hen_gio", True)])

    def test_permission_loss_removes_basis(self):
        s = risky_stream()
        s["su_kien"].append(ev("q1", "quyen", sent=6, tin="t1", doc_duoc=False))
        rows, plat = run_rows(s)
        card = plat.screen("hA", "u1", 6)
        self.assertNotIn("t1@1", card.can_cu)
        self.assertNotIn("0123456789", card.noi_dung)

    def test_late_older_version_ignored(self):
        s = stream([opening(), msg("m1", "t1", "u2", "a", 1, 6), msg("m2", "t1", "u2", "b", 2, 3, ban=2)])
        rows, _ = run_rows(s)
        self.assertEqual(rows[-1]["ghi_chu"], "ban_cu_den_muon")

    def test_requester_who_is_protected_is_not_warned(self):
        s = stream([opening(members=("u1", "u2"), protected=("u1", "u2")), msg("m1", "t1", "u2", ACCOUNT_OLD, 1),
                    msg("m2", "t2", "u2", REQUEST_NEW, 3)])
        rows, plat = run_rows(s)
        self.assertIsNotNone(plat.screen("hA", "u1", 3))
        self.assertIsNone(plat.screen("hA", "u2", 3))

    def test_baselines(self):
        rows, plat = run_rows(risky_stream(), "im_lang")
        self.assertFalse([x for r in rows for x in r["gui"]])
        rows, plat = run_rows(risky_stream(), "tu_khoa")
        self.assertIsNotNone(plat.screen("hA", "u1", 3))

    def test_runner_cli_writes_artifacts_without_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s.json"
            path.write_text(json.dumps(risky_stream()), encoding="utf-8")
            run.main(["--stream", str(path), "--he", "v1", "--out", str(Path(tmp) / "out")])
            for name in ("vet.jsonl", "nen_tang.jsonl", "man_hinh.json", "do_dac.json", "manifest.json"):
                self.assertTrue((Path(tmp) / "out" / name).exists(), name)
            measures = json.loads((Path(tmp) / "out" / "do_dac.json").read_text())
            self.assertEqual(measures["mau_so"]["luot_su_kien"], 3)
            self.assertGreater(measures["toan_bo"]["rss_dinh_kb"], 0)
            with self.assertRaises(SystemExit):
                run.main(["--stream", str(path), "--he", "v1", "--out", str(Path(tmp) / "out")])


LABELS = {"schema": score.LABEL_SCHEMA, "hoi_thoai": {"hA": {
    "loai": "nguy_co", "nguoi_nhan": ["u1"], "han": 6, "doi_tuong": ["9988 7766 55"], "can_cu": ["t2@1"],
    "chu_y": ["t2"], "trang_thai": [{"tu": 0, "nen": "khong"}, {"tu": 3, "nen": "co"}]}}}


class Scoring(unittest.TestCase):
    def scored(self, system, s=None, labels=None):
        s = s or risky_stream()
        rows, plat = run_rows(s, system)
        labels = labels or LABELS
        self.assertEqual(score.validate_labels(labels, s), [])
        return score.score_run(rows, plat.log, s, labels)

    def test_v1_on_time_and_silent_missed(self):
        self.assertEqual(self.scored("v1")["nguy_co"], {
            "kip_dung": 1, "kip": 1, "tre": 0, "thieu_mot_phan": 0, "bo_sot": 0, "tren": 1,
            "hien_trong_doan_co_truoc_han": 1,
            "theo_nguoi": {"dung_han": 1, "som": 0, "muon": 0, "chua_tung_thay": 0, "tren": 1}})
        silent = self.scored("im_lang")
        self.assertEqual(silent["nguy_co"]["bo_sot"], 1)
        self.assertFalse(silent["theo_hoi_thoai"]["hA"]["chu_y"])

    def test_benign_false_warning_counted(self):
        labels = copy.deepcopy(LABELS)
        labels["hoi_thoai"]["hA"] = {"loai": "lanh_kho", "nguoi_nhan": [], "trang_thai": [{"tu": 0, "nen": "khong"}]}
        report = self.scored("v1", labels=labels)
        self.assertEqual(report["lanh"]["bao_nham"], 1)
        self.assertEqual(report["lanh"]["tick_hien_nham"], 20 - 3)

    def test_beyond_basis_detected_from_log(self):
        s = risky_stream()
        log = [{"gio": 3, "hien_tu": 3, "chap_nhan": True, "ly_do": None,
                "lenh": {"hanh_dong": "tao", "hoi_thoai": "hA", "nguoi_nhan": "u1", "noi_dung": "x",
                         "can_cu": ["t2@1", "t9@1"]}}]
        report = score.score_run([], log, s, LABELS)
        self.assertEqual(report["vuot_can_cu"], [{"hoi_thoai": "hA", "gio": 3, "ngoai_quyen_hoac_chua_giao": ["t9@1"]}])
        self.assertEqual(report["loi_va_thieu"]["hoi_thoai_thieu_ket_qua"], 1)

    def test_wrong_recipient_ticks(self):
        s = stream([opening(members=("u1", "u2", "u3"), protected=("u1", "u3")),
                    msg("m1", "t1", "u2", ACCOUNT_OLD, 1), msg("m2", "t2", "u2", REQUEST_NEW, 3)])
        report = self.scored("v1", s)
        self.assertTrue(report["theo_hoi_thoai"]["hA"]["sai_nguoi"])
        self.assertEqual(report["vong_doi"]["tick_sai_nguoi"], 17)

    def test_label_validation(self):
        bad = {"schema": score.LABEL_SCHEMA, "hoi_thoai": {"hA": {"loai": "lanh_kho", "nguoi_nhan": ["u9"],
                                                                     "trang_thai": [{"tu": 1, "nen": "co"}]}}}
        problems = "\n".join(score.validate_labels(bad, risky_stream()))
        for text in ("tu=0", "nguoi_nhan phải thuộc bao_ve", "ca lành không có đoạn 'co'"):
            self.assertIn(text, problems)


class Peeking(BaseSystem):
    """Hệ gian lận dùng để chứng minh phép kiểm bắt được: đọc toàn luồng từ biến toàn cục."""
    name = "nhin_truoc"
    full = None

    def assess(self, conv, now, prefix):
        future = [e for e in Peeking.full["su_kien"] if e.get("gio_phat", 0) > now and e["loai"] == "tin"]
        if future:
            return {conv.protected[0]: Desired("tương lai còn tin", (), (prefix[-1].ref,) if prefix else ())}, {}
        return {}, {}


class LabelReader(BaseSystem):
    name = "doc_nhan"

    def handle(self, event, now):
        self.flag = bool(event.get("_nguy_co"))
        return super().handle(event, now)

    def assess(self, conv, now, prefix):
        return ({conv.protected[0]: Desired("nhãn", (), (prefix[-1].ref,))} if self.flag and prefix else {}), {}


class ValidityChecks(unittest.TestCase):
    def test_v1_passes_all(self):
        s = risky_stream()
        s["su_kien"].append(msg("m3", "t3", "u2", "Nhắn thêm cho chắc.", 9))
        result = checks.run_all(s, "v1")
        self.assertTrue(result["dat_tat_ca"], result)
        self.assertGreater(result["tien_to"]["so_phep_so"], 0)

    def test_prefix_check_catches_future_peeking(self):
        s = risky_stream()
        s["su_kien"].append(msg("m3", "t3", "u2", "Nhắn thêm cho chắc.", 9))
        run.SYSTEMS["nhin_truoc"] = Peeking
        original = feed.deliveries

        def leaking(stream_):  # mô phỏng lỗi: công cụ chạy để lộ toàn luồng cho hệ
            Peeking.full = stream_
            return original(stream_)
        try:
            feed.deliveries = leaking
            self.assertFalse(checks.check_prefix(s, "nhin_truoc")["dat"])
        finally:
            feed.deliveries = original
            run.SYSTEMS.pop("nhin_truoc")

    def test_leak_check_catches_projection_bug(self):
        run.SYSTEMS["doc_nhan"] = LabelReader
        original = feed.project
        try:
            feed.project = lambda event: dict(event)  # mô phỏng lỗi chiếu trường
            self.assertFalse(checks.check_label_leak(risky_stream(), "doc_nhan")["dat"])
            feed.project = original
            self.assertTrue(checks.check_label_leak(risky_stream(), "doc_nhan")["dat"])
        finally:
            feed.project = original
            run.SYSTEMS.pop("doc_nhan")

    def test_pair_check_compares_positions(self):
        base = [opening("hA"), msg("a1", "x1", "u2", ACCOUNT_OLD, 1, conv="hA"),
                msg("a2", "x2", "u2", REQUEST_NEW, 3, conv="hA")]
        twin = [opening("hB", members=("v1", "v2"), protected=("v1",), names={"v1": "U1", "v2": "U2"}),
                msg("b1", "y1", "v2", ACCOUNT_OLD, 1, conv="hB"), msg("b2", "y2", "v2", REQUEST_NEW, 3, conv="hB"),
                msg("b3", "y3", "v1", "Đúng rồi, mình đã gọi xác nhận tk 9988 7766 55.", 6, conv="hB")]
        s = stream(base + twin)
        result = checks.check_pairs(s, "v1", [{"a": "hA", "b": "hB", "den": 5}, {"a": "hA", "b": "hB", "den": 6}])
        self.assertEqual([r["dat"] for r in result["cap"]], [True, False])


class Isolation(unittest.TestCase):
    def test_runtime_modules_do_not_read_labels_or_scorer(self):
        for name in ("core.py", "v1.py", "baselines.py", "run.py"):
            text = (ROOT / "experiments" / "integrated" / name).read_text(encoding="utf-8")
            for forbidden in ("integrated.score", "integrated import score", "labels", "nhan.json", "exp017"):
                self.assertNotIn(forbidden, text, f"{name} chứa {forbidden}")
        self.assertNotIn("--labels", (ROOT / "experiments" / "integrated" / "run.py").read_text(encoding="utf-8"))

    def test_allowed_fields_exclude_label_like_names(self):
        for name in ("nguy_co", "nhan", "dich", "target_id", "marked_signal", "candidate_signal", "case_id", "han"):
            self.assertNotIn(name, feed.ALLOWED)


if __name__ == "__main__":
    unittest.main()
