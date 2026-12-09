"""Development tests for EXP-014. They use dev cases, dev-seed synthetic cases and small random cases only; no method
runs on cases.json."""

from copy import deepcopy
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from experiments.exp013 import run as run013
from experiments.exp014 import oracle, run
from experiments.exp014.baselines import KeyOnly, KeyOnlyUnassigned, Withhold
from experiments.exp014.contract import ContractError, check_case
from experiments.exp014.engine import BUDGET, Closed, Generate, Limited
from experiments.exp014.mutants import MUTANTS, LatestRequestVersion, LocalUnknown, PartialAsComplete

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
        self.assertEqual(mine["phan_xu"]["dung"], 35)
        self.assertEqual(mine["claim"], {"dung": 35, "vuot": 0, "chua_du": 0})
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

    def bad_answers(self, edit):
        answers = deepcopy(self.answers)
        edit(answers)
        with self.assertRaises(ContractError):
            run.compare_labels(dev_sheet(), answers, DEV)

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

    def test_outputs_are_locked_to_their_query(self):
        self.bad_answers(lambda a: a[Generate.name]["ma_ngoai_so"][0].update(at=999))
        self.bad_answers(lambda a: a[Generate.name]["ma_ngoai_so"][0].update(query_id="q2"))
        self.bad_answers(lambda a: a[Generate.name]["ma_ngoai_so"][0]["tap_gan"].update(bien=["C1", "R", "X"]))
        self.bad_answers(lambda a: a[Generate.name]["ma_ngoai_so"][0]["claim"].update(yeu_cau="C1"))
        self.bad_answers(lambda a: a[KeyOnly.name]["mo_ho_giu_loi_hep"][0]["tap_gan"]["theo_ban"][0]["cach_gan"][0]
                         .update(R="HD-77"))
        self.bad_answers(lambda a: a.pop(KeyOnlyUnassigned.name))
        self.bad_answers(lambda a: a[Generate.name]["ma_ngoai_so"].pop())
        self.bad_answers(lambda a: a[Generate.name]["ma_ngoai_so"][0].update(issues=None))
        self.bad_answers(lambda a: a[Generate.name]["ma_ngoai_so"][1].update(issues={}))
        self.bad_answers(lambda a: a[Withhold.name]["ma_ngoai_so"][0].update(
            tap_gan=a[Generate.name]["ma_ngoai_so"][0]["tap_gan"]))
        self.bad_answers(lambda a: a[Limited.name]["gioi_han_tim_kiem"][0]["tap_gan"]["theo_ban"][0].update(
            cach_gan=[{"C1": "HD-01"}]))

    def test_batch_gate_needs_every_query_labelled(self):
        def skip(s):
            s["cases"]["ma_ngoai_so"][0].update(labelled=False)
        self.rejected(skip)
        sheet = dev_sheet()
        skip(sheet)
        report = run.compare_labels(sheet, self.answers, DEV, complete=False)    # development only
        self.assertEqual((report["labelled"], report["skipped"]), (34, 1))
        self.assertEqual(report["methods"][Generate.name]["queries"], 34)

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
