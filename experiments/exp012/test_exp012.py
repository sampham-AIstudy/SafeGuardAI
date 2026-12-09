"""Development tests for EXP-012. They use dev cases and dev-seed streams only; no engine runs on cases.json."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from experiments.exp012 import run
from experiments.exp012.baseline import FullRecompute
from experiments.exp012.contract import ContractError, check_stream, intersect, union
from experiments.exp012.engine import Incremental
from experiments.exp012.mutants import MUTANTS

HERE = Path(__file__).parent
DEV = run.load_cases(run.DEV_CASES, "dev")


def links(state):
    return {(e["value"], *e["artifacts"]) for e in state}


def replay(name, engine_cls=Incremental):
    engine, trace = engine_cls(), []
    for event in DEV[name]["events"]:
        stats = engine.apply(event)
        trace.append((event["event_id"], stats, deepcopy(engine.state())))
    return engine, trace


def mention(**change):
    base = {"event_id": "e1", "known_at": 1, "op": "mention",
            "mention": {"mention_id": "m1", "version": 1, "artifact": "a", "scope": "s", "namespace": "n",
                        "value": "K", "valid": [1, None], "origin": "o", "derived_from": None, "access": "g"}}
    for key, value in change.items():
        (base["mention"] if key in base["mention"] else base)[key] = value
    return base


class ContractTests(unittest.TestCase):
    def test_extra_field_is_rejected(self):
        event = mention()
        event["mention"]["edges"] = ["b"]
        with self.assertRaises(ContractError):
            check_stream([event])

    def test_bad_values_are_rejected(self):
        for change in ({"valid": [5, 5]}, {"valid": [-1, None]}, {"version": 0}, {"value": "  "},
                       {"known_at": 1.5}, {"artifact": "có dấu"}):
            with self.subTest(change=change), self.assertRaises(ContractError):
                check_stream([mention(**change)])

    def test_known_at_cannot_go_backwards(self):
        with self.assertRaises(ContractError):
            check_stream([mention(known_at=5), mention(event_id="e2", mention_id="m2", known_at=4)])

    def test_replay_must_repeat_content(self):
        check_stream([mention(), mention(known_at=2)])
        with self.assertRaises(ContractError):
            check_stream([mention(), mention(known_at=2, value="J")])
        with self.assertRaises(ContractError):
            check_stream([mention(), mention(event_id="e2", known_at=2, value="J")])

    def test_codes_are_nfc_and_trimmed_only(self):
        composed = check_stream([mention(value="Ế1")])[0]["mention"]["value"]
        decomposed = check_stream([mention(value=" Ế1 ")])[0]["mention"]["value"]
        self.assertEqual(composed, decomposed)
        self.assertNotEqual(check_stream([mention(value="k")])[0]["mention"]["value"], "K")

    def test_intervals_are_half_open(self):
        self.assertIsNone(intersect([1, 5], [5, 9]))
        self.assertEqual(intersect([1, None], [3, 9]), [3, 9])
        self.assertEqual(intersect([1, None], [3, None]), [3, None])
        self.assertEqual(union([[5, 9], [1, 5], [20, None], [25, 30]]), [[1, 9], [20, None]])

    def test_input_files_carry_no_answers(self):
        for path in (run.DEV_CASES, run.EVAL_CASES):
            self.assertEqual(run.no_given_answers(path), [], path)

    def test_eval_cases_validate_without_running_engines(self):
        cases = run.load_cases(run.EVAL_CASES, "eval")
        self.assertGreaterEqual(len(cases), 10)
        self.assertFalse(set(cases) & set(DEV))


class DocumentExampleTests(unittest.TestCase):
    def test_late_link_copy_and_correction(self):
        engine, trace = replay("vi-du-tai-lieu")
        _, _, after_b = trace[1]
        self.assertEqual(after_b, [{
            "artifacts": ["chuyen-khoan-B", "hoa-don-A"], "scope": "an-phu", "namespace": "ma-hd",
            "value": "K-7731", "valid": [[1004, 1020]],
            "proofs": [{"a": ["B1@1"], "b": ["A1@1"], "roots": ["obs-B1", "obs-A1"], "valid": [1004, 1020]}]}])
        _, _, after_copy = trace[2]
        self.assertEqual([p["roots"] for p in after_copy[0]["proofs"]], [["obs-B1", "obs-A1"]] * 2)
        self.assertEqual(sorted(p["b"] for p in after_copy[0]["proofs"]), [["A1-ocr@1", "A1@1"], ["A1@1"]])
        _, stats, after_fix = trace[3]
        self.assertEqual(after_fix, [])
        self.assertEqual(stats["cause"], "sua")
        self.assertEqual(stats["dirty"], 2)
        self.assertEqual(stats["old_key"], ["an-phu", "ma-hd", "K-7731"])
        self.assertEqual(stats["proofs_retracted"], 2)

    def test_no_look_ahead_by_known_time(self):
        engine, _ = replay("vi-du-tai-lieu")
        self.assertEqual(engine.as_of(1006), [])
        self.assertEqual(links(engine.as_of(1007)), {("K-7731", "chuyen-khoan-B", "hoa-don-A")})
        self.assertEqual(engine.as_of(1009), [])

    def test_alternative_support_and_revocation(self):
        _, trace = replay("ho-tro-thay-the")
        after_fix = trace[3][2]
        self.assertEqual([p["roots"] for p in after_fix[0]["proofs"]], [["obs-B1", "obs-kho"]])
        self.assertEqual(after_fix[0]["valid"], [[1004, 1015]])
        self.assertEqual(trace[3][1]["support_changed"], [["an-phu", "ma-hd", "K-7731", "chuyen-khoan-B", "hoa-don-A"]])
        self.assertEqual(trace[4][2], [])
        self.assertEqual(trace[4][1]["cause"], "mat_quyen")
        self.assertEqual(trace[5][2], after_fix)


class CaseTests(unittest.TestCase):
    def final(self, name):
        return links(replay(name)[0].state())

    def test_scope_and_namespace(self):
        self.assertEqual(self.final("khac-pham-vi"), {("K-1", "don-A", "don-D")})

    def test_touching_intervals_then_late_correction(self):
        _, trace = replay("khong-giao-thoi-gian")
        self.assertEqual(trace[1][2], [])
        self.assertEqual(trace[2][2][0]["valid"], [[950, 1000]])

    def test_correction_handles_old_and_new_key(self):
        _, trace = replay("sua-ca-khoa-cu-moi")
        stats = trace[3][1]
        self.assertEqual(stats["edges_removed"], [["an-phu", "ma-hd", "K-2", "don-A", "don-B"]])
        self.assertEqual(stats["edges_added"], [["an-phu", "ma-hd", "J-2", "don-A", "don-C"]])

    def test_same_root_is_not_independent(self):
        self.assertEqual(self.final("ban-sao-cung-goc"),
                         {("K-4", "don-A", "don-E"), ("K-4", "don-E", "thu-B"), ("K-4", "ban-scan-D", "don-E")})

    def test_replays_and_old_versions(self):
        _, trace = replay("lap-lai")
        self.assertEqual([t[1]["duplicate"] for t in trace], [None, None, "event", "version", None, None])
        self.assertTrue(trace[5][1]["stale_version"])
        self.assertEqual(trace[5][2], [])

    def test_cycle_does_not_support_itself(self):
        _, trace = replay("vong")
        self.assertEqual(trace[2][2], [])
        self.assertEqual(links(trace[3][2]), {("K-6", "don-X", "don-Z"), ("K-6", "don-Y", "don-Z")})

    def test_noise(self):
        found = self.final("nhieu")
        self.assertIn(("MÃ-Ế1", "don-A", "don-B"), found)
        self.assertFalse({f for f in found if f[0] in ("K-55", "K-5S", "k-55")})
        self.assertEqual(len({f for f in found if f[0] == "0000"}), 6)

    def test_tombstones(self):
        _, trace = replay("xoa")
        self.assertEqual(trace[2][1]["candidate_visits"], 0)
        self.assertEqual(trace[2][1]["proofs_retracted"], 1)
        self.assertEqual(trace[4][2], [])


class ControlTests(unittest.TestCase):
    def test_engines_agree_on_every_dev_step_and_prefix(self):
        for name, case in DEV.items():
            steps, prefixes = run.run_stream(case["events"])
            with self.subTest(case=name):
                self.assertTrue(all(s["agree"] for s in steps))
                self.assertTrue(all(p["agree"] for p in prefixes))

    def test_every_mutant_is_caught_on_dev_cases(self):
        caught = {cls.name: 0 for cls in MUTANTS}
        for case in DEV.values():
            for name, bad in run.mutant_disagreement(case["events"]).items():
                caught[name] += bad
        self.assertTrue(all(caught.values()), caught)

    def test_control_is_independent_code(self):
        source = (HERE / "baseline.py").read_text()
        self.assertNotIn("engine", source.replace("engine.py", ""))

    def test_synthetic_stream_is_deterministic_and_agrees(self):
        events = run.synthetic_stream(run.DEV_SEED, 200)
        self.assertEqual(run.fingerprint(events), run.fingerprint(run.synthetic_stream(run.DEV_SEED, 200)))
        self.assertNotEqual(run.fingerprint(events), run.fingerprint(run.synthetic_stream(run.DEV_SEED + 1, 200)))
        steps, prefixes = run.run_stream(events)
        self.assertTrue(all(s["agree"] for s in steps) and all(p["agree"] for p in prefixes))
        ops = {e["op"] for e in events}
        self.assertEqual(ops, {"mention", "delete", "revoke", "grant"})

    def test_dev_seed_is_not_registered(self):
        self.assertNotIn(run.DEV_SEED, run.EVAL_SEEDS)

    def test_incremental_examines_fewer_candidates_on_dev_stream(self):
        steps, _ = run.run_stream(run.synthetic_stream(run.DEV_SEED, 300))
        summary = run.summarize(steps, [])
        self.assertLess(summary["inc_pair_checks"], summary["full_pair_checks"])
        self.assertLessEqual(summary["inc_pair_checks"], summary["inc_candidate_visits"])

    def test_same_interface(self):
        for cls in (Incremental, FullRecompute):
            engine = cls()
            for event in DEV["vi-du-tai-lieu"]["events"]:
                self.assertIn("pair_checks", engine.apply(event))
            self.assertEqual(engine.as_of(1007)[0]["value"], "K-7731")


def originals_sharing_a_grant():
    """D18 counter-example 1: two independent originals under one grant, no copies; revoke, then grant."""
    def m(eid, t, mid, art, origin, access="g-chung", derived=None):
        return mention(event_id=eid, known_at=t, mention_id=mid, artifact=art, origin=origin, access=access,
                       derived_from=derived)
    return check_stream([m("e1", 1, "a1", "A", "oa"), m("e2", 2, "b1", "B", "ob"),
                         {"event_id": "e3", "known_at": 3, "op": "revoke", "grant": "g-chung"},
                         {"event_id": "e4", "known_at": 4, "op": "grant", "grant": "g-chung"}])


def source_with_copy_on_other_grant(copy_access="g-sao"):
    def m(eid, t, mid, art, origin, access, derived=None):
        return mention(event_id=eid, known_at=t, mention_id=mid, artifact=art, origin=origin, access=access,
                       derived_from=derived)
    return check_stream([m("e1", 1, "a1", "A", "oa", "g-goc"), m("e2", 2, "c1", "C", "oc", copy_access, "a1"),
                         m("e3", 3, "b1", "B", "ob", "g-khac"),
                         {"event_id": "e4", "known_at": 4, "op": "revoke", "grant": "g-goc"}])


class BrokenAsOf(Incremental):
    """Right current state at every step, wrong history: the D18 counter-example for lost mismatch locations."""
    def as_of(self, known_at):
        return []


class CounterTests(unittest.TestCase):
    def test_shared_grant_without_copies_is_all_direct(self):
        engine = Incremental()
        stats = [engine.apply(e) for e in originals_sharing_a_grant()]
        self.assertEqual([(s["direct"], s["via_copies"]) for s in stats[2:]], [(2, 0), (2, 0)])
        self.assertEqual(stats[2]["proofs_retracted"], stats[2]["proofs_retracted_direct"])
        self.assertEqual(stats[2]["proofs_retracted_via_copy"], 0)
        steps, prefixes = run.run_stream(originals_sharing_a_grant())
        self.assertEqual(run.summarize(steps, prefixes)["touched"]["steps_with_via_copies"], 0)

    def test_regrant_counts_visits_and_undirected_pairs_apart(self):
        engine, control = Incremental(), FullRecompute()
        for event in originals_sharing_a_grant():
            inc, full = engine.apply(event), control.apply(event)
        self.assertEqual(inc["candidate_visits"], 2)     # a1 meets b1, b1 meets a1
        self.assertEqual(inc["pair_checks"], 1)          # one undirected pair
        self.assertEqual(full["pair_checks"], 1)
        self.assertEqual(len(engine.state()), 1)

    def test_copy_on_other_grant_is_reached_via_copy(self):
        engine = Incremental()
        stats = [engine.apply(e) for e in source_with_copy_on_other_grant()][-1]
        self.assertEqual((stats["direct"], stats["via_copies"]), (1, 1))
        # a1–b1 is retracted directly; c1–b1 only because its source lost the grant.
        self.assertEqual((stats["proofs_retracted_direct"], stats["proofs_retracted_via_copy"]), (1, 1))
        self.assertEqual(engine.state(), [])

    def test_copy_carrying_the_revoked_grant_is_direct(self):
        engine = Incremental()
        stats = [engine.apply(e) for e in source_with_copy_on_other_grant(copy_access="g-goc")][-1]
        self.assertEqual((stats["direct"], stats["via_copies"]), (2, 0))
        self.assertEqual(stats["proofs_retracted_via_copy"], 0)

    def test_synthetic_mismatches_keep_location_and_parts(self):
        result = run.scaling(run.DEV_SEED, 60, memory=False, incremental=BrokenAsOf)
        self.assertEqual(result["steps_agree"], result["events"])
        rows = result["mismatches"]
        self.assertTrue(rows)
        self.assertEqual({r["check"] for r in rows}, {"as_of"})
        self.assertEqual(result["prefixes"] - result["prefixes_agree"], len(rows))
        for row in rows:
            self.assertEqual((row["seed"], row["size"]), (run.DEV_SEED, 60))
            self.assertTrue(row["diff"]["missing"])
            self.assertTrue(all(p["incremental"] is None and p["full_recompute"] for p in row["parts"]))
        self.assertEqual(run.scaling(run.DEV_SEED, 60, memory=False)["mismatches"], [])

    def test_step_mismatches_keep_step_and_event(self):
        from experiments.exp012.mutants import NoRetract
        steps, prefixes = run.run_stream(DEV["xoa"]["events"], incremental=NoRetract)
        rows = run.mismatches(steps, prefixes, case="xoa")
        first = next(r for r in rows if r["check"] == "step")
        self.assertEqual((first["case"], first["step"], first["event_id"]), ("xoa", 3, "e3"))
        self.assertEqual(first["parts"][0]["full_recompute"], None)

    def test_summary_reports_time_and_rechecks_per_event_type(self):
        steps, prefixes = run.run_stream(run.synthetic_stream(run.DEV_SEED, 120))
        summary = run.summarize(steps, prefixes)
        for row in summary["by_op"].values():
            for key in ("inc_ms", "full_ms", "inc_rechecked", "full_resolved", "inc_pair_checks",
                        "inc_candidate_visits", "full_pair_checks"):
                self.assertIn(key, row)


class LabelTests(unittest.TestCase):
    def sheet(self):
        sheet = run.template()
        for rows in sheet["cases"].values():
            rows[-1]["links"] = []
        return sheet

    def test_template_has_every_step_unlabelled(self):
        sheet = run.template()
        self.assertEqual(set(sheet["cases"]), set(run.load_cases(run.EVAL_CASES, "eval")))
        self.assertTrue(all(row["links"] is None for rows in sheet["cases"].values() for row in rows))
        with self.assertRaises(ValueError):
            run.check_labels(sheet)

    def test_compare_labels_counts_agreement(self):
        sheet = self.sheet()
        link = {"artifacts": ["y", "x"], "scope": "s", "namespace": "n", "value": "K", "valid": [[1, None]],
                "roots": [["ry", "rx"]]}
        name = next(iter(sheet["cases"]))
        sheet["cases"][name][-1]["links"] = [link]
        points = {n: [{"step": r["step"], "event_id": r["event_id"], "incremental": [], "full_recompute": []}
                      for r in rows] for n, rows in sheet["cases"].items()}
        stored = dict(link, artifacts=["x", "y"], roots=[["rx", "ry"]])
        points[name][-1]["incremental"] = [stored]
        report = run.compare_labels(sheet, points)
        self.assertEqual(report["cases"][name]["incremental_agree"], 1)
        self.assertEqual(report["cases"][name]["full_recompute_agree"], 0)

    def points(self):
        return {n: [{"step": r["step"], "event_id": r["event_id"], "incremental": [], "full_recompute": []}
                    for r in rows] for n, rows in run.template()["cases"].items()}

    def test_checkpoints_must_match_registered_steps(self):
        """D18 counter-example: empty or partial checkpoint files used to give a report over 0 steps."""
        sheet, name = self.sheet(), next(iter(run.template()["cases"]))
        broken = []
        empty = self.points()
        empty[name] = []
        broken.append(empty)
        missing = self.points()
        missing[name] = missing[name][:-1]
        broken.append(missing)
        duplicate = self.points()
        duplicate[name] = duplicate[name] + duplicate[name][-1:]
        broken.append(duplicate)
        renamed = self.points()
        renamed[name][0]["event_id"] = "khac"
        broken.append(renamed)
        reordered = self.points()
        reordered[name] = reordered[name][::-1]
        broken.append(reordered)
        dropped = self.points()
        del dropped[name]
        broken.append(dropped)
        extra = self.points() | {"ca-la": []}
        broken.append(extra)
        one_side = self.points()
        del one_side[name][0]["incremental"]
        broken.append(one_side)
        for points in broken:
            with self.assertRaises(ValueError):
                run.compare_labels(sheet, points)

    def test_label_rows_must_match_registered_steps(self):
        sheet, name = self.sheet(), next(iter(run.template()["cases"]))
        sheet["cases"][name] = sheet["cases"][name] + sheet["cases"][name][-1:]
        with self.assertRaises(ValueError):
            run.check_labels(sheet)
        sheet = self.sheet()
        sheet["cases"][name][0]["note"] = "x"
        with self.assertRaises(ValueError):
            run.check_labels(sheet)

    def test_unlabelled_steps_are_skipped_not_agreed(self):
        report = run.compare_labels(self.sheet(), self.points())
        steps = sum(len(rows) for rows in run.template()["cases"].values())
        cases = len(run.template()["cases"])
        self.assertEqual(report["totals"]["steps"], steps)
        self.assertEqual(report["totals"]["labelled_steps"], cases)
        self.assertEqual(report["totals"]["skipped_steps"], steps - cases)
        self.assertEqual(report["totals"]["incremental_agree"], cases)

    def test_registration_check_finds_changed_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "registration.sha256"
            path.write_text(f"{run.file_hash(run.DEV_CASES)}  experiments/exp012/dev_cases.json\n"
                            f"{'0' * 64}  experiments/exp012/cases.json\n")
            self.assertEqual(run.verify_registration(path), ["experiments/exp012/cases.json"])


if __name__ == "__main__":
    unittest.main()
