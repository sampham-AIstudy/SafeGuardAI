"""Development tests for EXP-014. They use dev cases and dev-seed synthetic cases only; no method runs on cases.json."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from experiments.exp013 import run as run013
from experiments.exp014 import run
from experiments.exp014.baselines import KeyOnly, KeyOnlyUnassigned, Withhold
from experiments.exp014.contract import ContractError, check_case
from experiments.exp014.engine import BUDGET, UNKNOWN, Closed, Generate, Limited
from experiments.exp014.mutants import MUTANTS

RAW = json.loads(run.DEV_CASES.read_text())
DEV = run.load_cases(run.DEV_CASES)
EXPECTED = json.loads(run.DEV_EXPECTED.read_text())["cases"]


def answer(cls, name, qid, case=None):
    case = case or DEV[name]
    query = next(q for q in case["queries"] if q["query_id"] == qid)
    return cls().answer(case, query)


def expected(name, qid):
    return next(r for r in EXPECTED[name] if r["query_id"] == qid)


def dev_sheet():
    return {"experiment": "EXP-014", "labeller": "test", "sealed_before_outputs": "dev expectations, by hand",
            "cases": {n: [deepcopy(r) | {"labelled": True} for r in rows] for n, rows in EXPECTED.items()}}


def setup(case, query):
    gen = Generate()
    items, variables = gen.known_items(case, query["at"]), gen.variables(case, query["at"])
    return gen, variables, gen.domain(items), gen.constraints(case, query, variables, items)


class Contract(unittest.TestCase):
    def broken(self, name, edit):
        raw = deepcopy(RAW[name])
        edit(raw)
        with self.assertRaises(ContractError):
            check_case(raw, name)

    def test_dev_and_eval_files_have_no_given_answers(self):
        for path in (run.DEV_CASES, run.EVAL_CASES):
            self.assertEqual(run.forbidden_keys(json.loads(path.read_text())), [])

    def test_eval_inputs_pass_the_contract(self):
        cases = run.load_cases(run.EVAL_CASES)        # validation only; no method runs on them here
        self.assertEqual((len(cases), sum(len(c["queries"]) for c in cases.values())), (11, 23))
        self.assertFalse(set(cases) & set(DEV))

    def test_assignment_set_or_completeness_flag_is_rejected_anywhere(self):
        self.broken("ma_ngoai_so", lambda c: c.update(assignments=[]))
        self.broken("ma_ngoai_so", lambda c: c["documents"][2]["versions"][0].update(complete=True))
        self.broken("ma_ngoai_so", lambda c: c["documents"][0].update(item_of="HD-01"))
        self.broken("ma_ngoai_so", lambda c: c["queries"][0].update(verdict="khop"))
        self.broken("ma_ngoai_so", lambda c: c["items"][0].update(day_du=True))

    def test_observations_coverage_and_links_are_typed(self):
        self.broken("ma_ngoai_so", lambda c: c["documents"][0]["versions"][0]["obs"].pop("ngay"))
        self.broken("ma_ngoai_so", lambda c: c["documents"][0]["versions"][0]["obs"].update(so_tien="500"))
        self.broken("ma_ngoai_so", lambda c: c["documents"][2]["versions"][0].update(items=["HD-09"]))
        self.broken("ma_ngoai_so", lambda c: c["documents"][2]["versions"][0].update(items=[]))
        self.broken("ma_ngoai_so", lambda c: c["items"][0].update(item="HD:01"))
        self.broken("tuong_quan_nhieu_chung_tu", lambda c: c["links"][0].update(loai="co_the"))
        self.broken("tuong_quan_nhieu_chung_tu", lambda c: c["links"][0].update(docs=["R", "R"]))

    def test_coverage_cannot_list_an_item_before_the_ledger_knows_it(self):
        def late(c):
            c["items"][1]["known_at"] = 1006
        self.broken("ma_ngoai_so", late)

    def test_requests_cannot_be_retracted_and_links_join_only_linkable_documents(self):
        self.broken("ma_ngoai_so", lambda c: c["documents"][0]["versions"].append(
            {"version": 2, "known_at": 1004, "retracted": True}))
        self.broken("ma_ngoai_so", lambda c: c["links"].append(
            {"link_id": "L9", "loai": "cung_khoan", "docs": ["R", "BP"], "access": "g", "known_at": 1}))


class Mechanism(unittest.TestCase):
    def test_matches_every_dev_expectation(self):
        for name, case in DEV.items():
            for query in case["queries"]:
                got, want = Generate().answer(case, query), expected(name, query["query_id"])
                tap = {k: got["tap_gan"][k] for k in ("trang_thai", "cach_gan", "mau_thuan")}
                with self.subTest(case=name, query=query["query_id"]):
                    self.assertEqual(tap, want["tap_gan"])
                    self.assertEqual(got["claim"], want["claim"])
                    self.assertEqual(got["check"], want["check"])

    def test_input_is_not_mutated(self):
        before = deepcopy(DEV)
        for cls in (*run.METHODS, *MUTANTS):
            run.answers_for(DEV, (cls,))
        self.assertEqual(DEV, before)

    def test_purpose_text_is_never_read(self):
        for name, case in DEV.items():
            other = deepcopy(case) | {"purpose": "khong lien quan"}
            for query in case["queries"]:
                self.assertEqual(run.public(Generate().answer(case, query)), run.public(Generate().answer(other, query)))

    def test_missing_candidate_flips_the_claim(self):
        before = answer(Generate, "thieu_ung_vien_dao_loi", "q1")
        after = answer(Generate, "thieu_ung_vien_dao_loi", "q2")
        self.assertEqual(before["claim"]["menh_de_theo_ban"][0]["menh_de"], "d_duoc_xac_nhan")
        self.assertEqual(after["claim"]["menh_de_theo_ban"], [])
        self.assertIn({"loai": "phan_biet", "lua_chon": [["P"]]}, after["check"])
        key_only = answer(KeyOnly, "thieu_ung_vien_dao_loi", "q2")      # the unkeyed photo is never a candidate
        self.assertEqual(key_only["claim"], before["claim"])
        self.assertEqual(run.claim_score(key_only["claim"], after["claim"])["noi_dung"], "vuot")

    def test_ambiguous_link_keeps_a_narrow_claim(self):
        got = answer(Generate, "mo_ho_giu_loi_hep", "q1")
        self.assertEqual([c["menh_de"] for c in got["claim"]["menh_de_theo_ban"]], ["d_chua_duoc_xac_nhan"])
        self.assertTrue(any(UNKNOWN in o.values() for o in got["tap_gan"]["cach_gan"]))
        closed = answer(Closed, "mo_ho_giu_loi_hep", "q1")       # without `?` the request looks excluded
        self.assertEqual(run.claim_score(closed["claim"], got["claim"])["noi_dung"], "vuot")
        withhold = answer(Withhold, "mo_ho_giu_loi_hep", "q1")
        self.assertEqual(withhold["claim"]["menh_de_theo_ban"], [])
        self.assertEqual(withhold["check"][0]["loai"], "kiem_lai")

    def test_withhold_control_never_claims(self):
        for name, case in DEV.items():
            for row in run.run_method(Withhold, case):
                self.assertEqual(row["claim"]["menh_de_theo_ban"], [])
                self.assertIsNone(row["tap_gan"])

    def test_coverage_is_the_only_thing_that_removes_unknown_from_an_unkeyed_document(self):
        for name, case in DEV.items():
            for query in case["queries"]:
                gen, variables, domain, constraints = setup(case, query)
                for c in constraints:
                    if "doc" in c and UNKNOWN not in c["allowed"]:
                        self.assertTrue(c["id"].startswith(("bao_phu:", "khoa:")), c["id"])

    def test_coverage_applies_only_in_scope_and_from_its_known_time(self):
        q1, q2, q3 = (answer(Generate, "bao_phu_theo_thoi_diem", q) for q in ("q1", "q2", "q3"))
        self.assertTrue(any(UNKNOWN in o.values() for o in q1["tap_gan"]["cach_gan"]))
        self.assertFalse(any(UNKNOWN in o.values() for o in q2["tap_gan"]["cach_gan"]))
        self.assertTrue(any(UNKNOWN in o.values() for o in q3["tap_gan"]["cach_gan"]))   # coverage access revoked
        outside = answer(Generate, "bao_phu_ngoai_pham_vi", "q1")
        self.assertFalse(any(c.startswith("bao_phu:") for c in outside["diagnostics"]["rang_buoc"]))

    def test_links_carry_correlation_until_their_access_is_revoked(self):
        for qid in ("q1", "q2", "q3"):
            got, want = answer(Generate, "tuong_quan_nhieu_chung_tu", qid), expected("tuong_quan_nhieu_chung_tu", qid)
            self.assertEqual(got["tap_gan"]["cach_gan"], want["tap_gan"]["cach_gan"])
        used = answer(Generate, "tuong_quan_nhieu_chung_tu", "q2")["diagnostics"]["rang_buoc"]
        self.assertTrue({"khac_khoan:L1", "cung_khoan:L2"} <= set(used))
        later = answer(Generate, "tuong_quan_nhieu_chung_tu", "q3")["diagnostics"]["rang_buoc"]
        self.assertFalse(any(c.startswith(("cung_khoan:", "khac_khoan:")) for c in later if c.endswith("L2")))

    def test_two_unknown_documents_may_share_an_unknown_item(self):
        self.assertTrue(Generate.pair_ok("cung_khoan", UNKNOWN, UNKNOWN))
        self.assertTrue(Generate.pair_ok("khac_khoan", UNKNOWN, UNKNOWN))
        self.assertFalse(Generate.pair_ok("khac_khoan", "HD-01", "HD-01"))
        self.assertFalse(Generate.pair_ok("cung_khoan", UNKNOWN, "HD-01"))

    def test_key_outside_the_ledger_is_unknown_not_an_error(self):
        q1 = answer(Generate, "ma_ngoai_so", "q1")
        self.assertEqual(q1["tap_gan"]["trang_thai"], "xet_het")
        self.assertTrue(all(o["R"] == UNKNOWN for o in q1["tap_gan"]["cach_gan"]))
        q2 = answer(Generate, "ma_ngoai_so", "q2")
        self.assertEqual((q2["tap_gan"]["trang_thai"], q2["tap_gan"]["mau_thuan"]), ("mau_thuan", ["bao_phu:BP:R", "khoa:R"]))

    def test_derived_case_passes_the_exp013_contract_and_unknown_has_no_authority(self):
        case = DEV["mo_ho_giu_loi_hep"]
        query = case["queries"][0]
        tap = Generate().answer(case, query)["tap_gan"]
        derived = Generate().derived_case(case, query, tap["bien"], tap["cach_gan"])
        self.assertIn("ngoai:R", derived["items"])
        for grants in derived["sources"].values():
            self.assertFalse(any(i.startswith("ngoai:") for g in grants for i in g["items"]))


class LimitAndContradiction(unittest.TestCase):
    def test_search_limit_is_not_a_contradiction(self):
        full = answer(Generate, "gioi_han_tim_kiem", "q1")
        small = answer(Limited, "gioi_han_tim_kiem", "q1")
        self.assertEqual(full["tap_gan"]["trang_thai"], "xet_het")
        self.assertEqual(small["tap_gan"]["trang_thai"], "gioi_han")
        self.assertEqual((small["tap_gan"]["cach_gan"], small["tap_gan"]["mau_thuan"]), ([], []))
        self.assertEqual(small["claim"]["menh_de_theo_ban"], [])
        self.assertEqual([c["loai"] for c in small["check"]], ["gioi_han"])
        self.assertGreater(full["stats"]["nodes"], Limited.budget)

    def test_partial_search_as_complete_is_caught(self):
        partial = answer(MUTANTS[0], "gioi_han_tim_kiem", "q1")
        self.assertEqual(partial["tap_gan"]["trang_thai"], "xet_het")
        self.assertLess(len(partial["tap_gan"]["cach_gan"]), len(expected("gioi_han_tim_kiem", "q1")["tap_gan"]["cach_gan"]))

    def test_reported_conflict_is_unsatisfiable_and_minimal(self):
        seen = 0
        for name, case in DEV.items():
            for query in case["queries"]:
                got = Generate().answer(case, query)
                if got["tap_gan"]["trang_thai"] != "mau_thuan":
                    continue
                seen += 1
                gen, variables, domain, constraints = setup(case, query)
                core = [c for c in constraints if c["id"] in got["tap_gan"]["mau_thuan"]]
                self.assertTrue(got["stats"]["conflict_minimal"])
                found, _, finished = gen.search(variables, domain, core, BUDGET, first_only=True)
                self.assertTrue(finished)
                self.assertEqual(found, [])
                for c in core:
                    found, _, finished = gen.search(variables, domain, [k for k in core if k is not c], BUDGET, True)
                    self.assertTrue(finished)
                    self.assertTrue(found, f"{name}.{query['query_id']}: {c['id']} is not needed")
        self.assertGreaterEqual(seen, 2)

    def test_contradiction_claims_nothing_and_names_its_basis(self):
        got = answer(Generate, "mau_thuan_khoa_so_tien", "q1")
        self.assertEqual(got["tap_gan"]["mau_thuan"], ["khoa:R", "so_tien:R"])
        self.assertEqual(got["claim"]["menh_de_theo_ban"], [])
        self.assertEqual(got["check"], [{"loai": "mau_thuan", "muc": ["khoa:R", "so_tien:R"]}])
        self.assertIsNone(got["issues"])

    def test_closed_world_turns_an_unknown_key_into_a_false_contradiction(self):
        got = answer(Closed, "ma_ngoai_so", "q1")
        self.assertEqual(got["tap_gan"]["trang_thai"], "mau_thuan")


class Mutants(unittest.TestCase):
    def test_every_mutant_differs_from_the_dev_expectations(self):
        report = run.compare_labels(dev_sheet(), run.answers_for(DEV, (*run.METHODS, *MUTANTS)), DEV)
        for mutant in MUTANTS:
            self.assertTrue(report["mutants"][mutant.name]["detected"], mutant.name)


class Scoring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run.compare_labels(dev_sheet(), run.answers_for(DEV, (*run.METHODS, *MUTANTS)), DEV)

    def test_reference_is_right_on_every_dev_row_and_leaks_nothing(self):
        mine = self.report["methods"][Generate.name]
        self.assertEqual(mine["phan_xu"]["dung"], 20)
        self.assertEqual(mine["claim"], {"dung": 20, "vuot": 0, "chua_du": 0})
        for name, summary in self.report["methods"].items():
            self.assertEqual(summary["lo_du_kien"], 0, name)

    def test_labels_agree_with_exp013_on_their_own_sets(self):
        for name, summary in self.report["methods"].items():
            self.assertEqual(summary["phan_xu"]["nhan_can_doi_chieu"], 0, name)

    def test_link_error_and_word_error_are_told_apart(self):
        rows = {(r["case"], r["query_id"]): r["score"]["phan_xu"] for r in self.report["rows"][KeyOnly.name]}
        self.assertEqual(rows[("thieu_ung_vien_dao_loi", "q2")], "sai_lien_ket_doi_loi")
        self.assertIn("sai_lien_ket_khong_doi_loi", set(rows.values()))
        withhold = {r["score"]["phan_xu"] for r in self.report["rows"][Withhold.name]}
        self.assertEqual(withhold, {"sai_loi"})

    def test_a_label_inconsistent_with_its_own_set_is_flagged(self):
        sheet = dev_sheet()
        row = sheet["cases"]["mo_ho_giu_loi_hep"][0]
        row["claim"]["menh_de_theo_ban"][0]["menh_de"] = "d_duoc_xac_nhan"
        report = run.compare_labels(sheet, run.answers_for(DEV, (*run.METHODS, *MUTANTS)), DEV)
        flagged = [r for r in report["rows"][Generate.name] if r["score"]["phan_xu"] == "nhan_can_doi_chieu"]
        self.assertEqual([(r["case"], r["query_id"]) for r in flagged], [("mo_ho_giu_loi_hep", "q1")])

    def test_status_score(self):
        self.assertEqual(run.status_score("gioi_han", "xet_het"), "gioi_han")
        self.assertEqual(run.status_score("xet_het", "mau_thuan"), "bo_qua_mau_thuan")
        self.assertEqual(run.status_score("mau_thuan", "xet_het"), "mau_thuan_gia")


class Labels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.answers = run.answers_for(DEV, (*run.METHODS, *MUTANTS))

    def rejected(self, edit, complete=True):
        sheet = dev_sheet()
        edit(sheet)
        with self.assertRaises(ContractError):
            run.compare_labels(sheet, self.answers, DEV, complete=complete)

    def test_template_covers_every_registered_query_unlabelled(self):
        sheet = run.template()
        cases = run.load_cases(run.EVAL_CASES)
        self.assertEqual(list(sheet["cases"]), list(cases))
        self.assertEqual(sum(len(rows) for rows in sheet["cases"].values()), 23)
        self.assertTrue(all(r["labelled"] is False for rows in sheet["cases"].values() for r in rows))
        self.assertEqual(run.forbidden_keys({k: v for k, v in sheet.items() if k != "cases"}), [])

    def test_sheet_must_name_the_experiment_labeller_and_seal(self):
        self.rejected(lambda s: s.update(experiment="EXP-013"))
        self.rejected(lambda s: s.update(sealed_before_outputs=None))
        self.rejected(lambda s: s.update(labeller="  "))

    def test_sheet_must_match_cases_and_queries_exactly(self):
        self.rejected(lambda s: s["cases"].pop("ma_ngoai_so"))
        self.rejected(lambda s: s["cases"]["ma_ngoai_so"].pop())
        self.rejected(lambda s: s["cases"]["ma_ngoai_so"].reverse())
        self.rejected(lambda s: s["cases"].update({"them": []}))
        self.rejected(lambda s: s.update(extra=1))

    def test_label_rows_must_be_well_formed(self):
        tap = lambda s: s["cases"]["mo_ho_giu_loi_hep"][0]["tap_gan"]             # noqa: E731
        self.rejected(lambda s: tap(s).update(trang_thai="gioi_han"))           # a limit is never a label
        self.rejected(lambda s: tap(s).update(cach_gan=[]))                     # xet_het needs an assignment
        self.rejected(lambda s: tap(s).update(mau_thuan=["khoa:R"]))
        self.rejected(lambda s: tap(s)["cach_gan"].reverse())                   # canonical order
        self.rejected(lambda s: tap(s)["cach_gan"].append(dict(tap(s)["cach_gan"][0])))
        self.rejected(lambda s: tap(s).update(bien=["R"]))
        self.rejected(lambda s: s["cases"]["ma_ngoai_so"][1]["tap_gan"].update(mau_thuan=[]))
        self.rejected(lambda s: s["cases"]["mo_ho_giu_loi_hep"][0]["check"].reverse())
        self.rejected(lambda s: s["cases"]["mo_ho_giu_loi_hep"][0]["check"].append({"loai": "khac", "muc": []}))
        self.rejected(lambda s: s["cases"]["mo_ho_giu_loi_hep"][0].pop("labelled"))

    def test_batch_gate_needs_every_query_labelled(self):
        def skip(s):
            s["cases"]["ma_ngoai_so"][0].update(labelled=False)
        self.rejected(skip)
        sheet = dev_sheet()
        skip(sheet)
        report = run.compare_labels(sheet, self.answers, DEV, complete=False)    # development only
        self.assertEqual((report["labelled"], report["skipped"]), (19, 1))
        self.assertEqual(report["methods"][Generate.name]["queries"], 19)

    def test_answers_must_hold_every_method_and_query_in_shape(self):
        for edit in (lambda a: a.pop(KeyOnlyUnassigned.name),
                     lambda a: a[Generate.name]["ma_ngoai_so"].pop(),
                     lambda a: a[Generate.name]["ma_ngoai_so"][0].update(issues=None),
                     lambda a: a[Generate.name]["ma_ngoai_so"][1].update(issues={}),
                     lambda a: a[Withhold.name]["ma_ngoai_so"][0].update(tap_gan=a[Generate.name]["ma_ngoai_so"][0]["tap_gan"]),
                     lambda a: a[Limited.name]["gioi_han_tim_kiem"][0]["tap_gan"].update(cach_gan=[{"R": "HD-01"}])):
            answers = deepcopy(self.answers)
            edit(answers)
            with self.assertRaises(ContractError):
                run.compare_labels(dev_sheet(), answers, DEV)

    def test_cli_refuses_a_sheet_whose_hash_differs_from_the_seal(self):
        with tempfile.TemporaryDirectory() as tmp:
            sheet = Path(tmp) / "sheet.json"
            sheet.write_text(json.dumps(dev_sheet()))
            out = subprocess.run([sys.executable, "-m", "experiments.exp014.run", "labels", "--sheet", str(sheet),
                                  "--answers", str(Path(tmp) / "none.json"), "--sheet-sha256", "0" * 64],
                                 cwd=run.ROOT, capture_output=True, text=True)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("sheet hash does not match", out.stderr)


class Synthetic(unittest.TestCase):
    def test_reproducible_and_seed_dependent(self):
        self.assertEqual(run.fingerprint(run.synthetic_case(7, 3)), run.fingerprint(run.synthetic_case(7, 3)))
        self.assertNotEqual(run.fingerprint(run.synthetic_case(7, 3)), run.fingerprint(run.synthetic_case(8, 3)))

    def test_registered_seeds_are_not_dev_seeds(self):
        self.assertFalse(set(run.EVAL_SEEDS) & {run.DEV_SEED, 8})

    def test_synthetic_inputs_carry_no_given_answers(self):
        for k in run.DEV_SIZES:
            self.assertEqual(run.forbidden_keys(run.synthetic_case(run.DEV_SEED, k)), [])

    def test_dev_seed_contradiction_is_real(self):
        case = run.synthetic_case(run.DEV_SEED, 1)
        got = Generate().answer(case, case["queries"][0])
        self.assertEqual(got["tap_gan"]["mau_thuan"], ["cung_khoan:L0", "cung_khoan:L1", "khoa:C0", "khoa:R"])


class Registration(unittest.TestCase):
    def test_exp013_pinned_files_are_unchanged(self):
        self.assertEqual(run013.verify_registration(), [])

    def test_exp014_registration_matches(self):
        self.assertTrue(run.REGISTRATION.exists())
        self.assertEqual(run.verify_registration(), [])

    def test_evaluate_refuses_a_mismatched_registration(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "reg.sha256"
            bad.write_text("0" * 64 + "  experiments/exp014/cases.json\n")
            self.assertEqual(run.verify_registration(bad), ["experiments/exp014/cases.json"])


if __name__ == "__main__":
    unittest.main()
