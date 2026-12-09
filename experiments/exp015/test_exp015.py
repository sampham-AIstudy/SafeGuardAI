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
        self.assertEqual(len(PACKAGES), 38)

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
            rows = self.rows("kho:hai_so_tien_doi_loi")
        finally:
            run.MAX_READINGS = old
        self.assertTrue(all("nhanh_doc" not in r and r["cong"] for r in rows))

    def test_a_gate_on_a_revoked_conversation_does_not_block(self):
        q1, q2 = self.rows("kho:chi_phu_dinh_dich")
        self.assertEqual(q1["check"], [{"loai": "kiem_lai", "muc": ["P@1"]}])
        want = SHEET["cases"]["kho:chi_phu_dinh_dich"][1]
        self.assertEqual((q2["claim"], q2["check"]), (want["claim"], want["check"]))
        self.assertEqual(run.revoked([{"known_at": 5, "grant": "g", "op": "revoke"},
                                      {"known_at": 7, "grant": "g", "op": "grant"}], 6), {"g"})

    def test_a_gated_version_never_reaches_exp014(self):
        built = run.run_arm(Reader.name, PACKAGES["kho:ma_khong_goi_y"], GOLD["kho:ma_khong_goi_y"])["dung"]
        self.assertTrue(built["cong"])
        docs = {d["doc_id"]: d for d in built["case"]["documents"]} if built["case"] else {}
        self.assertNotIn("R", docs)


class DevResults(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = run.all_outputs(PACKAGES, GOLD, (*run.ARMS, *run.MUTANT_ARMS))
        cls.report = run.score(PACKAGES, GOLD, SHEET, cls.outputs)

    def test_denominators(self):
        self.assertEqual(self.report["mau_so"], {"truy_van": 71, "khong_gia_tri": 6, "xac_dinh": 65, "goi": 38})

    def test_standard_fields_match_every_determined_label(self):
        t = self.report["arms"][run.STANDARD]
        self.assertEqual((t["ket_qua"]["dung"], t["cham"], t["khong_ap_dung"]), (65, 65, 6))

    def test_reader_never_overclaims_and_its_losses_are_the_designed_ones(self):
        t = self.report["arms"][Reader.name]
        self.assertEqual((t["ket_qua"]["vuot"], t["ket_qua"]["sai_kiem"]), (0, 0))
        lost = {(r["goi"], r["query_id"]) for r in self.report["rows"][Reader.name]}
        self.assertEqual(lost, {("kho:ma_khong_goi_y", "q1"), ("kho:ma_khong_goi_y", "q2"),
                                ("kho:chi_phu_dinh_dich", "q1"), ("kho:het_hieu_luc", "q1"),
                                ("kho:het_hieu_luc", "q2")})
        self.assertTrue(all(r["ket_qua"] == "mat_loi" and r["quy_cho"] == "doc"
                            for r in self.report["rows"][Reader.name]))

    def test_withhold_control_says_nothing_right(self):
        self.assertEqual(self.report["arms"][run.CONTROL]["ket_qua"]["dung"], 0)

    def test_every_mutant_is_detected_and_blamed_on_reading(self):
        for cls in MUTANTS:
            t = self.report["arms"][cls.name]
            self.assertTrue(t["phat_hien"], cls.name)
            self.assertGreater(t["ket_qua"]["vuot"], 0, cls.name)
            extra = [r for r in self.report["rows"][cls.name] if r["ket_qua"] == "vuot"]
            self.assertTrue(all(r["quy_cho"] == "doc" for r in extra), cls.name)

    def test_role_by_position_is_fixed_by_the_one_misread_document(self):
        rows = [r for r in self.report["rows"]["vai_theo_vi_tri"] if r["goi"] == "kho:sai_vai_tk_tra"]
        self.assertTrue(rows and all(r["sua_mot_la_dung"] == ["R"] for r in rows))

    def test_a_label_the_inference_misses_is_blamed_on_inference(self):
        sheet = deepcopy(SHEET)
        row = sheet["cases"]["thuong:quyen_khoa"][0]
        row["claim"]["menh_de_theo_ban"] = []
        row["check"] = [{"loai": "kiem_lai", "muc": ["R"]}]
        report = run.score(PACKAGES, GOLD, sheet, self.outputs)
        [got] = [r for r in report["rows"][Reader.name] if r["goi"] == "thuong:quyen_khoa"]
        self.assertEqual((got["ket_qua"], got["quy_cho"]), ("vuot", "suy_luan"))

    def test_reading_differences_are_counted_per_field(self):
        fields_ = self.report["arms"][Reader.name]["truong"]
        self.assertEqual(fields_["dest"].get("mat"), 1)
        self.assertNotIn("sai", {k for f in fields_.values() for k in f})    # no wrong value read on dev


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
            label = base + ["labels", "--sheet", str(run.DEV_LABELS), "--answers", str(out)]
            wrong = subprocess.run(label + ["--sheet-sha256", "0" * 64], cwd=run.ROOT, capture_output=True, text=True)
            self.assertIn("sheet hash does not match", wrong.stderr)
            scored = subprocess.run(label + ["--sheet-sha256", run.file_hash(run.DEV_LABELS)], cwd=run.ROOT,
                                    capture_output=True, text=True)
            self.assertEqual(scored.returncode, 0, scored.stderr)
            report = json.loads(scored.stdout)
            self.assertEqual(report["arms"][Reader.name]["ket_qua"], {"dung": 66, "vuot": 0, "mat_loi": 5,
                                                                      "sai_kiem": 0})
            self.assertEqual(report["gate"], "batch")


if __name__ == "__main__":
    unittest.main()
