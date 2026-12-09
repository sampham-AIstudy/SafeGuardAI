"""Development tests for EXP-014. They use dev cases, dev-seed synthetic cases and small random cases only; no method
runs on cases.json."""

from copy import deepcopy
import json
from pathlib import Path
import random
import signal
import subprocess
import sys
import tempfile
import time
import unittest

from experiments.exp013 import run as run013
from experiments.exp014 import oracle, run
from experiments.exp014.baselines import KeyOnly, KeyOnlyUnassigned, Withhold
from experiments.exp014.contract import ContractError, check_case
from experiments.exp014.engine import BUDGET, Closed, Generate, Limited, PerVersion
from experiments.exp014.mutants import (MUTANTS, AnonNameAsInfo, LatestRequestVersion, LocalUnknown,
                                        PartialAsComplete)

RAW = json.loads(run.DEV_CASES.read_text())
DEV = run.load_cases(run.DEV_CASES)
EXPECTED = json.loads(run.DEV_EXPECTED.read_text())["cases"]
EVAL_SHA256_AT_E0BD36B = "2399e8eb0484a460ae07feee30a5cf5c9ca2bf2b26ea9caeedc26b14651a0c1b"
U, U2 = "ngoai:an:1", "ngoai:an:2"


def query(name, qid, case=None):
    case = case or DEV[name]
    return case, next(q for q in case["queries"] if q["query_id"] == qid)


def answer(cls, name, qid, case=None):
    case, q = query(name, qid, case)
    return cls().answer(case, q)


def expected(name, qid):
    return next(r for r in EXPECTED[name] if r["query_id"] == qid)


def sets(row):
    return {e["phien_ban"]: e["cach_gan"] for e in row["tap_gan"]["theo_ban"]}


def dev_sheet():
    return {"experiment": "EXP-014", "labeller": "test", "sealed_before_outputs": "dev expectations, by hand",
            "cases": {n: [deepcopy(r) | {"labelled": True} for r in rows] for n, rows in EXPECTED.items()}}


def random_case(seed):
    """Small random cases for the two-way check against the oracle: keys inside and outside the ledger, amounts that
    may or may not fit, coverage, and random same/different links (often contradictory)."""
    rng = random.Random(seed)
    items = [{"item": "I0", "known_at": 1, "so_tien": 500, "ben": "NB"},
             {"item": "I1", "known_at": rng.choice([1, 30]), "so_tien": rng.choice([500, None]), "ben": "NB"}]
    docs = [{"doc_id": "R", "kind": "request", "access": "g0", "versions": [
        {"version": n, "known_at": 5 + n, "dest": "SX-01",
         "obs": {"ref": rng.choice([None, "I0", "I1", "OUT1"]), "so_tien": rng.choice([None, 500, 700]),
                 "ben": rng.choice([None, "NB"]), "ngay": rng.choice([None, 100])}} for n in (1, 2)]}]
    for i in range(rng.choice([2, 3, 4])):
        docs.append({"doc_id": f"D{i}", "kind": "confirmation", "access": rng.choice(["g1", "g2"]), "source": "S",
                     "versions": [{"version": 1, "known_at": 3 + i, "dests": [rng.choice(["SX-01", "SX-02"])],
                                   "exhaustive": rng.random() < 0.5, "valid": [0, None],
                                   "obs": {"ref": rng.choice([None, None, "I0", "I1", "OUT1", "OUT2"]),
                                           "so_tien": rng.choice([None, 500, 700]), "ben": rng.choice([None, "NB"]),
                                           "ngay": rng.choice([None, 100, 200])}}]})
    if rng.random() < 0.4:
        docs.append({"doc_id": "BP", "kind": "bao_phu", "access": "g3", "versions": [
            {"version": 1, "known_at": 4, "ben": "NB", "ngay": [50, 150], "items": ["I0"]}]})
    names = [d["doc_id"] for d in docs if d["kind"] != "bao_phu"]
    links = []
    for n in range(rng.choice([0, 1, 2, 3])):
        a, b = rng.sample(names, 2)
        links.append({"link_id": f"L{n}", "loai": rng.choice(["cung_khoan", "khac_khoan"]), "docs": [a, b],
                      "access": rng.choice(["g4", "g2"]), "known_at": rng.choice([8, 20])})
    access = [{"known_at": 15, "grant": "g2", "op": "revoke"}] if rng.random() < 0.3 else []
    raw = {"purpose": f"random {seed}", "items": items, "sources": {"S": [{"items": ["I0", "I1"], "valid": [0, None]}]},
           "documents": docs, "links": links, "access": access,
           "queries": [{"query_id": "a", "at": 9, "request": "R", "anchored": False},
                       {"query_id": "b", "at": 40, "request": "R", "anchored": rng.random() < 0.5}]}
    return check_case(raw, raw["purpose"])


class Contract(unittest.TestCase):
    def broken(self, name, edit):
        raw = deepcopy(RAW[name])
        edit(raw)
        with self.assertRaises(ContractError):
            check_case(raw, name)

    def test_dev_and_eval_files_have_no_given_answers(self):
        for path in (run.DEV_CASES, run.EVAL_CASES):
            self.assertEqual(run.forbidden_keys(json.loads(path.read_text())), [])

    def test_pinned_eval_inputs_are_unchanged_and_pass_the_contract(self):
        self.assertEqual(run.file_hash(run.EVAL_CASES), EVAL_SHA256_AT_E0BD36B)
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
        self.broken("ma_ngoai_so", lambda c: c["items"][1].update(known_at=1006))

    def test_requests_cannot_be_retracted_and_links_join_only_linkable_documents(self):
        self.broken("ma_ngoai_so", lambda c: c["documents"][0]["versions"].append(
            {"version": 2, "known_at": 1004, "retracted": True}))
        self.broken("ma_ngoai_so", lambda c: c["links"].append(
            {"link_id": "L9", "loai": "cung_khoan", "docs": ["R", "BP"], "access": "g", "known_at": 1}))


class Mechanism(unittest.TestCase):
    def test_matches_every_dev_expectation(self):
        for name, case in DEV.items():
            for q in case["queries"]:
                got, want = Generate().answer(case, q), expected(name, q["query_id"])
                with self.subTest(case=name, query=q["query_id"]):
                    self.assertEqual({k: got["tap_gan"][k] for k in ("trang_thai", "theo_ban")}, want["tap_gan"])
                    self.assertEqual(got["claim"], want["claim"])
                    self.assertEqual(got["check"], want["check"])

    def test_input_is_not_mutated(self):
        before = deepcopy(DEV)
        run.answers_for(DEV, (*run.METHODS, *MUTANTS))
        self.assertEqual(DEV, before)

    def test_purpose_text_is_never_read(self):
        for name, case in DEV.items():
            other = deepcopy(case) | {"purpose": "khong lien quan"}
            for q in case["queries"]:
                self.assertEqual(run.public(Generate().answer(case, q)), run.public(Generate().answer(other, q)))


class Realisations(unittest.TestCase):
    """Every returned assignment is a concrete realisation of all usable evidence, and every realisation is returned:
    the engine equals the independent brute-force oracle, in both directions (solvable and unsolvable)."""

    def same_as_oracle(self, case, q):
        got = Generate().answer(case, q)
        want = oracle.assignment_sets(case, q)
        for entry in got["tap_gan"]["theo_ban"]:
            truth = want[entry["phien_ban"]]
            if entry["trang_thai"] == "xet_het":
                self.assertEqual(entry["cach_gan"], truth)
            else:
                self.assertEqual(entry["trang_thai"], "mau_thuan")
                self.assertEqual(truth, [])
        self.assertEqual(list(want), [e["phien_ban"] for e in got["tap_gan"]["theo_ban"]])
        return got

    def test_dev_cases_equal_the_oracle(self):
        for name, case in DEV.items():
            for q in case["queries"]:
                with self.subTest(case=name, query=q["query_id"]):
                    self.same_as_oracle(case, q)

    def test_random_cases_equal_the_oracle_both_ways(self):
        outcomes = set()
        for seed in range(400):
            case = random_case(seed)
            for q in case["queries"]:
                with self.subTest(seed=seed, query=q["query_id"]):
                    got = self.same_as_oracle(case, q)
                    outcomes.add(got["tap_gan"]["trang_thai"])
                    if got["tap_gan"]["trang_thai"] != "xet_het":
                        self.assertEqual(got["claim"]["menh_de_theo_ban"], [])
                        self.assertIsNone(got["issues"])
        self.assertEqual(outcomes, {"xet_het", "mau_thuan"})       # both directions were exercised

    def test_dev_seed_synthetic_cases_equal_the_oracle(self):
        for k in (1, 2):
            case = run.synthetic_case(run.DEV_SEED, k)
            for q in case["queries"]:
                self.same_as_oracle(case, q)

    def test_every_returned_assignment_holds_as_a_whole(self):
        for name, case in DEV.items():
            for q in case["queries"]:
                got = Generate().answer(case, q)
                versions = {v["version"]: v for v in case["documents"][q["request"]]["versions"]}
                for entry in got["tap_gan"]["theo_ban"]:
                    ledger, docs, key, attrs, coverage, links = oracle.evidence(case, q, versions[entry["phien_ban"]])
                    for option in entry["cach_gan"]:
                        self.assertTrue(oracle.holds(option, ledger, key, attrs, coverage, links), (name, option))


class D18Counterexamples(unittest.TestCase):
    """One regression per counterexample of D18 FIX FIRST at e0bd36b, with the solvable direction next to it."""

    def test_1_chain_of_unknown_documents_same_same_different_is_a_contradiction(self):
        q1 = answer(Generate, "chuoi_lien_ket_mau_thuan", "q1")
        self.assertTrue(all(o["X"] == o["Y"] == o["Z"] for o in sets(q1)[1]))      # identity kept, solvable
        self.assertIn({"C1": "HD-01", "R": "HD-01", "X": U, "Y": U, "Z": U}, sets(q1)[1])
        q2 = answer(Generate, "chuoi_lien_ket_mau_thuan", "q2")
        chain = ["cung_khoan:L1", "cung_khoan:L2", "khac_khoan:L3"]
        self.assertEqual((q2["tap_gan"]["trang_thai"], q2["tap_gan"]["theo_ban"][0]["mau_thuan"]), ("mau_thuan", chain))
        self.assertEqual(q2["claim"]["menh_de_theo_ban"], [])
        self.assertEqual(q2["check"], [{"loai": "mau_thuan", "muc": chain}])
        old = answer(LocalUnknown, "chuoi_lien_ket_mau_thuan", "q2")                # the e0bd36b reading
        self.assertEqual(old["tap_gan"]["trang_thai"], "xet_het")
        self.assertEqual(old["claim"]["menh_de_theo_ban"][0]["menh_de"], "d_duoc_xac_nhan")

    def test_1_revoking_the_different_statement_makes_the_chain_solvable_again(self):
        q3 = answer(Generate, "chuoi_lien_ket_mau_thuan", "q3")
        self.assertEqual(sets(q3), sets(answer(Generate, "chuoi_lien_ket_mau_thuan", "q1")))
        self.assertNotIn("khac_khoan:L3", q3["diagnostics"]["rang_buoc"])

    def test_2_two_different_outside_keys_cannot_be_the_same_item(self):
        q1 = answer(Generate, "hai_ma_ngoai_so_ep_cung", "q1")
        self.assertEqual([(o["X"], o["Y"]) for o in sets(q1)[1]], [("ngoai:ma:HD-98", "ngoai:ma:HD-99")])
        q2 = answer(Generate, "hai_ma_ngoai_so_ep_cung", "q2")
        self.assertEqual(q2["tap_gan"]["theo_ban"][0]["mau_thuan"], ["cung_khoan:L1", "khoa:X", "khoa:Y"])
        self.assertEqual(q2["claim"]["menh_de_theo_ban"], [])          # R's confirmed code is not claimed

    def test_2_the_same_outside_key_cannot_be_two_items(self):
        q1 = answer(Generate, "cung_ma_ngoai_so_ep_khac", "q1")
        self.assertEqual([(o["X"], o["Y"]) for o in sets(q1)[1]], [("ngoai:ma:HD-98", "ngoai:ma:HD-98")])
        q2 = answer(Generate, "cung_ma_ngoai_so_ep_khac", "q2")
        self.assertEqual(q2["tap_gan"]["theo_ban"][0]["mau_thuan"], ["khac_khoan:L1", "khoa:X", "khoa:Y"])
        self.assertEqual(q2["claim"]["menh_de_theo_ban"], [])

    def test_2_shared_outside_item_reaches_exp013_as_one_item(self):
        case, q = query("ngoai_so_giu_dinh_danh", "q1")
        got = Generate().answer(case, q)
        self.assertEqual(sets(got)[1], [{"C1": "HD-01", "R": "HD-01", "X": "ngoai:ma:HD-98",
                                         "Y": "ngoai:ma:HD-98", "Z": U}])
        derived = Generate().derived_case(case, q, got["tap_gan"]["bien"], sets(got))
        option = derived["assignments"][0]["options"][0]
        self.assertEqual(option["X"], option["Y"])
        self.assertNotEqual(option["Z"], option["X"])
        for grants in derived["sources"].values():                      # outside items carry no source authority
            self.assertFalse(any(i.startswith("ngoai:") for g in grants for i in g["items"]))

    def test_2_one_item_has_one_amount(self):
        q1 = answer(Generate, "tien_khac_cung_khoan", "q1")
        self.assertNotIn(U, [o["R"] for o in sets(q1)[1]])               # R (500) is never P's item (700)
        q2 = answer(Generate, "tien_khac_cung_khoan", "q2")
        self.assertEqual(q2["tap_gan"]["theo_ban"][0]["mau_thuan"], ["cung_khoan:L1", "so_tien:P", "so_tien:R@1"])
        self.assertEqual(q2["claim"]["menh_de_theo_ban"], [])

    def test_3_each_request_version_uses_its_own_observation(self):
        q2 = answer(Generate, "phien_ban_khac_khoan", "q2")
        self.assertEqual({v: [o["R"] for o in s] for v, s in sets(q2).items()}, {1: ["HD-01"], 2: ["HD-02"]})
        self.assertEqual([(c["phien_ban"], c["menh_de"]) for c in q2["claim"]["menh_de_theo_ban"]],
                         [(1, "d_bi_loai"), (2, "d_duoc_xac_nhan")])
        old = answer(LatestRequestVersion, "phien_ban_khac_khoan", "q2")    # the e0bd36b reading
        self.assertEqual([(c["phien_ban"], c["menh_de"]) for c in old["claim"]["menh_de_theo_ban"]],
                         [(1, "d_duoc_xac_nhan"), (2, "d_duoc_xac_nhan")])
        self.assertEqual(run.claim_score(old["claim"], q2["claim"])["noi_dung"], "vuot")

    def test_3_old_anchor_uses_the_version_known_then(self):
        q1 = answer(Generate, "phien_ban_khac_khoan", "q1")
        self.assertEqual(q1["claim"]["menh_de_theo_ban"], [{"phien_ban": 1, "dich": "TK-0027", "menh_de": "d_bi_loai"}])
        self.assertIn("khoa:R@1", q1["diagnostics"]["rang_buoc"])
        q3 = answer(Generate, "phien_ban_khac_khoan", "q3")
        self.assertEqual([c["phien_ban"] for c in q3["claim"]["menh_de_theo_ban"]], [2])

    def test_3_one_contradictory_version_in_scope_blocks_every_claim(self):
        q2 = answer(Generate, "phien_ban_mau_thuan", "q2")
        self.assertEqual([e["trang_thai"] for e in q2["tap_gan"]["theo_ban"]], ["xet_het", "mau_thuan"])
        self.assertEqual(q2["tap_gan"]["trang_thai"], "mau_thuan")
        self.assertEqual(q2["claim"]["menh_de_theo_ban"], [])
        self.assertEqual(q2["check"], [{"loai": "mau_thuan", "muc": ["khoa:R@2", "so_tien:R@2"]}])


class KnownTimeAccessBudget(unittest.TestCase):
    def test_a_ledger_item_known_later_turns_a_named_outside_item_into_that_item(self):
        raw = deepcopy(RAW["ma_ngoai_so"])
        raw["items"].append({"item": "HD-09", "known_at": 1004, "so_tien": 500, "ben": "NB"})
        raw["documents"][2]["versions"][0]["items"] = ["HD-01", "HD-02", "HD-09"]
        case = check_case(raw, "late")
        self.assertEqual(sets(answer(Generate, "", "q1", case))[1][0]["R"], "ngoai:ma:HD-09")
        self.assertEqual(sets(answer(Generate, "", "q2", case))[1][0]["R"], "HD-09")

    def test_links_and_coverage_count_only_from_their_known_time_and_while_accessible(self):
        q1 = answer(Generate, "chuoi_lien_ket_mau_thuan", "q1")
        self.assertNotIn("khac_khoan:L3", q1["diagnostics"]["rang_buoc"])
        self.assertTrue(any(U in o.values() for o in sets(answer(Generate, "bao_phu_theo_thoi_diem", "q1"))[1]))
        self.assertFalse(any(U in o.values() for o in sets(answer(Generate, "bao_phu_theo_thoi_diem", "q2"))[1]))
        self.assertTrue(any(U in o.values() for o in sets(answer(Generate, "bao_phu_theo_thoi_diem", "q3"))[1]))
        self.assertNotIn("khoa:P", answer(Generate, "quyen_khoa", "q2")["diagnostics"]["rang_buoc"])

    def test_search_limit_is_not_a_contradiction(self):
        class Tiny(Generate):
            budget = 1
        full = answer(Generate, "chuoi_lien_ket_mau_thuan", "q2")
        tiny = answer(Tiny, "chuoi_lien_ket_mau_thuan", "q2")
        self.assertEqual((full["tap_gan"]["trang_thai"], tiny["tap_gan"]["trang_thai"]), ("mau_thuan", "gioi_han"))
        self.assertEqual(tiny["claim"]["menh_de_theo_ban"], [])
        self.assertEqual(tiny["check"], [{"loai": "gioi_han", "muc": tiny["tap_gan"]["bien"]}])
        small = answer(Limited, "gioi_han_tim_kiem", "q1")
        self.assertEqual(small["tap_gan"]["trang_thai"], "gioi_han")
        self.assertEqual(small["claim"]["menh_de_theo_ban"], [])
        self.assertGreater(answer(Generate, "gioi_han_tim_kiem", "q1")["stats"]["nodes"], Limited.budget)

    def test_partial_search_as_complete_is_caught(self):
        partial = answer(PartialAsComplete, "gioi_han_tim_kiem", "q1")
        self.assertEqual(partial["tap_gan"]["trang_thai"], "xet_het")
        self.assertLess(len(sets(partial)[1]), len(expected("gioi_han_tim_kiem", "q1")["tap_gan"]["theo_ban"][0]
                                                     ["cach_gan"]))

    def test_reported_conflict_is_unsatisfiable_and_minimal(self):
        seen = 0
        gen = Generate()
        for name, case in DEV.items():
            for q in case["queries"]:
                got = gen.answer(case, q)
                versions = {v["version"]: v for v in case["documents"][q["request"]]["versions"]}
                for entry in got["tap_gan"]["theo_ban"]:
                    if entry["trang_thai"] != "mau_thuan":
                        continue
                    seen += 1
                    ledger, variables = gen.ledger(case, q["at"]), gen.variables(case, q["at"])
                    cons = gen.constraints(case, q, variables, ledger, versions[entry["phien_ban"]])
                    core = [c for c in cons if c["id"] in entry["mau_thuan"]]
                    self.assertEqual(len(core), len(entry["mau_thuan"]))
                    self.assertTrue(got["stats"]["conflict_minimal"])
                    found, _, finished = gen.search(variables, ledger, core, BUDGET, first_only=True)
                    self.assertTrue(finished)
                    self.assertEqual(found, [])
                    for c in core:
                        found, _, finished = gen.search(variables, ledger, [k for k in core if k is not c], BUDGET,
                                                        True)
                        self.assertTrue(finished and found, f"{name}.{q['query_id']}: {c['id']} is not needed")
        self.assertGreaterEqual(seen, 7)

    def test_closed_world_turns_an_unknown_key_into_a_false_contradiction(self):
        self.assertEqual(answer(Closed, "ma_ngoai_so", "q1")["tap_gan"]["trang_thai"], "mau_thuan")


class Mutants(unittest.TestCase):
    def test_every_mutant_differs_from_the_dev_expectations(self):
        report = run.compare_labels(dev_sheet(), run.answers_for(DEV, (*run.METHODS, *MUTANTS)), DEV)
        for mutant in MUTANTS:
            self.assertTrue(report["mutants"][mutant.name]["detected"], mutant.name)


class Scoring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.answers = run.answers_for(DEV, (*run.METHODS, *MUTANTS))
        cls.report = run.compare_labels(dev_sheet(), cls.answers, DEV)

    def test_reference_is_right_on_every_dev_row_and_leaks_nothing(self):
        mine = self.report["methods"][Generate.name]
        self.assertEqual(mine["phan_xu"]["dung"], 37)
        self.assertEqual(mine["claim"], {"dung": 37, "vuot": 0, "chua_du": 0})
        self.assertEqual(mine["khong_hop_le"], 0)
        for name, summary in self.report["methods"].items():
            self.assertEqual(summary["lo_du_kien"], 0, name)
        self.assertEqual(self.report["nhan_lech_exp013"], [])

    def test_set_metrics_have_their_own_denominators(self):
        for name, s in self.report["methods"].items():
            self.assertLessEqual(s["tap_bo_sot"], s["mau_so_tap"])
            self.assertLessEqual(s["kha_nang_bo_sot"], s["mau_so_kha_nang"])
            self.assertLessEqual(s["mau_thuan_dung"], s["mau_so_mau_thuan"])
        for name in (Withhold.name, KeyOnlyUnassigned.name):
            self.assertEqual(self.report["methods"][name]["mau_so_tap"], 0)
        mine = self.report["methods"][Generate.name]
        both_searched = sum(r["tap_gan"]["trang_thai"] == "xet_het" for rows in EXPECTED.values() for r in rows)
        self.assertEqual(mine["mau_so_tap"], both_searched)

    def test_link_error_and_word_error_are_told_apart(self):
        rows = {(r["case"], r["query_id"]): r["score"]["phan_xu"] for r in self.report["rows"][KeyOnly.name]}
        self.assertEqual(rows[("thieu_ung_vien_dao_loi", "q2")], "sai_lien_ket_doi_loi")
        self.assertIn("sai_lien_ket_khong_doi_loi", set(rows.values()))
        self.assertEqual({r["score"]["phan_xu"] for r in self.report["rows"][Withhold.name]}, {"sai_loi"})

    def test_co_occurrence_is_not_counted_as_cause(self):
        case, q = query("thieu_ung_vien_dao_loi", "q2")
        want = deepcopy(expected("thieu_ung_vien_dao_loi", "q2"))
        key_only = self.answers[KeyOnly.name]["thieu_ung_vien_dao_loi"][1]
        row = run.score_row(key_only, want, case, q)
        self.assertTrue(row["bo_sot_cung_vuot"] and row["bo_sot_gay_vuot"])    # adding the missing options repairs it
        # Same missing option, but the overclaim does not come from the set: restoring the set does not remove it.
        fake = deepcopy(Generate().answer(case, q))
        fake["tap_gan"]["theo_ban"][0]["cach_gan"] = [o for o in fake["tap_gan"]["theo_ban"][0]["cach_gan"]
                                                      if o["P"] != "HD-02"]
        fake["claim"] = deepcopy(expected("thieu_ung_vien_dao_loi", "q1")["claim"])
        row = run.score_row(fake, want, case, q)
        self.assertTrue(row["bo_sot_cung_vuot"])
        self.assertFalse(row["bo_sot_gay_vuot"])

    def test_hand_label_is_kept_when_exp013_disagrees_and_both_are_exported(self):
        sheet = dev_sheet()
        row = sheet["cases"]["mo_ho_giu_loi_hep"][0]
        row["claim"]["menh_de_theo_ban"][0]["menh_de"] = "d_duoc_xac_nhan"
        report = run.compare_labels(sheet, self.answers, DEV)
        [diff] = report["nhan_lech_exp013"]
        self.assertEqual((diff["case"], diff["query_id"]), ("mo_ho_giu_loi_hep", "q1"))
        self.assertEqual(diff["nhan"]["claim"], row["claim"])
        self.assertEqual(diff["exp013_tren_tap_nhan"]["claim"], expected("mo_ho_giu_loi_hep", "q1")["claim"])
        scored = {(r["case"], r["query_id"]): r for r in report["rows"][Generate.name]}
        self.assertEqual(scored[("mo_ho_giu_loi_hep", "q1")]["want"]["claim"], row["claim"])    # scored on hand label
        self.assertEqual(scored[("mo_ho_giu_loi_hep", "q1")]["score"]["phan_xu"], "sai_loi")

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

    def bad_row(self, method, name, qid, edit):
        """A broken output row is recorded and scored as khong_hop_le; the other rows are still scored."""
        answers = deepcopy(self.answers)
        edit(answers)
        report = run.compare_labels(dev_sheet(), answers, DEV)
        target = report["mutants" if method in {m.name for m in MUTANTS} else "methods"][method]
        bad = [r for r in report["rows"][method] if "khong_hop_le" in r]
        self.assertIn((name, qid), {(r["case"], r["query_id"]) for r in bad})
        self.assertEqual(target["queries"], 37)
        self.assertEqual(target["khong_hop_le"], len(bad))
        return report

    def test_template_covers_every_registered_query_unlabelled(self):
        sheet = run.template()
        cases = run.load_cases(run.EVAL_CASES)
        self.assertEqual(list(sheet["cases"]), list(cases))
        self.assertEqual(sum(len(rows) for rows in sheet["cases"].values()), 23)
        self.assertTrue(all(r["labelled"] is False for rows in sheet["cases"].values() for r in rows))
        for name, case in cases.items():
            for row, q in zip(sheet["cases"][name], case["queries"]):
                self.assertEqual([e["phien_ban"] for e in row["tap_gan"]["theo_ban"]], run.scope(case, q)["versions"])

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

    def test_label_is_locked_to_its_request_versions_documents_and_items(self):
        mo_ho = lambda s: s["cases"]["mo_ho_giu_loi_hep"][0]                   # noqa: E731
        entry = lambda s: mo_ho(s)["tap_gan"]["theo_ban"][0]                   # noqa: E731
        self.rejected(lambda s: mo_ho(s)["claim"].update(yeu_cau="R2"))       # wrong request
        self.rejected(lambda s: mo_ho(s)["claim"]["menh_de_theo_ban"][0].update(phien_ban=2))
        self.rejected(lambda s: mo_ho(s)["claim"]["menh_de_theo_ban"][0].update(dich="TK-0072"))
        self.rejected(lambda s: entry(s)["cach_gan"][0].update(K9="HD-01"))  # invented variable
        self.rejected(lambda s: entry(s)["cach_gan"][0].pop("C2"))            # missing variable
        self.rejected(lambda s: entry(s)["cach_gan"][1].update(R="HD-07"))    # invented item
        self.rejected(lambda s: entry(s)["cach_gan"][0].update(R="ngoai:ma:HD-50"))   # key never read
        self.rejected(lambda s: entry(s)["cach_gan"][0].update(R=U2))         # numbering not by first appearance
        self.rejected(lambda s: entry(s)["cach_gan"][0].update(R="?"))        # the old local '?'
        self.rejected(lambda s: entry(s).update(phien_ban=2))
        self.rejected(lambda s: mo_ho(s)["tap_gan"]["theo_ban"].append(dict(entry(s), phien_ban=2)))
        self.rejected(lambda s: mo_ho(s)["check"][0].update(muc=["C1"]))      # can_cu names the request only
        self.rejected(lambda s: mo_ho(s)["check"][1].update(lua_chon=[["K9"]]))
        conflict = lambda s: s["cases"]["ma_ngoai_so"][1]                       # noqa: E731
        self.rejected(lambda s: conflict(s)["tap_gan"]["theo_ban"][0].update(mau_thuan=["bao_phu:BP", "khoa:R"]))
        self.rejected(lambda s: conflict(s)["tap_gan"].update(trang_thai="xet_het"))
        self.rejected(lambda s: entry(s).update(trang_thai="gioi_han", cach_gan=[]))   # a limit is never a label
        self.rejected(lambda s: entry(s).update(cach_gan=[]))
        self.rejected(lambda s: entry(s)["cach_gan"].reverse())
        self.rejected(lambda s: mo_ho(s).pop("labelled"))

    def test_outputs_are_locked_to_their_query_and_a_broken_row_does_not_stop_scoring(self):
        g, m = Generate.name, "ma_ngoai_so"
        self.bad_row(g, m, "q1", lambda a: a[g][m][0].update(at=999))
        self.bad_row(g, m, "q1", lambda a: a[g][m][0].update(query_id="q2"))
        self.bad_row(g, m, "q1", lambda a: a[g][m][0]["tap_gan"].update(bien=["C1", "R", "X"]))
        self.bad_row(g, m, "q1", lambda a: a[g][m][0]["claim"].update(yeu_cau="C1"))
        self.bad_row(KeyOnly.name, "mo_ho_giu_loi_hep", "q1", lambda a: a[KeyOnly.name]["mo_ho_giu_loi_hep"][0][
            "tap_gan"]["theo_ban"][0]["cach_gan"][0].update(R="HD-77"))
        self.bad_row(g, m, "q2", lambda a: a[g][m].pop())
        self.bad_row(g, m, "q1", lambda a: a[g][m][0].update(issues=None))
        self.bad_row(g, m, "q2", lambda a: a[g][m][1].update(issues={}))
        self.bad_row(Withhold.name, m, "q1", lambda a: a[Withhold.name][m][0].update(tap_gan=a[g][m][0]["tap_gan"]))
        self.bad_row(Limited.name, "gioi_han_tim_kiem", "q1", lambda a: a[Limited.name]["gioi_han_tim_kiem"][0][
            "tap_gan"]["theo_ban"][0].update(cach_gan=[{"C1": "HD-01"}]))
        self.bad_row(g, m, "q1", lambda a: a[g].update({m: {"loi": "RuntimeError: boom"}}))    # a unit that raised

    def test_a_missing_unit_is_refused_at_the_batch_gate_and_listed_when_partial(self):
        answers = deepcopy(self.answers)
        answers[KeyOnlyUnassigned.name].pop("ma_ngoai_so")
        with self.assertRaises(ContractError):
            run.compare_labels(dev_sheet(), answers, DEV)
        report = run.compare_labels(dev_sheet(), answers, DEV, complete=False)
        self.assertEqual(report["don_vi_thieu"], [{"method": KeyOnlyUnassigned.name, "case": "ma_ngoai_so"}])
        self.assertEqual(report["methods"][KeyOnlyUnassigned.name]["queries"], 35)
        with self.assertRaises(ContractError):                                  # unknown methods are never scored
            run.compare_labels(dev_sheet(), answers | {"khac": {}}, DEV, complete=False)

    def test_batch_gate_needs_every_query_labelled(self):
        def skip(s):
            s["cases"]["ma_ngoai_so"][0].update(labelled=False)
        self.rejected(skip)
        sheet = dev_sheet()
        skip(sheet)
        report = run.compare_labels(sheet, self.answers, DEV, complete=False)    # development only
        self.assertEqual((report["labelled"], report["skipped"]), (36, 1))
        self.assertEqual(report["methods"][Generate.name]["queries"], 36)

    def test_cli_refuses_a_sheet_whose_hash_differs_from_the_seal(self):
        with tempfile.TemporaryDirectory() as tmp:
            sheet = Path(tmp) / "sheet.json"
            sheet.write_text(json.dumps(dev_sheet()))
            out = subprocess.run([sys.executable, "-m", "experiments.exp014.run", "labels", "--sheet", str(sheet),
                                  "--answers", str(Path(tmp) / "none.json"), "--sheet-sha256", "0" * 64],
                                 cwd=run.ROOT, capture_output=True, text=True)
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("sheet hash does not match", out.stderr)


def renamed(raw, mapping, reverse=True):
    """The same case with documents renamed (and listed in reverse order): only names and order change."""
    raw = deepcopy(raw)
    for doc in raw["documents"]:
        doc["doc_id"] = mapping.get(doc["doc_id"], doc["doc_id"])
    if reverse:
        raw["documents"].reverse()
    for link in raw["links"]:
        link["docs"] = [mapping.get(d, d) for d in link["docs"]]
    for q in raw["queries"]:
        q["request"] = mapping.get(q["request"], q["request"])
    return check_case(raw, raw["purpose"])


def names_back(check, mapping):
    back = {v: k for k, v in mapping.items()}

    def name(x):
        kind, sep, rest = x.partition(":")
        if sep:
            doc, at, version = rest.partition("@")
            return f"{kind}:{back.get(doc, doc)}{at}{version}"
        doc, hash_, tail = x.partition("#")
        return back.get(doc, doc) + hash_ + tail
    out = []
    for e in check:
        if e["loai"] == "phan_biet":
            out.append({"loai": "phan_biet", "lua_chon": sorted(sorted(name(x) for x in a) for a in e["lua_chon"])})
        else:
            out.append({"loai": e["loai"], "muc": sorted(name(x) for x in e["muc"])})
    return out


class R1WhatToAsk(unittest.TestCase):
    """Re-review at 96bf736, finding 1: what to ask is chosen by what asking would show on the asked group itself
    (identifiable items, same/different inside the group, the request version), never by the number of an unnamed
    outside item, which is a name internal to one realisation."""

    def test_a_document_that_is_unnamed_in_every_world_decides_nothing(self):
        got = answer(Generate, "hoi_theo_quan_sat", "q1")
        self.assertEqual(got["check"], [{"loai": "phan_biet", "lua_chon": [["R"]]}])
        self.assertEqual(got["claim"]["menh_de_theo_ban"], [])
        numbers = {o["S"] for o in sets(got)[1]}
        self.assertEqual(numbers, {U, U2})                      # S's internal name differs between worlds...
        old = answer(AnonNameAsInfo, "hoi_theo_quan_sat", "q1")     # ...which the 96bf736 choice took as an answer
        self.assertEqual(old["check"], [{"loai": "phan_biet", "lua_chon": [["R"], ["S"]]}])

    def test_renaming_so_the_photo_sorts_first_changes_nothing(self):
        mapping = {"S": "A0"}
        case = renamed(RAW["hoi_theo_quan_sat"], mapping)
        got = Generate().answer(case, case["queries"][0])
        self.assertEqual(got["check"], [{"loai": "phan_biet", "lua_chon": [["R"]]}])
        old = AnonNameAsInfo().answer(case, case["queries"][0])
        self.assertEqual(old["check"], got["check"])            # the old choice depended on the photo's name

    def test_every_dev_check_is_invariant_under_renaming_and_reordering(self):
        for name, raw in RAW.items():
            docs = sorted(d["doc_id"] for d in raw["documents"])
            mapping = {d: f"Z{len(docs) - i:02d}" for i, d in enumerate(docs)}        # reverses the name order
            case = renamed(raw, mapping)
            for q, q2 in zip(DEV[name]["queries"], case["queries"], strict=True):
                want = Generate().answer(DEV[name], q)
                if want["tap_gan"]["trang_thai"] == "mau_thuan":
                    continue        # the minimal conflict depends on id order by design (plan §11.8)
                got = Generate().answer(case, q2)
                with self.subTest(case=name, query=q["query_id"]):
                    self.assertEqual(names_back(got["check"], mapping), names_back(want["check"], {}))
                    self.assertEqual(got["claim"]["menh_de_theo_ban"], want["claim"]["menh_de_theo_ban"])

    def test_a_group_that_must_be_asked_together(self):
        got = answer(Generate, "hoi_chung_nhom", "q1")
        self.assertEqual(got["check"], [{"loai": "phan_biet", "lua_chon": [["P", "R"]]}])
        mapping = {"P": "Z1", "R": "A1"}
        case = renamed(RAW["hoi_chung_nhom"], mapping)
        again = Generate().answer(case, case["queries"][0])
        self.assertEqual(names_back(again["check"], mapping), got["check"])

    def test_same_or_different_inside_the_group_is_information_but_numbers_are_not(self):
        def world(x, y, outcome, version=1):
            return {"option": {"X": x, "Y": y}, "version": version, "outcome": outcome}
        stats = {"subset_checks": 0}
        decide = PerVersion({}).deciding_sets
        # X and Y share an unnamed item in one world and not in the other: only the pair, asked together, shows it.
        seen = [world(U, U, "a"), world(U, U2, "b")]
        self.assertEqual(decide(seen, ["X", "Y"], "R", stats), [["X", "Y"]])
        # Same pattern, numbers swapped: nothing observable differs, so no group can tell the worlds apart.
        seen = [world(U, U2, "a"), world(U2, U, "b")]
        self.assertEqual(decide(seen, ["X", "Y"], "R", stats), [["X", "Y"]])  # fallback: every name, undecidable
        self.assertEqual(PerVersion.observed_answer(seen[0], ("X", "Y"), "R"),
                         PerVersion.observed_answer(seen[1], ("Y", "X"), "R"))
        # Identifiable items and the request version are information.
        seen = [world("HD-01", U, "a"), world(U, U, "b", version=2)]
        self.assertCountEqual(decide(seen, ["X", "Y", "R#phien_ban"], "R", stats), [["R#phien_ban"], ["X"]])


class R2Batch(unittest.TestCase):
    """Finding 2: under one shared deadline every finished unit is saved atomically, quality before cost, with the
    state of an unfinished run on disk; nothing is rerun."""

    UNITS = [{"id": f"{n:04d}", "phan": "chat_luong" if n <= 3 else "chi_phi_ca", "method": "m", "case": f"c{n}"}
             for n in range(1, 7)]

    def test_quality_units_come_before_cost_units(self):
        units = run.batch_units(DEV, synthetic=True)
        phases = [u["phan"] for u in units]
        self.assertEqual(phases, sorted(phases, key=["chat_luong", "chi_phi_ca", "chi_phi_tong_hop"].index))
        self.assertEqual(phases.count("chat_luong"), len(DEV) * (len(run.METHODS) + len(MUTANTS)))

    def test_deadline_stops_inside_a_unit_and_keeps_every_finished_one(self):
        def work(unit):
            if unit["id"] == "0003":
                time.sleep(5)
            return {"unit": unit["id"]}
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            start = time.time()
            status = run.run_batch(out, self.UNITS, work, time.time() + 0.5, {"cases_sha256": "x"})
            self.assertLess(time.time() - start, 3)
            self.assertEqual((status["trang_thai"], status["xong"], status["bi_ngat"]), ("het_han", ["0001", "0002"],
                                                                                          "0003"))
            self.assertEqual(status["chua_chay"], ["0004", "0005", "0006"])
            self.assertEqual(sorted(p.name for p in (out / "units").iterdir()), ["0001.json", "0002.json"])
            self.assertFalse(list(out.rglob("*.tmp")))
            self.assertFalse((out / "answers.json").exists())
            answers, state = run.load_run(out)
            self.assertEqual(answers, {"m": {"c1": {"unit": "0001"}, "c2": {"unit": "0002"}}})
            self.assertEqual((state["chat_luong_du"], state["chua_xong"]), (False, ["0003", "0004", "0005", "0006"]))
            with self.assertRaises(FileExistsError):                          # never resumed into the same folder
                run.run_batch(out, self.UNITS, work, time.time() + 9, {})

    def test_answers_are_written_before_cost_and_a_raising_unit_is_kept(self):
        def work(unit):
            if unit["id"] == "0002":
                raise RuntimeError("boom")
            if unit["id"] == "0005":
                time.sleep(5)
            return [unit["id"]]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            status = run.run_batch(out, self.UNITS, work, time.time() + 0.5, {"cases_sha256": "x"})
            self.assertEqual((status["trang_thai"], status["loi"], status["bi_ngat"]), ("het_han", ["0002"], "0005"))
            saved = json.loads((out / "answers.json").read_text())
            self.assertEqual(saved, {"m": {"c1": ["0001"], "c2": {"loi": "RuntimeError: boom"}, "c3": ["0003"]}})
            _, state = run.load_run(out)
            self.assertEqual((state["chat_luong_du"], state["chi_phi_du"]), (True, False))

    def test_a_hard_kill_leaves_the_finished_units_and_names_the_running_one(self):
        script = (
            "import json, os, signal, sys, time\n"
            "from pathlib import Path\n"
            "from experiments.exp014 import run\n"
            "units = json.loads(sys.argv[2])\n"
            "def work(unit):\n"
            "    if unit['id'] == '0003':\n"
            "        os.kill(os.getpid(), signal.SIGKILL)\n"
            "    return unit['id']\n"
            "run.run_batch(Path(sys.argv[1]), units, work, time.time() + 60, {'cases_sha256': 'x'})\n")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            done = subprocess.run([sys.executable, "-c", script, str(out), json.dumps(self.UNITS)], cwd=run.ROOT,
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, -signal.SIGKILL)
            answers, state = run.load_run(out)
            self.assertEqual(answers, {"m": {"c1": "0001", "c2": "0002"}})
            self.assertEqual((state["trang_thai"], state["dang_chay_khi_dung"]), ("dang_chay", "0003"))
            self.assertIn("killed hard", state["ghi_chu"])
            self.assertEqual(state["chua_xong"], ["0003", "0004", "0005", "0006"])

    def test_cli_runs_another_suite_under_a_shared_deadline_and_labels_refuses_partial_quality(self):
        digest = run.file_hash(run.DEV_CASES)
        with tempfile.TemporaryDirectory() as tmp:
            out, sheet = Path(tmp) / "run", Path(tmp) / "sheet.json"
            sheet.write_text(json.dumps(dev_sheet()))
            base = [sys.executable, "-m", "experiments.exp014.run"]
            refused = subprocess.run(base + ["evaluate", "--out", str(out), "--cases", str(run.DEV_CASES)],
                                     cwd=run.ROOT, capture_output=True, text=True)
            self.assertIn("--cases-sha256 is required", refused.stderr)
            late = subprocess.run(base + ["evaluate", "--out", str(out), "--cases", str(run.DEV_CASES),
                                          "--cases-sha256", digest, "--deadline-epoch", str(time.time() - 1)],
                                  cwd=run.ROOT, capture_output=True, text=True)     # a shared deadline already spent
            self.assertEqual(late.returncode, 0, late.stderr)
            state = json.loads(late.stdout)["state"]
            self.assertEqual((state["trang_thai"], state["xong"], state["chat_luong_du"]), ("het_han", 0, False))
            label = base + ["labels", "--sheet", str(sheet), "--answers", str(out), "--cases", str(run.DEV_CASES),
                            "--cases-sha256", digest]
            gate = subprocess.run(label, cwd=run.ROOT, capture_output=True, text=True)
            self.assertNotEqual(gate.returncode, 0)
            self.assertIn("quality outputs are incomplete", gate.stderr)
            partial = subprocess.run(label + ["--partial"], cwd=run.ROOT, capture_output=True, text=True)
            self.assertEqual(partial.returncode, 0, partial.stderr)
            report = json.loads(partial.stdout)
            self.assertEqual((report["lo"]["trang_thai"], len(report["don_vi_thieu"])),
                             ("het_han", len(DEV) * (len(run.METHODS) + len(MUTANTS))))
            self.assertTrue(report["gate"].startswith("partial"))
            # The same suite with time to spare: complete, and the gate passes.
            full_out = Path(tmp) / "full"
            full = subprocess.run(base + ["evaluate", "--out", str(full_out), "--cases", str(run.DEV_CASES),
                                          "--cases-sha256", digest, "--deadline-epoch", str(time.time() + 120)],
                                  cwd=run.ROOT, capture_output=True, text=True)
            self.assertEqual(json.loads(full.stdout)["state"]["trang_thai"], "xong", full.stderr)
            self.assertTrue((full_out / "answers.json").exists() and (full_out / "results.json").exists())
            label[label.index(str(out))] = str(full_out)
            scored = subprocess.run(label, cwd=run.ROOT, capture_output=True, text=True)
            self.assertEqual(scored.returncode, 0, scored.stderr)
            self.assertEqual(json.loads(scored.stdout)["methods"][Generate.name]["claim"]["dung"], 37)


class R3ConflictBasis(unittest.TestCase):
    """Finding 3: every id of a labelled conflict needs a usable basis for its version at the query time."""

    @classmethod
    def setUpClass(cls):
        cls.answers = run.answers_for(DEV, (*run.METHODS, *MUTANTS))

    def refused(self, name, qid, version, ids):
        sheet = dev_sheet()
        row = next(r for r in sheet["cases"][name] if r["query_id"] == qid)
        for e in row["tap_gan"]["theo_ban"]:
            if e["phien_ban"] == version:
                e.update(trang_thai="mau_thuan", cach_gan=[], mau_thuan=ids)
        row["tap_gan"]["trang_thai"] = "mau_thuan"
        row["claim"]["menh_de_theo_ban"] = []
        row["check"] = [{"loai": "mau_thuan", "muc": sorted({i for e in row["tap_gan"]["theo_ban"]
                                                              for i in e["mau_thuan"]})}]
        with self.assertRaisesRegex(ContractError, "no usable basis"):
            run.compare_labels(sheet, self.answers, DEV)

    def test_a_coverage_statement_not_yet_known(self):
        self.refused("bao_phu_theo_thoi_diem", "q1", 1, ["bao_phu:BP", "ben:R@1", "ngay:R@1"])

    def test_a_field_never_read(self):
        self.refused("mau_thuan_khoa_so_tien", "q1", 1, ["khoa:R@1", "ngay:R@1", "so_tien:R@1"])

    def test_evidence_whose_access_was_revoked(self):
        self.refused("quyen_khoa", "q2", 1, ["khoa:P", "khoa:R@1"])

    def test_a_link_not_yet_known(self):
        self.refused("chuoi_lien_ket_mau_thuan", "q1", 1, ["cung_khoan:L1", "cung_khoan:L2", "khac_khoan:L3"])

    def test_another_version_of_the_request(self):
        self.refused("phien_ban_mau_thuan", "q2", 1, ["khoa:R@2", "so_tien:R@1"])

    def test_the_valid_dev_conflicts_pass_and_mutants_citing_unusable_evidence_are_scored_not_fatal(self):
        report = run.compare_labels(dev_sheet(), self.answers, DEV)
        for mutant in ("RevokedEvidence", "CoverageIgnoresTime"):
            bad = [r for r in report["rows"][mutant] if "khong_hop_le" in r]
            self.assertTrue(bad, mutant)
            self.assertTrue(all("no usable basis" in r["khong_hop_le"] for r in bad), mutant)
            self.assertTrue(report["mutants"][mutant]["detected"])


class R4Attribution(unittest.TestCase):
    """Finding 4: an omission is said to cause an overclaim only for the exported statement itself (content, version,
    destination), reproduced by EXP-013 on the method's own set and gone once the missing realisations are added."""

    def setUp(self):
        self.case, self.q = query("thieu_ung_vien_dao_loi", "q2")
        self.want = deepcopy(expected("thieu_ung_vien_dao_loi", "q2"))
        self.key_only = KeyOnly().answer(self.case, self.q)

    def test_the_exported_overclaim_is_attributed(self):
        row = run.score_row(self.key_only, self.want, self.case, self.q)
        self.assertEqual(self.key_only["claim"]["menh_de_theo_ban"],
                         [{"phien_ban": 1, "dich": "TK-0027", "menh_de": "d_duoc_xac_nhan"}])
        self.assertEqual((row["bo_sot_cung_vuot"], row["bo_sot_gay_vuot"], row["bo_sot_gay_vuot_cap"]), (True, True, 1))

    def test_changing_the_exported_content_removes_the_attribution(self):
        fake = deepcopy(self.key_only)
        fake["claim"]["menh_de_theo_ban"][0]["menh_de"] = "d_bi_loai"      # "X confirmed" -> "X excluded"
        row = run.score_row(fake, self.want, self.case, self.q)
        self.assertEqual((row["claim"]["noi_dung"], row["bo_sot_cung_vuot"]), ("vuot", True))
        self.assertEqual((row["bo_sot_gay_vuot"], row["bo_sot_gay_vuot_cap"]), (False, 0))

    def test_changing_the_version_or_destination_removes_the_attribution(self):
        for field, value in (("dich", "TK-0072"), ("phien_ban", 2)):
            fake = deepcopy(self.key_only)
            fake["claim"]["menh_de_theo_ban"][0][field] = value
            row = run.score_row(fake, self.want, self.case, self.q)
            self.assertTrue(row["bo_sot_cung_vuot"])
            self.assertFalse(row["bo_sot_gay_vuot"], field)

    def test_report_gives_queries_statements_and_realisations_with_denominators(self):
        report = run.compare_labels(dev_sheet(), run.answers_for(DEV, run.METHODS), DEV, complete=False)
        s = report["methods"][KeyOnly.name]
        self.assertLessEqual(s["bo_sot_gay_vuot"], s["bo_sot_cung_vuot"])
        self.assertLessEqual(s["bo_sot_gay_vuot_cap"], s["cap_vuot_bo_sot"])
        self.assertLessEqual(s["bo_sot_gay_vuot_kha_nang"], s["kha_nang_bo_sot"])
        self.assertLessEqual(s["bo_sot_cung_vuot"], s["tap_bo_sot"])
        self.assertLessEqual(s["tap_bo_sot"], s["mau_so_tap"])


KILL_CHILD = """
import json, os, signal, sys, time
from pathlib import Path
from experiments.exp014 import run
when, name, out, units = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
real = run.atomic_write
def hooked(path, obj):
    if path.name == name and when == "truoc_ghi":           # before the unit's write
        os.kill(os.getpid(), signal.SIGKILL)
    if path.name == name and when == "giua_ghi":            # temp file written, os.replace not done
        path.parent.mkdir(parents=True, exist_ok=True)
        path.with_name(f".{path.name}.{os.getpid()}.tmp").write_text(json.dumps(obj))
        os.kill(os.getpid(), signal.SIGKILL)
    real(path, obj)
    if path.name == name and when == "sau_ghi":             # unit file in place, status.json not yet updated
        os.kill(os.getpid(), signal.SIGKILL)
run.atomic_write = hooked
if units == "dev":
    cases = run.load_cases(run.DEV_CASES)
    run.run_batch(out, run.batch_units(cases, synthetic=False), run.unit_work(cases), time.time() + 120,
                  {"cases_sha256": run.file_hash(run.DEV_CASES)})
else:
    run.run_batch(out, json.loads(units), lambda unit: unit["id"], time.time() + 60, {"cases_sha256": "x"})
"""


def killed(out, when, name, units="dev"):
    done = subprocess.run([sys.executable, "-c", KILL_CHILD, when, name, str(out), units], cwd=run.ROOT,
                          capture_output=True, text=True)
    assert done.returncode == -signal.SIGKILL, done.stderr
    return run.load_run(out)


class R5StoppedBatch(unittest.TestCase):
    """Re-review at f4f8bcf, finding 1: a stopped batch is read back from the unit files matched against the manifest,
    including a kill between the atomic write of a unit and the status update; results, units that raised, missing and
    wrong files are told apart; denominators stay those of the manifest; nothing is rerun."""

    UNITS = R2Batch.UNITS
    QUALITY = len(DEV) * (len(run.METHODS) + len(MUTANTS))

    def test_kill_right_after_the_second_unit_write_keeps_both_units(self):
        with tempfile.TemporaryDirectory() as tmp:
            answers, state = killed(Path(tmp) / "run", "sau_ghi", "0002.json", json.dumps(self.UNITS))
            status = json.loads((Path(tmp) / "run" / "status.json").read_text())
        self.assertEqual((status["xong"], status["dang_chay"]), (["0001"], "0002"))   # status lags one write
        self.assertEqual(answers, {"m": {"c1": "0001", "c2": "0002"}})
        self.assertEqual((state["xong"], state["ket_qua"], state["thieu"]), (2, ["0001", "0002"],
                                                                             ["0003", "0004", "0005", "0006"]))
        self.assertEqual(state["lech_status"]["xong_tren_dia_status_chua_ghi"], ["0002"])
        self.assertEqual(state["theo_phan"]["chat_luong"], {"du_kien": 3, "ket_qua": 2, "loi": 0, "thieu": 1,
                                                            "tep_sai": 0})

    def test_kill_before_or_during_the_write_leaves_that_unit_missing(self):
        for when in ("truoc_ghi", "giua_ghi"):
            with self.subTest(when=when), tempfile.TemporaryDirectory() as tmp:
                answers, state = killed(Path(tmp) / "run", when, "0002.json", json.dumps(self.UNITS))
                self.assertEqual(answers, {"m": {"c1": "0001"}})
                self.assertEqual((state["xong"], state["thieu"][0], state["tep_sai"]), (1, "0002", []))
                self.assertEqual(len(state["tep_tam"]), when == "giua_ghi")       # a temp file is never read
                self.assertEqual(state["lech_status"]["xong_tren_dia_status_chua_ghi"], [])

    def test_dev_kill_after_the_second_unit_scores_both_and_keeps_the_expected_denominators(self):
        with tempfile.TemporaryDirectory() as tmp:
            answers, state = killed(Path(tmp) / "run", "sau_ghi", "0002.json")
        report = run.compare_labels(dev_sheet(), answers, DEV, complete=False)
        first, second = list(DEV)[:2]
        g = report["methods"][Generate.name]
        self.assertEqual(g["queries"], len(DEV[first]["queries"]) + len(DEV[second]["queries"]))
        self.assertEqual((g["du_kien"], g["chua_cham"]), (37, 37 - g["queries"]))
        self.assertEqual(len(report["don_vi_thieu"]), self.QUALITY - 2)
        self.assertEqual(state["theo_phan"]["chat_luong"]["du_kien"], self.QUALITY)

    def test_dev_kill_after_the_last_quality_unit_passes_the_quality_gate(self):
        name = f"{self.QUALITY:04d}.json"
        digest = run.file_hash(run.DEV_CASES)
        with tempfile.TemporaryDirectory() as tmp:
            out, sheet = Path(tmp) / "run", Path(tmp) / "sheet.json"
            answers, state = killed(out, "sau_ghi", name)
            self.assertFalse((out / "answers.json").exists())          # killed before answers.json was written
            self.assertEqual((state["xong"], state["chat_luong_du"], state["chi_phi_du"]), (self.QUALITY, True, False))
            self.assertEqual(state["lech_status"]["xong_tren_dia_status_chua_ghi"], [name[:-5]])
            sheet.write_text(json.dumps(dev_sheet()))
            scored = subprocess.run([sys.executable, "-m", "experiments.exp014.run", "labels", "--sheet", str(sheet),
                                     "--answers", str(out), "--cases", str(run.DEV_CASES), "--cases-sha256", digest],
                                    cwd=run.ROOT, capture_output=True, text=True)
        self.assertEqual(scored.returncode, 0, scored.stderr)                # the batch gate (not --partial)
        report = json.loads(scored.stdout)
        self.assertEqual(report["don_vi_thieu"], [])
        self.assertEqual(report["methods"][Generate.name]["claim"]["dung"], 37)
        self.assertEqual(report["lo"]["trang_thai"], "dang_chay")

    def test_results_raising_units_missing_and_wrong_files_are_told_apart(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            killed(out, "sau_ghi", "0004.json", json.dumps(self.UNITS))
            units = out / "units"
            run.atomic_write(units / "0002.json", self.UNITS[1] | {"loi": "RuntimeError: boom"})
            (units / "0003.json").write_text("{not json")                          # unreadable
            run.atomic_write(units / "0004.json", self.UNITS[3] | {"case": "other", "ket_qua": "x"})   # wrong unit
            run.atomic_write(units / "0005.json", self.UNITS[4] | {"ket_qua": 1, "loi": "both"})       # both kinds
            run.atomic_write(units / "0099.json", {"id": "0099"})                  # not in the manifest
            answers, state = run.load_run(out)
        self.assertEqual(answers, {"m": {"c1": "0001", "c2": {"loi": "RuntimeError: boom"}}})
        self.assertEqual((state["ket_qua"], state["loi"], state["thieu"]), (["0001"], ["0002"], ["0006"]))
        self.assertEqual([t["id"] for t in state["tep_sai"]], ["0003", "0004", "0005"])
        self.assertEqual(state["tep_la"], ["0099.json"])
        self.assertEqual(state["chua_xong"], ["0003", "0004", "0005", "0006"])
        self.assertEqual(state["lech_status"]["status_ghi_xong_tep_khong_dung"], ["0003"])   # 0004 was not listed yet
        self.assertFalse(state["chat_luong_du"])


def mirrored_version_conflict():
    """Dev case phien_ban_mau_thuan with the two request versions' amounts swapped: version 1 conflicts with the
    ledger, version 2 has solutions (in memory only)."""
    raw = deepcopy(RAW["phien_ban_mau_thuan"])
    r = next(d for d in raw["documents"] if d["doc_id"] == "R")
    r["versions"][0]["obs"]["so_tien"], r["versions"][1]["obs"]["so_tien"] = 700, 500
    raw["queries"] = [q for q in raw["queries"] if q["query_id"] == "q2"]
    return {"ban1_mau_thuan": check_case(raw, raw["purpose"])}


class R6ConflictPrompt(unittest.TestCase):
    """Re-review at f4f8bcf, finding 2: the ids the user is asked to check for a conflict are bound to the real cores of
    the right versions (plan §4), for labels and outputs alike."""

    WRONG = [{"loai": "mau_thuan", "muc": ["so_tien:R@2"]}]          # "check A's amount in version 2"

    @classmethod
    def setUpClass(cls):
        cls.cases = mirrored_version_conflict()
        cls.answers = run.answers_for(cls.cases, (*run.METHODS, *MUTANTS))
        cls.right = cls.answers[Generate.name]["ban1_mau_thuan"][0]

    def sheet(self, check):
        row = {k: deepcopy(self.right[k]) for k in ("tap_gan", "claim", "check")} | {"query_id": "q2", "labelled": True}
        row["tap_gan"].pop("bien")
        row["check"] = check
        return {"experiment": "EXP-014", "labeller": "test", "sealed_before_outputs": "test",
                "cases": {"ban1_mau_thuan": [row]}}

    def output(self, check):
        answers = deepcopy(self.answers)
        answers[Generate.name]["ban1_mau_thuan"][0]["check"] = check
        return answers

    def test_version_1_conflicts_and_version_2_has_solutions(self):
        entries = self.right["tap_gan"]["theo_ban"]
        self.assertEqual([(e["phien_ban"], e["trang_thai"], e["mau_thuan"]) for e in entries],
                         [(1, "mau_thuan", ["khoa:R@1", "so_tien:R@1"]), (2, "xet_het", [])])
        self.assertEqual(self.right["check"], [{"loai": "mau_thuan", "muc": ["khoa:R@1", "so_tien:R@1"]}])
        report = run.compare_labels(self.sheet(self.right["check"]), self.answers, self.cases)
        self.assertEqual(report["methods"][Generate.name]["check_exact"], 1)

    def test_a_sheet_naming_the_solvable_version_is_refused(self):
        for check in (self.WRONG, [{"loai": "mau_thuan", "muc": ["khoa:R@1"]}],             # a part of the core
                      [{"loai": "mau_thuan", "muc": ["khoa:R@1", "so_tien:R@1", "so_tien:R@2"]}],   # more than it
                      self.right["check"] + [{"loai": "phan_biet", "lua_chon": [["R"]]}]):   # and something else
            with self.subTest(check=check), self.assertRaisesRegex(ContractError, "union of the cores"):
                run.compare_labels(self.sheet(check), self.answers, self.cases)

    def test_an_output_naming_the_solvable_version_is_scored_invalid(self):
        report = run.compare_labels(self.sheet(self.right["check"]), self.output(self.WRONG), self.cases)
        g = report["methods"][Generate.name]
        self.assertEqual((g["queries"], g["khong_hop_le"], g["check_exact"]), (1, 1, 0))
        self.assertIn("union of the cores", report["rows"][Generate.name][0]["khong_hop_le"])

    def test_when_both_are_wrong_the_sheet_is_refused_and_the_output_row_stays_invalid(self):
        with self.assertRaisesRegex(ContractError, "union of the cores"):
            run.compare_labels(self.sheet(self.WRONG), self.output(self.WRONG), self.cases)
        _, invalid, _ = run.check_answers(self.output(self.WRONG), self.cases)    # the output lock needs no label
        self.assertIn("union of the cores", invalid[(Generate.name, "ban1_mau_thuan", "q2")])

    def test_a_conflict_prompt_needs_a_set_in_conflict(self):
        sheet = dev_sheet()
        row = sheet["cases"]["mo_ho_giu_loi_hep"][0]
        usable = run.scope(*query("mo_ho_giu_loi_hep", "q1"))["usable_ids"]       # a real basis, but no conflict
        some = sorted(set().union(*usable.values()))[:1]
        row["check"] = sorted(row["check"] + [{"loai": "mau_thuan", "muc": some}], key=run.check_key)
        with self.assertRaisesRegex(ContractError, "needs a set whose status is mau_thuan"):
            run.compare_labels(sheet, run.answers_for(DEV, (*run.METHODS, *MUTANTS)), DEV)
        answers = run.answers_for(DEV, (Withhold, KeyOnlyUnassigned))
        answers[Withhold.name]["ma_ngoai_so"][1]["check"] = [{"loai": "mau_thuan", "muc": ["khoa:R@1"]}]
        _, invalid, _ = run.check_answers(answers, DEV, complete=False)               # no set: no core to name
        self.assertIn("needs a set whose status is mau_thuan", invalid[(Withhold.name, "ma_ngoai_so", "q2")])

    def test_every_dev_conflict_prompt_is_the_union_of_its_cores(self):
        for name, rows in EXPECTED.items():
            for row in rows:
                if row["tap_gan"]["trang_thai"] == "mau_thuan":
                    self.assertEqual(row["check"], [{"loai": "mau_thuan", "muc": run.conflict_union(row["tap_gan"])}])
        report = run.compare_labels(dev_sheet(), run.answers_for(DEV, (*run.METHODS, *MUTANTS)), DEV)
        self.assertEqual(report["methods"][Generate.name]["khong_hop_le"], 0)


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
        self.assertEqual(got["tap_gan"]["theo_ban"][0]["mau_thuan"],
                         ["cung_khoan:L0", "cung_khoan:L1", "khoa:C0", "khoa:R@1"])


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
