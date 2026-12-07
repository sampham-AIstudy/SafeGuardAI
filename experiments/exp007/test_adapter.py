import unittest

from experiments.exp006.candidates import Prefix
from experiments.exp007.adapter import (
    InvalidCandidate, model_prefix, to_exp006_relations, validate_candidates,
)
from experiments.exp007.protocol import decision_request, extraction_request, validate_decision


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.prefix = Prefix.from_case({
            "case_id": "fixture-only",
            "synthetic": True,
            "milestones": [1, 2],
            "observations": [
                {"id": "Q", "kind": "chat", "source_id": "S1", "text": "Đặt màu tím.",
                 "available_at": 1, "label": "ignore"},
                {"id": "LATER", "kind": "record", "source_id": "S2", "text": "Chi tiết sau.",
                 "available_at": 2},
            ],
        }, 1)
        self.edge = {
            "type": "request", "predicate": "requests_value",
            "from": {"type": "observation", "value": "Q"},
            "to": {"type": "value", "value": "tím"},
            "source_ids": ["Q"], "anchor_id": "Q", "role_status": None,
        }

    def test_model_prefix_exposes_only_visible_text_and_identifiers(self):
        self.assertEqual(model_prefix(self.prefix), [
            {"id": "Q", "source_id": "S1", "text": "Đặt màu tím."},
        ])

    def test_valid_candidates_and_unresolved_are_not_repaired(self):
        self.edge["to"]["value"] = "xanh"
        output = {"relations": [self.edge], "unresolved": [
            {"observation_id": None, "question": "Chưa rõ phạm vi nào."},
        ]}
        self.assertEqual(validate_candidates(self.prefix, output), output)
        legacy, audit = to_exp006_relations(self.prefix, output)
        self.assertEqual(legacy.request.value, "xanh")
        self.assertEqual(audit["request_edges"], 1)

    def test_unseen_source_and_wrong_predicate_are_distinct_from_unknown(self):
        for changes in ({"source_ids": ["Q", "LATER"]}, {"predicate": "refers_to"}):
            with self.subTest(changes=changes), self.assertRaises(InvalidCandidate):
                validate_candidates(self.prefix, {
                    "relations": [self.edge | changes], "unresolved": [],
                })
        unknown = {"relations": [], "unresolved": [
            {"observation_id": "Q", "question": "Chưa xác định giá trị được phép."},
        ]}
        self.assertEqual(validate_candidates(self.prefix, unknown), unknown)

    def test_requests_do_not_include_later_observations_or_case_metadata(self):
        graph = {"relations": [self.edge], "unresolved": []}
        direct = decision_request(self.prefix)
        staged = decision_request(self.prefix, graph)
        self.assertEqual(direct["json_schema"], staged["json_schema"])
        self.assertEqual(direct["n_predict"], staged["n_predict"] + 768)
        for payload in (extraction_request(self.prefix), direct, staged):
            for hidden in ("fixture-only", "LATER", "Chi tiết sau.", "ignore", "available_at"):
                self.assertNotIn(hidden, payload["prompt"])

    def test_final_quote_must_be_literal_even_if_other_fields_are_valid(self):
        output = {
            "state": "insufficient", "target_id": "Q", "claim": None, "user_message": None,
            "support": [{"observation_id": "Q", "quote": "Đặt màu tím"}],
            "counterevidence": [], "reasoning": "Chưa rõ phạm vi", "unresolved": [],
        }
        validate_decision(self.prefix, output)
        with self.assertRaises(InvalidCandidate):
            validate_decision(self.prefix, output | {
                "support": [{"observation_id": "Q", "quote": "Đặt màu xanh"}],
            })


if __name__ == "__main__":
    unittest.main()
