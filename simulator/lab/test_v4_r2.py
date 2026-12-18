"""Contract tests for the r2 A/B runner on a minimal technical event (not study data)."""
import unittest

from experiments.study_8144.r2_prepare import digest, task_payload
from experiments.study_8144.r2_score import provenance
from . import v4_r2 as R

TEXT = "STORM X FORECAST/ADVISORY NUMBER 5\n\nFORECAST VALID 11/0600Z 27.4N 94.7W\nMAX WIND  85 KT...GUSTS 105 KT.\n"
SCOPE = dict(subject="AL992024", field="forecast_max_wind", advisory=5, issued_at="2024-09-09T21:00Z",
             valid_at="2024-09-11T06:00Z", unit="kt")
QUOTE = "FORECAST VALID 11/0600Z 27.4N 94.7W\nMAX WIND  85 KT...GUSTS 105 KT."


def event(value=85):
    from hashlib import sha256
    return dict(case_id="s-test", event_id="e-test", operation="publish", split="development",
                designated_advisory=5, issued_at="2024-09-09T21:00Z", available_source_ids=["t1"],
                sources=dict(t1=dict(kind="text", text=TEXT, sha256=sha256(TEXT.encode()).hexdigest())),
                claims=[dict(claim_id="q1", scope=SCOPE, value=value, statement="x")])


class Fake:
    kind = "replay"
    last_usage = None

    def __init__(self, value):
        self.value, self.prompts = value, []

    def __call__(self, prompt, images, schema, guard):
        self.prompts.append(prompt)
        return self.value


def obs(**change):
    return dict(dict(source_id="t1", quote_lines=QUOTE.splitlines(), value=85, **SCOPE), **change)


class R2Runner(unittest.TestCase):
    def test_b_compares_scoped_verbatim_values_in_code(self):
        e = event(value=85)
        for raw, status in ((obs(), "supported"), (obs(valid_at="2024-09-11T18:00Z"), "insufficient"),
                            (obs(quote_lines=["MAX WIND 85 KT"]), "insufficient"), (obs(quote_lines=[QUOTE.replace(chr(10), "...")]), "insufficient"), (obs(advisory=3), "insufficient")):
            pred, trace, _ = R.run_arm("B", e, None, Fake({"claims": [dict(claim_id="q1", observations=[raw])]}))
            self.assertEqual(pred["claims"][0]["status"], status, raw)
        e = event(value=65)
        pred, _, _ = R.run_arm("B", e, None, Fake({"claims": [dict(claim_id="q1", observations=[obs()])]}))
        self.assertEqual(pred["claims"][0]["status"], "contradicted")
        self.assertEqual(pred["claims"][0]["observations"][0]["role"], "refute")

    def test_mixed_values_stay_open_as_conflict(self):
        from hashlib import sha256
        e = event()
        other = TEXT.replace("85 KT", "70 KT")
        e["sources"]["t2"] = dict(kind="text", text=other, sha256=sha256(other.encode()).hexdigest())
        raw = {"claims": [dict(claim_id="q1", observations=[obs(), obs(source_id="t2", value=70,
                                                                      quote_lines=QUOTE.replace("85 KT", "70 KT").splitlines())])]}
        pred, _, _ = R.run_arm("B", e, None, Fake(raw))
        self.assertEqual(pred["claims"][0]["status"], "insufficient")
        self.assertEqual(pred["errors"], [dict(stage="decide", code="conflict", claim_id="q1")])
        # A value the quote does not state is dropped, not counted as a conflict.
        raw = {"claims": [dict(claim_id="q1", observations=[obs(), obs(value=86)])]}
        pred, _, _ = R.run_arm("B", event(), None, Fake(raw))
        self.assertEqual(pred["claims"][0]["status"], "supported")

    def test_trace_binds_task_and_reads_for_scorer(self):
        e = event()
        for arm in ("A", "B"):
            raw = {"claims": [dict(claim_id="q1", status="supported", note="n", observations=[dict(obs(), role="support")])]}
            pred, trace, _ = R.run_arm(arm, e, None, Fake(raw))
            proof = provenance(e, trace)
            self.assertTrue(proof["bound"] and proof["decided"], arm)
            self.assertEqual(proof["decision_viewed"], {"t1"})
            self.assertEqual(pred["input_sha256"], digest(e))
            self.assertEqual(trace["calls"][0]["task_sha256"], digest(task_payload(e)))

    def test_prompt_hides_case_event_operation_and_paths(self):
        fake = Fake({"claims": []})
        R.run_arm("A", event(), None, fake)
        for secret in ("s-test", "e-test", "publish", "development"):
            self.assertNotIn(secret, fake.prompts[0])

    def test_failed_call_and_missing_claim_are_reported(self):
        def boom(*_):
            raise ValueError("incomplete")
        pred, trace, _ = R.run_arm("A", event(), None, boom)
        self.assertEqual(pred["errors"][0]["code"], "call_failed")
        self.assertFalse(trace["calls"][0]["ok"])
        pred, _, _ = R.run_arm("A", event(), None, Fake({"claims": []}))
        self.assertEqual(pred["errors"][0]["code"], "missing_claim")


if __name__ == "__main__":
    unittest.main()
