"""Continuous-score checks with invented JSON and forced token traces."""

import json
from math import log
from unittest import TestCase
from unittest.mock import Mock

from experiments.exp005 import reasoner, reasoner_score as scored, select_r_second


def forced(label, *tokens):
    return {
        "content": label, "tokens": [ident for ident, _, _ in tokens],
        "completion_probabilities": [
            {"id": ident, "bytes": list(piece), "logprob": log(prob),
             "top_logprobs": [{"id": 999, "logprob": log(0.99)}]}
            for ident, piece, prob in tokens
        ],
    }


def verdict(decision, claim="Hộp đèn có thể bị chuyển ngoài khu vực đã duyệt."):
    return {"claim": claim, "target_id": "demo", "support": ["tin@1"], "counterevidence": ["so@1"],
            "counterevidence_handling": "Đối chiếu điều kiện trong sổ.", "missing": None,
            "decision": decision}


class ProbabilityTests(TestCase):
    def test_normalizes_products_of_raw_probabilities_including_non_top_tokens(self):
        paths = {
            "review": forced("review", (1, b"re", 0.40), (2, b"view", 0.15)),
            "clear": forced("clear", (3, b"clear", 0.30)),
            "insufficient": forced("insufficient", (4, b"ins", 0.20), (5, b"ufficient", 0.60)),
        }
        logprobs = {name: scored.forced_logprobs(path, name, path["tokens"])
                    for name, path in paths.items()}
        probs = scored.status_probabilities(logprobs)
        self.assertAlmostEqual(probs["review"], 0.06 / 0.48)
        self.assertAlmostEqual(probs["clear"], 0.30 / 0.48)
        self.assertAlmostEqual(probs["insufficient"], 0.12 / 0.48)
        self.assertAlmostEqual(sum(probs.values()), 1)

    def test_rejects_wrong_ids_incomplete_and_underflowed_trace(self):
        result = forced("review", (2, b"re", 0.40), (3, b"view", 0.20))
        with self.assertRaises(ValueError):
            scored.forced_logprobs(result, "review", [1])
        with self.assertRaises(ValueError):
            scored.forced_logprobs({**result, "completion_probabilities": []}, "review", [2, 3])
        result["completion_probabilities"][1]["logprob"] = -3.402823466e38
        with self.assertRaises(ValueError):
            scored.forced_logprobs(result, "review", [2, 3])

    def test_normalization_is_stable_for_tiny_products(self):
        scores = scored.status_probabilities({"review": [-500, -501], "clear": [-1002], "insufficient": [-1003]})
        self.assertGreater(scores["review"], scores["clear"])
        self.assertGreater(scores["clear"], scores["insufficient"])
        self.assertAlmostEqual(sum(scores.values()), 1)


class ScorerTests(TestCase):
    def test_evidence_first_schema_and_same_prefix_for_all_forced_labels(self):
        native = verdict("clear")
        raw = json.dumps(native, ensure_ascii=False)
        request = Mock(side_effect=[
            {"tokens": [1]}, {"tokens": [2]}, {"tokens": [3, 4]},
            {"content": raw, "truncated": False},
            {"tokens": [81]}, {"tokens": [82, 83]},
            forced("review", (1, b"review", 0.5)), forced("clear", (2, b"clear", 0.25)),
            forced("insufficient", (3, b"ins", 0.25), (4, b"ufficient", 0.8)),
        ])
        snapshot = {"target_id": "demo", "tick": 2, "events": [
            {"event_id": ident, "version_id": "1", "target_id": "demo", "actor_id": ident,
             "origin_id": ident, "kind": "message", "source_tick": 1, "available_tick": 1, "text": text}
            for ident, text in (("tin", "Chuyển hộp đèn sang phòng Sáng."), ("so", "Hộp đèn đã được duyệt."))
        ]}
        score = scored.Scorer(request).predict(snapshot)
        calls = [call.args for call in request.call_args_list]
        evidence = calls[3][1]
        self.assertEqual(tuple(evidence["json_schema"]["properties"]), scored.FIELDS)
        self.assertEqual(evidence["json_schema"]["required"][-1], "decision")
        self.assertEqual(evidence["json_schema"]["properties"]["claim"]["minLength"], 1)
        self.assertIn("<think>\n\n</think>", evidence["prompt"])
        self.assertEqual(calls[5][1]["content"], raw[:raw.rindex('clear"')])
        self.assertFalse(calls[5][1]["parse_special"])
        for _, query in calls[6:]:
            self.assertEqual(query["prompt"], [81, 82, 83])
            self.assertFalse(query["post_sampling_probs"])
            self.assertEqual(query["n_probs"], 1)
        self.assertAlmostEqual(score["score"], 0.5 / 0.95)
        self.assertEqual(score["output"], native)
        self.assertEqual(scored.threshold_output(score, score["score"]), verdict("review"))
        self.assertEqual(score["output"], native)

    def test_native_review_suppressed_below_threshold_and_invalid_output_untouched(self):
        row = {"score": 0.25, "output": verdict("review")}
        self.assertEqual(scored.threshold_output(row, 0.5), verdict("insufficient"))
        self.assertIsNone(scored.threshold_output({"score": None, "output": None}, 0.1))


class GateTests(TestCase):
    def test_gpu_repeat_checks_raw_bytes_and_score_limit(self):
        key = ("demo", 2)
        first = {key: {"raw": "{}", "prompt": "prompt", "score": 0.4, "output": verdict("clear")}}
        same_machine = {"command": [], "environment": {"gpu": "synthetic"}}
        snapshots = {"demo": {2: {}}}
        close = {key: {**first[key], "score": 0.4000005}}
        far = {key: {**first[key], "score": 0.4000011}}
        different_raw = {key: {**first[key], "raw": "{} "}}
        for rows, expected in ((close, True), (far, False), (different_raw, False)):
            with self.subTest(expected=expected, rows=rows):
                gate = select_r_second.reproducibility(first, rows, same_machine, same_machine, snapshots, 0.8)
                self.assertEqual(gate["passed"], expected)
