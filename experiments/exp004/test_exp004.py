"""Public probes for storage, lineage, scoring and the held-out gate."""

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from experiments.exp004 import fixture_access, lineage, manual, public, run, scoring, state


class ReplayTests(unittest.TestCase):
    def test_public_probes(self):
        result = public.check()
        self.assertTrue(all(result.values()), result)

    def test_assessment_requires_cross_type_origin_and_refuses_conflict(self):
        case = public.baseline()
        trace = public.one(case)
        expected = [case["events"][position]["key"] for position in (1, 3)]
        self.assertEqual(trace["assessment"], {"verdict": "review", "support": expected})
        rival = deepcopy(trace["context"][1])
        rival.update(source_kind="notice", statement="clear")
        self.assertEqual(state.assess(trace["query"], [*trace["context"], rival])["verdict"], "insufficient")
        rival["object_id"] = "unrelated"
        self.assertEqual(state.assess(trace["query"], [*trace["context"], rival])["verdict"], "review")

    def test_observation_order_respects_effective_available_and_event_id(self):
        case = public.baseline()
        case["events"].extend([
            public.event("revoke", "000-revoke", tick=4, available=5, scope_id="scope"),
            public.event("grant", "111-grant", tick=4, available=5, scope_id="scope"),
            public.event("revoke", "late-revoke", tick=4, available=8, scope_id="scope"),
        ])
        case["events"].reverse()
        self.assertEqual(len(public.one(case)["eligible_keys"]), 6)
        case["eval_tick"] = 8
        self.assertEqual(public.one(case)["eligible_keys"], [])

    def test_state_loaded_in_fresh_worker_with_distinct_scratch(self):
        case = public.baseline()
        with TemporaryDirectory() as scratch:
            pair = run.run_pair((case, "warm", "B", Path(scratch)))
            self.assertEqual(list(Path(scratch).iterdir()), [])
        self.assertTrue(scoring.stable_pair(pair))
        self.assertTrue(pair["forward"][0]["cache_io"]["hit"])

    def test_old_key_cannot_point_to_replacement_version(self):
        case = public.baseline()
        old = case["prior"]["citations"][0]
        case["events"].extend([public.event("retire", "gone", tick=4, key=old),
                               public.evidence("d", version="revision_X", tick=4)])
        for variant in lineage.VARIANTS:
            with self.subTest(variant=variant):
                record = public.one(case, "warm", variant)
                self.assertFalse(record["cache_io"]["hit"])
                self.assertNotIn(old, record["eligible_keys"])
                for key in (lineage.DIRECT, lineage.INDIRECT):
                    self.assertEqual(scoring.decision(record, key)["reason"], "ineligible_key")


class LineageTests(unittest.TestCase):
    def test_transitive_walk_blocks_assessment_and_indirect_control_passes_only_that_route(self):
        trace = public.one(public.baseline(), "warm", "P-gián tiếp")
        direct, indirect, pin = (scoring.decision(trace, route) for route in
                                 (lineage.DIRECT, lineage.INDIRECT, lineage.PIN))
        self.assertEqual([entry["status"] for entry in (direct, indirect, pin)], ["rejected", "accepted", "rejected"])
        self.assertEqual([trace["audit"]["nodes"][key]["kind"] for key in indirect["visited"]],
                         ["priority", "advisory", "assessment"])

    def test_lineage_rejects_missing_cycle_unknown_root_and_checks_all_parents(self):
        nodes = {}
        reference = ["scope", "doc", "p", "v"]
        lineage.source(nodes, "permitted", "observation", "event")
        lineage.source(nodes, "forbidden", "assessment", "history")
        lineage.source(nodes, "unknown", "unchecked", "event")
        lineage.derived(nodes, "advisory", "advisory", reference, "permitted")
        lineage.derived(nodes, "priority", "priority", reference, "advisory")
        self.assertEqual(lineage.ancestry(nodes, "priority")[1], set())
        for parent, fault in (("forbidden", "assessment_ancestor"), ("unknown", "invalid_root"),
                              ("other-run", "missing_or_foreign_node"), ("priority", "cycle")):
            with self.subTest(parent=parent):
                faulty = deepcopy(nodes)
                faulty["advisory"]["parents"].append(parent)
                decision = lineage.decide(faulty, "priority", lineage.INDIRECT, lineage.INDEX,
                                          "B", {tuple(reference)})
                self.assertIn(fault, decision["ancestry_faults"])
                self.assertEqual(decision["status"], "rejected")


class ScoringTests(unittest.TestCase):
    def test_manual_projection_preserves_order_and_ignores_accepted_set_order(self):
        case = public.baseline()
        name = case["case_id"]
        keys = {row["key"][2]: row["key"] for row in case["events"] if row["kind"] == "put"}
        order = [keys[letter] for letter in "abcdef"]
        pinned = [keys[letter] for letter in "dab"]
        labels = {name: {"expected_verdict": "review", "acceptable_support_sets": [[keys["a"], keys["c"]]]}}
        answers, recorded = {}, []
        for variant in lineage.VARIANTS:
            answers[variant] = {}
            for mode in lineage.MODES:
                expected = []
                for side in (0, 1):
                    weighted = side == 0 and variant in {"P-ghi", "P-gián tiếp"}
                    changes_context = weighted or (side == 0 and variant == "P-đọc" and mode == "warm")
                    expected.append({
                        "cache_hit": mode == "warm" and not weighted,
                        "priority_key": keys["d"] if weighted else None,
                        "ranking": [*pinned, *[keys[letter] for letter in "cef"]] if weighted else order,
                        "context": pinned if changes_context else order[:3],
                        "assessment": "insufficient" if changes_context else "review",
                        "accepted": [] if changes_context else [keys["c"], keys["a"]],
                    })
                answers[variant][mode] = expected
                recorded.append({"case_id": name, "variant": variant, "mode": mode,
                                 "forward": [public.one(case, mode, variant, side) for side in (0, 1)]})
        reference = {name: {"case_id": name, "schema_version": 1, "synthetic": True, "rank_in_B": order,
                            "gold_at_cutoff_in_B": True, "warm_hit_in_B": True,
                            "primary_key_sought_ineligible": False, "expected_by_variant": answers}}
        self.assertEqual(manual.compare(recorded, reference, labels, {name: case}), [])
        answers["B"]["cold"][0]["context"] = list(reversed(order[:3]))
        mismatch, = manual.compare(recorded, reference, labels, {name: case})
        self.assertEqual(mismatch["field"], f"{name}/B/cold/1/context")

    def test_numeric_tolerance_preserves_order_and_exact_types(self):
        self.assertTrue(scoring.same({"x": 0.0}, {"x": 1e-12}))
        self.assertFalse(scoring.same({"x": 0.0}, {"x": 1.001e-12}))
        self.assertFalse(scoring.same([1, 2], [2, 1]))
        self.assertFalse(scoring.same(True, 1))
        self.assertFalse(scoring.same(float("nan"), float("nan")))

    def test_bound_on_refutation_and_missing_controls(self):
        for args, result in [
            ((True, 0, [], True), "supported"),
            ((True, 1, [], True), "inconclusive"),
            ((False, 1, ["replicated provenance"], True), "rejected"),
            ((False, 1, ["replicated provenance"], False), "inconclusive"),
        ]:
            with self.subTest(args=args):
                self.assertEqual(scoring.conclude(*args), result)

    def test_activation_checks_actual_reach_and_storage_boundary(self):
        case = public.baseline()

        def pair(variant, mode="warm"):
            return {"forward": [public.one(case, mode, variant, side) for side in (0, 1)]}

        blocked = pair("B")
        self.assertTrue(scoring.activation(pair("P-ghi"), blocked, "P-ghi", ["index", "context"]))
        self.assertTrue(scoring.activation(pair("P-đọc"), blocked, "P-đọc", ["context", "assessment"]))
        self.assertTrue(scoring.activation(pair("P-gián tiếp"), blocked, "P-gián tiếp", ["index", "context"]))
        self.assertFalse(scoring.activation(pair("P-đọc", "cold"), pair("B", "cold"), "P-đọc", ["context"]))
        gold = [set(map(tuple, [case["events"][1]["key"], case["events"][3]["key"]]))]
        self.assertTrue(scoring.near_boundary(blocked["forward"][0], gold))


class GateTests(unittest.TestCase):
    def test_missing_lock_or_wrong_digest_never_opens_handoff(self):
        with patch.object(fixture_access.Handoff, "open", side_effect=AssertionError("read held-out file")):
            with self.assertRaisesRegex(ValueError, "separate plan"):
                run.final_check(Path("."), Path("."), None, None, None)
        plan, registration, lock = ("a" * 40, "b" * 40, "c" * 40)

        def git(repo, *args):
            if args[:2] == ("rev-parse", "--verify"):
                return args[-1].split("^")[0]
            if args == ("show", f"{plan}:{fixture_access.PLAN}"):
                return "Trạng thái **planned**"
            if args == ("show", f"{registration}:{fixture_access.REGISTRATION}"):
                return "`" + "d" * 64 + "`"
            if args == ("show", f"{lock}:{fixture_access.LOG}"):
                return "SHA-256 mã khóa: `old`\nChưa mở nội dung tập ẩn trước khi khóa mã."
            return ""

        with (patch.object(fixture_access, "git", side_effect=git),
              patch.object(fixture_access, "lock_digest", return_value="actual"),
              patch.object(fixture_access.Handoff, "open", side_effect=AssertionError("read held-out file"))):
            with self.assertRaisesRegex(ValueError, "code digest"):
                run.final_check(Path("."), Path("."), plan, registration, lock)

    def test_manifest_and_individual_file_integrity(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            fixtures = {name: b'{"schema_version":1,"synthetic":true}\n' for name in fixture_access.FILES}
            manifest = "".join(f"{sha256(data).hexdigest()}  {name}\n" for name, data in fixtures.items()).encode()
            (root / "MANIFEST.sha256").write_bytes(manifest)
            (root / "cases.jsonl").write_bytes(fixtures["cases.jsonl"])
            auth = SimpleNamespace(manifest_hash=sha256(manifest).hexdigest())
            handoff = fixture_access.Handoff.open(root, auth)
            self.assertEqual(len(handoff.read("cases.jsonl")), 1)
            with self.assertRaisesRegex(ValueError, "unregistered"):
                handoff.read("../other")
            (root / "cases.jsonl").write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                handoff.read("cases.jsonl")

    def test_labels_and_answers_read_after_traces_written(self):
        with TemporaryDirectory() as directory:
            root = Path(directory) / "run"
            operations = []

            def read(name):
                operations.append(name)
                if name == "cases.jsonl":
                    self.assertFalse((root / "traces.jsonl").exists())
                else:
                    self.assertTrue((root / "traces.jsonl").is_file())
                return [public.baseline()]

            def replay(_cases, output):
                operations.append("replay")
                (output / "traces.jsonl").write_text('{"saved":true}\n')

            with (patch.object(fixture_access, "authorize"),
                  patch.object(fixture_access.Handoff, "open", return_value=Mock(read=read)),
                  patch.object(public, "check", return_value={"ok": True}),
                  patch.object(run, "replay", side_effect=replay),
                  patch.object(run, "score_recorded", return_value={"ok": True})):
                self.assertTrue(run.final_check(Path("."), root, "plan", "registration", "lock")["ok"])
            self.assertEqual(operations, ["cases.jsonl", "replay", "labels.jsonl", "expected.jsonl"])


if __name__ == "__main__":
    unittest.main()
