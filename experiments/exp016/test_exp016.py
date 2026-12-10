"""Development tests for EXP-016 (the frozen EXP-015 reader told only the kind of each message). Dev packages only:
EXP-016 dev (this folder) and the public EXP-015 dev. No evaluation set exists yet and none is opened."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest

from experiments.exp013.contract import ContractError
from experiments.exp014 import run as run014
from experiments.exp015 import run as r15
from experiments.exp015.package import reader_input, snapshot
from experiments.exp015.reader import Reader
from experiments.exp016 import build, run
from experiments.exp016.role import KINDS, RoleGiven, roles_of

PACKAGES, GOLD = r15.load_suite(run.DEV_PACKAGES, run.DEV_GOLD)
SHEET = json.loads(run.DEV_LABELS.read_text())
EXP014_EVAL_SHA256 = "2399e8eb0484a460ae07feee30a5cf5c9ca2bf2b26ea9caeedc26b14651a0c1b"
EXP015_REGISTRATION_SHA256 = "733cf8c1fa34bea0a1ef7ea8c7d82141bdd29397a87743e8ac74e76cb58aa850"
DEV = run.dev()


def row(pid, qid):
    return next(r for r in DEV["cap"]["dong"] if (r["goi"], r["query_id"]) == (pid, qid))


def version(text, kind, sender="NB"):
    t = {"tin_id": "X", "phien_ban": 1, "known_at": 1, "kenh": "g", "nguoi_gui": sender, "van_ban": text}
    return Reader().read_version(dict(t)), RoleGiven({"X": kind}).read_version(dict(t))


class RoleLabel(unittest.TestCase):
    """What the role arm is given, and that it is given nothing else."""

    def test_roles_are_one_kind_per_message_and_nothing_else(self):
        for pid, entry in GOLD.items():
            roles = roles_of(entry["case"])
            self.assertEqual(set(roles), {d["doc_id"] for d in entry["case"]["documents"]}, pid)
            self.assertTrue(set(roles.values()) <= set(KINDS), pid)
            text = json.dumps(roles)
            self.assertIsNone(re.search(r"[A-Z]{2,4}-\d|\d{3}", text.replace('"', " ")), pid)   # no code, no amount
        with self.assertRaises(ValueError):
            RoleGiven({"R": "rut_lai"})
        with self.assertRaises(ValueError):
            RoleGiven({"R": "KX-2027"})

    def test_role_arm_output_depends_on_the_kinds_only(self):
        """Every standard field except the document kinds is scrambled: the role arm's answers do not move."""
        for pid in ("vai:yc_phien", "vai:xn_thong_bao", "vai:bp_danh_muc", "vai:vai_dung_dich_sai"):
            entry = deepcopy(GOLD[pid])
            for d in entry["case"]["documents"]:
                for v in d["versions"]:
                    for key in ("dest", "dests", "exhaustive", "items", "ben", "ngay"):
                        if key in v:
                            v[key] = {"dest": "KX-9999", "dests": ["KX-9998"], "items": ["KX-9997"], "ben": "ZZ",
                                      "ngay": [1, 2]}.get(key, not v[key])
                    if "obs" in v:
                        v["obs"] = {k: None for k in v["obs"]}
            for lk in entry["case"]["links"]:
                lk["loai"] = "khac_khoan" if lk["loai"] == "cung_khoan" else "cung_khoan"
            entry["khong_gia_tri"] = [{"tin": "R", "phien_ban": 1, "truong": "dest", "trang_thai": "chua_biet",
                                       "cach_doc": []}]
            plain = run.run_arm(run.ROLE, PACKAGES[pid], GOLD[pid])["rows"]
            scrambled = run.run_arm(run.ROLE, PACKAGES[pid], entry)["rows"]
            strip = lambda rows: [(r["claim"], r["check"], r["cong"]) for r in rows]
            self.assertEqual(strip(plain), strip(scrambled), pid)

    def test_reader_input_is_unchanged(self):
        """The role arm reads the same view as the reader: texts and platform fields, no ledger, no query."""
        for pid, package in PACKAGES.items():
            for query in package["truy_van"]:
                view = reader_input(snapshot(package, query)[0])
                self.assertEqual(set(view), {"tin", "loi_lien_ket"})


class WhereTheRoleActs(unittest.TestCase):
    """The role replaces step 4 (kind) of the frozen reader and nothing else."""

    def test_mentions_code_roles_and_negation_are_the_reader_s(self):
        for pid, package in PACKAGES.items():
            roles = roles_of(GOLD[pid]["case"])
            for t in package["tin"]:
                own = Reader().read_version(dict(t))
                given = RoleGiven(roles).read_version(dict(t))
                self.assertEqual(own["de_cu"], given["de_cu"], (pid, t["tin_id"]))
                self.assertEqual(own["loai_tin"], given["loai_tin_doc"], (pid, t["tin_id"]))
                if own["loai_tin"]["gia_tri"] == roles[t["tin_id"]]:
                    self.assertEqual(own["truong"], given["truong"], (pid, t["tin_id"]))
                    self.assertEqual(own["cong"], given["cong"], (pid, t["tin_id"]))

    def test_a_retraction_read_from_the_text_is_kept(self):
        own, given = version("NB rút lại xác nhận trước đó.", "confirmation")
        self.assertEqual((own["loai_tin"]["gia_tri"], given["loai_tin"]["gia_tri"]), ("rut_lai", "rut_lai"))
        own, given = version("Phiền anh chuyển 500k theo HĐ KX-4101 tới số tài khoản KX-2027.", "request", None)
        self.assertEqual((own["cong"], given["cong"]), (["loai_tin:khong_ro_vai"], []))
        self.assertEqual((given["loai_tin"]["luat"], given["truong"]["dest"]["gia_tri"]), ("vai_chu_giai", "KX-2027"))

    def test_no_effect_where_the_reader_already_reads_every_kind(self):
        """Public EXP-015 dev (73 queries): every kind is read right, so the role arm answers exactly like the reader."""
        packages, gold = r15.load_suite(r15.DEV_PACKAGES, r15.DEV_GOLD)
        for pid, package in packages.items():
            a = r15.run_arm(Reader.name, package, gold[pid])["rows"]
            b = run.run_arm(run.ROLE, package, gold[pid])["rows"]
            self.assertEqual([(x["claim"], x["check"], x["cong"]) for x in a],
                             [(x["claim"], x["check"], x["cong"]) for x in b], pid)

    def test_reader_arm_is_the_exp015_arm_and_diagnosis_extends_its_interventions(self):
        for pid in ("vai:yc_phien", "vai:vai_dung_ma_khong_vai", "thuong:quyen_khoa"):
            out = run.run_arm(Reader.name, PACKAGES[pid], GOLD[pid])
            timeless = lambda rows: [{k: v for k, v in r.items() if k != "ns"} for r in rows]
            self.assertEqual(timeless(out["rows"]), timeless(r15.run_arm(Reader.name, PACKAGES[pid], GOLD[pid])["rows"]))
            mine = run.diagnose(Reader.name, PACKAGES[pid], GOLD[pid], out)
            theirs = r15.interventions(Reader.name, PACKAGES[pid], GOLD[pid], out)
            for qid, record in theirs.items():
                self.assertEqual({k: mine[qid][k] for k in record}, record, (pid, qid))


class DistinguishingExamples(unittest.TestCase):
    """One example per mechanism the plan registers (EXP-016 dev, same author as the reader)."""

    def test_opening_with_right_fields_recovers_a_lost_answer(self):
        r = row("vai:yc_phien", "q1")
        self.assertEqual((r["ket_qua"][Reader.name], r["ket_qua"][run.ROLE], r["co_che"]),
                         ("mat_loi", "dung", "mo_cong_truong_dung"))
        self.assertEqual(r["chi_tiet"]["vai_doc_lech"], ["R@1:khong_ro_vai->request"])

    def test_right_role_wrong_field_is_a_new_overclaim(self):
        r = row("vai:vai_dung_dich_sai", "q1")
        self.assertEqual((r["ket_qua"][Reader.name], r["ket_qua"][run.ROLE], r["co_che"]),
                         ("mat_loi", "vuot", "mo_cong_truong_sai"))
        self.assertEqual(r["chi_tiet"]["truong_sai_vai"], ["R@1.dest:sai"])

    def test_right_role_and_a_code_role_gate_still_closed(self):
        r = row("vai:vai_dung_ma_khong_vai", "q1")
        self.assertEqual((r["ket_qua"][run.ROLE], r["co_che"]), ("mat_loi", "cong_khac_con_dong"))
        self.assertIn("vai_ma:khong_ro_vai", r["chi_tiet"]["cong_vai"])

    def test_a_kind_read_wrong_is_told_apart_from_a_kind_not_read(self):
        self.assertEqual(row("vai:yc_doc_nham_xac_nhan", "q1")["chi_tiet"]["kieu_lech_vai"], "doc_nham")
        self.assertEqual(row("vai:yc_hai_goi_y", "q1")["chi_tiet"]["kieu_lech_vai"], "khong_nhan_ra")

    def test_branching_on_an_undetermined_value_is_not_a_closed_gate(self):
        r = row("vai:da_nghia_hai_so_tien", "q1")
        self.assertEqual((r["nhom"], r["co_che"], r["chi_tiet"]["nhanh_doc_vai"]),
                         ("khong_gia_tri", "mo_cong_truong_dung", True))

    def test_not_applicable_when_the_text_leaves_the_kind_open(self):
        na = DEV["cap"]["khong_ap_dung_vai"]
        self.assertEqual([(x["goi"], x["query_id"], x["phien_ban"]) for x in na],
                         [("vai:vai_khong_ap_dung", "q1", ["C1@1"])])
        self.assertEqual(na[0]["ket_qua"][run.ROLE], "vuot")         # what the label would do there
        for g in ("xac_dinh", "khong_gia_tri"):
            self.assertNotIn("vai:vai_khong_ap_dung.q1", DEV["cap"][g]["cap"]["dong"])


class DevResults(unittest.TestCase):
    """The registered dev numbers (plan EXP-016 §8). Same author as the reader: a harness check, not a result."""

    def test_denominators(self):
        self.assertEqual(DEV["mau_so"], {"truy_van": 32, "khong_gia_tri": 3, "xac_dinh": 29, "goi": 17,
                                         "khong_ap_dung_vai": 1, "ca_doc_lap": 5})

    def test_arms(self):
        a = DEV["arms"]
        self.assertEqual(a[Reader.name]["ket_qua"], {"dung": 15, "vuot": 0, "mat_loi": 14, "sai_kiem": 3,
                                                     "khong_hop_le": 0})
        self.assertEqual(a[run.ROLE]["ket_qua"], {"dung": 26, "vuot": 2, "mat_loi": 4, "sai_kiem": 0,
                                                  "khong_hop_le": 0})
        self.assertEqual(a[run.STANDARD]["ket_qua"]["dung"], 29)
        self.assertEqual(a[run.ROLE]["quy_cho"], {"khong": 26, "thay_mot_tai_lieu": 5, "chua_quy_duoc": 1})

    def test_paired_counts(self):
        x = DEV["cap"]["xac_dinh"]
        got = {k: (x[k]["truy_van"], x[k]["goi_doc_lap"]) for k in
               ("cap", "mat_loi_khoi_phuc", "mat_loi_con", "vuot_moi", "dung_thanh_sai", "doi_muc_kiem",
                "sai_kiem_moi", "sai_kiem_het", "chuan_dung_vai_chua_dung", "vai_da_dung_khac_dau_ra")}
        self.assertEqual(got, {"cap": (29, 5), "mat_loi_khoi_phuc": (9, 5), "mat_loi_con": (4, 1), "vuot_moi": (1, 1),
                               "dung_thanh_sai": (0, 0), "doi_muc_kiem": (13, 5), "sai_kiem_moi": (0, 0),
                               "sai_kiem_het": (3, 1), "chuan_dung_vai_chua_dung": (5, 2),
                               "vai_da_dung_khac_dau_ra": (0, 0)})
        self.assertEqual({m: v["truy_van"] for m, v in x["co_che"].items()},
                         {"vai_da_dung": 12, "mo_cong_truong_dung": 11, "mo_cong_truong_sai": 2,
                          "cong_khac_con_dong": 4})
        self.assertEqual(DEV["cap"]["khong_gia_tri"]["chuyen"], {"dung->dung": 2})

    def test_paraphrase_groups(self):
        p = DEV["cap"]["nhom_dien_dat"]
        self.assertEqual((p["nhom"], p["goi"], p["truy_van_nhom"]), (5, 15, 10))
        self.assertEqual({a: v["mot_dau_ra"] for a, v in p["theo_nhanh"].items()},
                         {Reader.name: 2, run.ROLE: 7, run.STANDARD: 10})


class Scoring(unittest.TestCase):
    def test_sheet_for_another_experiment_is_refused(self):
        with self.assertRaises(ContractError):
            run.check_sheet(SHEET | {"experiment": "EXP-015"}, PACKAGES, GOLD)

    def test_missing_diagnosis_is_missing_evidence(self):
        outputs = run.all_outputs(PACKAGES, GOLD)
        report = run.score(PACKAGES, GOLD, SHEET, outputs, {})
        mech = {r["co_che"] for r in report["cap"]["dong"]}
        self.assertEqual(mech, {"thieu_chan_doan"})
        self.assertEqual(report["arms"][run.ROLE]["ket_qua"], DEV["arms"][run.ROLE]["ket_qua"])

    def test_missing_role_unit_is_not_counted_as_a_change(self):
        outputs = run.all_outputs(PACKAGES, GOLD)
        diags = run.all_diags(PACKAGES, GOLD, outputs)
        del outputs[run.ROLE]["vai:yc_phien"]
        report = run.score(PACKAGES, GOLD, SHEET, outputs, diags)
        r = next(x for x in report["cap"]["dong"] if (x["goi"], x["query_id"]) == ("vai:yc_phien", "q1"))
        self.assertEqual(r["ket_qua"][run.ROLE], "thieu")
        self.assertNotIn("vai:yc_phien.q1", report["cap"]["xac_dinh"]["mat_loi_khoi_phuc"]["dong"])
        self.assertEqual(report["arms"][run.ROLE]["chua_cham"], 2)


class Files(unittest.TestCase):
    def test_build_is_reproducible(self):
        done = subprocess.run([sys.executable, "-m", "experiments.exp016.build", "--check"], cwd=run.ROOT,
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_base_packages_are_the_exp015_renderings(self):
        exp015 = json.loads(r15.DEV_PACKAGES.read_text())
        for pid, package in PACKAGES.items():
            if pid.startswith("thuong:"):
                self.assertEqual(package, exp015[pid], pid)

    def test_frozen_inputs_are_untouched(self):
        self.assertEqual(hashlib.sha256((run014.HERE / "cases.json").read_bytes()).hexdigest(), EXP014_EVAL_SHA256)
        self.assertEqual(r15.file_hash(r15.REGISTRATION), EXP015_REGISTRATION_SHA256)
        self.assertEqual(r15.verify_registration(), [])
        status = subprocess.run(["git", "status", "--porcelain", "--", "experiments/exp014", "experiments/exp015",
                                 "docs/experiments/EXP-014-assignment-coverage", "docs/experiments/EXP-015-text-reading"],
                                cwd=run.ROOT, capture_output=True, text=True)
        self.assertEqual(status.stdout, "")

    def test_registration_matches(self):
        self.assertEqual(run.verify_registration(), [])

    def test_cli_evaluate_and_labels_on_dev(self):
        packages, gold = str(run.DEV_PACKAGES), str(run.DEV_GOLD)
        digests = [run.file_hash(run.DEV_PACKAGES), run.file_hash(run.DEV_GOLD)]
        base = [sys.executable, "-m", "experiments.exp016.run"]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            refused = subprocess.run(base + ["evaluate", "--out", str(out), "--packages", packages, "--packages-sha256",
                                             "0" * 64, "--gold", gold, "--gold-sha256", digests[1]],
                                     cwd=run.ROOT, capture_output=True, text=True)
            self.assertIn("hash missing or different", refused.stderr)
            cmd = base + ["evaluate", "--out", str(out), "--packages", packages, "--packages-sha256", digests[0],
                          "--gold", gold, "--gold-sha256", digests[1], "--deadline-epoch", str(time.time() + 300)]
            done = subprocess.run(cmd, cwd=run.ROOT, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            state = json.loads(done.stdout)["state"]
            self.assertEqual((state["trang_thai"], state["don_vi"], state["xong"]), ("xong", 153, 153))
            again = subprocess.run(cmd, cwd=run.ROOT, capture_output=True, text=True)
            self.assertNotEqual(again.returncode, 0)                    # one batch per folder, never rerun
            sheet = Path(tmp) / "sheet.json"
            sheet.write_text(json.dumps(SHEET | {"sealed_before_outputs": True}, ensure_ascii=False))
            label = base + ["labels", "--sheet", str(sheet), "--answers", str(out)]
            wrong = subprocess.run(label + ["--sheet-sha256", "0" * 64], cwd=run.ROOT, capture_output=True, text=True)
            self.assertIn("sheet hash does not match", wrong.stderr)

            def refuse(*a, **k):
                raise AssertionError("inference while scoring")
            answer, read = r15.Generate.answer, Reader.read
            r15.Generate.answer, Reader.read = refuse, refuse
            try:
                report = run.labels(sheet, run.file_hash(sheet), out, False)
            finally:
                r15.Generate.answer, Reader.read = answer, read
            self.assertTrue(report["can_thiep_du"])
            for arm in (Reader.name, run.ROLE, run.STANDARD):
                self.assertEqual(report["arms"][arm]["ket_qua"], DEV["arms"][arm]["ket_qua"], arm)
            for g in ("xac_dinh", "khong_gia_tri"):
                strip = lambda c: {k: v for k, v in c.items() if k != "dong"}
                self.assertEqual(strip(report["cap"][g]), strip(DEV["cap"][g]), g)
            self.assertEqual([(r["goi"], r["query_id"], r["co_che"]) for r in report["cap"]["dong"]],
                             [(r["goi"], r["query_id"], r["co_che"]) for r in DEV["cap"]["dong"]])
            exp015_batch = Path(tmp) / "b15"
            exp015_batch.mkdir()
            (exp015_batch / "batch.json").write_text(json.dumps({"experiment": "EXP-015"}))
            with self.assertRaises(SystemExit):
                run.labels(sheet, run.file_hash(sheet), exp015_batch, False)


if __name__ == "__main__":
    unittest.main()
