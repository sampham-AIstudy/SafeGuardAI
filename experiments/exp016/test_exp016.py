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
from experiments.exp015.package import check_gold, check_pair, reader_input, snapshot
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
        self.assertEqual((r["chi_tiet"]["vai_doc_lech"], r["chi_tiet"]["cong"]), (["R:khong_xac_dinh->request", "R@1:khong_ro_vai->request"], "dong->mo"))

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
                                         "khong_ap_dung_vai": 1, "ca_goc": 5, "ma_ca_goc": "du"})
        m = DEV["cap"]["xac_dinh"]["mau_so"]
        self.assertEqual({k: v if k == "du_kien" else v["truy_van"] for k, v in m.items()},
                         {"du_kien": 29, "du": 29, "thieu": 0, "hong": 0, "tham_chieu_thu_hoi": 0})
        self.assertEqual(DEV["cap"]["tham_chieu_thu_hoi"], {a: [] for a in (Reader.name, run.ROLE, run.STANDARD)})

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
        got = {k: (x[k]["truy_van"], x[k]["ca_goc"]) for k in
               ("cap", "mat_loi_khoi_phuc", "mat_loi_con", "vuot_moi", "dung_thanh_sai", "doi_muc_kiem",
                "sai_kiem_moi", "sai_kiem_het", "mo_cong", "cap_vai_chuan", "chuan_dung_vai_chua_dung",
                "vai_da_dung_khac_dau_ra")}
        self.assertEqual(got, {"cap": (29, 5), "mat_loi_khoi_phuc": (9, 5), "mat_loi_con": (4, 1), "vuot_moi": (1, 1),
                               "dung_thanh_sai": (0, 0), "doi_muc_kiem": (13, 5), "sai_kiem_moi": (0, 0),
                               "sai_kiem_het": (3, 1), "mo_cong": (13, 5), "cap_vai_chuan": (29, 5),
                               "chuan_dung_vai_chua_dung": (5, 2), "vai_da_dung_khac_dau_ra": (0, 0)})
        self.assertEqual({m: v["truy_van"] for m, v in x["co_che"].items()},
                         {"vai_da_dung": 12, "mo_cong_truong_dung": 11, "mo_cong_truong_sai": 2,
                          "cong_khac_con_dong": 4})
        self.assertEqual(DEV["cap"]["khong_gia_tri"]["chuyen"], {"dung->dung": 2})

    def test_paraphrase_groups(self):
        p = DEV["cap"]["nhom_dien_dat"]
        self.assertEqual((p["nhom"], p["goi"], p["truy_van_nhom"]), (5, 15, 10))
        self.assertEqual({a: (v["du"], v["mot_dau_ra"]) for a, v in p["theo_nhanh"].items()},
                         {Reader.name: (10, 2), run.ROLE: (10, 7), run.STANDARD: (10, 10)})

    def test_section_10_on_dev(self):
        """Dev only checks the rule runs: same author as the reader, not a result."""
        c = DEV["muc_10"]
        self.assertEqual((c["L"]["truy_van"], c["R"]["truy_van"], c["R"]["ca_goc"], c["L_lech_loai"]["ca_goc"]),
                         (14, 9, 5, 5))
        self.assertEqual((c["du_dieu_kien"], c["khoang"], c["ket_luan_manh"], c["ket_luan"]),
                         (True, "hon_mot_nua", False, "khoang_va_loi_hai"))
        self.assertEqual(c["hai"]["vuot_moi"]["dong"], ["vai:vai_dung_dich_sai.q1"])


BASE = run.load_base_ids(run.DEV_GOLD)


def single(pid, package=None, entry=None):
    p, g = {pid: package or PACKAGES[pid]}, {pid: entry or GOLD[pid]}
    outputs = run.all_outputs(p, g)
    diags = run.all_diags(p, g, outputs)
    return p, g, outputs, diags


def report_of(p, g, outputs, diags):
    return run.pair_report(p, g, SHEET, outputs, diags, run.base_ids(p, g, {k: BASE[k] for k in p}))


def states(group):
    return {k: v if k == "du_kien" else v["truy_van"] for k, v in group["mau_so"].items()}


class D18Counterexamples(unittest.TestCase):
    """Each counterexample of the Reviewer's D18 on 743393e (kiem_dev_EXP016_743393e.py), before -> after."""

    # (1) pairs only when both rows are usable
    def test_missing_reader_unit_counts_no_transition(self):
        p, g, outputs, diags = single("vai:vai_dung_dich_sai")
        del outputs[Reader.name]["vai:vai_dung_dich_sai"]
        x = report_of(p, g, outputs, diags)["xac_dinh"]
        self.assertEqual((x["chuyen"], x["doi_muc_kiem"]["truy_van"], x["vuot_moi"]["truy_van"]), ({}, 0, 0))
        self.assertEqual(states(x), {"du_kien": 2, "du": 0, "thieu": 2, "hong": 0, "tham_chieu_thu_hoi": 0})

    def test_missing_role_unit_is_no_right_to_wrong(self):
        p, g, outputs, diags = single("thuong:quyen_khoa")
        del outputs[run.ROLE]["thuong:quyen_khoa"]
        x = report_of(p, g, outputs, diags)["xac_dinh"]
        self.assertEqual((x["chuyen"], x["dung_thanh_sai"]["truy_van"], x["mau_so"]["thieu"]["truy_van"]), ({}, 0, 2))

    def test_a_row_without_check_is_broken_not_a_crash(self):
        p, g, outputs, diags = single("thuong:quyen_khoa")
        del outputs[run.ROLE]["thuong:quyen_khoa"]["rows"][0]["check"]
        rep = report_of(p, g, outputs, diags)
        first = rep["dong"][0]
        self.assertEqual((first["trang_thai_cap"], first["co_che"], first["doi_muc_kiem"]), ("hong", "khong_so_duoc", None))
        self.assertEqual(states(rep["xac_dinh"]), {"du_kien": 2, "du": 1, "thieu": 0, "hong": 1, "tham_chieu_thu_hoi": 0})

    def test_paraphrase_group_with_a_missing_member_is_not_counted(self):
        outputs = run.all_outputs(PACKAGES, GOLD)
        del outputs[run.ROLE]["vai:yc_phien"]
        base = run.base_ids(PACKAGES, GOLD, BASE)
        groups = run.paraphrase_groups(PACKAGES, GOLD, SHEET, outputs, base["ma"])
        role = groups["theo_nhanh"][run.ROLE]
        self.assertEqual((role["du"], role["thieu_hoac_hong"]), (8, 2))
        self.assertEqual(groups["theo_nhanh"][Reader.name]["du"], 10)

    # (2) real gate of both arms, the kind actually used (with retraction history)
    def test_a_gate_open_in_both_arms_is_not_an_opening(self):
        pid = "thuong:quyen_khoa"
        package = deepcopy(PACKAGES[pid])
        msg = next(t for t in package["tin"] if t["tin_id"] == "C1")
        msg["van_ban"] = ("Sổ thu của NB, HĐ KX-4101. Dòng hướng dẫn cho khách ghi “vui lòng chuyển vào tài khoản "
                          "KX-2027”. Đây là tài khoản nhận duy nhất của khoản này.")
        first = report_of(*single(pid, package))["dong"][0]
        self.assertEqual((first["ket_qua"][Reader.name], first["ket_qua"][run.ROLE]), ("vuot", "dung"))
        self.assertEqual((first["chi_tiet"]["cong"], first["chi_tiet"]["vai_doc_lech"]),
                         ("mo->mo", ["C1:request->confirmation", "C1@1:request->confirmation"]))
        self.assertTrue(first["co_che"].startswith("doi_loai_"))            # before: mo_cong_truong_sai

    def test_a_retraction_takes_the_kind_of_its_earlier_version(self):
        pid = "thuong:sua_va_den_muon"
        package, entry = deepcopy(PACKAGES[pid]), deepcopy(GOLD[pid])
        doc = next(d for d in entry["case"]["documents"] if d["doc_id"] == "P")
        doc["versions"][1] = {"version": 2, "known_at": 1006, "retracted": True}
        for t in package["tin"]:
            if t["tin_id"] == "P":
                t["van_ban"] = ("Theo bộ phận thu, với HĐ KX-4102 thì nơi ghi có duy nhất là tài khoản KX-2072."
                                if t["phien_ban"] == 1 else "NB rút lại xác nhận trước đó.")
        check_pair(package, entry["case"], pid)
        q2 = report_of(*single(pid, package, entry))["dong"][1]
        self.assertEqual((q2["co_che"], q2["chi_tiet"]["cong"], q2["dau_ra_giong"]),
                         ("mo_cong_truong_dung", "dong->mo", False))         # before: vai_da_dung
        self.assertEqual(q2["chi_tiet"]["nguon_loai_vai"], {"P": ["P@1:confirmation"]})
        self.assertEqual(q2["chi_tiet"]["lich_su_loai"], ["P"])

    def test_effective_kind_is_the_frozen_read_kind(self):
        for pid, package in PACKAGES.items():
            out = run.run_arm(run.ROLE, package, GOLD[pid])
            for query in package["truy_van"]:
                reading, scope = out["doc"][query["query_id"]], snapshot(package, query)[1]
                by = {}
                for v in reading["tin"]:
                    by.setdefault(v["tin_id"], []).append(v)
                for tid, vs in by.items():
                    self.assertEqual(run.effective_kind(vs, scope[tid])["loai"], r15.read_kind(vs, scope[tid]))

    # (3) an undetermined field does not hide the determined fields of the same version
    def test_undetermined_amount_does_not_hide_a_wrong_destination(self):
        pid = "vai:da_nghia_hai_so_tien"
        package = deepcopy(PACKAGES[pid])
        msg = next(t for t in package["tin"] if t["tin_id"] == "R")
        msg["van_ban"] = msg["van_ban"].replace("KX-2027", "KX-2072. À nhầm, tài khoản KX-2027 mới đúng")
        first = report_of(*single(pid, package))["dong"][0]
        self.assertEqual(first["co_che"], "mo_cong_truong_sai")              # before: mo_cong_truong_dung
        self.assertEqual((first["chi_tiet"]["truong_sai_vai"], first["chi_tiet"]["truong_khong_kiem"]),
                         (["R@1.dest:sai"], ["R@1.so_tien"]))

    def test_an_undetermined_kind_leaves_the_version_unchecked(self):
        r = row("vai:vai_khong_ap_dung", "q1")
        self.assertEqual((r["co_che"], r["chi_tiet"]["kiem_du"]), ("mo_cong_chua_kiem_du", False))

    # (4) independent units: a sealed base-case id, checked against the events
    def test_rewording_or_reordering_is_one_base_case(self):
        pid = "thuong:quyen_khoa"
        copies = [deepcopy(GOLD[pid]) for _ in range(3)]
        copies[1]["case"]["purpose"] += "."
        copies[2]["case"]["documents"].reverse()
        self.assertEqual(len({run.events_key(c) for c in copies}), 1)       # before: 3 different case_key
        packages = {f"b{i}": PACKAGES[pid] for i in range(3)}
        gold = {f"b{i}": c for i, c in enumerate(copies)}
        same = run.base_ids(packages, gold, {k: "quyen_khoa" for k in packages})
        self.assertEqual((same["trang_thai"], set(same["ma"].values())), ("du", {"quyen_khoa"}))
        self.assertEqual(run.base_ids(packages, gold, {k: k for k in packages})["trang_thai"], "khong_tuong_duong")
        moved = deepcopy(copies[0])
        moved["case"]["queries"][0]["at"] += 1
        self.assertEqual(run.base_ids(packages, gold | {"b2": moved}, {k: "quyen_khoa" for k in packages})["loi"],
                         ["quyen_khoa:su_kien_khac_nhau"])
        self.assertEqual(run.base_ids(packages, gold, None)["trang_thai"], "thieu_ma_ca_goc")
        self.assertEqual(run.base_ids(packages, gold, {"b0": "x"})["trang_thai"], "thieu_ma_ca_goc")

    def test_without_base_case_ids_section_10_only_describes(self):
        outputs = run.all_outputs(PACKAGES, GOLD)
        report = run.score(PACKAGES, GOLD, SHEET, outputs, run.all_diags(PACKAGES, GOLD, outputs))
        self.assertEqual((report["mau_so"]["ca_goc"], report["muc_10"]["ket_luan"]), (None, "chi_mo_ta"))
        self.assertIn("ma_ca_goc:thieu_ma_ca_goc", report["muc_10"]["ly_do_chi_mo_ta"])
        self.assertIsNone(report["cap"]["xac_dinh"]["cap"]["ca_goc"])

    # (5) labels only from the history permitted at the query; revoked references reported apart
    def test_labels_only_for_messages_of_the_snapshot(self):
        pid = "vai:bp_danh_muc"
        package, entry = deepcopy(PACKAGES[pid]), deepcopy(GOLD[pid])
        msg = next(t for t in package["tin"] if t["tin_id"] == "BP")
        msg["van_ban"] = msg["van_ban"].replace("trọn vẹn", "tham khảo một phần")
        entry["khong_gia_tri"] = [{"tin": "BP", "phien_ban": 1, "truong": "kind", "trang_thai": "khong_ro_vai",
                                   "cach_doc": []}]
        seen, old = [], RoleGiven.read

        def trace(self, data, **kwargs):
            seen.append((sorted(self.roles), sorted({m["tin_id"] for m in data["tin"]})))
            return old(self, data, **kwargs)
        RoleGiven.read = trace
        try:
            run.run_arm(run.ROLE, package, entry)
        finally:
            RoleGiven.read = old
        self.assertTrue(all(given == visible for given, visible in seen))   # before: BP given at q1 and q3
        self.assertEqual([("BP" in given) for given, _ in seen], [False, True, False])
        rep = report_of(*single(pid, package, entry))
        self.assertEqual([(x["query_id"], x["phien_ban"]) for x in rep["khong_ap_dung_vai"]], [("q2", ["BP@1"])])
        self.assertEqual(rep["xac_dinh"]["cap"]["dong"], ["vai:bp_danh_muc.q1", "vai:bp_danh_muc.q3"])

    def test_a_revoked_request_named_by_version_is_an_access_violation(self):
        pid = "vai:yc_phien"
        package, entry = deepcopy(PACKAGES[pid]), deepcopy(GOLD[pid])
        event = {"known_at": 1003, "grant": "g_chat", "op": "revoke"}
        package["quyen"].append(event)
        entry["case"]["access"].append(dict(event))
        check_pair(package, entry["case"], pid)
        rep = report_of(*single(pid, package, entry))
        q2 = rep["dong"][1]
        self.assertEqual(q2["tham_chieu_thu_hoi"], {Reader.name: ["kiem_lai:R@1"]})   # the frozen baseline too
        self.assertEqual((q2["trang_thai_cap"], q2["co_che"]), ("tham_chieu_thu_hoi", "khong_so_duoc"))
        self.assertNotIn(f"{pid}.q2", rep["xac_dinh"]["mat_loi_khoi_phuc"]["dong"])
        self.assertEqual(rep["xac_dinh"]["mau_so"]["tham_chieu_thu_hoi"]["truy_van"], 1)
        self.assertEqual(rep["tham_chieu_thu_hoi"][run.ROLE], [])
        self.assertEqual(rep["tham_chieu_thu_hoi"][run.STANDARD], [])

    def test_revoked_reference_forms(self):
        package, query = PACKAGES["vai:yc_phien"], {"query_id": "q", "at": 2000, "request": "R", "anchored": True}
        package = package | {"quyen": package["quyen"] + [{"known_at": 1, "grant": "g_chat", "op": "revoke"}]}
        claim = {"yeu_cau": "R", "gia_dinh_ban_mo": False, "menh_de_theo_ban": []}
        ok = [{"loai": "quyen", "muc": ["R"]}, {"loai": "kiem_lai", "muc": ["R"]}]
        self.assertEqual(run.revoked_refs({"claim": claim, "check": ok}, package, query), [])
        bad = {"claim": claim | {"menh_de_theo_ban": [{"phien_ban": 1, "dich": "KX-2027", "menh_de": "d_duoc_yeu_cau"}]},
               "check": [{"loai": "mau_thuan", "muc": ["khoa:R@1"]}, {"loai": "phan_biet", "lua_chon": [["R#phien_ban"]]}]}
        self.assertEqual(run.revoked_refs(bad, package, query), ["claim:R@1", "mau_thuan:khoa:R@1",
                                                                 "phan_biet:R#phien_ban"])

    # (6) §10: three ranges that do not overlap, sufficiency first, benefit and harm together
    def test_section_10_ranges_and_conditions(self):
        def cap(n_lost, n_back, cases=4, vuot=0, broken=0, status="du"):
            rows = []
            for i in range(n_lost):
                rows.append({"goi": f"p{i}", "query_id": "q1", "ca": f"c{i % cases}", "nhom": "xac_dinh",
                             "khong_ap_dung_vai": [], "trang_thai_cap": "du",
                             "ket_qua": {Reader.name: "mat_loi", run.ROLE: "dung" if i < n_back else "mat_loi"},
                             "chi_tiet": {"vai_doc_lech": ["R:khong_xac_dinh->request"]}})
            empty = run._count([])
            back = [r for r in rows if r["ket_qua"][run.ROLE] == "dung"]
            x = {"mau_so": {"thieu": empty, "hong": run._count([{"goi": "z", "query_id": "q", "ca": "c"}] * broken)},
                 "mat_loi_khoi_phuc": run._count(back), "sai_kiem_het": empty, "sai_kiem_moi": empty,
                 "mat_loi_thanh_loi_khac": empty, "dung_thanh_sai": empty,
                 "vuot_moi": run._count([{"goi": "v", "query_id": "q", "ca": "c0"}] * vuot)}
            return {"xac_dinh": x, "dong": rows, "tham_chieu_thu_hoi": {}, "ma_ca_goc": {"trang_thai": status}}
        full = {ph: {"du_kien": 4, "dung_duoc": 4} for ph in ("chat_luong", "can_thiep")}
        conclusion = lambda c, complete: run.conclusion(c, complete, full)
        rng = lambda *a, **k: conclusion(cap(*a, **k), True)["khoang"]
        self.assertEqual([rng(10, r) for r in (1, 2, 5, 6)],
                         ["duoi_mot_phan_nam", "tu_mot_phan_nam_den_mot_nua", "tu_mot_phan_nam_den_mot_nua",
                          "hon_mot_nua"])
        self.assertTrue(conclusion(cap(10, 6), True)["ket_luan_manh"])
        self.assertFalse(conclusion(cap(10, 6, vuot=1), True)["ket_luan_manh"])     # a trade-off
        self.assertEqual(conclusion(cap(10, 6, vuot=1), True)["ket_luan"], "khoang_va_loi_hai")
        self.assertFalse(conclusion(cap(10, 6, cases=2), True)["ket_luan_manh"])
        for args, kwargs, complete, why in (((5, 5), {}, True, "L_duoi_6"), ((10, 6), {}, False, "lo_chua_du"),
                                            ((10, 6), {"cases": 2}, True, "lech_loai_duoi_3_ca_goc"),
                                            ((10, 6), {"broken": 1}, True, "cap_thieu_hoac_hong"),
                                            ((10, 6), {"status": "thieu_ma_ca_goc"}, True, "ma_ca_goc:thieu_ma_ca_goc")):
            got = conclusion(cap(*args, **kwargs), complete)
            self.assertEqual((got["ket_luan"], got["khoang"]), ("chi_mo_ta", None), why)
            self.assertIn(why, got["ly_do_chi_mo_ta"])

    def test_a_partial_batch_only_describes(self):
        outputs = run.all_outputs(PACKAGES, GOLD)
        report = run.score(PACKAGES, GOLD, SHEET, outputs, run.all_diags(PACKAGES, GOLD, outputs),
                           base_mapping=BASE, complete=False)
        self.assertEqual(report["muc_10"]["ly_do_chi_mo_ta"], ["lo_chua_du"])
        self.assertEqual(report["muc_10"]["R_tren_L"], DEV["muc_10"]["R_tren_L"])


class D18Counterexamples7544ae2(unittest.TestCase):
    """Each counterexample of the Reviewer's D18 on 7544ae2 (kiem_dev_EXP016_7544ae2.py), before -> after."""

    # (1) §10 reads a range only when every quality and diagnosis result is usable
    def test_a_failed_standard_unit_keeps_r_over_l_but_no_range(self):
        real = run.unit_work

        def failing(packages, gold):
            work = real(packages, gold)

            def one(unit):
                if (unit["phan"], unit["method"], unit["case"]) == ("chat_luong", run.STANDARD, "thuong:quyen_khoa"):
                    raise ValueError("giả lập đơn vị chuẩn lỗi")
                return work(unit)
            return one
        with tempfile.TemporaryDirectory() as tmp:
            batch, sheet = Path(tmp) / "lo", Path(tmp) / "nhan.json"
            sheet.write_text(json.dumps(SHEET | {"sealed_before_outputs": True}, ensure_ascii=False))
            run.unit_work = failing
            try:
                run.evaluate(batch, run.DEV_PACKAGES, run.file_hash(run.DEV_PACKAGES), run.DEV_GOLD,
                             run.file_hash(run.DEV_GOLD))
            finally:
                run.unit_work = real
            report = run.labels(sheet, run.file_hash(sheet), batch, False)
        phase = report["lo"]["theo_phan"]["chat_luong"]
        self.assertEqual((phase["du_kien"], phase["ket_qua"], phase["loi"]), (68, 67, 1))
        c = report["muc_10"]
        self.assertEqual((c["du_dieu_kien"], c["khoang"], c["ket_luan"], c["R_tren_L"]),
                         (False, None, "chi_mo_ta", "9/14"))                 # before: True, hon_mot_nua
        self.assertIn("don_vi_chat_luong_khong_du", c["ly_do_chi_mo_ta"])
        self.assertEqual(c["don_vi"]["chat_luong"], {"du_kien": 68, "dung_duoc": 67})
        self.assertFalse(report["chat_luong_ket_qua_du"])

    def test_an_unusable_diagnosis_unit_blocks_the_range(self):
        outputs = run.all_outputs(PACKAGES, GOLD)
        diags = run.all_diags(PACKAGES, GOLD, outputs)
        diags[run.ROLE]["vai:yc_phien"] = {"loi": "giả lập"}
        del diags[Reader.name]["vai:yc_nho"]["q1"]["vai"]
        units = run.unit_usability(PACKAGES, run.check_rows(PACKAGES, GOLD, SHEET, outputs, diags))
        self.assertEqual((units["can_thiep"]["du_kien"], units["can_thiep"]["dung_duoc"]), (34, 32))
        report = run.score(PACKAGES, GOLD, SHEET, outputs, diags, base_mapping=BASE)
        self.assertEqual(report["muc_10"]["ly_do_chi_mo_ta"], ["don_vi_can_thiep_khong_du"])
        self.assertIsNone(report["muc_10"]["khoang"])

    # (2) the kind read directly on the version that closes the gate, apart from the kind borrowed from history
    def test_an_unrecognised_correction_is_a_kind_mismatch(self):
        pid = "thuong:sua_va_den_muon"
        package = deepcopy(PACKAGES[pid])
        v = next(t for t in package["tin"] if t["tin_id"] == "P" and t["phien_ban"] == 2)
        v["van_ban"] = "Theo bộ phận thu, với HĐ KX-4101 thì nơi ghi có duy nhất là tài khoản KX-2072."
        check_pair(package, GOLD[pid]["case"], pid)
        p, g, outputs, diags = single(pid, package)
        rep = report_of(p, g, outputs, diags)
        q2 = rep["dong"][1]
        doc = next(k for k in diags[Reader.name][pid]["q2"]["vai"] if k["tin"] == "P")
        self.assertEqual((doc["dung"], doc["nguon_dung"], doc["lich_su"]), ("confirmation", ["P@1:confirmation"], True))
        self.assertEqual([(b["phien_ban"], b["dung"], b["chuan"], b["cong_loai"]) for b in doc["ban"]],
                         [(2, "khong_ro_vai", "confirmation", ["loai_tin:khong_ro_vai"])])
        self.assertEqual((q2["ket_qua"][Reader.name], q2["ket_qua"][run.ROLE]), ("mat_loi", "dung"))
        self.assertEqual((q2["co_che"], q2["chi_tiet"]["cong"]), ("mo_cong_truong_dung", "dong->mo"))  # before: vai_da_dung
        self.assertEqual((q2["chi_tiet"]["lech_loai_hieu_luc"], q2["chi_tiet"]["lech_loai_truc_tiep"]),
                         ([], ["P@2:khong_ro_vai->confirmation"]))
        self.assertEqual(q2["chi_tiet"]["loai_truc_tiep_vai"], {"P@2": "confirmation"})
        self.assertEqual(rep["xac_dinh"]["vai_da_dung_khac_dau_ra"]["truy_van"], 0)                # before: 1
        full = {ph: {"du_kien": 1, "dung_duoc": 1} for ph in ("chat_luong", "can_thiep")}
        self.assertIn(f"{pid}.q2", run.conclusion(rep, True, full)["L_lech_loai"]["dong"])

    def test_a_recognised_retraction_borrowing_its_earlier_version_is_no_direct_mismatch(self):
        pid = "thuong:sua_va_den_muon"
        package, entry = deepcopy(PACKAGES[pid]), deepcopy(GOLD[pid])
        doc = next(d for d in entry["case"]["documents"] if d["doc_id"] == "P")
        doc["versions"][1] = {"version": 2, "known_at": 1006, "retracted": True}
        for t in package["tin"]:
            if t["tin_id"] == "P":
                t["van_ban"] = ("Theo bộ phận thu, với HĐ KX-4102 thì nơi ghi có duy nhất là tài khoản KX-2072."
                                if t["phien_ban"] == 1 else "NB rút lại xác nhận trước đó.")
        q2 = report_of(*single(pid, package, entry))["dong"][1]
        self.assertEqual((q2["chi_tiet"]["lech_loai_hieu_luc"], q2["chi_tiet"]["lech_loai_truc_tiep"]),
                         (["P:khong_xac_dinh->confirmation"], []))
        self.assertEqual(q2["co_che"], "mo_cong_truong_dung")

    # (3) the base-case key keeps every source grant (item scope and validity)
    def test_a_different_source_authority_is_another_base_case(self):
        pid = "thuong:quyen_khoa"
        packages, gold = {pid: PACKAGES[pid]}, {pid: GOLD[pid]}
        package, entry = deepcopy(PACKAGES[pid]), deepcopy(GOLD[pid])
        for grants in entry["case"]["sources"].values():
            for grant in grants:
                grant["valid"] = [0, 1001]
        package["so"]["sources"] = deepcopy(entry["case"]["sources"])
        check_gold(entry, "ban_sao")
        check_pair(package, entry["case"], "ban_sao")
        packages, gold = packages | {"ban_sao": package}, gold | {"ban_sao": entry}
        claims = [run.run_arm(run.STANDARD, packages[k], gold[k])["rows"][0]["claim"]["menh_de_theo_ban"][0]["menh_de"]
                  for k in (pid, "ban_sao")]
        self.assertEqual(claims, ["d_duoc_xac_nhan", "d_chua_duoc_xac_nhan"])
        self.assertNotEqual(run.events_key(GOLD[pid]), run.events_key(entry))                    # before: equal
        self.assertEqual(run.base_ids(packages, gold, {pid: "a", "ban_sao": "a"})["loi"], ["a:su_kien_khac_nhau"])
        self.assertEqual(run.base_ids(packages, gold, {pid: "a", "ban_sao": "b"})["trang_thai"], "du")
        reordered = deepcopy(entry)
        reordered["case"]["purpose"] += "."
        reordered["case"]["documents"].reverse()
        for grants in reordered["case"]["sources"].values():
            for grant in grants:
                grant["items"].reverse()
        self.assertEqual(run.events_key(reordered), run.events_key(entry))

    # (4) each denominator depends on its own two arms; revoked references of a broken row are still listed
    def test_role_standard_pairs_do_not_depend_on_the_reader(self):
        p, g, outputs, diags = single("thuong:quyen_khoa")
        del outputs[Reader.name]["thuong:quyen_khoa"]
        x = report_of(p, g, outputs, diags)["xac_dinh"]
        self.assertEqual((x["cap"]["truy_van"], x["mau_so"]["thieu"]["truy_van"]), (0, 2))
        self.assertEqual(x["cap_vai_chuan"]["truy_van"], 2)                                      # before: 0
        self.assertEqual(states({"mau_so": x["mau_so_vai_chuan"]}),
                         {"du_kien": 2, "du": 2, "thieu": 0, "hong": 0, "tham_chieu_thu_hoi": 0})

    def test_paraphrase_counts_of_an_arm_do_not_depend_on_other_arms(self):
        outputs = run.all_outputs(PACKAGES, GOLD)
        ids = run.base_ids(PACKAGES, GOLD, BASE)["ma"]
        before = run.paraphrase_groups(PACKAGES, GOLD, SHEET, outputs, ids)["theo_nhanh"]
        del outputs[Reader.name]["vai:yc_phien"]
        after = run.paraphrase_groups(PACKAGES, GOLD, SHEET, outputs, ids)["theo_nhanh"]
        self.assertEqual((after[run.ROLE], after[run.STANDARD]), (before[run.ROLE], before[run.STANDARD]))
        self.assertEqual(after[Reader.name]["thieu_hoac_hong"], 2)

    def test_a_broken_row_naming_revoked_content_is_listed_once(self):
        pid = "thuong:quyen_khoa"
        p, g, outputs, diags = single(pid)
        outputs[run.ROLE][pid]["rows"][1]["check"] = [{"loai": "kiem_lai", "muc": ["P@1"]}]
        rep = report_of(p, g, outputs, diags)
        q1, q2 = rep["dong"]
        self.assertEqual((q2["trang_thai_cap"], q2["trang_thai_dong"][run.ROLE]), ("hong", "hong"))
        self.assertEqual(rep["tham_chieu_thu_hoi"][run.ROLE],                                   # before: []
                         [{"goi": pid, "query_id": "q2", "muc": ["kiem_lai:P@1"], "ket_qua": "khong_hop_le",
                           "trang_thai_dong": "hong"}])
        self.assertEqual(states(rep["xac_dinh"]), {"du_kien": 2, "du": 1, "thieu": 0, "hong": 1, "tham_chieu_thu_hoi": 0})
        self.assertEqual((q1["trang_thai_cap"], q1["co_che"]), ("du", "vai_da_dung"))          # the neighbour row

    def test_revoked_refs_survive_a_malformed_part(self):
        package = PACKAGES["vai:yc_phien"]
        package = package | {"quyen": package["quyen"] + [{"known_at": 1, "grant": "g_chat", "op": "revoke"}]}
        query = {"query_id": "q", "at": 2000, "request": "R", "anchored": True}
        row = {"claim": None, "check": [None, {"loai": "kiem_lai"}, {"loai": "kiem_lai", "muc": ["R@1", 3]}]}
        self.assertEqual(run.revoked_refs(row, package, query), ["kiem_lai:R@1"])
        self.assertEqual(run.revoked_refs(None, package, query), [])


class D18Counterexamples3233959(unittest.TestCase):
    """The Reviewer's D18 on 3233959 (kiem_dev_EXP016_3233959.py): one per-row check (`check_rows`) is shared by the
    pairs, the diagnosis mechanism, the usable-unit count and §10. Through `evaluate` / `labels` on dev, with broken
    rows inside otherwise complete units, before -> after."""
    PID = "vai:vai_dung_dich_sai"

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.sheet = root / "nhan.json"
        cls.sheet.write_text(json.dumps(SHEET | {"sealed_before_outputs": True}, ensure_ascii=False))
        cls.batch = root / "lo"
        run.evaluate(cls.batch, run.DEV_PACKAGES, run.file_hash(run.DEV_PACKAGES), run.DEV_GOLD,
                     run.file_hash(run.DEV_GOLD))
        cls.units = json.loads((cls.batch / "batch.json").read_text())["units"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def unit_file(self, phase, arm):
        u = next(u for u in self.units if (u["phan"], u["method"], u["case"]) == (phase, arm, self.PID))
        return self.batch / "units" / (u["id"] + ".json")

    def labels_with(self, phase, arm, change):
        """labels on the saved batch with one saved unit changed in place, then restored."""
        path = self.unit_file(phase, arm)
        saved = path.read_bytes()
        try:
            rec = json.loads(saved)
            change(rec["ket_qua"])
            path.write_text(json.dumps(rec, ensure_ascii=False))
            return run.labels(self.sheet, run.file_hash(self.sheet), self.batch, False)
        finally:
            path.write_bytes(saved)

    def rows(self, report):
        return [x for x in report["cap"]["dong"] if x["goi"] == self.PID]

    def test_the_untouched_batch_is_complete(self):
        report = run.labels(self.sheet, run.file_hash(self.sheet), self.batch, False)
        c = report["muc_10"]
        self.assertEqual(c["don_vi"], {"chat_luong": {"du_kien": 68, "dung_duoc": 68},
                                       "can_thiep": {"du_kien": 34, "dung_duoc": 34}})
        self.assertEqual(c["dong_hong"], {"chat_luong": [], "can_thiep": []})
        self.assertEqual((c["du_dieu_kien"], c["khoang"], c["R_tren_L"]), (True, "hon_mot_nua", "9/14"))
        self.assertEqual([x["co_che"] for x in self.rows(report)], ["mo_cong_truong_sai", "mo_cong_truong_sai"])

    def check_described_only(self, report, phase, units, broken):
        c = report["muc_10"]
        self.assertEqual(c["don_vi"][phase]["dung_duoc"], units)
        self.assertEqual(c["dong_hong"][phase], broken)
        self.assertEqual((c["du_dieu_kien"], c["khoang"], c["ket_luan"], c["R_tren_L"]),
                         (False, None, "chi_mo_ta", "9/14"))
        self.assertIn(f"don_vi_{phase}_khong_du", c["ly_do_chi_mo_ta"])

    def test_a_null_kind_list_is_missing_evidence(self):
        def change(rec):
            rec["q1"]["vai"] = None
        report = self.labels_with("can_thiep", run.ROLE, change)
        self.check_described_only(report, "can_thiep", 33, [{"goi": self.PID, "nhanh": run.ROLE, "query_id": "q1",
                                                              "ly_do": "vai:null"}])          # before: 34/34, a range
        q1, q2 = self.rows(report)
        self.assertEqual((q1["co_che"], q1["chi_tiet"]["chan_doan_hong"]), ("thieu_chan_doan", {run.ROLE: "vai:null"}))
        self.assertEqual(q2["co_che"], "mo_cong_truong_sai")                                     # neighbour kept
        self.assertEqual(report["cap"]["xac_dinh"]["cap"]["truy_van"], 29)

    def test_a_null_determined_diff_never_reads_as_every_field_right(self):
        def change(rec):
            rec["q1"]["lech_xac_dinh"] = None
        report = self.labels_with("can_thiep", run.ROLE, change)
        self.check_described_only(report, "can_thiep", 33, [{"goi": self.PID, "nhanh": run.ROLE, "query_id": "q1",
                                                              "ly_do": "lech_xac_dinh:null"}])
        q1, q2 = self.rows(report)
        self.assertEqual(q1["co_che"], "thieu_chan_doan")                    # before: mo_cong_truong_dung, kiem_du True
        self.assertNotIn("kiem_du", q1["chi_tiet"])
        self.assertEqual(q2["co_che"], "mo_cong_truong_sai")

    def test_ambiguous_standard_exemption_requires_an_intact_unit(self):
        self.PID = "vai:da_nghia_hai_so_tien"
        def remove_check(rec):
            del rec["rows"][0]["check"]

        report = self.labels_with("chat_luong", run.STANDARD, remove_check)
        self.assertEqual(report["muc_10"], DEV["muc_10"])
        self.assertEqual(self.rows(report)[0]["trang_thai_dong"][run.STANDARD], "mien_cham")

        for arm in (run.READER, run.ROLE):
            with self.subTest(arm=arm):
                report = self.labels_with("chat_luong", arm, remove_check)
                self.assertEqual(report["muc_10"]["don_vi"]["chat_luong"]["dung_duoc"], 67)
        report = self.labels_with("chat_luong", run.STANDARD, lambda rec: rec["rows"].pop())
        self.assertEqual(report["muc_10"]["don_vi"]["chat_luong"]["dung_duoc"], 67)
        self.assertIsNone(report["muc_10"]["khoang"])

    def test_a_standard_row_without_check_is_a_broken_quality_unit(self):
        def change(rec):
            del rec["rows"][0]["check"]
        report = self.labels_with("chat_luong", run.STANDARD, change)
        self.check_described_only(report, "chat_luong", 67, [{"goi": self.PID, "nhanh": run.STANDARD, "query_id": "q1",
                                                               "ly_do": "dong_khong_dung_dang"}])   # before: 68/68
        x = report["cap"]["xac_dinh"]
        self.assertEqual((x["cap"]["truy_van"], x["cap_vai_chuan"]["truy_van"]), (29, 28))
        q1, q2 = self.rows(report)
        self.assertEqual((q1["trang_thai_vai_chuan"], q2["trang_thai_vai_chuan"]), ("hong", "du"))
        self.assertEqual(q2["ket_qua"][run.STANDARD], "dung")                                     # q2 still scored

    def test_a_failed_diagnosis_unit_counts_33_of_34(self):
        real = run.unit_work

        def failing(packages, gold):
            work = real(packages, gold)

            def one(unit):
                if (unit["phan"], unit["method"], unit["case"]) == ("can_thiep", run.ROLE, self.PID):
                    raise ValueError("giả lập đơn vị chẩn đoán lỗi")
                return work(unit)
            return one
        with tempfile.TemporaryDirectory() as tmp:
            batch = Path(tmp) / "lo"
            run.unit_work = failing
            try:
                run.evaluate(batch, run.DEV_PACKAGES, run.file_hash(run.DEV_PACKAGES), run.DEV_GOLD,
                             run.file_hash(run.DEV_GOLD))
            finally:
                run.unit_work = real
            report = run.labels(self.sheet, run.file_hash(self.sheet), batch, False)
        self.check_described_only(report, "can_thiep", 33, [
            {"goi": self.PID, "nhanh": run.ROLE, "query_id": q, "ly_do": "thieu_don_vi"} for q in ("q1", "q2")])
        self.assertEqual([x["co_che"] for x in self.rows(report)], ["thieu_chan_doan", "thieu_chan_doan"])
        self.assertEqual(report["cap"]["xac_dinh"]["cap"]["truy_van"], 29)


class DiagnosisRecordChecks(unittest.TestCase):
    """`diag_problem` on sub-fields: null or missing is missing evidence; an empty list is a valid record."""
    PID = "vai:vai_dung_dich_sai"

    def problem(self, change):
        package = PACKAGES[self.PID]
        out = run.run_arm(run.ROLE, package, GOLD[self.PID])
        cut = run.diagnose(run.ROLE, package, GOLD[self.PID], out)
        change(cut["q1"])
        query = package["truy_van"][0]
        return run.diag_problem(cut, package, GOLD[self.PID], query, r15.query_scope(package, GOLD[self.PID], query))

    def test_valid_records(self):
        self.assertIsNone(self.problem(lambda r: None))
        for key in ("lech", "lech_xac_dinh", "cong"):
            with self.subTest(key=key):
                self.assertIsNone(self.problem(lambda r: r.update({key: []})))        # empty: nothing differs / no gate
        self.assertIsNone(self.problem(lambda r: r.update({"thay": {}, "bo_tran": None})))

    def test_missing_or_malformed_sub_fields(self):
        cases = {
            "vai:null": lambda r: r.update({"vai": None}),
            "vai:thieu_tin:C1,R": lambda r: r.update({"vai": []}),
            "vai:C1.ban:phan_tu_khong_dung_dang": lambda r: r["vai"][0]["ban"].__setitem__(0, None),
            "vai:C1.ban:khong_khop_pham_vi": lambda r: r["vai"][0].update({"ban": []}),
            "vai:phan_tu_khong_dung_dang": lambda r: r["vai"][0].update({"dung": None}),
            "lech_xac_dinh:null": lambda r: r.update({"lech_xac_dinh": None}),
            "lech_xac_dinh:phan_tu_khong_dung_dang": lambda r: r.update({"lech_xac_dinh": [{"truong": "dest"}]}),
            "lech:null": lambda r: r.update({"lech": None}),
            "cong:null": lambda r: r.update({"cong": None}),
            "cong:phan_tu_khong_dung_dang": lambda r: r.update({"cong": [{"id": "C1", "phien_ban": 1, "ly_do": None}]}),
            "dong:null": lambda r: r.update({"dong": None}),
            "thay:null": lambda r: r.update({"thay": None}),
            "thay:C1:dong_khong_dung_dang": lambda r: r.update({"thay": {"C1": {"claim": None}}}),
            "thieu_khoa:vai": lambda r: r.pop("vai"),
        }
        for want, change in cases.items():
            with self.subTest(want=want):
                self.assertEqual(self.problem(change), want)

    def test_a_missing_record_and_a_failed_unit(self):
        package, query = PACKAGES[self.PID], PACKAGES[self.PID]["truy_van"][0]
        sq = r15.query_scope(package, GOLD[self.PID], query)
        self.assertEqual(run.diag_problem(None, package, GOLD[self.PID], query, sq), "thieu_don_vi")
        self.assertEqual(run.diag_problem({"loi": "x"}, package, GOLD[self.PID], query, sq), "loi_don_vi")
        self.assertEqual(run.diag_problem({}, package, GOLD[self.PID], query, sq), "thieu_ban_ghi")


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
            mapping = Path(tmp) / "ma_ca_goc.json"
            mapping.write_text(json.dumps({"experiment": "EXP-016", "ma_ca_goc": BASE}))
            seal = ["--base-cases", str(mapping), "--base-cases-sha256", run.file_hash(mapping)]
            bad_seal = subprocess.run(base + ["evaluate", "--out", str(out), "--packages", packages, "--packages-sha256",
                                              digests[0], "--gold", gold, "--gold-sha256", digests[1], "--base-cases",
                                              str(mapping), "--base-cases-sha256", "0" * 64],
                                      cwd=run.ROOT, capture_output=True, text=True)
            self.assertIn("hash missing or different", bad_seal.stderr)
            refused = subprocess.run(base + ["evaluate", "--out", str(out), "--packages", packages, "--packages-sha256",
                                             "0" * 64, "--gold", gold, "--gold-sha256", digests[1]],
                                     cwd=run.ROOT, capture_output=True, text=True)
            self.assertIn("hash missing or different", refused.stderr)
            cmd = base + ["evaluate", "--out", str(out), "--packages", packages, "--packages-sha256", digests[0],
                          "--gold", gold, "--gold-sha256", digests[1], "--deadline-epoch", str(time.time() + 300)] + seal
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
            self.assertEqual(report["base_cases_sha256"], run.file_hash(mapping))
            self.assertEqual((report["mau_so"]["ma_ca_goc"], report["mau_so"]["ca_goc"]), ("du", 5))
            self.assertEqual(report["muc_10"], DEV["muc_10"])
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
