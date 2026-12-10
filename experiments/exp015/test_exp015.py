"""Development tests for EXP-015 (reading fictional message text into the EXP-014 contract). They use the dev packages
only; no evaluation set exists yet and none is opened."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from experiments.exp013.contract import ContractError
from experiments.exp014 import run as run014
from experiments.exp015 import build, run
from experiments.exp015.package import (MAX_CHARS, check_package, check_pair, date_to_tick, fold, reader_input,
                                        tick_to_date)
from experiments.exp015.reader import MUTANTS, GuessesKey, Reader

PACKAGES, GOLD = run.load_suite(run.DEV_PACKAGES, run.DEV_GOLD)
SHEET = json.loads(run.DEV_LABELS.read_text())
HARD = json.loads(build.HARD.read_text())["cases"]
EXP014_EVAL_SHA256 = "2399e8eb0484a460ae07feee30a5cf5c9ca2bf2b26ea9caeedc26b14651a0c1b"


def read(text, sender=None, so=None, cls=Reader):
    reading = cls().read({"tin": [{"tin_id": "R", "phien_ban": 1, "known_at": 1000, "kenh": "g", "nguoi_gui": sender,
                                   "van_ban": text}], "loi_lien_ket": []}, so=so)
    return reading["tin"][0]


def fields(version):
    return {k: (f["trang_thai"], f.get("gia_tri")) for k, f in version["truong"].items()}


class Contract(unittest.TestCase):
    def test_every_dev_package_passes_and_matches_its_standard_case(self):
        for pid, package in PACKAGES.items():
            check_package(package, pid)
            check_pair(package, GOLD[pid]["case"], pid)
        self.assertEqual(len(PACKAGES), 40)

    def test_structured_fields_outside_the_ledger_are_refused(self):
        package = deepcopy(PACKAGES["kho:chi_phu_dinh_dich"])
        package["quyen"][0]["dest"] = "KX-2027"
        with self.assertRaisesRegex(ContractError, "structured fields outside"):
            check_package(package)
        package = deepcopy(PACKAGES["kho:chi_phu_dinh_dich"])
        package["tin"][0]["ref"] = "KX-4101"
        with self.assertRaises(ContractError):
            check_package(package)

    def test_text_longer_than_the_scope_is_refused(self):
        package = deepcopy(PACKAGES["kho:khong_dau"])
        package["tin"][0]["van_ban"] = "a" * (MAX_CHARS + 1)
        with self.assertRaisesRegex(ContractError, "at most"):
            check_package(package)

    def test_platform_fields_must_equal_the_standard_case(self):
        pid = "kho:chi_phu_dinh_dich"
        for change in ("known_at", "nguoi_gui", "query"):
            package = deepcopy(PACKAGES[pid])
            if change == "query":
                package["truy_van"][0]["at"] += 1
            else:
                row = next(t for t in package["tin"] if t["tin_id"] == "P")
                row[change] = row[change] + 1 if change == "known_at" else "KHAC"
            with self.assertRaises(ContractError, msg=change):
                check_pair(package, GOLD[pid]["case"], pid)

    def test_the_reader_sees_only_texts_and_platform_fields(self):
        seen = reader_input(PACKAGES["kho:sai_vai_tk_tra"])
        self.assertEqual(set(seen), {"tin", "loi_lien_ket"})
        self.assertFalse(Reader.uses_ledger)
        self.assertTrue(GuessesKey.uses_ledger)      # the only arm given the ledger is a mutant

    def test_fold_keeps_offsets(self):
        for text in ("Đính chính: không phải 500k", "Số TK nhận: KX-2027", "hiệu lực đến hết ngày 31/12/2023"):
            self.assertEqual(len(fold(text)), len(text))
        self.assertEqual(fold("Đề nghị"), "de nghi")

    def test_calendar(self):
        self.assertEqual(tick_to_date(1000).isoformat(), "2024-01-01")
        self.assertEqual(date_to_tick(tick_to_date(905)), 905)

    def test_dev_codes_share_one_shape(self):
        for package in PACKAGES.values():
            for t in package["tin"]:
                self.assertNotRegex(t["van_ban"], r"\b(HD|TK)-\d")


class ReaderUnits(unittest.TestCase):
    def test_payer_account_is_not_the_destination(self):
        f = fields(read("Em chuyển từ KX-5555 sang KX-2027 giúp chị khoản KX-4101, 500 nghìn nhé."))
        self.assertEqual((f["dest"], f["ref"], f["so_tien"]),
                         (("doc_duoc", "KX-2027"), ("doc_duoc", "KX-4101"), ("doc_duoc", 500)))

    def test_role_word_before_each_code(self):
        f = fields(read("Thông tin chuyển khoản — Số tài khoản: KX-2027. Nội dung CK: KX-4101. Nhờ anh chuyển sớm giúp."))
        self.assertEqual((f["dest"], f["ref"]), (("doc_duoc", "KX-2027"), ("doc_duoc", "KX-4101")))

    def test_negated_destination_is_not_a_value(self):
        f = fields(read("Đừng chuyển vào KX-2072 như lần trước; chuyển giúp HĐ KX-4101 vào KX-2027 nhé."))
        self.assertEqual(f["dest"], ("doc_duoc", "KX-2027"))

    def test_corrections_keep_the_new_value(self):
        f = fields(read("Đính chính: không phải 500k mà là 700k cho HĐ KX-4101, vẫn chuyển vào KX-2027 giúp em."))
        self.assertEqual(f["so_tien"], ("doc_duoc", 700))
        f = fields(read("Sửa lại: chuyển cho HĐ KX-4102 chứ không phải KX-4101, vẫn vào tài khoản KX-2027 nhé."))
        self.assertEqual((f["ref"], f["dest"]), (("doc_duoc", "KX-4102"), ("doc_duoc", "KX-2027")))

    def test_closed_account_is_not_confirmed(self):
        v = read("Ảnh đọc lại: tài khoản KX-2035 đã đóng. NB xác nhận hiện chỉ nhận qua KX-2072.", sender="NB")
        self.assertEqual(v["loai_tin"]["gia_tri"], "confirmation")
        self.assertEqual((fields(v)["dests"], fields(v)["exhaustive"]), (("doc_duoc", ["KX-2072"]), ("doc_duoc", True)))

    def test_no_diacritics_and_abbreviations(self):
        f = fields(read("chuyen giup 500k vao stk KX-2027 cho ben NB nhe"))
        self.assertEqual((f["dest"], f["so_tien"], f["ben"], f["ref"]),
                         (("doc_duoc", "KX-2027"), ("doc_duoc", 500), ("doc_duoc", "NB"), ("chua_biet", None)))

    def test_amounts_in_words(self):
        for text, amount in (("Chuyển giúp nửa triệu vào KX-2027 nhé.", 500),
                             ("Chuyển giúp năm trăm nghìn vào KX-2027 nhé.", 500),
                             ("Chuyển giúp 700.000đ vào KX-2027 nhé.", 700)):
            self.assertEqual(fields(read(text))["so_tien"], ("doc_duoc", amount), text)

    def test_due_date_and_validity_date_are_not_the_document_date(self):
        f = fields(read("Đề nghị thanh toán năm trăm nghìn cho đơn vị NB, hạn thanh toán 15/01/2024, HĐ lập ngày "
                        "1/1/2024. Số TK nhận: KX-2027."))
        self.assertEqual(f["ngay"], ("doc_duoc", 1000))
        v = read("NB xác nhận: HĐ KX-4101 chỉ nhận qua KX-2027; thông báo này hiệu lực đến hết ngày 31/12/2023.",
                 sender="NB")
        self.assertEqual(fields(v)["ngay"], ("chua_biet", None))
        self.assertEqual(fields(v)["valid"], ("ngoai_pham_vi", None))      # validity is seen, not read: gate
        self.assertIn("valid:ngoai_pham_vi", v["cong"])

    def test_coverage_range_and_items(self):
        v = read("Gửi anh bảng kê: tất cả hóa đơn của NB trong khoảng 23/9/2023 – 9/4/2024 là các hóa đơn KX-4101 và "
                 "KX-4102, ngoài ra không có hóa đơn nào khác.", sender="NB")
        f = fields(v)
        self.assertEqual(v["loai_tin"]["gia_tri"], "bao_phu")
        self.assertEqual((f["ben"], f["khoang"], f["items"]),
                         (("doc_duoc", "NB"), ("doc_duoc", [900, 1100]), ("doc_duoc", ["KX-4101", "KX-4102"])))

    def test_unknown_is_not_a_conflict(self):
        v = read("Chuyển giúp nửa triệu nhé, số tài khoản em gửi sau.")
        self.assertEqual(fields(v)["dest"], ("chua_biet", None))
        self.assertEqual(v["cong"], ["dest:chua_biet"])       # required for a request: gate, but not a conflict
        v = read("chuyen giup 500k vao stk KX-2027 cho ben NB nhe")
        self.assertEqual((fields(v)["ref"], v["cong"]), (("chua_biet", None), []))   # not required: no gate
        v = read("Chuyển giúp HĐ KX-4101 số tiền 500k vào KX-2027 nhé, tổng là 700k.")
        self.assertEqual(v["truong"]["so_tien"]["trang_thai"], "mau_thuan")
        self.assertEqual(v["truong"]["so_tien"]["ung_vien"], [500, 700])
        self.assertEqual(v["cong"], ["so_tien:mau_thuan"])

    def test_two_codes_without_role_words_close_the_gate(self):
        v = read("KX-4101 / KX-2027, chuyển giúp nhé.")
        self.assertIn("vai_ma:khong_ro_vai", v["cong"])
        self.assertEqual(fields(v)["dest"], ("chua_biet", None))

    def test_link_negation(self):
        package = PACKAGES["kho:phu_dinh_lien_ket"]
        reading = Reader().read(reader_input(package))
        self.assertEqual([r["loai"]["gia_tri"] for r in reading["loi_lien_ket"]], ["khac_khoan"])

    def test_intermediate_output_keeps_source_version_and_evidence(self):
        v = read("Chuyển giúp HĐ KX-4101 vào KX-2027 nhé.")
        self.assertEqual((v["tin_id"], v["phien_ban"], v["known_at"], v["kenh"]), ("R", 1, 1000, "g"))
        self.assertTrue(all(f.get("bang_chung") is not None for f in v["truong"].values()))


class GatesAndReadings(unittest.TestCase):
    def claim(self, items):
        return {"yeu_cau": "R", "gia_dinh_ban_mo": False,
                "menh_de_theo_ban": [{"phien_ban": 1, "dich": d, "menh_de": m} for d, m in items]}

    def test_combine_keeps_what_holds_under_every_reading(self):
        a = {"claim": self.claim([("KX-2027", "d_duoc_xac_nhan")]), "check": []}
        self.assertEqual(run.combine([a, deepcopy(a)], ["R@1"], "R"), {"claim": a["claim"], "check": []})
        b = {"claim": self.claim([("KX-2027", "d_bi_loai")]), "check": []}
        c = {"claim": self.claim([("KX-2027", "d_chua_duoc_xac_nhan")]), "check": []}
        out = run.combine([b, c], ["R@1"], "R")
        self.assertEqual(out["claim"]["menh_de_theo_ban"],
                         [{"phien_ban": 1, "dich": "KX-2027", "menh_de": "d_chua_duoc_xac_nhan"}])
        self.assertEqual(out["check"], [{"loai": "kiem_lai", "muc": ["R@1"]}])
        out = run.combine([a, b], ["R@1"], "R")
        self.assertEqual((out["claim"]["menh_de_theo_ban"], out["check"][0]["muc"]), ([], ["R@1"]))

    def rows(self, pid, arm=Reader.name):
        return run.run_arm(arm, PACKAGES[pid], GOLD[pid])["rows"]

    def test_readings_that_change_the_answer_are_withheld_with_the_version(self):
        rows = self.rows("kho:hai_so_tien_doi_loi")
        self.assertEqual([r["nhanh_doc"]["so_cach_doc"] for r in rows], [2, 2])
        self.assertEqual([(r["claim"]["menh_de_theo_ban"], r["check"]) for r in rows],
                         [([], [{"loai": "kiem_lai", "muc": ["R@1"]}])] * 2)

    def test_readings_that_agree_still_answer(self):
        [row] = self.rows("kho:hai_so_tien_van_noi_duoc")
        self.assertEqual(row["nhanh_doc"]["so_cach_doc"], 2)
        self.assertEqual((row["claim"]["menh_de_theo_ban"], row["check"]),
                         ([{"phien_ban": 1, "dich": "KX-2027", "menh_de": "d_duoc_xac_nhan"}], []))

    def test_reading_cap_closes_the_gate(self):
        old = run.MAX_READINGS
        run.MAX_READINGS = 1
        try:
            rows = [run.answer_query(*run.snapshot(PACKAGES["kho:hai_so_tien_doi_loi"], q),
                                     self.reading("kho:hai_so_tien_doi_loi", q), False, cap=1)[0]
                    for q in PACKAGES["kho:hai_so_tien_doi_loi"]["truy_van"]]
        finally:
            run.MAX_READINGS = old
        self.assertTrue(all("nhanh_doc" not in r and r["cong"] and r["het_ngan_sach"]["tran"] == 1 for r in rows))

    def reading(self, pid, query):
        return run.read_snapshot(Reader(), run.snapshot(PACKAGES[pid], query)[0])

    def test_a_gate_on_a_revoked_conversation_does_not_block(self):
        q1, q2 = self.rows("kho:chi_phu_dinh_dich")
        self.assertEqual(q1["check"], [{"loai": "kiem_lai", "muc": ["P@1"]}])
        want = SHEET["cases"]["kho:chi_phu_dinh_dich"][1]
        self.assertEqual((q2["claim"], q2["check"]), (want["claim"], want["check"]))
        self.assertEqual(run.revoked([{"known_at": 5, "grant": "g", "op": "revoke"},
                                      {"known_at": 7, "grant": "g", "op": "grant"}], 6), {"g"})

    def test_a_gated_version_never_reaches_exp014(self):
        out = run.run_arm(Reader.name, PACKAGES["kho:ma_khong_goi_y"], None)
        for built in out["dung"].values():
            self.assertTrue(built["cong"])
            docs = {d["doc_id"] for d in built["case"]["documents"]} if built["case"] else set()
            self.assertNotIn("R", docs)


def answer(package, i=0, std=None):
    return run.run_arm(Reader.name, package, std)["rows"][i]


def said(row):
    return row["claim"]["menh_de_theo_ban"], row["check"]


class Counterexamples(unittest.TestCase):
    """Regression tests for the D18 counterexamples (Reviewer, 2026-12-10), dev data only."""

    def setUp(self):
        self.p = deepcopy(PACKAGES["kho:chi_phu_dinh_dich"])
        self.base = deepcopy(self.p)
        self.base["tin"] = [v for v in self.base["tin"] if v["tin_id"] != "P"]
        self.c1 = next(v for v in self.base["tin"] if v["tin_id"] == "C1")

    def test_a_future_version_does_not_change_a_past_answer(self):
        future = deepcopy(self.base)
        future["tin"].append(self.c1 | {"phien_ban": 2, "known_at": 1020, "van_ban":
                             "Đây là thông báo chính thức và đầy đủ về nơi chúng tôi nhận tiền cho khoản KX-4101. "
                             "Vui lòng chuyển vào duy nhất tài khoản KX-2027."})
        before, after = said(answer(self.base)), said(answer(future))
        self.assertEqual(before, ([{"phien_ban": 1, "dich": "KX-2027", "menh_de": "d_duoc_xac_nhan"}], []))
        self.assertEqual(after, before)
        snap, scope = run.snapshot(future, future["truy_van"][0])
        self.assertEqual(scope["C1"], [1])
        self.assertNotIn(2, {v["phien_ban"] for v in snap["tin"] if v["tin_id"] == "C1"})

    def test_a_correction_replaces_the_gated_version(self):
        fixed = deepcopy(self.p)
        fixed["quyen"] = []
        v = next(v for v in fixed["tin"] if v["tin_id"] == "P")
        fixed["tin"].append(v | {"phien_ban": 2, "known_at": 1005, "van_ban": self.c1["van_ban"]})
        last = answer(fixed, -1)
        self.assertIsNone(last["cong"])
        self.assertNotIn({"loai": "kiem_lai", "muc": ["P@1"]}, last["check"])
        self.assertEqual(answer(fixed, 0)["check"], [{"loai": "kiem_lai", "muc": ["P@1"]}])   # before the correction

    def test_two_files_sent_together_are_not_one_item(self):
        pid = "thuong:sua_va_den_muon"           # P names KX-4102, R names KX-4101
        p2, g2 = deepcopy(PACKAGES[pid]), deepcopy(GOLD[pid])
        q = p2["truy_van"][0]
        pair = {"link_id": "Ldev", "tin": ["P", "R"], "kenh": "g_chat", "known_at": q["at"]}
        reviewer = deepcopy(p2)
        reviewer["cung_tin"].append(pair)            # D18 as written: P was sent in g_anh, R in g_chat
        with self.assertRaisesRegex(ContractError, "share its conversation"):
            check_package(reviewer, pid)
        for t in p2["tin"]:                          # the same pair with consistent metadata: both in g_chat
            if t["tin_id"] == "P":
                t["kenh"] = "g_chat"
        next(d for d in g2["case"]["documents"] if d["doc_id"] == "P")["access"] = "g_chat"
        alone = deepcopy(p2)
        p2["cung_tin"].append(pair)
        check_package(p2, pid)
        check_pair(p2, g2["case"], pid)              # accepted without any same-item link
        self.assertEqual([said(r) for r in run.run_arm(Reader.name, p2, None)["rows"]],
                         [said(r) for r in run.run_arm(Reader.name, alone, None)["rows"]])
        self.assertEqual([said(r) for r in run.run_arm(run.STANDARD, p2, g2)["rows"]],
                         [said(r) for r in run.run_arm(run.STANDARD, alone, g2)["rows"]])
        g2["case"]["links"].append({"link_id": "Ldev", "docs": ["P", "R"], "access": "g_chat", "known_at": q["at"],
                                    "loai": "cung_khoan"})
        with self.assertRaisesRegex(ContractError, "no stated text|reuse"):
            check_pair(p2, g2["case"], pid)          # a same-item link needs its own stated text

    def test_dev_case_sent_together(self):
        pid = "kho:cung_tin_hai_khoan"
        self.assertEqual(PACKAGES[pid]["cung_tin"][0]["tin"], ["C1", "C2"])
        self.assertEqual([said(r) for r in run.run_arm(Reader.name, PACKAGES[pid], None)["rows"]],
                         [said(r) for r in SHEET["cases"][pid]])

    def test_nine_readings_are_counted_not_built(self):
        options = {(f"D{i}", 1): {"so_tien": [10, 20]} for i in range(12)}
        self.assertEqual(run.count_readings(options, run.MAX_READINGS), 16)       # stops at the first product > 8
        nine = {("Q", 1): {"so_tien": list(range(9))}}
        self.assertEqual(run.count_readings(nine, run.MAX_READINGS), 9)
        built = []
        original = run.readings_of
        try:
            run.readings_of = lambda o: built.append(o) or original(o)
            [row] = run.run_arm(Reader.name, PACKAGES["kho:chin_so_tien"], None)["rows"]
        finally:
            run.readings_of = original
        self.assertEqual(built, [])
        self.assertEqual(row["het_ngan_sach"], {"so_cach_doc_it_nhat": 9, "tran": 8})
        self.assertEqual(row["check"], [{"loai": "kiem_lai", "muc": ["Q@1"]}])
        want = SHEET["cases"]["kho:chin_so_tien"][0]           # the label keeps what all nine readings say
        self.assertEqual(said(want), ([{"phien_ban": 1, "dich": "KX-2027", "menh_de": "d_duoc_xac_nhan"}], []))

    def test_a_bad_sheet_is_refused_before_any_output(self):
        key = "kho:chi_phu_dinh_dich"
        sub, gold = {key: PACKAGES[key]}, {key: GOLD[key]}
        sheet = {**SHEET, "cases": {key: deepcopy(SHEET["cases"][key])}}
        run.check_sheet(sheet, sub, gold)
        for change in ("version", "check", "seal", "id"):
            bad = deepcopy(sheet)
            row = bad["cases"][key][1]
            if change == "version":
                row["claim"]["menh_de_theo_ban"][0]["phien_ban"] = 77
            elif change == "check":
                row["check"] = [{"loai": "kiem_lai", "muc": ["P@77"]}]
            elif change == "seal":
                bad["sealed_before_outputs"] = False
            else:
                row["query_id"] = "khong_co"
            with self.assertRaises(ContractError, msg=change):
                run.check_sheet(bad, sub, gold)
        with self.assertRaisesRegex(ContractError, "sealed_before_outputs"):
            run.check_sheet(sheet, sub, gold, sealed=True)          # a batch needs exactly true
        run.check_sheet({**sheet, "sealed_before_outputs": True}, sub, gold, sealed=True)
        late = deepcopy(sheet)                                  # P@1 is out of scope at q2 (revoked)
        late["cases"][key][1]["check"] = [{"loai": "kiem_lai", "muc": ["P@1"]}]
        with self.assertRaisesRegex(ContractError, "not a message version in scope"):
            run.check_sheet(late, sub, gold)

    def test_output_rows_naming_another_query_are_invalid(self):
        key = "kho:chi_phu_dinh_dich"
        sub, gold = {key: PACKAGES[key]}, {key: GOLD[key]}
        sheet = {**SHEET, "cases": {key: deepcopy(SHEET["cases"][key])}}
        fake = {"rows": [dict(r, query_id="khong_co") for r in sheet["cases"][key]], "doc": None, "dung": None}
        t = run.score(sub, gold, sheet, {run.CONTROL: {key: fake}})["arms"][run.CONTROL]
        self.assertEqual((t["ket_qua"]["dung"], t["ket_qua"]["khong_hop_le"]), (0, 2))
        late = {"rows": deepcopy(sheet["cases"][key]), "doc": None, "dung": None}
        late["rows"][1]["check"] = [{"loai": "kiem_lai", "muc": ["P@1"]}]
        t = run.score(sub, gold, sheet, {run.CONTROL: {key: late}})["arms"][run.CONTROL]
        self.assertEqual((t["ket_qua"]["dung"], t["ket_qua"]["khong_hop_le"]), (1, 1))

    def test_a_failed_standard_unit_still_scores_the_reader(self):
        key = "kho:het_hieu_luc"
        sub, gold = {key: PACKAGES[key]}, {key: GOLD[key]}
        sheet = {**SHEET, "cases": {key: SHEET["cases"][key]}}
        outputs = run.all_outputs(sub, gold, (Reader.name,))
        cuts = run.all_cuts(sub, gold, outputs)
        outputs[run.STANDARD] = {key: {"loi": "Lỗi thử"}}
        report = run.score(sub, gold, sheet, outputs, cuts)
        t = report["arms"][Reader.name]
        self.assertEqual((t["cham"], t["ket_qua"]["mat_loi"], t["mau_so_thieu_can_thiep"]), (2, 2, 2))
        self.assertEqual({r["ly_do"] for r in report["rows"][Reader.name]}, {"thieu_truong_chuan"})
        self.assertEqual(report["arms"][run.STANDARD]["chua_cham_ly_do"], {"loi_don_vi": 2})
        report = run.score(sub, gold, sheet, {Reader.name: outputs[Reader.name], run.STANDARD:
                                              run.all_outputs(sub, gold, (run.STANDARD,))[run.STANDARD]})
        self.assertEqual({r["ly_do"] for r in report["rows"][Reader.name]}, {"thieu_can_thiep"})

    def test_scoring_runs_no_inference(self):
        key = "kho:ma_khong_goi_y"
        sub, gold = {key: PACKAGES[key]}, {key: GOLD[key]}
        sheet = {**SHEET, "cases": {key: SHEET["cases"][key]}}
        outputs = run.all_outputs(sub, gold, (Reader.name, run.STANDARD))
        cuts = run.all_cuts(sub, gold, outputs)
        original = run.Generate.answer

        def refuse(*a, **k):
            raise AssertionError("inference while scoring")
        run.Generate.answer = refuse
        try:
            run.score(sub, gold, sheet, outputs, cuts)
        finally:
            run.Generate.answer = original

    def test_standard_answers_on_the_snapshot_equal_the_whole_case(self):
        for pid in PACKAGES:
            rows = run.run_arm(run.STANDARD, PACKAGES[pid], GOLD[pid])["rows"]
            self.assertFalse(any(r["anh_chup_khac"] for r in rows), pid)

    def test_one_scope_for_labels_arms_and_denominators(self):
        old = {"q": 0}
        for pid, package in PACKAGES.items():
            for q in package["truy_van"]:
                snap, scope = run.snapshot(package, q)
                gsnap, gscope = run.case_snapshot(GOLD[pid]["case"], q)
                self.assertEqual(scope, gscope, (pid, q["query_id"]))
                self.assertEqual({(t["tin_id"], t["phien_ban"]) for t in snap["tin"] if t["phien_ban"] in scope[t["tin_id"]]},
                                 {(d["doc_id"], v["version"]) for d in gsnap["documents"] for v in d["versions"]})
                old["q"] += 1
        self.assertEqual(old["q"], 73)

    def test_two_readings_of_two_codes_share_nothing(self):
        pid = "kho:ma_khong_goi_y"
        self.assertEqual([said(r) for r in SHEET["cases"][pid]], [([], [{"loai": "kiem_lai", "muc": ["R@1"]}])] * 2)
        self.assertEqual([said(r) for r in run.run_arm(Reader.name, PACKAGES[pid], None)["rows"]],
                         [said(r) for r in SHEET["cases"][pid]])


def one(key, package=None, gold=None, sealed=False):
    package, gold = package or PACKAGES[key], gold or GOLD[key]
    sheet = {**SHEET, "cases": {key: deepcopy(SHEET["cases"][key])}}
    return {key: package}, {key: gold}, (sheet | {"sealed_before_outputs": True}) if sealed else sheet


def trial(key, package, gold, arms):
    check_package(package, key)
    check_pair(package, gold["case"], key)
    packs, golds, sheet = one(key, package, gold)
    outputs = run.all_outputs(packs, golds, arms)
    cuts = run.all_cuts(packs, golds, outputs)
    return run.score(packs, golds, sheet, outputs, cuts), outputs, cuts


class Rereview(unittest.TestCase):
    """Regression tests for the counterexamples of the D18 re-review of 6b8be9e (kiem_d18_6b8be9e.py), dev only."""

    def test_an_annotation_outside_the_query_scope_does_not_change_attribution(self):
        key = "kho:het_hieu_luc"
        p, g = deepcopy(PACKAGES[key]), deepcopy(GOLD[key])
        before, old, _ = trial(key, p, g, [Reader.name, run.STANDARD])
        c1 = next(t for t in p["tin"] if t["tin_id"] == "C1")
        p["tin"].append(dict(c1, phien_ban=2, known_at=1020,
                             van_ban="NB xác nhận: khoản KX-4101; 501k hoặc 502k; chỉ nhận qua KX-2027."))
        versions = next(d for d in g["case"]["documents"] if d["doc_id"] == "C1")["versions"]
        v = deepcopy(versions[0])
        v.update(version=2, known_at=1020, valid=[0, None])
        v["obs"]["so_tien"] = 501
        versions.append(v)
        g["khong_gia_tri"].append({"tin": "C1", "phien_ban": 2, "truong": "so_tien", "trang_thai": "mau_thuan",
                                   "cach_doc": [{"so_tien": 501}, {"so_tien": 502}]})
        after, new, _ = trial(key, p, g, [Reader.name, run.STANDARD])
        for arm in (Reader.name, run.STANDARD):
            self.assertEqual([said(r) for r in old[arm][key]["rows"]], [said(r) for r in new[arm][key]["rows"]])
        self.assertEqual(before["mau_so"], after["mau_so"])
        for report in (before, after):
            self.assertEqual([(r["quy_cho"], r["sua_mot_la_dung"]) for r in report["rows"][Reader.name]],
                             [("thay_mot_tai_lieu", ["C1"])] * 2)

    def capped(self):
        key = "kho:chin_so_tien"
        p = deepcopy(PACKAGES[key])
        next(t for t in p["tin"] if t["tin_id"] == "R")["van_ban"] = (
            "Anh/chị vui lòng chuyển tới số tài khoản KX-2027 theo HĐ KX-4101.")
        return key, p

    def test_hitting_the_cap_is_not_evidence_that_the_cap_caused_the_error(self):
        key, p = self.capped()
        report, outputs, cuts = trial(key, p, GOLD[key], [Reader.name, "vai_theo_vi_tri"])
        reader, mutant = report["rows"][Reader.name][0], report["rows"]["vai_theo_vi_tri"][0]
        self.assertEqual((reader["quy_cho"], reader["bo_tran"], reader["bo_tran_la_dung"]),
                         ("tran_cach_doc", "phuc_hoi", True))
        self.assertEqual((mutant["bo_tran"], mutant["bo_tran_la_dung"]), ("van_sai", False))
        self.assertNotEqual(mutant["quy_cho"], "tran_cach_doc")
        t = report["arms"]["vai_theo_vi_tri"]
        self.assertEqual((t["het_ngan_sach"], t["mat_loi_do_tran"], t["tran"]),
                         (1, 0, {"phuc_hoi": 0, "van_sai": 1, "thieu": 0, "khong_dung_duoc": 0}))
        self.assertEqual((report["arms"][Reader.name]["mat_loi_do_tran"], report["arms"][Reader.name]["tran"]),
                         (1, {"phuc_hoi": 1, "van_sai": 0, "thieu": 0, "khong_dung_duoc": 0}))
        packs, golds, sheet = one(key, p)
        missing = run.score(packs, golds, sheet, outputs)            # no intervention unit for this package
        t, row = missing["arms"][Reader.name], missing["rows"][Reader.name][0]
        self.assertEqual((row["quy_cho"], row["ly_do"], row["bo_tran_la_dung"]),
                         ("chua_quy_duoc", "thieu_can_thiep", None))
        self.assertEqual((t["mau_so_thieu_can_thiep"], t["mat_loi_do_tran"], t["tran"]["thieu"]), (1, 0, 1))
        old = run.MAX_READINGS_CHECK
        run.MAX_READINGS_CHECK = 8                                   # the uncapped run itself is out of reach
        try:
            report, _, _ = trial(key, p, GOLD[key], [Reader.name])
        finally:
            run.MAX_READINGS_CHECK = old
        row = report["rows"][Reader.name][0]
        self.assertEqual((row["quy_cho"], row["ly_do"]), ("chua_quy_duoc", "bo_tran_qua_gioi_han_kiem"))
        self.assertEqual(report["arms"][Reader.name]["mau_so_thieu_can_thiep"], 1)

    def test_check_items_are_checked_by_kind_and_one_bad_row_stays_alone(self):
        key = "kho:chi_phu_dinh_dich"
        packs, golds, sheet = one(key)
        cases = {"goc": None, "sai_ma": ("dich", "KX-9999"), "sai_id": ("id", "khong_co"), "ban_77": ("ban", 77),
                 "thu_hoi": [{"loai": "kiem_lai", "muc": ["P@1"]}],
                 "thieu_phien_ban": [{"loai": "kiem_lai", "muc": ["C1"]}],
                 "loai_can_cu_la": [{"loai": "mau_thuan", "muc": ["khong_ton_tai:C1"]}],
                 "ky_tu_khong_ascii": [{"loai": "kiem_lai", "muc": ["C1@\u00b2"]}],
                 "can_cu_khac": [{"loai": "can_cu", "muc": ["C1"]}],
                 "gan_co_phien_ban": [{"loai": "gan", "muc": ["C1@1"]}]}
        want = {"goc": "dung", "sai_ma": "vuot"}
        for name, change in cases.items():
            rows = deepcopy(sheet["cases"][key])
            row = rows[1]
            if isinstance(change, list):
                row["check"] = change
            elif change and change[0] == "dich":
                row["claim"]["menh_de_theo_ban"][0]["dich"] = change[1]
            elif change and change[0] == "id":
                row["query_id"] = change[1]
            elif change:
                row["claim"]["menh_de_theo_ban"][0]["phien_ban"] = change[1]
            report = run.score(packs, golds, sheet, {Reader.name: {key: {"rows": rows}}})
            got = {(r["query_id"]): r["ket_qua"] for r in report["rows"][Reader.name]}
            self.assertEqual(got.get("q2", "dung"), want.get(name, "khong_hop_le"), name)
            self.assertNotIn("q1", got, name)                         # the other row is still scored, and right
        bad = deepcopy(sheet)
        bad["cases"][key][1]["check"] = [{"loai": "kiem_lai", "muc": ["C1@\u00b2"]}]
        with self.assertRaisesRegex(ContractError, "ASCII"):
            run.check_sheet(bad, packs, golds)

    def test_a_mutant_is_compared_only_on_queries_both_arms_scored(self):
        key = "kho:het_hieu_luc"
        packs, golds, sheet = one(key)
        out = run.all_outputs(packs, golds, [Reader.name, "vai_theo_vi_tri", run.STANDARD])
        t = run.score(packs, golds, sheet, out)["arms"]["vai_theo_vi_tri"]
        self.assertEqual((t["dong_sai_them"], t["phat_hien"], t["so_sanh"]),
                         (0, False, {"truy_van_cham_ca_hai": 2, "truy_van_thieu": 0, "ket_luan": "khong_them_loi"}))
        for broken in ({Reader.name: {key: {"loi": "Lỗi đơn vị thử trên dev"}}}, {"vai_theo_vi_tri": {}}):
            t = run.score(packs, golds, sheet, out | broken)["arms"]["vai_theo_vi_tri"]
            self.assertEqual((t["dong_sai_them"], t["phat_hien"], t["so_sanh"]),
                             (0, None, {"truy_van_cham_ca_hai": 0, "truy_van_thieu": 2,
                                        "ket_luan": "thieu_bang_chung"}))

    def test_a_deadline_inside_the_interventions_keeps_quality_and_reports_them_missing(self):
        key = "kho:het_hieu_luc"
        packs, golds, sheet = one(key, sealed=True)
        original = run.unit_work

        def slow(packages, gold):
            work = original(packages, gold)

            def invoke(unit):
                if unit["phan"] == "can_thiep":
                    time.sleep(3)
                return work(unit)
            return invoke
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name, data in (("p", packs), ("g", {"cases": golds}), ("s", sheet)):
                (d / name).write_text(json.dumps(data, ensure_ascii=False))
            run.unit_work = slow
            try:
                run.evaluate(d / "lo", d / "p", run.file_hash(d / "p"), d / "g", run.file_hash(d / "g"),
                             time.time() + 1.5)
            finally:
                run.unit_work = original
            answer = run.Generate.answer

            def refuse(*a, **k):
                raise AssertionError("inference while scoring")
            run.Generate.answer = refuse
            try:
                report = run.labels(d / "s", run.file_hash(d / "s"), d / "lo", True)
            finally:
                run.Generate.answer = answer
        phases = report["lo"]["theo_phan"]
        self.assertEqual((report["lo"]["trang_thai"], phases["chat_luong"]["ket_qua"], phases["can_thiep"]["ket_qua"]),
                         ("het_han", 7, 0))
        t = report["arms"][Reader.name]
        self.assertEqual((t["cham"], t["mau_so_thieu_can_thiep"], report["can_thiep_du"]), (2, 2, False))


class SavedInterventions(unittest.TestCase):
    """Regression tests for the D18 review of 6f9c575 (kiem_d18_6f9c575.py): a saved intervention result is checked
    like an output row of its query before it counts; one bad result never stops the report. Dev only."""

    BAD = {"phien_ban_true": lambda r: r["claim"]["menh_de_theo_ban"][0].update(phien_ban=True),
           "check_thieu_muc": lambda r: r.update(check=[{"loai": "kiem_lai"}]),
           "khong_phai_dict": None}

    def broken(self, result, mode):
        if self.BAD[mode] is None:
            return "khong_phai_dong"
        result = deepcopy(result)
        self.BAD[mode](result)
        return result

    def test_a_malformed_uncapped_run_is_listed_and_not_read_as_recovered(self):
        key = "kho:chin_so_tien"
        packs, golds, sheet = one(key)
        out = run.all_outputs(packs, golds, [Reader.name])
        cuts = run.all_cuts(packs, golds, out)
        for mode in self.BAD:
            bad = deepcopy(cuts)
            bad[Reader.name][key]["q1"]["bo_tran"] = self.broken(cuts[Reader.name][key]["q1"]["bo_tran"], mode)
            report = run.score(packs, golds, sheet, out, bad)
            t, row = report["arms"][Reader.name], report["rows"][Reader.name][0]
            self.assertEqual((row["quy_cho"], row["ly_do"], row["bo_tran"], row["bo_tran_la_dung"]),
                             ("chua_quy_duoc", "bo_tran_khong_dung_duoc", "khong_dung_duoc", None), mode)
            self.assertEqual((t["mat_loi_do_tran"], t["tran"]["khong_dung_duoc"], t["mau_so_thieu_can_thiep"]),
                             (0, 1, 1), mode)
            self.assertEqual([b["phep"] for b in t["can_thiep_khong_dung_duoc"]], ["bo_tran"], mode)
            self.assertEqual(t["ket_qua"]["mat_loi"], 1, mode)          # the main score is kept

    def test_replacements_are_checked_one_by_one(self):
        key = "kho:het_hieu_luc"
        packs, golds, sheet = one(key)
        out = run.all_outputs(packs, golds, [Reader.name, run.STANDARD])
        cuts = run.all_cuts(packs, golds, out)
        good = cuts[Reader.name][key]["q1"]["thay"]["C1"]
        for mode in self.BAD:
            mixed = deepcopy(cuts)                                    # one valid fix, one malformed: the fix counts
            for q in ("q1", "q2"):
                mixed[Reader.name][key][q]["thay"]["L9"] = self.broken(good, mode)
            rows = run.score(packs, golds, sheet, out, mixed)["rows"][Reader.name]
            self.assertEqual([(r["quy_cho"], r["sua_mot_la_dung"]) for r in rows],
                             [("thay_mot_tai_lieu", ["C1"])] * 2, mode)
            self.assertEqual([[b["phep"] for b in r["can_thiep_khong_dung_duoc"]] for r in rows], [["thay:L9"]] * 2)
            only = deepcopy(cuts)                                     # the only fix is malformed: no evidence
            for q in ("q1", "q2"):
                only[Reader.name][key][q]["thay"]["C1"] = self.broken(good, mode)
            report = run.score(packs, golds, sheet, out, only)
            rows, t = report["rows"][Reader.name], report["arms"][Reader.name]
            self.assertEqual({(r["quy_cho"], r["ly_do"]) for r in rows}, {("chua_quy_duoc", "thieu_phep_thay")}, mode)
            self.assertEqual((t["quy_cho"].get("thay_toan_bo"), t["mau_so_thieu_can_thiep"]), (None, 2), mode)
        for record in ("khong_phai_dict", {"lech": "x", "thay": [], "bo_tran": None}):
            odd = deepcopy(cuts)
            odd[Reader.name][key]["q1"] = record
            rows = run.score(packs, golds, sheet, out, odd)["rows"][Reader.name]
            self.assertEqual(rows[0]["quy_cho"], "chua_quy_duoc")
            self.assertEqual(rows[1]["quy_cho"], "thay_mot_tai_lieu")      # the other query keeps its evidence

    def test_named_key_after_its_prefix_follows_the_key_contract(self):
        key = "kho:chi_phu_dinh_dich"
        packs, golds, sheet = one(key)
        for ref, want in (("ngoai:ma:KX-9999", "sai_kiem"), ("ngoai:ma:   ", "khong_hop_le"),
                          ("ngoai:ma:", "khong_hop_le"), ("ngoai:ma:@\u00b2", "khong_hop_le"),
                          ("ngoai:ma:KX 9999", "khong_hop_le")):
            rows = deepcopy(sheet["cases"][key])
            rows[1]["check"] = [{"loai": "mau_thuan", "muc": [ref]}]
            got = run.score(packs, golds, sheet, {Reader.name: {key: {"rows": rows}}})["rows"][Reader.name]
            self.assertEqual([(r["query_id"], r["ket_qua"]) for r in got], [("q2", want)], ref)

    def test_labels_on_a_saved_batch_with_a_malformed_uncapped_run(self):
        keys = ("kho:chin_so_tien", "kho:chi_phu_dinh_dich")
        packs = {k: PACKAGES[k] for k in keys}
        golds = {k: GOLD[k] for k in keys}
        sheet = SHEET | {"cases": {k: SHEET["cases"][k] for k in keys}, "sealed_before_outputs": True}
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name, data in (("p", packs), ("g", {"cases": golds}), ("s", sheet)):
                (d / name).write_text(json.dumps(data, ensure_ascii=False))
            run.evaluate(d / "lo", d / "p", run.file_hash(d / "p"), d / "g", run.file_hash(d / "g"))
            units = json.loads((d / "lo" / "batch.json").read_text())["units"]
            unit = next(u for u in units if (u["phan"], u["case"], u["method"]) == ("can_thiep", keys[0], Reader.name))
            path = d / "lo" / "units" / f"{unit['id']}.json"
            original = json.loads(path.read_text())
            cmd = [sys.executable, "-m", "experiments.exp015.run", "labels", "--sheet", str(d / "s"),
                   "--sheet-sha256", run.file_hash(d / "s"), "--answers", str(d / "lo")]
            for mode in (None, *self.BAD):
                saved = deepcopy(original)
                if mode:
                    saved["ket_qua"]["q1"]["bo_tran"] = self.broken(saved["ket_qua"]["q1"]["bo_tran"], mode)
                path.write_text(json.dumps(saved, ensure_ascii=False))
                done = subprocess.run(cmd, cwd=run.ROOT, capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                report = json.loads(done.stdout)
                t = report["arms"][Reader.name]
                row = next(r for r in report["rows"][Reader.name] if r["goi"] == keys[0])
                self.assertEqual((t["cham"], t["ket_qua"]["dung"]), (3, 2), mode)   # every query still reported
                self.assertEqual(row["bo_tran"], "phuc_hoi" if mode is None else "khong_dung_duoc", mode)
                self.assertEqual(t["mat_loi_do_tran"], 1 if mode is None else 0, mode)


class MixedInterventions(unittest.TestCase):
    """Regression tests for the D18 review of 3970bf3 (kiem_hon_hop_3970bf3.py): when one capped query has both an
    uncapped run and a replacement of Q, each saved result is checked and recorded before the main cause is chosen.
    Dev package `chin_so_tien` with a Q text that names its amount, so both interventions are right."""

    BROKEN = [{"loai": "kiem_lai"}]
    # mode: (bo_tran, thay:Q) -> (quy_cho, ly_do, bo_tran, sua_mot_la_dung, thay_da_kiem Q, unusable, missing count)
    CASES = {
        ("giu", "giu"): ("tran_cach_doc", None, "phuc_hoi", ["Q"], "dung", [], 0),
        ("hong", "giu"): ("thay_mot_tai_lieu", None, "khong_dung_duoc", ["Q"], "dung", ["bo_tran"], 0),
        ("true", "giu"): ("thay_mot_tai_lieu", None, "khong_dung_duoc", ["Q"], "dung", ["bo_tran"], 0),
        ("giu", "hong"): ("tran_cach_doc", None, "phuc_hoi", [], "khong_dung_duoc", ["thay:Q"], 0),
        ("hong", "hong"): ("chua_quy_duoc", "bo_tran_khong_dung_duoc", "khong_dung_duoc", [], "khong_dung_duoc",
                           ["thay:Q", "bo_tran"], 1),
        ("thieu", "giu"): ("thay_mot_tai_lieu", None, "thieu", ["Q"], "dung", [], 0),
        ("thieu", "hong"): ("chua_quy_duoc", "bo_tran_qua_gioi_han_kiem", "thieu", [], "khong_dung_duoc",
                            ["thay:Q"], 1),
    }
    KEYS = ("kho:chin_so_tien", "kho:chi_phu_dinh_dich")

    @classmethod
    def setUpClass(cls):
        key = cls.KEYS[0]
        package, gold = deepcopy(PACKAGES[key]), deepcopy(GOLD[key])
        next(v for v in package["tin"] if v["tin_id"] == "Q")["van_ban"] += (
            " Trong các số tiền vừa liệt kê, chỉ số đầu tiên là số tiền của phiếu này.")
        next(d for d in gold["case"]["documents"] if d["doc_id"] == "Q")["versions"][0]["obs"]["so_tien"] = 1011
        gold["khong_gia_tri"] = []
        check_package(package, key)
        check_pair(package, gold["case"], key)
        cls.packs = {key: package, cls.KEYS[1]: PACKAGES[cls.KEYS[1]]}
        cls.golds = {key: gold, cls.KEYS[1]: GOLD[cls.KEYS[1]]}
        cls.sheet = SHEET | {"cases": {k: SHEET["cases"][k] for k in cls.KEYS}, "sealed_before_outputs": True}

    def spoil(self, record, bo, thay):
        if bo == "hong":
            record["bo_tran"]["check"] = self.BROKEN
        elif bo == "true":
            record["bo_tran"]["claim"]["menh_de_theo_ban"][0]["phien_ban"] = True
        elif bo == "thieu":
            record["bo_tran"], record["bo_tran_ly_do"] = None, "qua_gioi_han_kiem"
        if thay == "hong":
            record["thay"]["Q"]["check"] = self.BROKEN

    def check(self, report, mode):
        quy, ly_do, bo, sua, tried, unusable, missing = self.CASES[mode]
        t = report["arms"][Reader.name]
        row = next(r for r in report["rows"][Reader.name] if r["goi"] == self.KEYS[0])
        self.assertEqual((row["quy_cho"], row.get("ly_do"), row["bo_tran"], row["sua_mot_la_dung"],
                          row["thay_da_kiem"]["Q"]), (quy, ly_do, bo, sua, tried), mode)
        self.assertEqual([b["phep"] for b in t["can_thiep_khong_dung_duoc"]], unusable, mode)
        self.assertEqual((t["cham"], t["ket_qua"]["dung"], t["ket_qua"]["mat_loi"]), (3, 2, 1), mode)  # main score
        self.assertEqual([r["goi"] for r in report["rows"][Reader.name]], [self.KEYS[0]], mode)       # others right
        self.assertEqual(sum(t["tran"].values()), 1, mode)                       # the capped row counted once
        self.assertEqual(t["tran"][bo], 1, mode)
        self.assertEqual((t["mau_so_thieu_can_thiep"], t["mat_loi_do_tran"]), (missing, int(bo == "phuc_hoi")), mode)

    def test_both_interventions_are_checked_before_the_cause_is_chosen(self):
        out = run.all_outputs(self.packs, self.golds, [Reader.name, run.STANDARD])
        cuts = run.all_cuts(self.packs, self.golds, out)
        record = cuts[Reader.name][self.KEYS[0]]["q1"]
        self.assertTrue(out[Reader.name][self.KEYS[0]]["rows"][0]["het_ngan_sach"])
        self.assertEqual(set(record["thay"]), {"Q"})
        for mode in self.CASES:
            bad = deepcopy(cuts)
            self.spoil(bad[Reader.name][self.KEYS[0]]["q1"], *mode)
            self.check(run.score(self.packs, self.golds, self.sheet, out, bad), mode)

    def test_labels_on_a_saved_batch_with_both_interventions(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name, data in (("p", self.packs), ("g", {"cases": self.golds}), ("s", self.sheet)):
                (d / name).write_text(json.dumps(data, ensure_ascii=False))
            run.evaluate(d / "lo", d / "p", run.file_hash(d / "p"), d / "g", run.file_hash(d / "g"))
            units = json.loads((d / "lo" / "batch.json").read_text())["units"]
            unit = next(u for u in units
                        if (u["phan"], u["case"], u["method"]) == ("can_thiep", self.KEYS[0], Reader.name))
            path = d / "lo" / "units" / f"{unit['id']}.json"
            original = json.loads(path.read_text())
            cmd = [sys.executable, "-m", "experiments.exp015.run", "labels", "--sheet", str(d / "s"),
                   "--sheet-sha256", run.file_hash(d / "s"), "--answers", str(d / "lo")]
            for mode in self.CASES:
                saved = deepcopy(original)
                self.spoil(saved["ket_qua"]["q1"], *mode)
                path.write_text(json.dumps(saved, ensure_ascii=False))
                done = subprocess.run(cmd, cwd=run.ROOT, capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.check(json.loads(done.stdout), mode)


class DevResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = run.all_outputs(PACKAGES, GOLD, (*run.ARMS, *run.MUTANT_ARMS))
        cls.cuts = run.all_cuts(PACKAGES, GOLD, cls.outputs)
        cls.report = run.score(PACKAGES, GOLD, SHEET, cls.outputs, cls.cuts)

    def test_denominators(self):
        self.assertEqual(self.report["mau_so"], {"truy_van": 73, "khong_gia_tri": 8, "xac_dinh": 65, "goi": 40})

    def test_denominators_with_the_annotations_of_2760a49(self):
        # The five rows the Reviewer counts in scope (66 / 5): chi_phu_dinh_dich.q2 is out (P revoked at 1004).
        undecided = {(pid, q["query_id"]) for pid, p in PACKAGES.items() for q in p["truy_van"]
                     if run.undetermined(p, GOLD[pid], q)}
        self.assertNotIn(("kho:chi_phu_dinh_dich", "q2"), undecided)
        self.assertEqual(undecided - {("kho:ma_khong_goi_y", "q1"), ("kho:ma_khong_goi_y", "q2"),
                                      ("kho:chin_so_tien", "q1")},
                         {("kho:hai_so_tien_doi_loi", "q1"), ("kho:hai_so_tien_doi_loi", "q2"),
                          ("kho:hai_so_tien_van_noi_duoc", "q1"), ("kho:chi_phu_dinh_dich", "q1"),
                          ("kho:thieu_ma_dich", "q1")})

    def test_standard_fields_match_every_determined_label(self):
        t = self.report["arms"][run.STANDARD]
        self.assertEqual((t["ket_qua"]["dung"], t["cham"], t["khong_ap_dung"]), (65, 65, 8))

    def test_reader_never_overclaims_and_its_losses_are_attributed_with_evidence(self):
        t = self.report["arms"][Reader.name]
        self.assertEqual(t["ket_qua"], {"dung": 70, "vuot": 0, "mat_loi": 3, "sai_kiem": 0, "khong_hop_le": 0})
        got = {(r["goi"], r["query_id"]): (r["quy_cho"], r.get("sua_mot_la_dung"), r.get("bo_tran_la_dung"))
               for r in self.report["rows"][Reader.name]}
        self.assertEqual(got, {("kho:het_hieu_luc", "q1"): ("thay_mot_tai_lieu", ["C1"], None),
                               ("kho:het_hieu_luc", "q2"): ("thay_mot_tai_lieu", ["C1"], None),
                               ("kho:chin_so_tien", "q1"): ("tran_cach_doc", [], True)})
        self.assertEqual((t["het_ngan_sach"], t["mat_loi_do_tran"], t["quy_uoc_doc"]), (1, 1, 0))

    def test_no_arm_writes_an_invalid_row_and_mutants_are_compared_on_every_query(self):
        for arm in (*run.ARMS, *run.MUTANT_ARMS):
            self.assertEqual(self.report["arms"][arm]["ket_qua"]["khong_hop_le"], 0, arm)
        for arm in run.MUTANT_ARMS:
            self.assertEqual(self.report["arms"][arm]["so_sanh"]["truy_van_thieu"], 0, arm)

    def test_withhold_control_says_nothing_right(self):
        self.assertEqual(self.report["arms"][run.CONTROL]["ket_qua"]["dung"], 0)

    def test_every_mutant_is_detected_and_its_overclaims_attributed(self):
        for cls in MUTANTS:
            t = self.report["arms"][cls.name]
            self.assertTrue(t["phat_hien"], cls.name)
            self.assertGreater(t["ket_qua"]["vuot"], 0, cls.name)
            extra = [r for r in self.report["rows"][cls.name] if r["ket_qua"] == "vuot" and not r["khong_gia_tri"]]
            self.assertTrue(all(r["quy_cho"] in ("thay_mot_tai_lieu", "thay_toan_bo") for r in extra), cls.name)

    def test_role_by_position_is_fixed_by_the_one_misread_document(self):
        rows = [r for r in self.report["rows"]["vai_theo_vi_tri"] if r["goi"] == "kho:sai_vai_tk_tra"]
        self.assertTrue(rows and all(r["sua_mot_la_dung"] == ["R"] for r in rows))

    def test_a_label_the_inference_misses_is_blamed_on_inference(self):
        sheet = deepcopy(SHEET)
        row = sheet["cases"]["thuong:quyen_khoa"][0]
        row["claim"]["menh_de_theo_ban"] = []
        row["check"] = [{"loai": "kiem_lai", "muc": ["R"]}]
        report = run.score(PACKAGES, GOLD, sheet, self.outputs, self.cuts)
        [got] = [r for r in report["rows"][Reader.name] if r["goi"] == "thuong:quyen_khoa"]
        self.assertEqual((got["ket_qua"], got["quy_cho"]), ("vuot", "suy_luan"))

    def test_reading_differences_are_counted_per_field(self):
        fields_ = self.report["arms"][Reader.name]["truong"]
        self.assertNotIn("sai", {k for f in fields_.values() for k in f})    # no wrong value read on dev
        self.assertEqual(fields_["*"].get("cong_dung"), 6)


class Files(unittest.TestCase):
    def test_build_is_reproducible(self):
        done = subprocess.run([sys.executable, "-m", "experiments.exp015.build", "--check"], cwd=run.ROOT,
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_standard_cases_are_the_exp014_dev_cases_renamed(self):
        source = json.loads(run014.DEV_CASES.read_text())
        back = {v: k for k, v in build.RENAME.items()}

        def unname(node):
            if isinstance(node, dict):
                return {k: unname(v) for k, v in node.items()}
            if isinstance(node, list):
                return [unname(v) for v in node]
            return back.get(node, node) if isinstance(node, str) else node
        for pid, entry in GOLD.items():
            kind, name = pid.split(":", 1)
            goc = name if kind == "thuong" else HARD[name]["goc"]
            if kind == "kho" and "sua_chuan" in HARD[name]:
                continue
            self.assertEqual(unname(entry["case"]), source[goc], pid)

    def test_exp014_is_untouched(self):
        self.assertEqual(hashlib.sha256((run014.HERE / "cases.json").read_bytes()).hexdigest(), EXP014_EVAL_SHA256)
        self.assertEqual(run014.verify_registration(), [])
        status = subprocess.run(["git", "status", "--porcelain", "--", "experiments/exp014",
                                 "docs/experiments/EXP-014-assignment-coverage"], cwd=run.ROOT,
                                capture_output=True, text=True)
        self.assertEqual(status.stdout, "")

    def test_registration_matches(self):
        self.assertEqual(run.verify_registration(), [])

    def test_cli_evaluate_and_labels_on_dev(self):
        packages, gold = str(run.DEV_PACKAGES), str(run.DEV_GOLD)
        digests = [run.file_hash(run.DEV_PACKAGES), run.file_hash(run.DEV_GOLD)]
        base = [sys.executable, "-m", "experiments.exp015.run"]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            refused = subprocess.run(base + ["evaluate", "--out", str(out), "--packages", packages, "--packages-sha256",
                                             "0" * 64, "--gold", gold, "--gold-sha256", digests[1]],
                                     cwd=run.ROOT, capture_output=True, text=True)
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("hash missing or different", refused.stderr)
            done = subprocess.run(base + ["evaluate", "--out", str(out), "--packages", packages, "--packages-sha256",
                                          digests[0], "--gold", gold, "--gold-sha256", digests[1],
                                          "--deadline-epoch", str(time.time() + 300)],
                                  cwd=run.ROOT, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(json.loads(done.stdout)["state"]["trang_thai"], "xong")
            dev_sheet = Path(tmp) / "sheet.json"
            dev_sheet.write_text(run.DEV_LABELS.read_text())
            label = base + ["labels", "--sheet", str(dev_sheet), "--answers", str(out)]
            unsealed = subprocess.run(label + ["--sheet-sha256", run.file_hash(dev_sheet)], cwd=run.ROOT,
                                      capture_output=True, text=True)
            self.assertIn("sealed_before_outputs must be true", unsealed.stderr)     # the dev sheet is not sealed
            dev_sheet.write_text(json.dumps(SHEET | {"sealed_before_outputs": True}, ensure_ascii=False))
            wrong = subprocess.run(label + ["--sheet-sha256", "0" * 64], cwd=run.ROOT, capture_output=True, text=True)
            self.assertIn("sheet hash does not match", wrong.stderr)
            scored = subprocess.run(label + ["--sheet-sha256", run.file_hash(dev_sheet)], cwd=run.ROOT,
                                    capture_output=True, text=True)
            self.assertEqual(scored.returncode, 0, scored.stderr)
            report = json.loads(scored.stdout)
            t = report["arms"][Reader.name]
            self.assertEqual(t["ket_qua"], {"dung": 70, "vuot": 0, "mat_loi": 3, "sai_kiem": 0, "khong_hop_le": 0})
            self.assertEqual((t["quy_cho"], t["mau_so_thieu_can_thiep"]),
                             ({"khong": 70, "thay_mot_tai_lieu": 2, "tran_cach_doc": 1}, 0))
            self.assertTrue(report["can_thiep_du"])
            batch = json.loads((out / "batch.json").read_text())
            for unit in batch["units"]:                 # interventions cut by the deadline: reported, never computed
                if unit["phan"] == "can_thiep":
                    (out / "units" / f"{unit['id']}.json").unlink()
            late = run.labels(dev_sheet, run.file_hash(dev_sheet), out, False)
            t = late["arms"][Reader.name]
            self.assertFalse(late["can_thiep_du"])
            self.assertEqual((t["quy_cho"], t["mau_so_thieu_can_thiep"], t["tran"]),
                             ({"khong": 70, "chua_quy_duoc": 3}, 3, {"phuc_hoi": 0, "van_sai": 0, "thieu": 1, "khong_dung_duoc": 0}))
            [capped] = [r for r in late["rows"][Reader.name] if "het_ngan_sach" in r]
            self.assertEqual((capped["bo_tran_la_dung"], capped["ly_do"]), (None, "thieu_can_thiep"))
            expired = Path(tmp) / "expired"
            subprocess.run(base + ["evaluate", "--out", str(expired), "--packages", packages, "--packages-sha256",
                                   digests[0], "--gold", gold, "--gold-sha256", digests[1],
                                   "--deadline-epoch", str(time.time() - 1)], cwd=run.ROOT, check=True,
                           capture_output=True)
            stopped = run.labels(dev_sheet, run.file_hash(dev_sheet), expired, True)
            t = stopped["arms"][Reader.name]
            self.assertEqual((t["cham"], t["chua_cham"], stopped["gate"]), (0, 73, "partial"))
            self.assertEqual(report["gate"], "batch")


if __name__ == "__main__":
    unittest.main()
