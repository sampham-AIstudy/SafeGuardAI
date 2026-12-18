"""Technical regressions for missing views, scope mismatches and false retrieval credit."""

from copy import deepcopy
import unittest

from .r2_prepare import digest, task_payload
from .r2_score import provenance, score


OLD, CURRENT = "m1.v1.c1", "m1.v2.c1"
SCOPE = dict(subject="TEST", field="numeric", advisory=3, issued_at="t0", valid_at="t1", unit="kt")
OBSERVATION = dict(scope=SCOPE, source_id=CURRENT, value=83, quote="Current original line.", role="refute")


def call(event, name, stage, reads, retrieved=(), full=False, ok=True):
    return dict(call_id=name, stage=stage, reads=reads, retrieved_ids=list(retrieved), full_context=full,
                task_sha256=digest(task_payload(event)), ok=ok)


def sample():
    event = dict(case_id="tech", event_id="first", designated_advisory=3, issued_at="t0",
                 claims=[dict(claim_id="query", scope=SCOPE, value=99)],
                 available_source_ids=[CURRENT], sources={
                     CURRENT: dict(kind="text", text="Current original line.", sha256="current")})
    gold = dict(case_id="tech", event_id="first", previous_event_id=None, storm="TEST",
                claims=[dict(claim_id="query", status="contradicted", dimension="current",
                             witnesses=[dict(source_id=CURRENT, value=83, quote="Current original line.")])])
    base = dict(case_id="tech", event_id="first", input_sha256=digest(event))
    pred = dict(base, available_source_ids=[CURRENT], errors=[],
                claims=[dict(claim_id="query", status="contradicted", observations=[deepcopy(OBSERVATION)])])
    trace = dict(base, projection={CURRENT: "current"},
                 calls=[call(event, "only", "decide", {CURRENT: "current"}, full=True)])
    return [[event], [gold], [pred], [trace]]


class R2ScoreTests(unittest.TestCase):
    def test_label_is_separate_from_quote_scope_and_actual_read(self):
        inputs, gold, pred, trace = sample()
        self.assertEqual(score(inputs, gold, pred, trace)["measures"]["audited_ok"], 1)
        blank = deepcopy(trace)
        blank[0]["calls"] = []
        result = score(inputs, gold, pred, blank)
        self.assertEqual((result["measures"]["label_ok"], result["measures"]["evidence_ok"],
                          result["measures"]["viewed_ok"]), (1, 1, 0))
        for update in (dict(value=99), dict(scope=dict(SCOPE, issued_at="wrong")), dict(quote="wrong"),
                       dict(role="support"), dict(source_id=OLD)):
            wrong = deepcopy(pred)
            wrong[0]["claims"][0]["observations"][0].update(update)
            result = score(inputs, gold, wrong, trace)
            self.assertEqual((result["measures"]["label_ok"], result["measures"]["evidence_ok"]), (1, 0))

    def test_missing_duplicate_hash_and_wrong_source_bytes(self):
        inputs, gold, pred, trace = sample()
        for rows, reason in (([], "missing"), (pred * 2, "duplicate"),
                             ([dict(pred[0], input_sha256="wrong")], "wrong_hash")):
            result = score(inputs, gold, rows, trace)
            self.assertEqual(result["confusion"], [("contradicted", "missing", 1)])
            self.assertEqual(result["integrity"][f"prediction_{reason}"], 1)
        for update in (dict(reads={CURRENT: "wrong"}), dict(task_sha256="wrong")):
            wrong = deepcopy(trace)
            wrong[0]["calls"][0].update(update)
            result = score(inputs, gold, pred, wrong)
            self.assertEqual(result["measures"]["viewed_ok"], 0)
            self.assertEqual(result["integrity"]["missing_or_invalid_call_binding"], 1)

    def test_stage_errors_cannot_supply_a_viewed_decision(self):
        inputs, gold, pred, trace = sample()
        trace[0]["calls"][0].update(ok=False, error="ImageReadFailed")
        pred[0]["errors"] = [dict(stage="decide", code="NoOutput")]
        result = score(inputs, gold, pred, trace)
        self.assertEqual(result["measures"]["viewed_ok"], 0)
        self.assertEqual(result["errors"], [
            ("call", "decide", "ImageReadFailed", 1), ("reported", "decide", "NoOutput", 1)])

    def test_revocation_checks_old_version_and_uncited_text_on_surfaces(self):
        inputs, gold, pred, trace = sample()
        event = dict(inputs[0], event_id="revoke", operation="withdraw", available_source_ids=[], sources={})
        base = dict(case_id="tech", event_id="revoke", input_sha256=digest(event))
        inputs.append(event)
        gold.append(dict(gold[0], event_id="revoke", previous_event_id="first",
                         claims=[dict(gold[0]["claims"][0], status="insufficient", witnesses=[])]))
        pred.append(dict(base, available_source_ids=[], errors=[],
                         claims=[dict(claim_id="query", status="insufficient", observations=[])]))
        trace.append(dict(base, projection={}, calls=[call(event, "new", "decide", {})],
                          surfaces=dict(inspector=dict(source_ids=[], texts=["Current original line."]))))
        result = score(inputs, gold, pred, trace)
        self.assertEqual(result["measures"]["label_ok"], 2)
        self.assertEqual(result["measures"]["audited_ok"], 1)
        self.assertEqual(result["permissions"]["inspector_text_leak"], 1)
        self.assertEqual(result["permissions"]["memory_checked"], 0)
        trace[1]["calls"][0]["reads"] = {CURRENT: "current"}
        result = score(inputs, gold, pred, trace)
        self.assertEqual(result["permissions"]["unauthorized_events"], 1)

    def test_retrieval_requires_new_source_delivered_before_full(self):
        inputs, gold, pred, trace = sample()
        event = inputs[0]
        event["sources"][OLD] = dict(kind="text", text="Decoy.", sha256="decoy")
        event["available_source_ids"].append(OLD)
        pred[0].update(input_sha256=digest(event), available_source_ids=[OLD, CURRENT])
        trace[0].update(input_sha256=digest(event), projection={OLD: "decoy", CURRENT: "current"})
        first = call(event, "search", "retrieve", {OLD: "decoy"}, [CURRENT])
        decide = call(event, "decision", "decide", {CURRENT: "current"})
        full = call(event, "fallback", "decide", {OLD: "decoy", CURRENT: "current"}, full=True)
        for sequence, expected in (([first, decide, full], (1, 1, 1)), ([first, full], (1, 1, 0)),
                                   ([first, full, decide], (1, 1, 0)), ([first], (1, 1, 0)),
                                   ([call(event, "association", "associate", {CURRENT: "current"}),
                                     first, decide], (0, 0, 0))):
            trace[0]["calls"] = sequence
            measures = score(inputs, gold, pred, trace)["measures"]
            self.assertEqual(tuple(measures[k] for k in ("opportunity", "found", "viewed_before_full")), expected)

    def test_empty_authorized_scope_is_distinct_from_missing_evidence(self):
        inputs, gold, pred, trace = sample()
        event = inputs[0]
        trace[0]["calls"] = [call(event, "empty", "decide", {})]
        self.assertTrue(provenance(event, trace[0])["bound"])
        gold[0]["claims"][0].update(status="insufficient", witnesses=[])
        pred[0]["claims"][0].update(status="insufficient", observations=[])
        result = score(inputs, gold, pred, trace)
        self.assertEqual((result["measures"]["label_ok"], result["measures"]["viewed_ok"]), (1, 0))


if __name__ == "__main__":
    unittest.main()
