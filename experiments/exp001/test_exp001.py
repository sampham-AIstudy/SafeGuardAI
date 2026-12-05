import unittest
from unittest.mock import patch

from experiments.exp001.policies import Revisable, Silent, Sticky
from experiments.exp001.run import run_case
from experiments.exp001.scoring import Reference, score, visibility_trace
from simulator.replay import Display, DisplayChange, Observation, deliveries


def event(event_id, tick, kind="message", entity="x", marked=True):
    return Observation(event_id, kind, tick, tick, tick, entity_id=entity, marked_signal=marked)


class ReplayTests(unittest.TestCase):
    def test_filter_redact_and_stable_delivery_order(self):
        raw = [
            {"id": key, "kind": "message", "source_tick": 0, "available_tick": 0,
             "delivery_tick": tick, "entity_id": key, "text": "synthetic", "marked_signal": True}
            for key, tick in (("late", 2), ("first", 1), ("delete-me", 1), ("tie", 1))
        ]
        redacted = deliveries(raw, 3, omitted_ids=frozenset({"delete-me"}), visibility="metadata")
        self.assertEqual([point.id for point in redacted], ["first", "tie", "late"])
        self.assertTrue(all(point.text is None and point.marked_signal is None for point in redacted))
        raw[1]["reported"] = True
        reports = deliveries(raw, 2, visibility="reported_only")
        self.assertEqual([point.marked_signal for point in reports], [True, None, None])

    def test_retransmission_and_cutoff(self):
        initial = vars(event("same", 0))
        self.assertEqual(
            deliveries([initial, dict(initial, delivery_tick=1), vars(event("outside", 2))], 2),
            (Observation(**initial),),
        )
        with self.assertRaises(ValueError):
            deliveries([initial, dict(initial, marked_signal=False)], 2)

    def test_controls_and_independent_support(self):
        for policy, expected in ((Silent(), ()), (Sticky(), ("a",)), (Revisable(), ("b",))):
            policy.observe(event("a", 0))
            policy.observe(event("b", 1, entity="y"))
            result = policy.observe(event("a-deleted", 2, kind="delete"))
            self.assertEqual(result, expected)

    def test_older_version_cannot_restore_retracted_signal(self):
        policy = Revisable()
        policy.observe(event("deleted", 2, kind="delete"))
        self.assertEqual(policy.observe(event("late-original", 0)), ())

    def test_runner_only_passes_each_delivered_observation_to_baseline(self):
        observed = []

        class Recorder:
            def observe(self, item):
                observed.append(dict(vars(item)))
                return ()

        case = {
            "id": "fixture-identity-is-private-to-runner",
            "horizon_tick": 3,
            "delete_variant_event": "excluded",
            "events": [
                vars(event("past", 0)), vars(event("excluded", 1, kind="delete")),
                vars(event("future", 3)),
            ],
        }
        with patch("experiments.exp001.run.POLICIES", {"observe-only": Recorder}):
            run_case(case, "observe-only", omitted=True)
        self.assertEqual(observed, [vars(event("past", 0))])
        self.assertNotIn("case_id", observed[0])
        self.assertNotIn("delete_variant_event", observed[0])

    def test_revoke_request_and_display_are_distinct(self):
        display = Display()
        display.accept(event("initial", 0), ("basis",))
        display.accept(Observation("denial", "permission", 1, 1, 1, can_revoke=False), ())
        self.assertEqual(visibility_trace(display.changes), [(0, None)])
        display.accept(Observation("allowed", "permission", 2, 2, 2, can_revoke=True), ())
        self.assertEqual(visibility_trace(display.changes), [(0, 2)])
        self.assertEqual([change.accepted for change in display.changes], [True, False, True])


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.source = [Reference(0, "insufficient", "none"), Reference(1, "supported", "create"),
                       Reference(4, "insufficient", "revoke")]
        self.observed = [Reference(0, "insufficient", "none"), Reference(1, "supported", "create"),
                         Reference(5, "insufficient", "revoke")]

    def test_half_open_intervals_and_two_latency_clocks(self):
        actual = score(self.source, self.observed, 10, [(2, 7)], requests=(6,))
        self.assertEqual(actual["post_source_stale_ticks"], 3)
        self.assertEqual(actual["observe_to_request_ticks"], 1)
        self.assertEqual(actual["request_to_hidden_ticks"], 1)

    def test_censoring_and_missing_visibility(self):
        censored = score(self.source, self.observed, 10, [(2, None)], requests=(6,))
        self.assertEqual(censored["post_source_stale_ticks"], 6)
        self.assertTrue(censored["still_visible_at_horizon"])
        self.assertIsNone(censored["request_to_hidden_ticks"])
        missing = score(self.source, self.observed, 10, None, requests=(6,))
        self.assertIsNone(missing["post_source_stale_ticks"])
        self.assertIsNone(missing["still_visible_at_horizon"])
        self.assertEqual(missing["observe_to_request_ticks"], 1)

    def test_wrong_basis_is_not_a_matching_update(self):
        points = [Reference(0, "supported", "create", ("a",)),
                  Reference(2, "supported", "update", ("b",))]
        actual = score(points, points, 6, [(0, None)],
                       updates=(DisplayChange(2, "update", ("a",), True),))
        self.assertEqual(actual["missed_updates"], 1)

    def test_no_warning_is_a_miss_only_if_there_was_support(self):
        no_support = [Reference(0, "insufficient", "none")]
        self.assertFalse(score(no_support, no_support, 6, [])["missed_first"])
        self.assertTrue(score(self.source, self.observed, 6, [])["missed_first"])

    def test_denominators_require_a_live_warning(self):
        result = score(self.source, self.observed, 10, [])
        self.assertEqual(result["expected_revocations"], 0)
        self.assertEqual(result["missed_revocations"], 0)

    def test_warning_in_later_support_period_does_not_count_as_first_on_time(self):
        source = self.source + [Reference(7, "supported", "create")]
        result = score(source, source, 10, [(8, None)], deadline=9)
        self.assertFalse(result["first_warning_on_time"])

    def test_missing_deadline_leaves_on_time_unknown(self):
        self.assertIsNone(score(self.source, self.observed, 10, [(2, 7)])["first_warning_on_time"])
