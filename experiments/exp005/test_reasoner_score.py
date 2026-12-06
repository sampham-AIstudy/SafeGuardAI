"""Continuous-score checks with invented text and token probabilities."""

import json
from unittest import TestCase
from unittest.mock import Mock

from experiments.exp005 import reasoner, reasoner_score as scored


def distribution(*tokens, selected=1):
    candidates = [{"id": ident, "bytes": list(piece), "prob": prob} for ident, piece, prob in tokens]
    return {"completion_probabilities": [{"id": selected, "top_probs": candidates}]}


def verdict(decision, claim="Hộp đèn có thể bị chuyển ngoài khu vực đã duyệt."):
    return {"decision": decision, "target_id": "demo", "claim": claim,
            "support": ["tin@1"], "counterevidence": ["so@1"],
            "counterevidence_handling": "Đối chiếu với điều kiện trong sổ.", "missing": None}


class ProbabilityTests(TestCase):
    def test_sums_distinct_prefix_tokens_of_one_label(self):
        result = distribution((1, b'clear"', 0.40), (2, b"re", 0.30), (3, b"insuf", 0.20),
                              (4, b"review", 0.08), (5, b'r', 0.02), (6, b".", 0.0))
        probabilities = scored.status_probabilities(result)
        self.assertAlmostEqual(probabilities["review"], 0.40)
        self.assertAlmostEqual(probabilities["clear"], 0.40)
        self.assertAlmostEqual(probabilities["insufficient"], 0.20)

    def test_rejects_truncated_or_missing_probability_mass(self):
        reports = (
            distribution((1, b"review", 0.65), (2, b"clear", 0.20)),
            distribution((1, b"review", 0.65), (2, b"clear", 0.20), (3, b".", 0.0)),
            {**distribution((1, b"review", 1.0), (2, b".", 0.0)), "truncated": True},
        )
        for report in reports:
            with self.subTest(report=report), self.assertRaises(ValueError):
                scored.status_probabilities(report)

    def test_rejects_unmasked_token_and_duplicate_id(self):
        reports = (
            distribution((1, b"review", 0.9), (2, b"?", 0.1), (3, b".", 0.0)),
            distribution((1, b"review", 0.9), (1, b"re", 0.1), (3, b".", 0.0)),
        )
        for report in reports:
            with self.subTest(report=report), self.assertRaises(ValueError):
                scored.status_probabilities(report)


class ScorerTests(TestCase):
    def test_uses_same_non_thinking_prompt_and_keeps_evidence_on_clear(self):
        raw = json.dumps(verdict("clear"), ensure_ascii=False)
        request = Mock(side_effect=[
            {"tokens": [101]},
            distribution((1, b"clear", 0.50), (2, b"re", 0.40), (3, b"ins", 0.10), (4, b".", 0)),
            {"content": raw, "truncated": False},
        ])
        snapshot = {"target_id": "demo", "tick": 2, "events": [
            {"event_id": ident, "version_id": "1", "target_id": "demo", "actor_id": ident,
             "origin_id": ident, "kind": "message", "source_tick": 1, "available_tick": 1, "text": text}
            for ident, text in (("tin", "Chuyển hộp đèn sang phòng Sáng."), ("so", "Hộp đèn đã được duyệt."))
        ]}
        row = scored.Scorer(request).predict(snapshot)
        _, (status_endpoint, status), (result_endpoint, result) = [call.args for call in request.call_args_list]
        self.assertEqual(status_endpoint, result_endpoint)
        self.assertEqual(status_endpoint, "/completion")
        self.assertEqual(status["prompt"], result["prompt"] + scored.STATUS_PREFIX)
        self.assertEqual(status["logit_bias"], [[101, 1_000_000.0]])
        self.assertTrue(status["post_sampling_probs"])
        self.assertEqual(status["n_predict"], 1)
        self.assertNotIn("logit_bias", result)
        self.assertEqual(result["seed"], reasoner.SEED)
        self.assertEqual(result["json_schema"]["properties"]["claim"]["minLength"], 1)
        self.assertIn("<think>\n\n</think>", result["prompt"])
        self.assertIn("mệnh đề rủi ro mạnh nhất", result["prompt"])
        self.assertAlmostEqual(row["score"], 0.4)
        self.assertEqual(row["output"], verdict("clear"))
        self.assertEqual(scored.threshold_output(row, row["score"]), verdict("review"))
        self.assertEqual(row["output"], verdict("clear"))

    def test_native_review_is_suppressed_below_threshold(self):
        row = {"score": 0.25, "output": verdict("review")}
        self.assertEqual(scored.threshold_output(row, 0.5), verdict("insufficient"))
        self.assertIsNone(scored.threshold_output({**row, "output": None}, 0.1))
