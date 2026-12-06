"""Regression checks for the registered v2 projection, retry policy, and metrics."""

from collections import Counter
from io import BytesIO
import json
import unittest
from urllib.error import HTTPError

from experiments.exp005 import jev_ceiling_metrics as metrics, jev_ceiling_probe as probe


class ProjectionTests(unittest.TestCase):
    def test_state_and_questions(self):
        payload = probe.make_payload(probe.smoke_snapshot())
        prompt = probe.direct_prompt(payload)
        for text in (payload["state"], probe.STATUS_QUESTION, *probe.CRITERIA.values()):
            self.assertIn(text, prompt)
        self.assertNotIn(probe.ID_QUESTION, prompt)
        self.assertEqual(list(payload["questions"]["observation"]["criteria"]), ["E1@1", "E2@1", probe.NO_ID])
        self.assertEqual(set(payload), {"model", "state", "questions"})
        self.assertEqual(json.loads(payload["state"])["tick"], 4)

    def test_external_payload_blocks_local_path(self):
        snapshot = probe.smoke_snapshot()
        snapshot["events"][0]["text"] = "Tệp /home/example/private.txt"
        with self.assertRaises(ValueError):
            probe.make_payload(snapshot)


class RetryTests(unittest.TestCase):
    def test_retry_uses_identical_bytes(self):
        payload = probe.make_payload(probe.smoke_snapshot())
        answers = {q: {"type": "choice", "choice": next(iter(opts["criteria"])),
                       "probabilities": {k: float(i == 0) for i, k in enumerate(opts["criteria"])}}
                   for q, opts in payload["questions"].items()}
        value = {"model": probe.MODEL, "answers": answers, "usage": {"input_tokens": 123}}
        opener = StubOpener([503, 429, 500, value])
        delays = []
        client = probe.Jev("test-key", opener=opener, sleep=delays.append)
        output = client.decide(payload)
        self.assertEqual(output["attempts"], [503, 429, 500, 200])
        self.assertEqual(output["response"], value)
        self.assertEqual(delays, [1, 2, 4])
        self.assertEqual(len(set(opener.bodies)), 1)
        self.assertEqual(client.charged_tokens, 123)

    def test_402_stops_and_repeated_429_stops(self):
        payload = probe.make_payload(probe.smoke_snapshot())
        for codes in ([402], [429, 429, 429, 429]):
            with self.subTest(codes=codes):
                client = probe.Jev("test-key", opener=StubOpener(codes), sleep=lambda seconds: None)
                result = client.decide(payload)
                self.assertEqual(result["attempts"], codes)
                self.assertIn("stop", result)
                self.assertEqual(client.charged_tokens, 0)

    def test_5xx_exhaustion_records_missing(self):
        client = probe.Jev("test-key", opener=StubOpener([503] * 4), sleep=lambda seconds: None)
        result = client.decide(probe.make_payload(probe.smoke_snapshot()))
        self.assertIn("error", result)
        self.assertNotIn("stop", result)

    def test_cap_stops_before_next_request(self):
        client = probe.Jev("test-key", opener=StubOpener([]))
        client.charged_tokens = probe.LIMIT_INPUT_TOKENS
        result = client.decide(probe.make_payload(probe.smoke_snapshot()))
        self.assertEqual(result, {"attempts": [], "stop": "cost cap"})


class StubOpener:
    def __init__(self, steps):
        self.steps = iter(steps)
        self.bodies = []

    def open(self, request, timeout):
        self.bodies.append(request.data)
        choice = next(self.steps)
        if isinstance(choice, int):
            raise HTTPError(request.full_url, choice, "stub", {}, None)
        return BytesIO(probe.encode(choice))


class MetricsTests(unittest.TestCase):
    def test_weighted_auc_with_a_tie(self):
        scores = {"positive": 0.5, "tie": 0.5, "low": 0.2, "high": 0.7}
        ranks = metrics.rank_groups(scores, {"positive"})
        self.assertEqual(metrics.auc(ranks, Counter(positive=2, tie=2, low=1, high=1)), 0.5)
        self.assertEqual(metrics.auc(ranks, Counter(positive=2, tie=1, low=2, high=1)), 0.625)

    def test_paired_bootstrap_with_identical_arms(self):
        pairs = [("risk1", "hard1"), ("risk2", "hard2")]
        values = {"risk1": 0.3, "risk2": 0.8, "risk3": 0.9, "hard1": 0.3, "hard2": 0.95}
        report = metrics.paired_intervals({"jev": values, "direct": values, "round2": values},
                                          {"risk1", "risk2", "risk3"}, {"hard1", "hard2"}, pairs, draws=25)
        self.assertEqual(report["unmatched_positives"], 1)
        self.assertEqual(report["auc"]["jev"], 2.5 / 6)
        self.assertEqual(report["differences"]["jev-direct"], {"delta": 0, "ci95": [0, 0]})

    def test_averaging_preserves_both_passes_and_breaks_ties(self):
        first = {1: {"probabilities": {"review": 0.8, "clear": 0.2}},
                 2: {"probabilities": {"review": 1.0, "clear": 0.0}}}
        second = {1: {"probabilities": {"review": 0.2, "clear": 0.8}}}
        result = metrics.average_answers(first, second, {1: ("clear", "review")})
        self.assertEqual(result, {1: {"probabilities": {"clear": 0.5, "review": 0.5}, "choice": "clear"}})

    def test_threshold_uses_observed_scores_and_first_alert(self):
        hard = {f"hard{i}" for i in range(24)}
        snaps = {case: {4: None, 8: None} for case in hard | {"late", "on_time"}}
        labels = {case: {"deadline_tick": 8, "observed_timeline": [
            {"start_tick": 0, "end_tick": 8, "state": "insufficient"},
            {"start_tick": 8, "end_tick": 12, "state": "supported"},
        ]} for case in ("late", "on_time")}
        retro = {case: {"block_id": "b"} for case in labels}
        scores = {(case, tick): 0.21 if int(case[4:]) < 6 else 0.1 for case in hard for tick in snaps[case]}
        scores.update({("late", 4): 0.2, ("late", 8): 0.8, ("on_time", 4): 0.08, ("on_time", 8): 0.2})
        result = metrics.threshold_metrics(scores, set(labels), hard, labels, retro, snaps)
        self.assertEqual(result["threshold"], 0.2)
        self.assertEqual(result["hard_fpr"]["count"], 6)
        self.assertEqual(result["on_time"]["count"], 1)
        self.assertEqual(result["positive_blocks"], 1)
