"""Development tests for EXP-013. They use dev cases and dev-seed synthetic cases only; no method runs on cases.json."""

from copy import deepcopy
import json
import random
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
    return {"experiment": "EXP-013", "labeller": "test", "sealed_before_outputs": None,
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


class Mechanism(unittest.TestCase):
    def test_matches_every_dev_expectation(self):
        for name, rows in EXPECTED.items():
            for want in rows:
                got = answer(Certain, name, want["query_id"])
                self.assertEqual(run.public(got), want, f"{name}.{want['query_id']}")

    def test_input_is_not_mutated(self):
        for name, case in DEV.items():
            before = deepcopy(case)
            for cls in (Certain, EarlyStop, PickOne, AlwaysRecheck, *MUTANTS):
                run.run_method(cls, case)
            self.assertEqual(case, before, name)

    def test_empty_assignment_set_proves_nothing(self):
        got = answer(Certain, "rong_thieu_phu", "q2")
        self.assertIsNone(got["claim"])
        self.assertEqual(got["issues"]["gan"], {"trang_thai": "rong", "thieu": []})
        self.assertEqual(got["diagnostics"]["worlds"], 0)
        self.assertEqual(answer(VacuousEmpty, "rong_thieu_phu", "q2")["claim"]["menh_de"], "d_duoc_xac_nhan")

    def test_same_verdict_in_every_world_needs_no_link(self):
        got = answer(Certain, "hai_khoan_cung_lech", "q1")
        self.assertEqual(got["claim"]["menh_de"], "d_bi_loai")
        self.assertEqual(got["check"], [{"loai": "dich", "muc": ["R"]}])
        self.assertIsNone(answer(AlwaysRecheck, "hai_khoan_cung_lech", "q1")["claim"])

    def test_disagreeing_worlds_keep_the_weaker_common_claim(self):
        got = answer(Certain, "chung_yeu_hon", "q1")
        self.assertEqual(got["claim"]["menh_de"], "d_chua_duoc_xac_nhan")
        self.assertIn({"loai": "phan_biet", "muc": ["R"]}, got["check"])

    def test_pick_one_commits_to_the_first_option_and_current_version(self):
        self.assertEqual(answer(PickOne, "hai_khoan_khac_ket_luan", "q1")["claim"]["menh_de"], "d_bi_loai")
        self.assertEqual(answer(PickOne, "phien_ban", "q3")["claim"]["phien_ban"], [2])
        self.assertIsNone(answer(Certain, "hai_khoan_khac_ket_luan", "q1")["claim"])

    def test_early_stop_keeps_the_claim_but_loses_the_exact_link(self):
        full, early = answer(Certain, "hai_bien_mot_quyet", "q1"), answer(EarlyStop, "hai_bien_mot_quyet", "q1")
        self.assertIsNone(early["claim"])
        self.assertEqual(full["check"], [{"loai": "phan_biet", "muc": ["R"]}])
        self.assertEqual(early["check"], [{"loai": "phan_biet", "muc": ["P", "R"]}])
        self.assertTrue(early["stats"]["stopped_early"])
        self.assertLess(early["stats"]["worlds_evaluated"], full["stats"]["worlds_evaluated"])

    def test_link_can_be_a_joint_set_or_alternative_sets(self):
        case = deepcopy(RAW["hai_khoan_khac_ket_luan"])
        case["documents"][0]["versions"] = [{"version": 1, "known_at": 1002, "dest": "TK-0072"},
                                            {"version": 2, "known_at": 1003, "dest": "TK-0027"}]
        case["queries"] = [{"query_id": "q1", "at": 1005, "request": "R", "anchored": False}]
        joint = Certain().answer(check_case(case), check_case(case)["queries"][0])
        self.assertEqual(joint["check"], [{"loai": "phan_biet", "muc": ["R", "R#phien_ban"]}])
        case = deepcopy(RAW["hai_bien_mot_quyet"])
        case["assignments"][0]["options"] = [{"R": "K1", "P": "K1"}, {"R": "K2", "P": "K2"}]
        both = Certain().answer(check_case(case), check_case(case)["queries"][0])
        self.assertEqual(both["check"], [{"loai": "phan_biet", "muc": ["P"]}, {"loai": "phan_biet", "muc": ["R"]}])

    def test_option_order_does_not_change_the_mechanism(self):
        for name, raw in RAW.items():
            shuffled = deepcopy(raw)
            for t in shuffled["assignments"]:
                random.Random(3).shuffle(t["options"])
            case, other = DEV[name], check_case(shuffled, name)
            for q in case["queries"]:
                self.assertEqual(run.public(Certain().answer(case, q)), run.public(Certain().answer(other, q)))

    def test_more_worlds_never_strengthen_the_claim(self):
        for k in (1, 3, 5):
            for seed in (7, 8, 9):
                case = run.synthetic_case(seed, k)
                options = case["assignments"][0]["options"]
                part = deepcopy(case)
                part["assignments"][0]["options"] = options[: max(1, len(options) // 3)]
                for q in case["queries"]:
                    whole, sub = Certain().answer(case, q)["claim"], Certain().answer(part, q)["claim"]
                    if whole is not None:
                        self.assertIsNotNone(sub)
                        self.assertIn(whole["menh_de"], {sub["menh_de"]} | run.ENTAILS.get(sub["menh_de"], set()))


class Mutants(unittest.TestCase):
    def test_every_mutant_differs_from_the_dev_expectations(self):
        report = run.compare_labels(dev_sheet(), run.answers_for(DEV, (*run.METHODS, *MUTANTS)), DEV)
        for cls in MUTANTS:
            self.assertTrue(report["mutants"][cls.name]["detected"], cls.name)
        self.assertEqual(report["methods"]["tat_ca"]["claim"]["dung"], report["labelled"])


class Labels(unittest.TestCase):
    def setUp(self):
        self.answers = run.answers_for(DEV, (*run.METHODS, *MUTANTS))

    def rejected(self, edit):
        sheet = dev_sheet()
        edit(sheet)
        with self.assertRaises(ContractError):
            run.compare_labels(sheet, self.answers, DEV)

    def test_template_covers_every_registered_query_unlabelled(self):
        sheet = run.template()
        cases = run.load_cases(run.EVAL_CASES)
        self.assertEqual(list(sheet["cases"]), list(cases))
        for name, case in cases.items():
            self.assertEqual([r["query_id"] for r in sheet["cases"][name]], [q["query_id"] for q in case["queries"]])
            self.assertTrue(all(r["labelled"] is False for r in sheet["cases"][name]))

    def test_sheet_must_match_cases_and_queries_exactly(self):
        self.rejected(lambda s: s["cases"].pop("t4_moc"))
        self.rejected(lambda s: s["cases"]["t4_moc"].pop())
        self.rejected(lambda s: s["cases"]["t4_moc"].reverse())
        self.rejected(lambda s: s["cases"]["t4_moc"].append(dict(s["cases"]["t4_moc"][0])))
        self.rejected(lambda s: s["cases"].update({"them": []}))
        self.rejected(lambda s: s.update(extra=1))

    def test_rows_must_be_well_formed(self):
        self.rejected(lambda s: s["cases"]["t4_moc"][0].pop("labelled"))
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["claim"].update(menh_de="dung"))
        self.rejected(lambda s: s["cases"]["chung_yeu_hon"][0]["check"].reverse())
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["check"].append({"loai": "khac", "muc": []}))
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["issues"].pop("quyen"))
        self.rejected(lambda s: s["cases"]["t4_moc"][0]["issues"]["gan"].update(trang_thai="?"))

    def test_unlabelled_rows_are_skipped_not_counted_as_agreement(self):
        sheet = dev_sheet()
        sheet["cases"]["t4_moc"][0] = {"query_id": "q1", "labelled": False, "claim": None, "check": [],
                                       "issues": None}
        report = run.compare_labels(sheet, self.answers, DEV)
        self.assertEqual((report["labelled"], report["skipped"]), (27, 1))
        self.assertEqual(report["methods"]["tat_ca"]["queries"], 27)

    def test_answers_must_hold_every_method_and_query(self):
        answers = deepcopy(self.answers)
        answers.pop("dung_som")
        with self.assertRaises(ContractError):
            run.compare_labels(dev_sheet(), answers, DEV)
        answers = deepcopy(self.answers)
        answers["tat_ca"]["t4_moc"].pop()
        with self.assertRaises(ContractError):
            run.compare_labels(dev_sheet(), answers, DEV)

    def test_claim_relation(self):
        lech = {"menh_de": "d_bi_loai", "yeu_cau": "R", "phien_ban": [1], "dich": ["x"]}
        weak = lech | {"menh_de": "d_chua_duoc_xac_nhan"}
        self.assertEqual(run.claim_relation(weak, lech), "yeu_hon")
        self.assertEqual(run.claim_relation(lech, weak), "vuot")
        self.assertEqual(run.claim_relation(lech, None), "vuot")
        self.assertEqual(run.claim_relation(None, lech), "thieu")
        self.assertEqual(run.claim_relation(lech | {"phien_ban": [2]}, lech), "vuot")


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
