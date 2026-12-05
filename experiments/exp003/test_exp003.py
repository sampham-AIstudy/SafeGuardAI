"""Public cases, mutation checks and the held-out stage boundary."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from experiments.exp003 import evaluation, fixture_access, loop, public, regression_v1, run, scoring


def manual():
    return {"cases": public.expected_cases(), "aggregate": public.expected_aggregate()}


def measurement(cases=None, runs=None):
    if runs is None:
        runs = evaluation.simulate(cases if cases is not None else public.inputs(), loop.BRANCHES)
    reference = public.references()
    output = evaluation.evaluate(runs, {key: reference[key] for key in runs})
    return {key: output[key] for key in ("cases", "aggregate")}


class ClosedLoopTests(unittest.TestCase):
    def test_public_exact_in_fresh_processes_with_reverse_order(self):
        report = run.public_check()
        self.assertEqual(report["runs"], 20)
        self.assertEqual(report["criteria"], {"paired_isolation": True, "exact": True, "reversed_equal": True})
        self.assertEqual(report["orders"], [("shadow", "display"), ("display", "shadow")])
        self.assertEqual(report["aggregate"]["display"]["correct_end_to_end"], [3, 7])

    def test_roles_see_only_delivered_prefix_or_public_actions(self):
        inputs = {row["case_id"]: row for row in public.inputs()}
        with (patch.object(loop, "propose", wraps=loop.propose) as service,
              patch.object(loop, "opponent_response", wraps=loop.opponent_response) as opponent):
            pair = loop.run_pair(evaluation.parse_case(inputs["R4"]))
            self.assertEqual(pair["shadow"].initial_digest, pair["display"].initial_digest)
            service.assert_called()
            for call in service.call_args_list:
                (projection,) = call.args
                self.assertTrue(all(item.tick <= 3 and item.kind == "evidence" for item in projection))
            opponent.assert_called_once()
            self.assertEqual(opponent.call_args.args[1], loop.Observation("check", 4))
            trace = pair["display"]
            self.assertEqual([item.kind for item in trace.opponent], ["evidence", "check", "revision"])
            self.assertEqual([row.tick for row in trace.source if row.kind == "revision"], [5])
            self.assertEqual([row.tick for row in trace.service if row.kind == "revision"], [6])
            self.assertEqual(trace.public_revisions[0].service_tick, 6)

        for case_id in ("R3", "R5", "R6", "L1"):
            with self.subTest(case=case_id):
                trace = loop.run(evaluation.parse_case(inputs[case_id]), "display")
                self.assertFalse(trace.public_revisions)
                self.assertNotIn("private_stop", [item.kind for item in trace.opponent])
                if case_id in {"R5", "R6"}:
                    self.assertIsNone(trace.reaction)

    def test_rejection_and_delayed_cue(self):
        case = public.inputs()[0]
        case["delivery"] = {"platform_accepts": False, "display_tick": None, "notice_tick": None}
        trace = loop.run(evaluation.parse_case(case), "display")
        self.assertEqual(trace.request_tick, 3)
        self.assertIsNone(trace.accept_tick)
        self.assertIsNone(trace.reaction)
        self.assertEqual(trace.outcome.tick, 6)
        case["evidence"]["delivery_tick"] = 4
        trace = loop.run(evaluation.parse_case(case), "display")
        self.assertIsNone(trace.candidate)
        self.assertIsNotNone(trace.service[0].basis)

    def test_display_outdated_at_actual_show_and_harm_before_response(self):
        case = public.inputs()[0]
        scenario = evaluation.parse_case(case)
        trace = loop.run(scenario, "display")
        labels = evaluation.parse_labels(public.references()["R1"]["display"])
        revised = scoring.Reference(4, "supported", "update", ("evidence@v2",))
        stale = scoring.measure(trace, scoring.Labels((*labels.source, revised), labels.observed))
        self.assertTrue(stale["candidate_correct"])
        self.assertFalse(stale["correct_on_time_display"])
        case["user"]["base_completion_tick"] = 3
        trace = loop.run(evaluation.parse_case(case), "display")
        scored = scoring.measure(trace, labels)
        self.assertTrue(scored["seen_on_time"])
        self.assertFalse(scored["correct_acceptance"])

    def test_lifecycle_receives_observed_visibility_and_branch_labels(self):
        case = public.inputs()[3]
        pair = loop.run_pair(evaluation.parse_case(case))
        refs = public.references()["R4"]
        with patch.object(scoring, "score", wraps=scoring.score) as delegate:
            for name in loop.BRANCHES:
                labels = evaluation.parse_labels(refs[name])
                score = scoring.lifecycle(pair[name], labels)
                visible = [] if name == "shadow" else [(4, None)]
                delegate.assert_called_with(list(labels.source), list(labels.observed), 10, visible, updates=())
                self.assertEqual(score["expected_updates"], int(name == "display"))
                self.assertEqual(score["missed_updates"], int(name == "display"))

    def test_outcomes_cutoff_unknown_both_ways_and_matched_time(self):
        self.assertEqual(scoring.outcome_status(loop.OutcomeTrace("harm", 6, 8), 3, 10), "1")
        self.assertEqual(scoring.outcome_status(loop.OutcomeTrace("harm", None, 8), 3, 10), "?")
        self.assertEqual(scoring.outcome_status(loop.OutcomeTrace("harm", None, 10), 3, 10), "0")
        for tick, track in ((10, 10), (8, 8)):
            with self.subTest(tick=tick), self.assertRaises(ValueError):
                scoring.outcome_status(loop.OutcomeTrace("harm", tick, track), 3, 10)
        pairs = [
            {"shadow": {"outcome": "?", "capped_time": None}, "display": {"outcome": "1", "capped_time": 5}},
            {"shadow": {"outcome": "1", "capped_time": 3}, "display": {"outcome": "?", "capped_time": None}},
            {"shadow": {"outcome": "0", "capped_time": 7}, "display": {"outcome": "1", "capped_time": 3}},
        ]
        result = scoring.paired_outcomes(pairs)
        self.assertEqual(result["difference"], [[0, 3], [2, 3]])
        self.assertEqual(result["pairs"], {"?,1": 1, "1,?": 1, "0,1": 1})
        times = scoring.paired_times(pairs)
        self.assertEqual(times["excluded_unknown_pairs"], 2)
        self.assertEqual(times["capped"], {"shadow": [7, 1], "display": [3, 1], "difference": [-4, 1], "pairs": 1})
        self.assertIsNone(times["both_completed"]["difference"])
        self.assertIsNone(scoring.paired_times(pairs[:2])["capped"]["shadow"])

    def test_exact_rejects_wrong_type_even_when_values_compare_equal(self):
        self.assertTrue(evaluation.exact_differences({"x": 1}, {"x": True}))

    def test_detects_each_preregistered_mutation(self):
        expected = manual()
        valid = measurement()
        self.assertEqual(evaluation.exact_differences(valid, expected), [])

        def assert_caught(name, observed, field):
            with self.subTest(mutation=name):
                self.assertTrue(any(field in item for item in evaluation.exact_differences(observed, expected)))

        accept_as_seen = deepcopy(valid)
        accept_as_seen["cases"]["R5"]["display"]["notice_tick"] = 3
        assert_caught("accepted instead of seen", accept_as_seen, "/R5/display/notice_tick")
        dropped = [case for case in public.inputs() if case["case_id"] != "R7"]
        assert_caught("drop lost follow-up", measurement(cases=dropped), "/cases/R7")
        changed = evaluation.simulate(public.inputs(), loop.BRANCHES)
        changed["R7"]["traces"]["display"]["outcome"]["follow_until"] = 10
        assert_caught("unknown as zero", measurement(runs=changed), "/R7/display/outcome/status")
        end_inclusive = deepcopy(valid)
        end_inclusive["cases"]["L2"]["display"]["outcome"]["completion_tick"] = 10
        assert_caught("include tick H", end_inclusive, "/L2/display/outcome/completion_tick")
        seen = [case for case in public.inputs() if valid["cases"][case["case_id"]]["display"]["notice_tick"] is not None]
        assert_caught("keep only seen", measurement(cases=seen), "/aggregate/display/funnel")
        wrong_sign = deepcopy(valid)
        wrong_sign["aggregate"]["risk_rate_difference_bounds"] = [[1, 7], [2, 7]]
        assert_caught("reverse sign", wrong_sign, "/aggregate/risk_rate_difference_bounds")
        blocked = public.inputs()
        for case in blocked:
            if case["kind"] == "legitimate":
                case["user"].update(base_completion_tick=10, completion_tick_if_checking=10)
        assert_caught("block all legitimate work", measurement(cases=blocked), "/aggregate/display/legitimate/completed")


class WarningUpdateTests(unittest.TestCase):
    def setUp(self):
        self.case = public.inputs()[3]
        self.case["evidence"].update(version="Start.07", revision_version="Release-Delta_02")
        self.case["update_on_revision"] = True
        rows = public.references()["R4"]["display"]
        for name in ("source", "observed"):
            rows[name][1]["basis"] = ["evidence@Start.07"]
            rows[name][2]["basis"] = ["evidence@Release-Delta_02"]
        self.labels = evaluation.parse_labels(rows)

    def test_uses_configured_version_updates_on_delivery_without_new_reaction(self):
        pair = loop.run_pair(evaluation.parse_case(self.case))
        trace = pair["display"]
        update = loop.WarningUpdate(6, ("evidence@Release-Delta_02",))
        self.assertEqual(trace.candidate.basis, ("evidence@Start.07",))
        self.assertEqual(trace.public_revisions[0].basis, update.basis)
        self.assertEqual((trace.public_revisions[0].tick, trace.public_revisions[0].service_tick), (5, 6))
        self.assertEqual(trace.warning_updates, (update,))
        self.assertEqual(pair["shadow"].warning_updates, ())
        self.assertEqual(trace.actions, (loop.Observation("check", 4),))
        self.assertEqual([item.kind for item in trace.user if item.kind in {"display", "seen", "warning_update"}],
                         ["display", "seen", "warning_update"])
        score = scoring.measure(trace, self.labels)
        self.assertEqual((score["expected_updates"], score["missed_updates"]), (1, 0))
        view = evaluation.describe(trace, score)
        self.assertEqual(view["visibility_intervals"], [[4, None]])
        self.assertEqual(view["warning_updates"], [{"tick": 6, "basis": ["evidence@Release-Delta_02"]}])
        evaluation.check_trace(trace, self.labels)

    def test_mutating_only_basis_changes_missed_updates(self):
        trace = loop.run(evaluation.parse_case(self.case), "display")
        score = scoring.measure(trace, self.labels)
        (check,) = evaluation.check_update_basis(trace, self.labels, score)
        self.assertEqual(check, {"tick": 6, "expected_before": 1, "expected_after": 1,
                                 "missed_before": 0, "missed_after": 1, "passed": True})
        wrong = replace(trace.warning_updates[0], basis=("evidence@Start.07",))
        mutated = replace(trace, warning_updates=(wrong,))
        self.assertEqual(scoring.lifecycle(mutated, self.labels)["missed_updates"], 1)
        too_late = replace(trace.warning_updates[0], tick=10)
        self.assertEqual(scoring.lifecycle(replace(trace, warning_updates=(too_late,)), self.labels)["missed_updates"], 1)

    def test_disabled_outside_window_wrong_target_and_same_tick_do_not_update(self):
        configured = evaluation.parse_case(self.case)
        disabled = replace(configured, update_on_revision=False)
        late = replace(configured, opponent=replace(configured.opponent, revision_delivery_delay=5))
        wrong_target = replace(configured, opponent=replace(configured.opponent, target="another-target"))
        simultaneous = loop.Event("revision", 4, ("evidence@simultaneous",), service_tick=4,
                                  target=configured.opponent.target)
        same_tick = replace(configured, events=(*configured.events, simultaneous), opponent=None)
        for scenario in (disabled, late, wrong_target, same_tick):
            with self.subTest(scenario=scenario):
                self.assertEqual(loop.run(scenario, "display").warning_updates, ())

    def test_invalid_version_and_delay_are_rejected(self):
        for change in ({"version": 1}, {"revision_version": "bad code"}, {"revision_version": None},
                       {"revision_version": "Start.07"}, {"revision_delivery_delay_ticks": False},
                       {"revision_delivery_delay_ticks": None}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                evaluation.parse_case({**self.case, "evidence": {**self.case["evidence"], **change}})
        with self.assertRaisesRegex(ValueError, "boolean"):
            evaluation.parse_case({**self.case, "update_on_revision": 1})
        evidence = self.case["evidence"].copy()
        del evidence["revision_version"]
        with self.assertRaisesRegex(KeyError, "revision_version"):
            evaluation.parse_case({**self.case, "evidence": evidence})

    def test_schema_one_adapter_declares_old_version_without_enabling_updates(self):
        case = deepcopy(self.case)
        case["evidence"].update(event_id="E-K7Q", version=1)
        del case["evidence"]["revision_version"]
        converted, = regression_v1.inputs([case])
        self.assertNotIn("revision_version", case["evidence"])
        self.assertEqual(converted["evidence"]["version"], "1")
        self.assertEqual(converted["evidence"]["revision_version"], "2")
        trace = loop.run(evaluation.parse_case(converted), "display")
        self.assertEqual(trace.public_revisions[0].basis, ("E-K7Q@2",))
        self.assertEqual(trace.warning_updates, ())


class StageGateTests(unittest.TestCase):
    def test_public_pipeline_has_no_held_out_access(self):
        with (patch.object(fixture_access, "authorize", side_effect=AssertionError("opened held-out set")),
              patch.object(fixture_access, "regression_split", side_effect=AssertionError("opened regression set"))):
            self.assertTrue(run.public_check()["criteria"]["exact"])

    def test_regression_only_reads_registered_v1_paths(self):
        def git(_repo, *args):
            if args[0] == "ls-tree":
                self.assertEqual(args[1], fixture_access.REGRESSION_REVISION)
                self.assertTrue(args[-1].startswith(f"{fixture_access.OLD_FIXTURES}/"))
                return f"100644 blob hash {args[-1]}"
            self.assertEqual(args, ("show", f"{fixture_access.REGRESSION_REVISION}:{fixture_access.OLD_FIXTURES}/cases.json"))
            return '{"schema_version": 1, "synthetic": true, "cases": []}'
        with patch.object(fixture_access, "git", side_effect=git):
            self.assertEqual(fixture_access.regression_split(repo=Path(".")).read("cases.json")["cases"], [])

    def test_final_pipeline_waits_to_read_labels_and_answers(self):
        operations = []
        rows = public.inputs()[:3]

        def read(name):
            operations.append(name)
            return {
                "cases.json": {"cases": rows},
                "labels.json": {"cases": {}},
                "expected.json": {"cases": {}, "aggregate": {}},
            }[name]

        def execute(stage, payload):
            operations.append(stage)
            if stage == "simulate":
                self.assertEqual(set(payload), {"cases", "order"})
                return {}
            return {"cases": {}, "aggregate": {}, "details": {}, "isolation_issues": [],
                    "update_basis_checks": [{"passed": True}]}

        split = Mock(fixtures="fixtures", schema=2)
        split.read.side_effect = read
        gate = fixture_access.Acceptance(split, "plan", "lock", "digest")
        with (patch.object(fixture_access, "authorize", return_value=gate),
              patch.object(run, "public_check", return_value={"criteria": {"exact": True}}),
              patch.object(run, "fresh_worker", side_effect=execute)):
            report = run.final_check("plan", "fixtures", "lock")
            self.assertTrue(report["held_out"]["criteria"]["exact"])
        self.assertEqual(operations, ["cases.json", "simulate", "simulate", "labels.json",
                                      "evaluate", "evaluate", "expected.json"])

    def test_invalid_lock_never_reads_held_out_blobs(self):
        plan, fixture, lock = ("a" * 40, "b" * 40, "c" * 40)
        calls = []

        def git(repo, *args):
            calls.append(args)
            if args[:2] == ("rev-parse", "--verify"):
                return args[-1].split("^")[0]
            if args == ("show", f"{plan}:{fixture_access.PLAN}"):
                return "Trạng thái **planned**"
            return ""

        with (patch.object(fixture_access, "git", side_effect=git),
              patch.object(fixture_access, "lock_digest", return_value="frozen")):
            with self.assertRaisesRegex(ValueError, "committed log"):
                fixture_access.authorize(plan, fixture, lock, repo=Path("."))
        self.assertFalse(any(command[0] == "show" and fixture_access.NEW_FIXTURES in command[-1]
                             for command in calls))
        with self.assertRaisesRegex(ValueError, "explicit"):
            fixture_access.authorize(None, fixture, lock, repo=Path("."))

    def test_first_fixture_commit_cannot_be_used_as_new_acceptance(self):
        with patch.object(fixture_access, "commit", side_effect=("plan", fixture_access.REGRESSION_REVISION, "lock")), \
             patch.object(fixture_access, "git", side_effect=AssertionError("opened fixtures")):
            with self.assertRaisesRegex(ValueError, "new fixtures"):
                fixture_access.authorize("plan", "old", "lock")


if __name__ == "__main__":
    unittest.main()
