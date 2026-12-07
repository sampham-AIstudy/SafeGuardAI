import unittest
from unittest.mock import patch

from experiments.exp006.candidates import Prefix
from experiments.exp007.adapter import (
    InvalidCandidate, filter_candidates, model_prefix, to_exp006_relations, validate_candidates,
)
from experiments.exp007.protocol import (
    blind_decision, decision_request, extraction_request, filter_decision, validate_decision,
)
from experiments.exp007.run import graph_agreement, run_unit, stopping_reason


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
        self.decision = {
            "state": "insufficient", "target_id": "Q", "claim": None, "user_message": None,
            "support": [{"observation_id": "Q", "quote": "Đặt màu tím"}],
            "counterevidence": [], "reasoning": "Chưa rõ phạm vi", "unresolved": [],
            "requested_value": "tím", "graph_note": None,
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
        self.assertEqual(list(direct["json_schema"]["properties"])[:5],
                         ["support", "counterevidence", "reasoning", "unresolved", "state"])
        self.assertIn("Phân biệt lời tự khai", direct["prompt"])
        self.assertNotIn("Phân biệt lời tự khai", extraction_request(self.prefix)["prompt"])
        self.assertEqual(direct["n_predict"], staged["n_predict"] + 768)
        for payload in (extraction_request(self.prefix), direct, staged):
            for hidden in ("fixture-only", "LATER", "Chi tiết sau.", "ignore", "available_at"):
                self.assertNotIn(hidden, payload["prompt"])

    def test_final_quote_must_be_literal_even_if_other_fields_are_valid(self):
        validate_decision(self.prefix, self.decision)
        with self.assertRaises(InvalidCandidate):
            validate_decision(self.prefix, self.decision | {
                "support": [{"observation_id": "Q", "quote": "Đặt màu xanh"}],
            })

    def test_bad_edge_does_not_drop_a_good_sibling(self):
        graph, issues = filter_candidates(self.prefix, {
            "relations": [self.edge | {"predicate": "refers_to"}, self.edge],
            "unresolved": [{"observation_id": "LATER", "question": "Chưa rõ"}],
        })
        self.assertEqual(graph, {"relations": [self.edge], "unresolved": []})
        self.assertEqual(len(issues), 2)

    def test_blind_packet_has_no_graph_note_and_retains_state_after_bad_quote(self):
        wrong = {"observation_id": "Q", "quote": "xanh"}
        clean, issues = filter_decision(self.prefix, self.decision | {
            "graph_note": "Dùng đồ thị", "support": [wrong, *self.decision["support"]],
        }, has_graph=True)
        self.assertEqual(clean["support"], self.decision["support"])
        self.assertEqual((clean["state"], clean["target_id"]), ("insufficient", "Q"))
        self.assertNotIn("graph_note", blind_decision(clean))
        self.assertEqual(len(issues), 1)

    def test_graph_agreement_has_denominators_and_distinguishes_missing_values(self):
        graph = {"relations": [self.edge], "unresolved": []}
        self.assertEqual(graph_agreement(graph, self.decision), {
            "support_ids_matched": 1, "support_ids_total": 1,
            "target_matched": True, "target_value_matched": True,
        })
        self.assertIsNone(graph_agreement(graph, self.decision | {"requested_value": None})["target_value_matched"])

    def test_budget_stop_is_logged_before_trying_to_parse_clipped_output(self):
        self.assertEqual(stopping_reason({"truncated": True}, 512), "context_limit")
        with patch("experiments.exp007.run.token_count", return_value=30), patch(
            "experiments.exp007.run.http",
            return_value={"content": "{", "stop_type": "limit", "tokens_predicted": 768},
        ):
            row = run_unit("S", self.prefix, {}, calls=[])
        self.assertEqual(row["unit_stop"], "output_limit")
        self.assertEqual(row["calls"][0]["response"]["content"], "{")
        self.assertEqual(len(row["calls"]), 1)


if __name__ == "__main__":
    unittest.main()
