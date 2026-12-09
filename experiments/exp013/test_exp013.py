"""Development tests for EXP-013. They use dev cases and dev-seed synthetic cases only; no method runs on cases.json."""

from copy import deepcopy
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from experiments.exp013 import run
from experiments.exp013.baselines import AlwaysRecheck, PickOne
from experiments.exp013.contract import ContractError, check_case
from experiments.exp013.engine import Certain, EarlyStop
from experiments.exp013.mutants import MUTANTS, VacuousEmpty

RAW = json.loads(run.DEV_CASES.read_text())
DEV = run.load_cases(run.DEV_CASES)
EXPECTED = json.loads(run.DEV_EXPECTED.read_text())["cases"]


def answer(cls, name, qid):
    case = DEV[name]
    query = next(q for q in case["queries"] if q["query_id"] == qid)
    return cls().answer(case, query)


def dev_sheet():
    return {"experiment": "EXP-013", "labeller": "test", "sealed_before_outputs": "dev expectations, by hand",
            "cases": {n: [deepcopy(r) | {"labelled": True} for r in rows] for n, rows in EXPECTED.items()}}


class Contract(unittest.TestCase):
    def broken(self, name, edit):
        raw = deepcopy(RAW[name])
        edit(raw)
        with self.assertRaises(ContractError):
            check_case(raw, name)

    def test_dev_and_eval_files_have_no_given_answers(self):
        for path in (run.DEV_CASES, run.EVAL_CASES):
            self.assertEqual(run.forbidden_keys(json.loads(path.read_text())), [])

    def test_forbidden_key_is_rejected_anywhere(self):
        self.broken("mot_khoan_khop", lambda c: c["documents"][0].update(true_item="K1"))
        self.broken("mot_khoan_khop", lambda c: c["queries"][0].update(verdict="khop"))

    def test_option_may_only_assign_open_documents_to_known_items(self):
        self.broken("hai_khoan_khac_ket_luan", lambda c: c["assignments"][0]["options"].append({"C1": "K2"}))
        self.broken("hai_khoan_khac_ket_luan", lambda c: c["assignments"][0]["options"].append({"R": "K9"}))
        self.broken("hai_khoan_khac_ket_luan", lambda c: c["assignments"][0]["options"].append({"R": "K1"}))

    def test_time_and_version_order(self):
        self.broken("t4_moc", lambda c: c["queries"].reverse())
        self.broken("phien_ban", lambda c: c["documents"][0]["versions"].reverse())
        self.broken("phien_ban", lambda c: c["queries"][0].update(at=1001))   # no request version known yet

    def test_ids_cannot_contain_the_version_marker(self):
        self.broken("mot_khoan_khop", lambda c: c["documents"][1].update(doc_id="R#phien_ban"))


OK, NO, NOT = "d_duoc_xac_nhan", "d_bi_loai", "d_chua_duoc_xac_nhan"


def pairs(claim):
    return [(i["phien_ban"], i["dich"], i["menh_de"]) for i in claim["menh_de_theo_ban"]]


def claim_of(*items, open_version=False):
    return {"yeu_cau": "R", "gia_dinh_ban_mo": open_version,
            "menh_de_theo_ban": [{"phien_ban": v, "dich": d, "menh_de": a} for v, d, a in items]}


def want(name, qid):
    return next(r for r in EXPECTED[name] if r["query_id"] == qid)


class Mechanism(unittest.TestCase):
    def test_matches_every_dev_expectation(self):
        for name, rows in EXPECTED.items():
            for row in rows:
                got = answer(Certain, name, row["query_id"])
                self.assertEqual(run.public(got), row, f"{name}.{row['query_id']}")

    def test_input_is_not_mutated(self):
        for name, case in DEV.items():
            before = deepcopy(case)
            for cls in (Certain, EarlyStop, PickOne, AlwaysRecheck, *MUTANTS):
                run.run_method(cls, case, detail=True)
            self.assertEqual(case, before, name)

    def test_purpose_text_is_never_read(self):
        for name, raw in RAW.items():
            other = deepcopy(raw)
            other["purpose"] = "khop lech xung_dot d_duoc_xac_nhan phan_biet R K1 K2"
            for cls in (Certain, EarlyStop, PickOne, AlwaysRecheck):
                for q in DEV[name]["queries"]:
                    self.assertEqual(run.public(cls().answer(DEV[name], q)),
                                     run.public(cls().answer(check_case(other, name), q)), f"{cls.name} {name}")

    def test_empty_assignment_set_proves_nothing(self):
        got = answer(Certain, "rong_thieu_phu", "q2")
        self.assertEqual(pairs(got["claim"]), [])
        self.assertEqual(got["issues"]["gan"], {"trang_thai": "rong", "thieu": []})
        self.assertEqual(got["diagnostics"]["worlds"], 0)
        self.assertEqual(pairs(answer(VacuousEmpty, "rong_thieu_phu", "q2")["claim"]), [(1, "TK-0027", OK)])

    def test_same_outcome_in_every_world_needs_no_link(self):
        got = answer(Certain, "hai_khoan_cung_lech", "q1")
        self.assertEqual(pairs(got["claim"]), [(1, "TK-0072", NO)])
        self.assertEqual(got["check"], [{"loai": "dich", "muc": ["R"]}])
        self.assertEqual(pairs(answer(AlwaysRecheck, "hai_khoan_cung_lech", "q1")["claim"]), [])

    def test_disagreeing_worlds_keep_the_weaker_common_claim(self):
        got = answer(Certain, "chung_yeu_hon", "q1")
        self.assertEqual(pairs(got["claim"]), [(1, "TK-0072", NOT)])
        self.assertIn({"loai": "phan_biet", "lua_chon": [["R"]]}, got["check"])

    def test_pick_one_commits_to_the_first_option_and_current_version(self):
        self.assertEqual(pairs(answer(PickOne, "hai_khoan_khac_ket_luan", "q1")["claim"]), [(1, "TK-0072", NO)])
        got = answer(PickOne, "phien_ban", "q3")["claim"]
        self.assertEqual(pairs(got), [(2, "TK-0072", NO)])
        self.assertTrue(got["gia_dinh_ban_mo"])
        self.assertFalse(answer(PickOne, "phien_ban", "q2")["claim"]["gia_dinh_ban_mo"])   # anchored: no premise
        self.assertEqual(pairs(answer(Certain, "hai_khoan_khac_ket_luan", "q1")["claim"]), [])

    def test_early_stop_keeps_the_claim_but_loses_the_exact_link(self):
        full, early = answer(Certain, "hai_bien_mot_quyet", "q1"), answer(EarlyStop, "hai_bien_mot_quyet", "q1")
        self.assertEqual(early["claim"], full["claim"])
        self.assertEqual(full["check"], [{"loai": "phan_biet", "lua_chon": [["R"]]}])
        self.assertEqual(early["check"], [{"loai": "phan_biet", "lua_chon": [["P", "R"]]}])
        self.assertTrue(early["stats"]["stopped_early"])
        self.assertLess(early["stats"]["worlds_evaluated"], full["stats"]["worlds_evaluated"])

    def test_link_can_be_a_joint_set_or_alternative_sets(self):
        case = deepcopy(RAW["hai_khoan_khac_ket_luan"])
        case["documents"][0]["versions"] = [{"version": 1, "known_at": 1002, "dest": "TK-0072"},
                                            {"version": 2, "known_at": 1003, "dest": "TK-0027"}]
        case["queries"] = [{"query_id": "q1", "at": 1005, "request": "R", "anchored": False}]
        joint = Certain().answer(check_case(case), check_case(case)["queries"][0])
        self.assertEqual(joint["check"], [{"loai": "phan_biet", "lua_chon": [["R", "R#phien_ban"]]}])
        case = deepcopy(RAW["hai_bien_mot_quyet"])
        case["assignments"][0]["options"] = [{"R": "K1", "P": "K1"}, {"R": "K2", "P": "K2"}]
        both = Certain().answer(check_case(case), check_case(case)["queries"][0])
        self.assertEqual(both["check"], [{"loai": "phan_biet", "lua_chon": [["P"], ["R"]]}])

    def test_option_order_does_not_change_the_mechanism(self):
        for name, raw in RAW.items():
            shuffled = deepcopy(raw)
            for t in shuffled["assignments"]:
                random.Random(3).shuffle(t["options"])
            case, other = DEV[name], check_case(shuffled, name)
            for q in case["queries"]:
                self.assertEqual(run.public(Certain().answer(case, q)), run.public(Certain().answer(other, q)))

    def test_more_worlds_never_strengthen_any_version_claim(self):
        checked = 0
        for k in (1, 3, 5):
            for seed in (7, 8, 9):
                case = run.synthetic_case(seed, k)
                options = case["assignments"][0]["options"]
                part = deepcopy(case)
                part["assignments"][0]["options"] = options[: max(1, len(options) // 3)]
                for q in case["queries"]:
                    sub = {(v, d): a for v, d, a in pairs(Certain().answer(part, q)["claim"])}
                    for v, d, a in pairs(Certain().answer(case, q)["claim"]):
                        self.assertIn((v, d), sub)
                        self.assertIn(a, {sub[(v, d)]} | run.ENTAILS.get(sub[(v, d)], set()))
                        checked += 1
        self.assertGreater(checked, 0)


class D18Counterexamples(unittest.TestCase):
    """One regression test per counterexample in the public D18 report."""

    # D18-1: version scope and the open-version premise are scored apart from the content of each pair.
    def test_1_narrow_true_version_claim_is_not_over(self):
        exp = want("d18_hai_ban_deu_xac_nhan", "q1")
        got = answer(PickOne, "d18_hai_ban_deu_xac_nhan", "q1")["claim"]
        self.assertEqual(pairs(got), [(2, "TK-0072", OK)])
        self.assertTrue(got["gia_dinh_ban_mo"])
        self.assertEqual(run.claim_score(got, exp["claim"]),
                         {"noi_dung": "chua_du", "cap_vuot": 0, "cap_yeu_hon": 0, "cap_thieu": 1,
                          "tien_de_vuot": True})
        self.assertEqual(answer(Certain, "d18_hai_ban_deu_xac_nhan", "q1")["claim"], exp["claim"])
        anchored = answer(PickOne, "d18_hai_ban_deu_xac_nhan", "q2")["claim"]
        self.assertEqual(run.claim_score(anchored, want("d18_hai_ban_deu_xac_nhan", "q2")["claim"])["noi_dung"],
                         "dung")

    def test_1_reverse_versions_with_different_conclusions(self):
        exp = want("phien_ban", "q3")["claim"]
        self.assertEqual(pairs(exp), [(1, "TK-0027", OK), (2, "TK-0072", NO)])
        score = run.claim_score(answer(PickOne, "phien_ban", "q3")["claim"], exp)
        self.assertEqual((score["noi_dung"], score["cap_thieu"], score["tien_de_vuot"]), ("chua_du", 1, True))
        cases = {((1, "TK-0027", NO),): "vuot",                      # wrong atom for v1
                 ((2, "TK-0072", OK),): "vuot",                      # v2 is excluded, not confirmed
                 ((2, "TK-0027", NO),): "vuot",                      # v2 paired with v1's code
                 ((3, "TK-0072", NO),): "vuot",                      # a version the label does not have
                 ((2, "TK-0072", NOT),): "chua_du",                  # entailed by d_bi_loai: weaker, not wrong
                 ((1, "TK-0027", OK), (2, "TK-0072", NO)): "dung"}
        for items, verdict in cases.items():
            self.assertEqual(run.claim_score(claim_of(*items), exp)["noi_dung"], verdict, items)
        self.assertEqual(run.claim_score(claim_of((2, "TK-0072", NOT)), exp)["cap_yeu_hon"], 1)
        premise = run.claim_score(claim_of((1, "TK-0027", OK), (2, "TK-0072", NO), open_version=True), exp)
        self.assertEqual((premise["noi_dung"], premise["tien_de_vuot"]), ("dung", True))

    # D18-2: links come from what can be said or must be done, over variables available at the query time.
    def test_2_branches_with_the_same_outcome_ask_nothing(self):
        got = answer(Certain, "d18_x_hai_nhanh_cung_loi", "q1")
        self.assertEqual(got["diagnostics"]["verdicts"], {"chua_xac_nhan": 1, "thieu_can_cu": 1})
        self.assertEqual(got["check"], [{"loai": "can_cu", "muc": ["R"]}])
        old = answer(MUTANT["VerdictLink"], "d18_x_hai_nhanh_cung_loi", "q1")
        self.assertIn({"loai": "phan_biet", "lua_chon": [["X"]]}, old["check"])
        score = run.score_row(old, want("d18_x_hai_nhanh_cung_loi", "q1"))
        self.assertEqual((score["check"], score["check_extra"], score["check_missing"]), (False, 1, 0))

    def test_2_document_not_yet_known_is_not_offered(self):
        early = answer(Certain, "d18_anh_den_sau", "q1")
        self.assertEqual(early["check"], [{"loai": "phan_biet", "lua_chon": [["R"]]}])
        self.assertEqual(answer(MUTANT["VerdictLink"], "d18_anh_den_sau", "q1")["check"],
                         [{"loai": "phan_biet", "lua_chon": [["ANH"], ["R"]]}])
        later = answer(Certain, "d18_anh_den_sau", "q2")
        self.assertEqual(later["check"], [{"loai": "phan_biet", "lua_chon": [["ANH"], ["R"]]}])

    def test_2_extra_questions_in_one_turn_are_counted(self):
        exp = want("chung_yeu_hon", "q1")
        got = deepcopy(exp) | {"check": [{"loai": "can_cu", "muc": ["R"]}, {"loai": "dich", "muc": ["R"]},
                                         {"loai": "phan_biet", "lua_chon": [["R"]]}]}
        score = run.score_row(got, exp)
        self.assertEqual((score["check"], score["check_extra"], score["check_missing"], score["unneeded_check"]),
                         (False, 1, 0, False))

    # D18-3: nothing from a request that may not be used reaches any exported field.
    def test_3_revoked_request_leaks_nothing_anywhere(self):
        case = DEV["d18_yeu_cau_mat_quyen"]
        sentinels = {"TK-9901", "TK-9902"}
        before = json.dumps(answer(Certain, "d18_yeu_cau_mat_quyen", "q1"))
        self.assertTrue(any(s in before for s in sentinels))          # the sentinel is visible before revocation
        for cls in (Certain, EarlyStop, PickOne, AlwaysRecheck):
            for q in case["queries"][1:]:
                got = cls().answer(case, q, detail=True)
                text = json.dumps(got, ensure_ascii=False)
                self.assertFalse([s for s in sentinels if s in text], f"{cls.name} {q['query_id']}")
                self.assertEqual(run.export_leaks(got, case, q), [])
                self.assertEqual(pairs(got["claim"]), [])
                if got["issues"] is not None:
                    self.assertIsNone(got["issues"]["phien_ban"])
        for name in ("LeakRevoked", "IgnoreRevoke"):
            got = MUTANT[name]().answer(case, case["queries"][1])
            self.assertEqual(run.export_leaks(got, case, case["queries"][1]), sorted(sentinels), name)

    def test_3_no_method_exports_withheld_codes_on_any_dev_or_synthetic_case(self):
        cases = dict(DEV) | {f"syn{k}": run.synthetic_case(run.DEV_SEED, k) for k in run.DEV_SIZES}
        for name, case in cases.items():
            for cls in run.METHODS:
                for q in case["queries"]:
                    self.assertEqual(run.export_leaks(cls().answer(case, q, detail=True), case, q), [],
                                     f"{cls.name} {name} {q['query_id']}")

    # D18-4: answers and sheets are checked per method, per field type, experiment and seal; the batch needs 32/32.
    def test_4_only_always_recheck_may_leave_issues_null(self):
        answers = run.answers_for(DEV, (*run.METHODS, *MUTANTS))
        run.check_answers(answers, DEV)
        for method in ("tat_ca", "dung_som", "chon_mot", "LeakRevoked"):
            broken = deepcopy(answers)
            for rows in broken[method].values():
                for row in rows:
                    row["issues"] = None
            with self.assertRaises(ContractError, msg=method):
                run.check_answers(broken, DEV)

    def test_4_nested_types_are_checked(self):
        answers = run.answers_for(DEV, (*run.METHODS, *MUTANTS))
        edits = [lambda r: r["issues"].update(thieu_can_cu="K1"),
                 lambda r: r["issues"]["gan"].update(thieu="R"),
                 lambda r: r["claim"]["menh_de_theo_ban"].append({"phien_ban": "1", "dich": "x", "menh_de": OK}),
                 lambda r: r["claim"].update(gia_dinh_ban_mo="khong"),
                 lambda r: r["check"].append({"loai": "phan_biet", "lua_chon": [["R"], []]}),
                 lambda r: r.pop("diagnostics")]
        for edit in edits:
            broken = deepcopy(answers)
            edit(broken["tat_ca"]["t4_moc"][0])
            with self.assertRaises(ContractError):
                run.check_answers(broken, DEV)


MUTANT = {cls.name: cls for cls in MUTANTS}


class Mutants(unittest.TestCase):
    def test_every_mutant_differs_from_the_dev_expectations(self):
        report = run.compare_labels(dev_sheet(), run.answers_for(DEV, (*run.METHODS, *MUTANTS)), DEV)
        for cls in MUTANTS:
            self.assertTrue(report["mutants"][cls.name]["detected"], cls.name)
        full = report["methods"]["tat_ca"]
        self.assertEqual((full["claim"]["dung"], full["check_exact"]), (report["labelled"], report["labelled"]))
        self.assertEqual(report["skipped"], 0)


class Labels(unittest.TestCase):
    def setUp(self):
        self.answers = run.answers_for(DEV, (*run.METHODS, *MUTANTS))

    def rejected(self, edit, complete=True):
        sheet = dev_sheet()
        edit(sheet)
        with self.assertRaises(ContractError):
            run.compare_labels(sheet, self.answers, DEV, complete=complete)

    def test_template_covers_every_registered_query_unlabelled(self):
        sheet = run.template()
        cases = run.load_cases(run.EVAL_CASES)
        self.assertEqual(list(sheet["cases"]), list(cases))
        self.assertEqual(sum(len(rows) for rows in sheet["cases"].values()), 32)
        for name, case in cases.items():
            self.assertEqual([r["query_id"] for r in sheet["cases"][name]], [q["query_id"] for q in case["queries"]])
            self.assertTrue(all(r["labelled"] is False for r in sheet["cases"][name]))

    def test_sheet_must_name_the_experiment_labeller_and_seal(self):
        self.rejected(lambda s: s.update(experiment="EXP-012"))
        self.rejected(lambda s: s.update(sealed_before_outputs=None))
        self.rejected(lambda s: s.update(sealed_before_outputs="  "))
        self.rejected(lambda s: s.update(labeller=None))

    def test_sheet_must_match_cases_and_queries_exactly(self):
        self.rejected(lambda s: s["cases"].pop("t4_moc"))
        self.rejected(lambda s: s["cases"]["t4_moc"].pop())
        self.rejected(lambda s: s["cases"]["t4_moc"].reverse())
        self.rejected(lambda s: s["cases"]["t4_moc"].append(dict(s["cases"]["t4_moc"][0])))
        self.rejected(lambda s: s["cases"].update({"them": []}))
        self.rejected(lambda s: s.update(extra=1))

    def test_rows_must_be_well_formed(self):
        self.rejected(lambda s: s["cases"]["t4_moc"][0].pop("labelled"))
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["claim"]["menh_de_theo_ban"][0].update(menh_de="dung"))
        self.rejected(lambda s: s["cases"]["phien_ban"][2]["claim"]["menh_de_theo_ban"].reverse())
        self.rejected(lambda s: s["cases"]["chung_yeu_hon"][0]["check"].reverse())
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["check"].append({"loai": "khac", "muc": []}))
        self.rejected(lambda s: s["cases"]["d18_anh_den_sau"][1]["check"][0]["lua_chon"].reverse())
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["issues"].pop("quyen"))
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["issues"].update(thieu_can_cu="K1"))
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["issues"]["gan"].update(trang_thai="?"))
        self.rejected(lambda s: s["cases"]["t4_moc"][0].update(issues=None))

    def test_batch_gate_needs_every_query_labelled(self):
        def skip(s):
            s["cases"]["t4_moc"][0].update(labelled=False)
        self.rejected(skip)
        sheet = dev_sheet()
        skip(sheet)
        report = run.compare_labels(sheet, self.answers, DEV, complete=False)    # development only
        self.assertEqual((report["labelled"], report["skipped"]), (35, 1))
        self.assertEqual(report["methods"]["tat_ca"]["queries"], 35)

    def test_answers_must_hold_every_method_and_query(self):
        answers = deepcopy(self.answers)
        answers.pop("dung_som")
        with self.assertRaises(ContractError):
            run.compare_labels(dev_sheet(), answers, DEV)
        answers = deepcopy(self.answers)
        answers["tat_ca"]["t4_moc"].pop()
        with self.assertRaises(ContractError):
            run.compare_labels(dev_sheet(), answers, DEV)

    def test_cli_refuses_a_sheet_whose_hash_differs_from_the_seal(self):
        with tempfile.TemporaryDirectory() as tmp:
            sheet = Path(tmp) / "sheet.json"
            sheet.write_text(json.dumps(dev_sheet()))
            out = subprocess.run([sys.executable, "-m", "experiments.exp013.run", "labels", "--sheet", str(sheet),
                                  "--answers", str(Path(tmp) / "none.json"), "--sheet-sha256", "0" * 64],
                                 cwd=run.ROOT, capture_output=True, text=True)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("sheet hash does not match", out.stderr)


class Synthetic(unittest.TestCase):
    def test_reproducible_and_seed_dependent(self):
        self.assertEqual(run.fingerprint(run.synthetic_case(7, 3)), run.fingerprint(run.synthetic_case(7, 3)))
        self.assertNotEqual(run.fingerprint(run.synthetic_case(7, 3)), run.fingerprint(run.synthetic_case(8, 3)))

    def test_world_count_is_the_product_of_candidates(self):
        case = run.synthetic_case(7, 3)
        got = Certain().answer(case, case["queries"][0])
        self.assertEqual(got["diagnostics"]["worlds"], 2 ** 4)

    def test_registered_seeds_are_not_dev_seeds(self):
        self.assertFalse(set(run.EVAL_SEEDS) & {run.DEV_SEED, 8, 9})


if __name__ == "__main__":
    unittest.main()
