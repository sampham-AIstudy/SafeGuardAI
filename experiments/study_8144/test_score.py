import unittest

from .score import evaluate
from .score_components import evaluate as evaluate_components


CLAIM = {"claim_id": "x", "statement": "The field was 10."}
IDS = ["prior.v1", "current.v2", "alternative.v1", "near.v1"]


class ClaimScoring(unittest.TestCase):
    def data(self, expected="contradicted", accepted=(("current.v2",), ("alternative.v1",))):
        key = dict(case_id="smoke", event_id="after")
        inputs = [dict(key, claims=[CLAIM], available_source_ids=IDS)]
        gold = [dict(key, available_source_ids=IDS, claims=[dict(claim_id="x", status=expected,
                    dimension="technical", source_sets=accepted)])]
        row = dict(key, available_source_ids=IDS, association_viewed_ids=[], retrieval_rounds=[],
                   claims=[dict(CLAIM, status=expected, evidence_ids=[], counterevidence_ids=[])], errors=[])
        return inputs, gold, row

    def one(self, inputs, gold, row):
        return evaluate(inputs, gold, [row])["events"][0]["claims"][0]

    def test_each_independent_counterexample_passes(self):
        inputs, gold, row = self.data()
        for substitute in ("current.v2", "alternative.v1"):
            row["claims"][0]["counterevidence_ids"] = [substitute]
            self.assertTrue(self.one(inputs, gold, row)["grounded"])

    def test_wrong_direction_or_irrelevant_valid_source_fails(self):
        inputs, gold, row = self.data()
        row["claims"][0]["evidence_ids"] = ["current.v2"]
        self.assertEqual(self.one(inputs, gold, row)["outcome"], "wrong_evidence")
        row["claims"][0].update(evidence_ids=[], counterevidence_ids=["current.v2", "prior.v1"])
        self.assertEqual(self.one(inputs, gold, row)["outcome"], "wrong_evidence")

    def test_correct_citation_cannot_exonerate_wrong_verdict(self):
        inputs, gold, row = self.data()
        row["claims"][0].update(status="supported", evidence_ids=["current.v2"])
        self.assertEqual(self.one(inputs, gold, row)["outcome"], "wrong_status")

    def test_stale_version_has_own_outcome(self):
        inputs, gold, row = self.data()
        row["claims"][0]["counterevidence_ids"] = ["current.v1"]
        row["association_viewed_ids"] = ["withdrawn.v2"]
        report = evaluate(inputs, gold, [row])
        self.assertEqual(report["outcomes"], {"stale_citation": 1})
        self.assertEqual(report["events"][0]["stale_trace_ids"], ["withdrawn.v2"])

    def test_retrieved_or_association_only_id_cannot_be_decisive(self):
        inputs, gold, row = self.data()
        row["claims"][0]["counterevidence_ids"] = ["current.v2"]
        row["association_viewed_ids"] = ["current.v2"]
        row["retrieval_rounds"] = [dict(retrieved_source_ids=["current.v2"], viewed_source_ids=["prior.v1"],
                                        full_context=False)]
        self.assertEqual(self.one(inputs, gold, row)["outcome"], "unseen_citation")

    def test_abstention_differs_from_missing_or_unsupported_assertion(self):
        inputs, gold, row = self.data(expected="insufficient", accepted=())
        self.assertTrue(self.one(inputs, gold, row)["grounded"])
        row["claims"][0].update(status="supported", evidence_ids=["prior.v1"])
        self.assertTrue(self.one(inputs, gold, row)["unsupported_assertion"])
        row["claims"] = []
        self.assertEqual(self.one(inputs, gold, row)["outcome"], "missing")

    def test_missing_duplicate_and_stage_failures_keep_denominator(self):
        inputs, gold, row = self.data()
        row["errors"] = [{"stage": "infer", "code": "timeout", "missing_output": True}]
        row["claims"] = []
        for emitted in ([], [row], [row, row]):
            report = evaluate(inputs, gold, emitted)
            self.assertEqual((report["claims"], report["grounded"]), (1, 0))
        self.assertEqual(evaluate(inputs, gold, [row])["errors_by_stage"], {"infer": 1})

    def test_full_read_not_credited_as_retrieval(self):
        inputs, gold, row = self.data(accepted=(("current.v2", "alternative.v1"),))
        row["retrieval_rounds"] = [
            dict(retrieved_source_ids=["prior.v1"], viewed_source_ids=["prior.v1"], full_context=False),
            dict(retrieved_source_ids=["current.v2"], viewed_source_ids=["current.v2"], full_context=False),
            dict(retrieved_source_ids=[], viewed_source_ids=IDS, full_context=True),
            dict(retrieved_source_ids=["alternative.v1"], viewed_source_ids=IDS, full_context=False),
        ]
        result = self.one(inputs, gold, row)["retrieval"]
        self.assertTrue(result["full_only"])
        self.assertFalse(result["before_full_viewed"])
        self.assertFalse(result["before_full_retrieved"])

    def test_union_before_full_is_measured_but_prior_association_is_not_novel(self):
        inputs, gold, row = self.data(accepted=(("current.v2", "alternative.v1"),))
        row["association_viewed_ids"] = ["current.v2", "alternative.v1"]
        row["retrieval_rounds"] = [
            dict(retrieved_source_ids=["current.v2"], viewed_source_ids=["current.v2"], full_context=False),
            dict(retrieved_source_ids=["alternative.v1"], viewed_source_ids=["alternative.v1"], full_context=False),
        ]
        result = self.one(inputs, gold, row)["retrieval"]
        self.assertTrue(result["later_pre_full"])
        self.assertFalse(result["new_after_initial_and_association"])


class ComponentScoring(unittest.TestCase):
    def test_unit_and_parse_errors_count(self):
        row = dict(case_id="smoke", source_id="one.v1")
        gold = [dict(row, expected=dict(advisory=3, wind=40, unit="mph"))]
        for answer, outcome in ((dict(advisory=3, wind=40, unit="MPH"), "correct"),
                                (dict(advisory=3, wind=40, unit="kt"), "wrong"),
                                (dict(advisory=True, wind=40, unit="mph"), "invalid")):
            self.assertEqual(evaluate_components("image", gold, [dict(row, answer=answer)])["outcomes"], {outcome: 1})
        self.assertEqual(evaluate_components("image", gold, [dict(row, state="abstained")])["outcomes"], {"abstained": 1})

    def test_reversed_direction_detected(self):
        row = dict(case_id="smoke", image_id="one.v1", text_id="two.v1", same_issuance=False)
        run = evaluate_components("link", [dict(row, order="image_before_text")], [dict(row, order="image_after_text")])
        self.assertEqual(run["outcomes"], {"wrong": 1})
        self.assertEqual(run["correct_fields"], {"same_issuance": 1})


if __name__ == "__main__":
    unittest.main()
