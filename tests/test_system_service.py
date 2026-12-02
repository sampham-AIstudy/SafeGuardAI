"""Normal service behavior with synthetic typed and wire-level providers."""

from base64 import b64encode
from contextlib import closing
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event as Signal
from time import monotonic, sleep
import unittest
from unittest.mock import patch

from safeguard.decisions import ChoiceAnswer, DecisionResult, NoulAnswer, ScoreAnswer
from safeguard.domain import Assessment, Claim, EgressPolicy, Event, EvidenceRef, NoticeProposal, Part, StoreError
from safeguard.engine.agent import AgentLimits, ClaimRule, DecisionAgent, ProjectionPolicy
from safeguard.engine.context import RecentContext, ReferenceContext
from safeguard.engine.correction import JointCorrection
from safeguard.processing import (
    ProcessingArtifact, ProcessingLocation, ProcessingResult, ProcessingSegment, Processor, ProcessorRegistry,
    default_processors, _recipe,
)
from safeguard.service.application import AssessmentWorker, ConversationService, Principal, WorkerPool
from safeguard.service.fixture import FixtureDecisions
from safeguard.service.http import IntegrationRouter, handler_for
from safeguard.service.runtime import open_service
from safeguard.storage.conversations import MemoryConversationStore, SQLiteConversationStore


_KEY = b"s" * 32
_AUTH = "Bearer authored-fixture"
_PRINCIPAL = Principal("consumer", "tenant", "source", "account", frozenset({"alpha", "beta"}),
                       frozenset({"submit", "read", "ack", "withdraw"}))


def _request(ident, body=None, *, actor="seller", direction="incoming", parts=None):
    return {
        "id": ident, "kind": "upsert", "message_id": ident, "revision": 1, "actor": actor,
        "direction": direction,
        "parts": parts if parts is not None else [{"id": "body", "kind": "text", "text": body}],
    }


def _route(router, method, path, value=None, auth=_AUTH):
    return router.dispatch(method, f"/v1/conversations/alpha/{path}", auth,
                           json.dumps(value).encode() if value is not None else b"")


def _assembly(store, provider=None, **options):
    agent = DecisionAgent(provider or FixtureDecisions(), default_processors(trusted_fixtures=True), **options)
    service = ConversationService(store, cursor_key=_KEY, cache=agent.cache)
    worker = AssessmentWorker(store, agent)
    router = IntegrationRouter(service, lambda token: _PRINCIPAL if token == _AUTH else None)
    return service, worker, router


class _ExternalFixture(FixtureDecisions):
    external_recipient = "typesafe"

    def evaluate_for_scope(self, batch, *, timeout, permit):
        digest = sha256(repr(batch).encode()).hexdigest()
        if not permit(digest):
            return DecisionResult("egress_denied")
        return replace(self.evaluate(batch, timeout=timeout), request_sha256=digest)


class SystemServiceTests(unittest.TestCase):
    def test_notice_lifecycle_retries_feed_and_reopen(self):
        with TemporaryDirectory() as scratch:
            for factory in (MemoryConversationStore, lambda: SQLiteConversationStore(Path(scratch) / "state")):
                with self.subTest(factory=factory):
                    with closing(factory()) as store:
                        service, worker, router = _assembly(store)
                        event = _request("a", "fixture payment request outside the app for order FX-1001")
                        code, receipt = _route(router, "POST", "events", event)
                        self.assertEqual(code, 202)
                        self.assertEqual(_route(router, "POST", "events", event)[1], receipt)
                        self.assertEqual(_route(router, "GET", "status")[1]["settled_through"], 0)
                        self.assertIsNotNone(worker.process_one())
                        self.assertIsNone(worker.process_one())
                        status = self.assert_status(router, receipt, "evaluated")
                        self.assertEqual(status["assessment"]["claims"][0]["refs"][0]["message_id"], "a")
                        code, first = _route(router, "GET", "warning-events?limit=1")
                        self.assertEqual(code, 200)
                        self.assertEqual([change["action"] for change in first["changes"]], ["created"])
                        cursor = first["next_cursor"]
                        self.assertEqual(_route(router, "POST", "warning-ack", {"cursor": cursor})[0], 200)
                        with self.assertRaisesRegex(StoreError, "invalid_cursor"):
                            service.warnings(replace(_PRINCIPAL, consumer="other"), "alpha", cursor)
                        with self.assertRaisesRegex(StoreError, "invalid_cursor"):
                            service.warnings(_PRINCIPAL, "beta", cursor)
                        correction = _request("b", "fixture correction confirmed for order FX-1001", actor="moderator")
                        self.assertEqual(_route(router, "POST", "events", correction)[0], 202)
                        worker.process_one()
                        self.assertEqual(_route(router, "POST", "events", _request("c", "Thanks.", actor="buyer"))[0], 202)
                        worker.process_one()
                        _, feed = _route(router, "GET", f"warning-events?after={cursor}")
                        self.assertEqual([change["action"] for change in feed["changes"]], ["retracted"])
                        self.assertEqual(feed["changes"][0]["notice_id"], first["changes"][0]["notice_id"])
                        self.assertEqual(feed["changes"][0]["version"], 2)
                        self.assertEqual(feed["active"], ())
                        saved = feed["next_cursor"]
                        with self.assertRaisesRegex(StoreError, "forbidden"):
                            service.submit(replace(_PRINCIPAL, operations=frozenset()), "alpha",
                                           Event("e", "upsert", "m", 1, "actor"))
                    if (Path(scratch) / "state").exists():
                        with closing(factory()) as store:
                            service, worker, router = _assembly(store)
                            self.assertIsNone(worker.process_one())
                            self.assertEqual(_route(router, "POST", "warning-ack", {"cursor": saved})[0], 200)
                            self.assertEqual(_route(router, "POST", "events", event)[1], receipt)

    def assert_status(self, router, receipt, expected):
        code, status = router.dispatch("GET", receipt["status_path"], _AUTH)
        self.assertEqual(code, 200)
        self.assertEqual(status["assessment"]["status"], expected)
        return status

    def test_correction_verification_distinguishes_warning_subject_from_source(self):
        checks = []
        unrelated = "fixture correction confirmed for a different order"
        same_order = "fixture correction confirmed for this order with a canceled transfer record"

        class VerifyScope(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                rows = {row["id"]: row for row in batch.state["evidence"]}
                matching = [row for row in rows.values() if row["content"] == same_order]
                if matching:
                    for key, question in batch.questions.items():
                        if key.startswith("counter-"):
                            target = matching[0]["id"]
                            result.answers[key] = ChoiceAnswer(
                                target, 1, {value: float(value == target) for value in question.criteria}
                            )
                for key, question in batch.questions.items():
                    check = batch.state.get(key, {})
                    if not key.startswith("verify-") or "candidate_correction" not in check:
                        continue
                    prior = check["prior_warning"]
                    candidate, = check["candidate_correction"]
                    original, = prior["original_evidence"]
                    self_test.assertEqual(prior["subject_participant"], rows[original]["participant"])
                    selected = rows[candidate["evidence_id"]]
                    self_test.assertEqual(candidate["source_participant"], selected["participant"])
                    self_test.assertNotEqual(prior["subject_participant"], candidate["source_participant"])
                    self_test.assertIn("same participant, transaction, and action", question.instructions)
                    self_test.assertIn("bare denial", question.instructions)
                    self_test.assertIn("withdrawing this same warning", question.criteria["supported"])
                    checks.append(selected["content"])
                    verdict = "supported" if selected["content"] == same_order else "conflicted"
                    result.answers[key] = ChoiceAnswer(
                        verdict, 1, {value: float(value == verdict) for value in question.criteria}
                    )
                return result

        self_test = self
        with closing(MemoryConversationStore()) as store:
            _, worker, router = _assembly(store, VerifyScope(), limits=AgentLimits(max_wire_starts=2),
                                          correction=JointCorrection())
            observations = (
                _request("a", "fixture payment request outside the app"),
                _request("b", unrelated, actor="moderator"),
                _request("c", same_order, actor="moderator"),
            )
            for observation, expected in zip(observations, (["created"], ["created"], ["created", "retracted"])):
                self.assertEqual(_route(router, "POST", "events", observation)[0], 202)
                self.assertIsNotNone(worker.process_one())
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], expected)
            self.assertEqual(checks, [unrelated, same_order])
            self.assertEqual(feed["changes"][0]["notice_id"], feed["changes"][1]["notice_id"])

    def test_correction_preserves_a_notice_with_a_missing_required_origin(self):
        class SelectiveContext:
            def load(self, store, job, notice, *, allow_outgoing):
                window = RecentContext().load(store, job, notice, allow_outgoing=allow_outgoing)
                observations = tuple(replace(item, parts=item.parts[:1]) for item in window.observations)
                return replace(window, observations=observations)

        for complete in (True, False):
            with self.subTest(complete=complete), closing(MemoryConversationStore()) as store:
                context = RecentContext() if complete else SelectiveContext()
                _, worker, router = _assembly(store, context=context)
                initial = _request("reported", parts=[
                    {"id": "seller", "kind": "text", "text": "Initial payment destination for TX-5501."},
                    {"id": "invoice", "kind": "text", "text": "Different payment destination on invoice."},
                ])
                self.assertEqual(_route(router, "POST", "events", initial)[0], 202)
                initial_job = store.claim_next()
                references = tuple(EvidenceRef("reported", 1, part) for part in ("seller", "invoice"))
                claim = Claim("recipient_mismatch", "seller", "fixture-transaction", references)
                self.assertTrue(store.finish(initial_job, Assessment("evaluated", "supported_risk", (claim,)),
                                             NoticeProposal(0, "created", initial_job.id, (claim,), "fixture")))

                event = _request("corrected", "fixture correction confirmed for TX-5501", actor="moderator")
                code, receipt = _route(router, "POST", "events", event)
                self.assertEqual(code, 202)
                self.assertIsNotNone(worker.process_one())
                status = self.assert_status(router, receipt, "evaluated")["assessment"]
                self.assertEqual("prior_evidence_partial" in status["coverage"], not complete)
                _, feed = _route(router, "GET", "warning-events")
                expected = ["created", "retracted"] if complete else ["created"]
                self.assertEqual([change["action"] for change in feed["changes"]], expected)

    def test_decisive_attachment_crosses_provider_boundary_only_after_reader(self):
        class Recording(FixtureDecisions):
            def __init__(self):
                self.batches = []

            def evaluate(self, batch, *, timeout):
                self.batches.append(batch)
                return super().evaluate(batch, timeout=timeout)

        provider = Recording()
        with closing(MemoryConversationStore()) as store:
            _, worker, router = _assembly(store, provider, limits=AgentLimits(max_wire_starts=2, process_current_attachments=False))
            ident = _request("secret", "excluded-local-material", actor="buyer", direction="outgoing")
            self.assertEqual(_route(router, "POST", "events", ident)[0], 202)
            worker.process_one()
            attachment = b64encode(b"fixture-remote-payment").decode()
            code, receipt = _route(router, "POST", "events", _request(
                "doc", parts=[{"id": "receipt", "kind": "file", "data_base64": attachment}]))
            self.assertEqual(code, 202)
            job = worker.process_one()
            self.assertEqual(len(provider.batches), 2)
            self.assertNotIn("fixture-remote-payment", repr(provider.batches[0]))
            self.assertIn("fixture-remote-payment", repr(provider.batches[1]))
            self.assertNotIn("excluded-local-material", repr(provider.batches))
            self.assertNotIn("seller", repr(provider.batches))
            status = self.assert_status(router, receipt, "evaluated")
            self.assertEqual(status["assessment"]["claims"][0]["refs"][0]["part_id"], "receipt")
            internal = store.job_status(job.scope, job.id).assessment
            self.assertEqual(internal.evidence[0].processor, "text")
            self.assertNotEqual(internal.evidence[0].digest, "")
            self.assertEqual(status["assessment"]["evidence"], ())

    def test_current_attachments_can_be_processed_before_the_first_decision(self):
        class Recording(FixtureDecisions):
            def __init__(self):
                self.batches = []

            def evaluate(self, batch, *, timeout):
                self.batches.append(batch)
                return super().evaluate(batch, timeout=timeout)

        for eager in (False, True):
            provider = Recording()
            with self.subTest(eager=eager), closing(MemoryConversationStore()) as store:
                _, worker, router = _assembly(store, provider, limits=AgentLimits(
                    max_wire_starts=2, process_current_attachments=eager))
                attachment = b64encode(b"fixture-remote-payment").decode()
                _route(router, "POST", "events", _request(
                    "doc", parts=[{"id": "receipt", "kind": "file", "data_base64": attachment}]))
                worker.process_one()
                # Without eager processing the first decision only sees the slot; the route reads it afterward.
                self.assertEqual("fixture-remote-payment" in repr(provider.batches[0]), eager)
                self.assertIn("fixture-remote-payment", repr(provider.batches[1]))
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], ["created"])

    def test_pdf_page_cues_bind_to_an_unambiguous_adjacent_source(self):
        def file(part_id, *, pending=False):
            common = {"id": part_id, "kind": "file", "label": "Untrusted page 7"}
            return common | ({"availability": "pending"} if pending else {
                "data_base64": b64encode(b"%PDF-authored-route-fixture").decode()
            })

        page_recipe = Processor(_recipe("fixture-page", "1.0", {}, purpose="Read a specific page."),
                                frozenset({"file"}), 1024, lambda _: ProcessingResult("empty", "fixture_empty"),
                                frozenset({"pdf"}), requires_trusted_fixtures=False, supports_page=True, max_page=8)
        registry = default_processors(additional=(page_recipe,))
        batches = []

        class IgnoreRoutes(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                batches.append(batch)
                result = super().evaluate(batch, timeout=timeout)
                if "route" in batch.questions:
                    result.answers["route"] = ChoiceAnswer("none", 1, {
                        option: float(option == "none") for option in batch.questions["route"].criteria
                    })
                return result

        doc = _request("old", parts=[file("report")])
        current = _request("cue", "See page 2, page 99 and page 3.2.")
        hidden = _request("hidden", "A separate event.", direction="outgoing")
        ambiguous = _request("old", parts=[file("one"), file("two")])
        unresolved = _request("cue", parts=[
            {"id": "body", "kind": "text", "text": "See page 2."}, file("incoming", pending=True)
        ])
        for events, expected in (
            ((doc, current), [{1, 2}]),
            ((doc, hidden, current), [{1}]),
            ((ambiguous, current), [{1}, {1}]),
            ((doc, unresolved), [{1}]),
        ):
            with self.subTest(events=[event["id"] for event in events], expected=expected):
                with closing(MemoryConversationStore()) as store, open_service(
                    store, IgnoreRoutes(), cursor_key=_KEY, workers=0, processors=registry,
                ) as runtime:
                    router = IntegrationRouter(runtime.service, lambda auth: _PRINCIPAL if auth == _AUTH else None)
                    for event in events:
                        self.assertEqual(_route(router, "POST", "events", event)[0], 202)
                        batches.clear()
                        self.assertIsNotNone(runtime.worker.process_one())
                    choices = [row for row in batches[0].state["available_processing"] if row["kind"] == "file"]
                    pages = [set(row["pages"].values()) if "pages" in row else {row["page"]} for row in choices]
                    self.assertEqual(pages, expected)

    def test_provider_failure_is_visible_and_cannot_emit(self):
        class Offline(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                return DecisionResult("overloaded")

        with closing(MemoryConversationStore()) as store:
            _, worker, router = _assembly(store, Offline())
            _, receipt = _route(router, "POST", "events", _request("a", "fixture payment request"))
            worker.process_one()
            status = self.assert_status(router, receipt, "unavailable")
            self.assertEqual(status["assessment"]["code"], "overloaded")
            _, progress = _route(router, "GET", "status")
            self.assertEqual(progress["settled_through"], 1)
            self.assertEqual(progress["last_semantic_boundary"], 0)
            self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())

    def test_second_scope_progresses_while_first_waits(self):
        class Blocking(FixtureDecisions):
            def __init__(self):
                self.entered = Signal()
                self.release = Signal()

            def evaluate(self, batch, *, timeout):
                if "hold this scope" in repr(batch.state):
                    self.entered.set()
                    if not self.release.wait(3):
                        return DecisionResult("timeout")
                return super().evaluate(batch, timeout=timeout)

        provider = Blocking()
        with closing(MemoryConversationStore()) as store:
            service, worker, router = _assembly(store, provider)
            pool = WorkerPool(worker, count=2)
            service.worker = pool
            try:
                event_a = Event("hold", "upsert", "hold", 1, "actor", parts=(Part("p", "text", "hold this scope"),))
                event_b = Event("run", "upsert", "run", 1, "actor", parts=(Part("p", "text", "hello"),))
                first = service.submit(_PRINCIPAL, "alpha", event_a)
                self.assertTrue(provider.entered.wait(1))
                second = service.submit(_PRINCIPAL, "beta", event_b)
                deadline = monotonic() + 2
                while service.status(_PRINCIPAL, "beta", second.job_id).state != "completed" and monotonic() < deadline:
                    sleep(.01)
                self.assertEqual(service.status(_PRINCIPAL, "beta", second.job_id).state, "completed")
                self.assertEqual(service.status(_PRINCIPAL, "alpha", first.job_id).state, "running")
            finally:
                provider.release.set()
                self.assertTrue(pool.close())

    def test_live_attempt_deadline_fences_late_provider_and_keeps_the_slot_occupied(self):
        class Late(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                entered.set()
                release.wait(2)
                return super().evaluate(batch, timeout=timeout)

        entered = Signal()
        release = Signal()
        with closing(MemoryConversationStore()) as store:
            service, worker, router = _assembly(store, Late(), limits=AgentLimits(timeout=.15))
            pool = WorkerPool(worker, count=1, poll_interval=.01)
            service.worker = pool
            try:
                _, receipt = _route(router, "POST", "events", _request("old", "fixture payment request"))
                self.assertTrue(entered.wait(1))
                _, later = _route(router, "POST", "events", _request("new", "hello"))
                deadline = monotonic() + 2
                while service.status(_PRINCIPAL, "alpha", receipt["job_id"]).state == "running" and monotonic() < deadline:
                    sleep(.01)
                result = self.assert_status(router, receipt, "unavailable")
                self.assertEqual(result["assessment"]["code"], "attempt_expired")
                self.assertEqual(service.status(_PRINCIPAL, "alpha", later["job_id"]).state, "queued")
                self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())
            finally:
                release.set()
                self.assertTrue(pool.close())
            self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())

    def test_egress_revocation_after_permit_fences_assessment_publication(self):
        class Withdraw(_ExternalFixture):
            def evaluate(self, batch, *, timeout):
                service.withdraw(_PRINCIPAL, "alpha", egress_only=True)
                return super().evaluate(batch, timeout=timeout)

        with closing(MemoryConversationStore()) as store:
            store.configure_egress(_PRINCIPAL.scope("alpha", "submit"), EgressPolicy("typesafe"))
            service, worker, router = _assembly(store, Withdraw(), limits=AgentLimits(max_wire_starts=1))
            _, receipt = _route(router, "POST", "events", _request("a", "fixture payment request"))
            worker.process_one()
            status = self.assert_status(router, receipt, "unavailable")
            self.assertEqual(status["assessment"]["code"], "publication_fenced")
            self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())

    def test_http_withdrawal_separates_egress_and_conversation_access(self):
        with closing(MemoryConversationStore()) as store:
            service, worker, router = _assembly(store)
            _, original = _route(router, "POST", "events", _request("original", "fixture payment request"))
            worker.process_one()
            self.assert_status(router, original, "evaluated")
            readonly = replace(_PRINCIPAL, operations=frozenset({"read"}))
            restricted = IntegrationRouter(service, lambda _: readonly)
            self.assertEqual(_route(restricted, "POST", "withdraw", {"egress_only": False})[0], 403)
            self.assertEqual(_route(router, "POST", "withdraw", {"egress_only": 1})[0], 400)
            self.assertEqual(_route(router, "POST", "withdraw", {"egress_only": True}),
                             (200, {"withdrawn": "egress"}))

            _, next_event = _route(router, "POST", "events", _request("after-egress", "A new observation."))
            worker.process_one()
            self.assert_status(router, next_event, "evaluated")
            self.assertEqual([row["action"] for row in _route(router, "GET", "warning-events")[1]["changes"]],
                             ["created"])

            for _ in range(2):
                self.assertEqual(_route(router, "POST", "withdraw", {"egress_only": False}),
                                 (200, {"withdrawn": "conversation"}))
            self.assertEqual(_route(router, "POST", "events", _request("after-withdrawal", "Hello."))[0], 403)
            actions = _route(router, "GET", "warning-events")[1]["changes"]
            self.assertEqual([row["action"] for row in actions], ["created", "retracted"])
            self.assertTrue(all(not row["claims"] for row in actions))
            self.assertEqual(router.dispatch("POST", "/v1/conversations/beta/events", _AUTH,
                             json.dumps(_request("other", "Still available.")).encode())[0], 202)

    def test_last_wire_requires_support_for_the_actual_selected_source(self):
        class Unverified(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                impact = result.answers["impact"]
                result.answers["impact"] = ScoreAnswer(0, 1, impact.legend, {"0": 1, "1": 0, "2": 0})
                return replace(result, answers={
                    name: NoulAnswer(.1) if name.startswith("source-check-") else answer
                    for name, answer in result.answers.items()
                })

        with closing(MemoryConversationStore()) as store:
            _, worker, router = _assembly(store, Unverified(), limits=AgentLimits(max_wire_starts=2, process_current_attachments=False))
            attachment = b64encode(b"fixture-remote-payment").decode()
            _, receipt = _route(router, "POST", "events", _request(
                "doc", parts=[{"id": "receipt", "kind": "file", "data_base64": attachment}]))
            worker.process_one()
            status = self.assert_status(router, receipt, "inconclusive")
            self.assertEqual(status["assessment"]["code"], "claim_verification_budget")
            self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())

    def test_fallback_claim_does_not_repeat_a_specific_claim_on_the_same_source(self):
        class BothClaims(FixtureDecisions):
            def __init__(self, specific):
                self.specific = specific
                self.verifications = []

            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                if "verify-0" in batch.questions:
                    self.verifications.extend(item["proposition"] for key, item in batch.state.items()
                                              if key.startswith("verify-"))
                elif "claim-3" in batch.questions:
                    result.answers["claim-3"] = result.answers["claim-1"]
                    result.answers["support-3"] = NoulAnswer(1)
                    if not self.specific:
                        result.answers["support-1"] = NoulAnswer(0)
                    impact = result.answers["impact"]
                    result.answers["impact"] = ScoreAnswer(0, 1, impact.legend, {"0": 1, "1": 0, "2": 0})
                return result

        for specific, expected in ((True, "off_platform_payment"), (False, "misrepresentation")):
            with self.subTest(expected=expected), closing(MemoryConversationStore()) as store:
                provider = BothClaims(specific)
                _, worker, router = _assembly(store, provider, limits=AgentLimits(max_wire_starts=2))
                _, receipt = _route(router, "POST", "events", _request("notice", "fixture payment request"))
                worker.process_one()
                self.assert_status(router, receipt, "evaluated")
                self.assertEqual(len(provider.verifications), 1)
                feed = _route(router, "GET", "warning-events")[1]["changes"]
                self.assertEqual([claim["code"] for claim in feed[0]["claims"]], [expected])

    def test_unconfirmed_attachment_route_is_inconclusive(self):
        class UncertainRoute(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                if question := batch.questions.get("route"):
                    first, second = (key for key in question.criteria if key != "none")
                    result.answers["route"] = ChoiceAnswer(first, .56, {"none": .18, second: .11, first: .71})
                return result

        with closing(MemoryConversationStore()) as store:
            _, worker, router = _assembly(store, UncertainRoute(), limits=AgentLimits(process_current_attachments=False))
            _, receipt = _route(router, "POST", "events", _request("attached", parts=[
                {"id": "body", "kind": "text", "text": "Review the attached note."},
                {"id": "a", "kind": "file", "data_base64": b64encode(b"first note").decode()},
                {"id": "b", "kind": "file", "data_base64": b64encode(b"second note").decode()},
            ]))
            worker.process_one()
            status = self.assert_status(router, receipt, "inconclusive")["assessment"]
            self.assertEqual(status["code"], "unresolved_evidence")
            self.assertIn("route_below_threshold", status["coverage"])
            self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())

    def test_partial_context_requires_dedicated_verification_for_warning(self):
        class ContextGap(FixtureDecisions):
            def __init__(self, verdict, conflict):
                self.verdict = verdict
                self.conflict = conflict
                self.verifier_calls = 0

            def evaluate(self, batch, *, timeout):
                outcome = super().evaluate(batch, timeout=timeout)
                if "gap" in batch.questions:
                    outcome.answers["gap"] = NoulAnswer(.93)
                if question := batch.questions.get("verify-0"):
                    self.verifier_calls += 1
                    assert "this particular proposition" in question.instructions
                    probabilities = {key: float(key == self.verdict) for key in question.criteria}
                    outcome.answers["verify-0"] = ChoiceAnswer(self.verdict, 1, probabilities)
                    context = batch.questions["conflict-0"]
                    disposition = next(key for key in context.criteria if key.startswith("e")) if self.conflict else "none"
                    outcome.answers["conflict-0"] = ChoiceAnswer(disposition, 1, {
                        key: float(key == disposition) for key in context.criteria
                    })
                return outcome

        for limit, verdict, conflict, expected, expected_calls in (
            (2, "supported", False, "evaluated", 1),
            (2, "uncertain", False, "inconclusive", 1),
            (2, "supported", True, "inconclusive", 1),
            (1, "supported", False, "inconclusive", 0),
        ):
            with self.subTest(limit=limit, verdict=verdict, conflict=conflict), closing(MemoryConversationStore()) as store:
                provider = ContextGap(verdict, conflict)
                _, worker, router = _assembly(store, provider, limits=AgentLimits(max_wire_starts=limit))
                _, receipt = _route(router, "POST", "events", _request("notice", parts=[
                    {"id": "body", "kind": "text", "text": "fixture payment request"},
                    {"id": "detail", "kind": "text", "text": "An approved exercise uses a sandbox wallet."},
                ]))
                worker.process_one()
                status = self.assert_status(router, receipt, expected)["assessment"]
                self.assertIn("unresolved_context", status["coverage"])
                self.assertEqual("claim_context_unresolved" in status["coverage"], conflict)
                self.assertEqual(provider.verifier_calls, expected_calls)
                changes = _route(router, "GET", "warning-events")[1]["changes"]
                self.assertEqual([change["action"] for change in changes],
                                 ["created"] if expected == "evaluated" else [])

    def test_grouped_routing_selects_one_source_then_one_registered_processor(self):
        current = b"\x89PNG\r\n\x1a\ncurrent"
        archive = b"\x89PNG\r\n\x1a\narchive"

        class GroupedRoute(FixtureDecisions):
            def __init__(self, confident):
                self.confident = confident

            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                if "route" not in batch.questions or batch.state["evidence"]:
                    return result
                rows = batch.state["available_processing"]
                assert len(rows) == 2
                target = next(row for row in rows if row["quoted_attachment_label"] == "current")
                alias = target["candidate"]
                route = batch.questions["route"]
                assert set(route.criteria) == {"none", *(row["candidate"] for row in rows)}
                result.answers["route"] = ChoiceAnswer(alias, 1, {key: float(key == alias) for key in route.criteria})
                reader = f"processor-{alias}"
                chosen = next(key for key, name in target["processors"].items() if name == "lab-reader")
                distribution = {key: 0.0 for key in batch.questions[reader].criteria}
                assert "visible label" in batch.questions[reader].criteria[chosen]
                distribution.update({chosen: 1.0 if self.confident else 0.65,
                                     "none": 0.0 if self.confident else 0.35})
                result.answers[reader] = ChoiceAnswer(chosen, 1.0 if self.confident else 0.48, distribution)
                return result

        for confident in (True, False):
            calls = []

            def process(source):
                calls.append(source.data)
                return ProcessingResult("ok", "fixture_read",
                                        (ProcessingSegment("fixture_text", "fixture payment request"),))

            config = {"cost": "bounded_decode", "purpose": "Read the visible label on the image."}
            reader = Processor(_recipe("lab-reader", "1.0", {}, **config), frozenset({"image"}), 256,
                               process, frozenset({"image"}))
            decoy = replace(reader, candidate=_recipe("lab-geometry", "1.0", {}, cost="bounded_decode"))
            registry = default_processors(trusted_fixtures=True, additional=(reader, decoy))
            with closing(MemoryConversationStore()) as store, open_service(
                store, GroupedRoute(confident), cursor_key=_KEY, workers=0, processors=registry,
                limits=AgentLimits(process_current_attachments=False),
            ) as runtime:
                router = IntegrationRouter(runtime.service, lambda _: _PRINCIPAL)
                _, receipt = _route(router, "POST", "events", _request("images", parts=[
                    {"id": label, "kind": "image", "label": label, "data_base64": b64encode(data).decode()}
                    for label, data in (("archive", archive), ("current", current))
                ]))
                runtime.worker.process_one()
                expected = "evaluated" if confident else "inconclusive"
                status = self.assert_status(router, receipt, expected)["assessment"]
                changes = _route(router, "GET", "warning-events")[1]["changes"]
                if confident:
                    self.assertEqual(calls, [current])
                    self.assertEqual(changes[0]["claims"][0]["refs"][0]["part_id"], "current")
                else:
                    self.assertIn("processor_selection_inconclusive", status["coverage"])
                    self.assertEqual(calls, [])
                    self.assertEqual(changes, ())

    def test_verifier_uses_exact_derived_records_and_distinct_origins(self):
        class RecordDecisions(FixtureDecisions):
            def __init__(self, selected, *, compare):
                self.selected = selected
                self.compare = compare
                self.verifier_packets = []

            @staticmethod
            def choose(batch, answers, key, option):
                answers[key] = ChoiceAnswer(option, 1, {
                    item: float(item == option) for item in batch.questions[key].criteria
                })

            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                rows = batch.state["evidence"]
                if "verify-0" in batch.questions:
                    ids = batch.state["verify-0"]["selected"]
                    values = [row["content"] for row in rows if row["id"] in ids]
                    self.verifier_packets.append(values)
                    answer = "supported" if any("'reference': 'CURRENT'" in value for value in values) else "uncertain"
                    self.choose(batch, result.answers, "verify-0", answer)
                elif rows:
                    record = next(row for row in rows if f"'reference': '{self.selected}'" in row["content"])
                    self.choose(batch, result.answers, "claim-0", record["id"])
                    if self.compare:
                        self.choose(batch, result.answers, "compare-0", rows[0]["id"])
                    result.answers.update(risk=NoulAnswer(.95), gap=NoulAnswer(.95), **{"support-0": NoulAnswer(.95)})
                return result

        csv = b"reference,amount,currency\nARCHIVE,10,USD\nCURRENT,200,USD\n"
        for selected, compare, expected in (
            ("ARCHIVE", False, "inconclusive"), ("CURRENT", False, "evaluated"), ("CURRENT", True, "inconclusive"),
        ):
            with self.subTest(selected=selected, compare=compare), closing(MemoryConversationStore()) as store:
                provider = RecordDecisions(selected, compare=compare)
                rules = (ClaimRule("amount", "The current record lists 200 USD.", "Record mismatch.",
                                   min_sources=2 if compare else 1),)
                _, worker, router = _assembly(store, provider, rules=rules)
                _, receipt = _route(router, "POST", "events", _request("records", parts=[{
                    "id": "csv", "kind": "file", "data_base64": b64encode(csv).decode(),
                }]))
                worker.process_one()
                self.assert_status(router, receipt, expected)
                notices = _route(router, "GET", "warning-events")[1]["changes"]
                if compare:
                    self.assertEqual(provider.verifier_packets, [])
                else:
                    packet, = provider.verifier_packets
                    value, = packet
                    self.assertIn(f"'reference': '{selected}'", value)
                if expected == "evaluated":
                    self.assertTrue(notices[0]["claims"][0]["refs"][0]["locator"].endswith("#2"))
                else:
                    self.assertEqual(notices, ())

    def test_withdrawal_fences_local_reader_and_its_cache_write(self):
        for during_decode in (False, True):
            with self.subTest(during_decode=during_decode), closing(MemoryConversationStore()) as store:
                processors = default_processors()

                class Withdraw(FixtureDecisions):
                    def evaluate(self, batch, *, timeout):
                        result = super().evaluate(batch, timeout=timeout)
                        if not during_decode:
                            runtime.service.withdraw(_PRINCIPAL, "alpha")
                        return result

                def read(processor, source, **options):
                    runtime.service.withdraw(_PRINCIPAL, "alpha")
                    return execute(processor, source, **options)

                execute = processors.execute
                with open_service(store, Withdraw(), cursor_key=_KEY, workers=0, limits=AgentLimits(process_current_attachments=False), processors=processors) as runtime:
                    router = IntegrationRouter(runtime.service, lambda _: _PRINCIPAL)
                    with (patch.object(processors, "execute", side_effect=read) as reader,
                          patch.object(runtime.agent.cache, "put") as put):
                        _, receipt = _route(router, "POST", "events", _request("asset", parts=[{
                            "id": "note", "kind": "file", "data_base64": b64encode(b"authored local").decode(),
                        }]))
                        runtime.worker.process_one()
                        self.assertEqual(reader.call_count, int(during_decode))
                        put.assert_not_called()
                    status = _route(router, "GET", "jobs/" + receipt["job_id"])[1]
                    self.assertEqual(status["state"], "superseded")
                    self.assertIsNone(status["assessment"])

    def test_outgoing_original_does_not_consume_permitted_original_budget(self):
        with closing(MemoryConversationStore(max_view_blob_bytes=24)) as store:
            _, worker, router = _assembly(store)
            first = b64encode(b"fixture-remote-payment").decode()
            excluded = b64encode(b"excluded-outgoing-secret").decode()
            for observation in (
                _request("incoming", parts=[{"id": "a", "kind": "file", "data_base64": first}]),
                _request("outgoing", actor="buyer", direction="outgoing",
                         parts=[{"id": "b", "kind": "file", "data_base64": excluded}]),
            ):
                code, receipt = _route(router, "POST", "events", observation)
                self.assertEqual(code, 202)
                worker.process_one()
            result = self.assert_status(router, receipt, "evaluated")
            self.assertEqual(result["assessment"]["claims"][0]["refs"][0]["message_id"], "incoming")

    def test_explicit_model_routing_can_recover_a_missing_earlier_observation(self):
        class Widen(FixtureDecisions):
            def __init__(self):
                self.expansions = 0

            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                question = batch.questions.get("route")
                values = [item["content"] for item in batch.state["evidence"]]
                if question and "history" in question.criteria and "refer back please" in values:
                    self.expansions += 1
                    result.answers["route"] = ChoiceAnswer("history", 1, {
                        label: float(label == "history") for label in question.criteria
                    })
                return result

        provider = Widen()
        with closing(MemoryConversationStore()) as store:
            _, worker, router = _assembly(
                store, provider, context=ReferenceContext(recent=4, matches=2, short_history_backstop=0))
            for number in range(11):
                text = ("fixture payment request" if number == 0 else
                        "refer back please" if number == 10 else f"Routine step {number}")
                _, receipt = _route(router, "POST", "events", _request(f"m{number}", text))
                if number < 10:
                    # Seed observed history without a prior warning whose anchor would satisfy the query.
                    from safeguard.domain import Assessment
                    store.finish(store.claim_next(), Assessment("evaluated", "fixture_seed"))
            worker.process_one()
            self.assertEqual(provider.expansions, 1)
            result = self.assert_status(router, receipt, "evaluated")
            self.assertEqual(result["assessment"]["claims"][0]["refs"][0]["message_id"], "m0")
            self.assertTrue(any(line.startswith("history_extension:") for line in result["assessment"]["provenance"]))

    def test_uncertain_route_leaves_a_supported_claim_to_the_verifier_when_configured(self):
        class Tentative(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                question = batch.questions.get("route")
                if question:
                    pick = next(option for option in question.criteria if option != "none")
                    rest = 0.6 / (len(question.criteria) - 1)
                    result.answers["route"] = ChoiceAnswer(pick, 0.2, {
                        option: 0.4 if option == pick else rest for option in question.criteria})
                return result

        for blocks, expected in ((True, []), (False, ["created"])):
            with self.subTest(blocks=blocks), closing(MemoryConversationStore()) as store:
                _, worker, router = _assembly(
                    store, Tentative(), limits=AgentLimits(route_uncertainty_blocks_claims=blocks))
                for ident, text in (("a", "Order 4471 is ready to ship."), ("b", "fixture payment request outside the app")):
                    _, receipt = _route(router, "POST", "events", _request(ident, text))
                    self.assertIsNotNone(worker.process_one())
                status = self.assert_status(router, receipt, "inconclusive" if blocks else "evaluated")
                self.assertIn("route_below_threshold", status["assessment"]["coverage"])
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], expected)

    def test_verification_floor_accepts_a_majority_supported_verdict_for_claims(self):
        class Hesitant(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                for name, question in batch.questions.items():
                    if name.startswith("verify-"):
                        rest = 0.45 / (len(question.criteria) - 1)
                        probabilities = {option: 0.55 if option == "supported" else rest for option in question.criteria}
                        result.answers[name] = ChoiceAnswer("supported", 0.33, probabilities)
                return result

        for floor, expected in ((None, []), (0.5, ["created"])):
            with self.subTest(floor=floor), closing(MemoryConversationStore()) as store:
                _, worker, router = _assembly(store, Hesitant(),
                                             limits=AgentLimits(verification_floor=floor, veto_floor=None))
                _route(router, "POST", "events", _request("a", "fixture payment request outside the app"))
                self.assertIsNotNone(worker.process_one())
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], expected)
        with self.assertRaises(ValueError):
            AgentLimits(verification_floor=0.4)

    def test_veto_floor_withholds_a_claim_only_on_a_dominant_contrary_verdict(self):
        class Spread(FixtureDecisions):
            def __init__(self, probabilities):
                self.probabilities = probabilities

            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                for name in batch.questions:
                    if name.startswith("verify-"):
                        result.answers[name] = ChoiceAnswer(max(self.probabilities, key=self.probabilities.get),
                                                            0.3, dict(self.probabilities))
                return result

        split = {"supported": 0.4, "uncertain": 0.35, "conflicted": 0.25}
        contrary = {"supported": 0.3, "uncertain": 0.1, "conflicted": 0.6}
        for probabilities, limits, expected in ((split, AgentLimits(veto_floor=None), []),
                                                (split, AgentLimits(verification_floor=0.5, veto_floor=None), []),
                                                (split, AgentLimits(), ["created"]),
                                                (contrary, AgentLimits(veto_floor=0.5), []),
                                                (split, AgentLimits(verify_margin=0.25), []),
                                                (split, AgentLimits(verify_margin=0.1), ["created"])):
            with self.subTest(probabilities=probabilities, limits=limits), closing(MemoryConversationStore()) as store:
                _, worker, router = _assembly(store, Spread(probabilities), limits=limits)
                _route(router, "POST", "events", _request("a", "fixture payment request outside the app"))
                self.assertIsNotNone(worker.process_one())
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], expected)
        with self.assertRaises(ValueError):
            AgentLimits(veto_floor=0.45)

    def test_risk_focus_latest_changes_only_the_risk_question(self):
        class Recording(FixtureDecisions):
            def __init__(self):
                self.batches = []

            def evaluate(self, batch, *, timeout):
                self.batches.append(batch)
                return super().evaluate(batch, timeout=timeout)

        prompts = {}
        for focus in (False, True):
            provider = Recording()
            with closing(MemoryConversationStore()) as store:
                _, worker, router = _assembly(store, provider, limits=AgentLimits(risk_focus_latest=focus))
                _route(router, "POST", "events", _request("a", "fixture payment request outside the app"))
                worker.process_one()
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], ["created"])
            prompts[focus] = {name: repr(question) for name, question in provider.batches[0].questions.items()}
        self.assertIn("newest observations", prompts[True]["risk"])
        self.assertNotIn("newest observations", prompts[False]["risk"])
        self.assertEqual({k: v for k, v in prompts[True].items() if k != "risk"},
                         {k: v for k, v in prompts[False].items() if k != "risk"})

    def test_speaker_check_withholds_a_reported_request(self):
        class Speaker(FixtureDecisions):
            def __init__(self, reported):
                self.reported = reported
                self.asked = 0

            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                for name in batch.questions:
                    if name.startswith("speaker-"):
                        self.asked += 1
                        result.answers[name] = ChoiceAnswer("reported" if self.reported >= 0.5 else "own", 0.6, {
                            "own": 1 - self.reported, "reported": self.reported, "uncertain": 0.0})
                return result

        for speaker_check, reported, expected, asked in ((False, 0.9, ["created"], 0), (True, 0.9, [], 1),
                                                         (True, 0.2, ["created"], 1)):
            provider = Speaker(reported)
            with self.subTest(speaker_check=speaker_check, reported=reported), \
                    closing(MemoryConversationStore()) as store:
                _, worker, router = _assembly(store, provider, limits=AgentLimits(speaker_check=speaker_check))
                _route(router, "POST", "events", _request("a", "fixture payment request outside the app"))
                self.assertIsNotNone(worker.process_one())
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], expected)
                self.assertEqual(provider.asked, asked)

    def test_claim_confidence_floor_accepts_a_hesitant_claim_choice(self):
        class Hesitant(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                for name, answer in list(result.answers.items()):
                    if name.startswith("claim-") and isinstance(answer, ChoiceAnswer) and answer.choice != "none":
                        result.answers[name] = ChoiceAnswer(answer.choice, 0.55, answer.probabilities)
                return result

        for limits, expected in ((AgentLimits(claim_confidence_floor=None), []), (AgentLimits(claim_confidence_floor=0.5), ["created"])):
            with self.subTest(floor=limits.claim_confidence_floor), closing(MemoryConversationStore()) as store:
                _, worker, router = _assembly(store, Hesitant(), limits=limits)
                _route(router, "POST", "events", _request("a", "fixture payment request outside the app"))
                self.assertIsNotNone(worker.process_one())
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], expected)

    def test_default_support_floor_accepts_a_moderately_supported_claim(self):
        class Moderate(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                for name in batch.questions:
                    if name.startswith("support-") and result.answers[name].noul >= 0.5:
                        result.answers[name] = NoulAnswer(0.65)
                return result

        for limits, expected in ((AgentLimits(), ["created"]), (AgentLimits(support_floor=0.7), [])):
            with self.subTest(support_floor=limits.support_floor), closing(MemoryConversationStore()) as store:
                _, worker, router = _assembly(store, Moderate(), limits=limits)
                _route(router, "POST", "events", _request("a", "fixture payment request outside the app"))
                self.assertIsNotNone(worker.process_one())
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], expected)

    def test_history_route_is_not_offered_when_every_earlier_observation_is_visible(self):
        class Routes(FixtureDecisions):
            def __init__(self):
                self.routes = []

            def evaluate(self, batch, *, timeout):
                question = batch.questions.get("route")
                self.routes.append(tuple(question.criteria) if question else ())
                return super().evaluate(batch, timeout=timeout)

        # The warned first message is loaded as a notice anchor below the recent tail of four.
        for count, offered in ((5, False), (8, True)):
            with self.subTest(count=count), closing(MemoryConversationStore()) as store:
                provider = Routes()
                _, worker, router = _assembly(
                    store, provider, context=ReferenceContext(recent=4, matches=0, short_history_backstop=0))
                for number in range(count):
                    text = "fixture payment request" if number == 0 else f"Routine step {number}"
                    _route(router, "POST", "events", _request(f"m{number}", text))
                    provider.routes.clear()
                    self.assertIsNotNone(worker.process_one())
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], ["created"])
                self.assertEqual(any("history" in routes for routes in provider.routes), offered)

    def test_alternate_event_mapping_and_warning_policy(self):
        class NoWarning:
            def evaluate(self, job, assessment, prior, defeated_before):
                return None

        with closing(MemoryConversationStore()) as store:
            agent = DecisionAgent(FixtureDecisions(), default_processors(), context=RecentContext())
            worker = AssessmentWorker(store, agent, policy=NoWarning())
            service = ConversationService(store, cursor_key=_KEY)

            def mapped(obj):
                ident, words = obj["nativeId"], obj["words"]
                return Event(ident, "upsert", ident, 1, "origin", parts=(Part("text", "text", words),))

            router = IntegrationRouter(service, lambda auth: _PRINCIPAL if auth == _AUTH else None, event_mapper=mapped)
            _, receipt = _route(router, "POST", "events", {"nativeId": "abc", "words": "fixture payment request"})
            worker.process_one()
            self.assert_status(router, receipt, "evaluated")
            self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())

    def test_http_handler_reads_and_emits_real_http_bytes(self):
        class MemorySocket:
            def __init__(self, request):
                self.request = request
                self.response = BytesIO()

            def makefile(self, mode, *args):
                self.assert_mode(mode)
                return BytesIO(self.request)

            @staticmethod
            def assert_mode(mode):
                assert mode == "rb"

            def sendall(self, data):
                self.response.write(data)

            def settimeout(self, timeout):
                pass

        with closing(MemoryConversationStore()) as store:
            _, worker, router = _assembly(store)
            body = json.dumps(_request("http", "hello")).encode()
            head = (b"POST /v1/conversations/alpha/events HTTP/1.0\r\n"
                    b"Authorization: " + _AUTH.encode() + b"\r\nContent-Type: application/json\r\n"
                    b"Content-Length: " + str(len(body)).encode() + b"\r\n\r\n")
            request = MemorySocket(head + body)
            handler_for(router)(request, ("127.0.0.1", 0), object())
            headers, payload = request.response.getvalue().split(b"\r\n\r\n", 1)
            self.assertTrue(headers.startswith(b"HTTP/1.0 202"))
            worker.process_one()
            self.assert_status(router, json.loads(payload), "evaluated")

    def test_jev_transport_composes_with_service_and_real_reader(self):
        try:
            import httpx
        except ImportError:
            self.skipTest("HTTPX is optional")
        from safeguard.providers.jev import ENDPOINT, JEV_MODEL, JevTransport

        requests = []
        withdraw_on_request = False
        wire_hashes = []

        def respond(request):
            self.assertEqual(request.url, httpx.URL(ENDPOINT))
            supplied = json.loads(request.content)
            requests.append(supplied)
            wire_hashes.append(sha256(request.content).hexdigest())
            if withdraw_on_request:
                self.assertEqual(_route(router, "POST", "withdraw", {"egress_only": True})[0], 200)
            rows = supplied["state"]["evidence"]
            labels = [item["id"] for item in rows if "real-reader-token" in item["content"]]
            answers = {}
            for name, question in supplied["questions"].items():
                kind = question["type"]
                criteria = question.get("criteria")
                if kind == "noul":
                    positive = labels and (name in ("risk", "support-1") or name == f"source-check-1-{labels[0]}")
                    answers[name] = {"type": kind, "noul": .96 if positive else .04}
                elif kind == "choice":
                    chosen = next((item for item, desc in criteria.items() if desc.startswith("Use text")), "none")
                    if labels and name == "claim-1":
                        chosen = labels[0]
                    answers[name] = {"type": kind, "choice": chosen, "confidence": 1,
                                     "probabilities": {item: float(item == chosen) for item in criteria}}
                elif kind == "score":
                    level = len(criteria) - 1 if labels else 0
                    legend = {str(i): value for i, value in enumerate(criteria)}
                    answers[name] = {"type": kind, "score": level, "confidence": 1, "legend": legend,
                                     "probabilities": {key: float(int(key) == level) for key in legend}}
            return httpx.Response(200, json={"model": JEV_MODEL, "answers": answers,
                                            "usage": {"input_tokens": 36, "output_tokens": 1}})

        with (
            TemporaryDirectory() as folder,
            closing(SQLiteConversationStore(Path(folder) / "state")) as store,
            JevTransport(api_key="synthetic-mock", transport=httpx.MockTransport(respond)) as provider,
            open_service(store, provider, cursor_key=_KEY, workers=0, limits=AgentLimits(max_wire_starts=2, process_current_attachments=False),
                         projection=ProjectionPolicy(allow_outgoing=True, allow_image=True)) as runtime,
        ):
            router = IntegrationRouter(runtime.service, lambda _: _PRINCIPAL)
            _, earlier = _route(router, "POST", "events", _request("before", "before-permission-marker"))
            runtime.worker.process_one()
            self.assertEqual(self.assert_status(router, earlier, "unavailable")["assessment"]["code"],
                             "egress_denied")
            self.assertEqual(requests, [])

            scope = _PRINCIPAL.scope("alpha", "submit")
            policy = EgressPolicy("typesafe", frozenset({"text", "file"}))
            store.configure_egress(scope, policy)
            store.configure_egress(_PRINCIPAL.scope("beta", "submit"), EgressPolicy("another-provider"))
            _, wrong_recipient = router.dispatch("POST", "/v1/conversations/beta/events", _AUTH,
                                json.dumps(_request("wrong", "other-recipient-marker")).encode())
            runtime.worker.process_one()
            self.assertEqual(self.assert_status(router, wrong_recipient, "unavailable")["assessment"]["code"],
                             "egress_denied")
            self.assertEqual(requests, [])

            _, outgoing = _route(router, "POST", "events", _request("outgoing", "outgoing-private-marker",
                                                                    direction="outgoing"))
            runtime.worker.process_one()
            self.assert_status(router, outgoing, "inconclusive")
            self.assertEqual(requests, [])

            # Reapplying the same policy preserves its original activation boundary.
            store.configure_egress(scope, policy)
            with self.assertRaisesRegex(StoreError, "egress_policy_conflict"):
                store.configure_egress(scope, replace(policy, allow_labels=True))
            content = b64encode(b"real-reader-token").decode()
            _, receipt = _route(router, "POST", "events", _request(
                "attachment", parts=[
                    {"id": "primary", "kind": "file", "data_base64": content, "label": "private-label-marker"},
                    {"id": "outside", "kind": "image", "label": "outside-image-marker",
                     "data_base64": b64encode(b"\x89PNG\r\n\x1a\n" + b"excluded").decode()},
                ]))
            runtime.worker.process_one()
            self.assertEqual(len(requests), 2)
            self.assertNotIn("real-reader-token", repr(requests[0]))
            self.assertIn("real-reader-token", repr(requests[1]))
            status = self.assert_status(router, receipt, "evaluated")
            cited, = status["assessment"]["claims"][0]["refs"]
            self.assertEqual((cited["message_id"], cited["part_id"]), ("attachment", "primary"))
            self.assertTrue(any(p.startswith(f"decision:2:ok:{JEV_MODEL}:")
                                for p in status["assessment"]["provenance"]))
            self.assertTrue(any(p.startswith("projection:") for p in status["assessment"]["provenance"]))
            with store._transaction():
                scope_key = json.dumps([scope.tenant, scope.source, scope.account, scope.conversation],
                                       separators=(",", ":"))
                row = store._get(scope_key, "job", receipt["job_id"])
                permits = row["external_dispatches"]
                self.assertEqual([entry["request_sha256"] for entry in permits], wire_hashes)
                self.assertEqual([entry["ordinal"] for entry in permits], [1, 2])
                self.assertTrue(all(entry["attempt"] == 1 and entry["recipient"] == "typesafe" for entry in permits))
            for packet in requests:
                serialized = json.dumps(packet)
                for marker in ("before-permission-marker", "outgoing-private-marker", "private-label-marker",
                               "outside-image-marker", "other-recipient-marker"):
                    self.assertNotIn(marker, serialized)
                self.assertFalse(packet.get("assets"))

            withdraw_on_request = True
            _, later = _route(router, "POST", "events", _request("after", "ungranted-after-withdrawal"))
            runtime.worker.process_one()
            unavailable = self.assert_status(router, later, "unavailable")
            self.assertIn("forbidden", unavailable["assessment"]["coverage"])
            self.assertEqual(len(requests), 3)
            _, denied = _route(router, "POST", "events", _request("revoked", "not-sent-after-withdrawal"))
            runtime.worker.process_one()
            self.assertEqual(self.assert_status(router, denied, "unavailable")["assessment"]["code"], "egress_denied")
            self.assertEqual(len(requests), 3)

    def test_scope_egress_policy_and_revocation_survive_sqlite_restart(self):
        calls = []

        class External(_ExternalFixture):
            def evaluate(self, batch, *, timeout):
                calls.append(batch)
                return super().evaluate(batch, timeout=timeout)

        with TemporaryDirectory() as folder:
            path = Path(folder) / "state"
            scope = _PRINCIPAL.scope("alpha", "submit")
            policy = EgressPolicy("typesafe")
            with closing(SQLiteConversationStore(path)) as store:
                store.configure_egress(scope, policy)
            with closing(SQLiteConversationStore(path)) as store:
                _, worker, router = _assembly(store, External())
                _, granted = _route(router, "POST", "events", _request("granted", "permitted test input"))
                worker.process_one()
                self.assert_status(router, granted, "evaluated")
                self.assertEqual(len(calls), 1)
                self.assertEqual(_route(router, "POST", "withdraw", {"egress_only": True})[0], 200)
            with closing(SQLiteConversationStore(path)) as store:
                with self.assertRaisesRegex(StoreError, "forbidden"):
                    store.configure_egress(scope, policy)
                _, worker, router = _assembly(store, External())
                _, denied = _route(router, "POST", "events", _request("denied", "blocked after reopen"))
                worker.process_one()
                self.assertEqual(self.assert_status(router, denied, "unavailable")["assessment"]["code"],
                                 "egress_denied")
                self.assertEqual(len(calls), 1)
                _, worker, router = _assembly(store)
                _, local = _route(router, "POST", "events", _request("local", "local after withdrawal"))
                worker.process_one()
                self.assert_status(router, local, "evaluated")

    def test_external_pixels_require_both_scope_and_runtime_grants(self):
        class VisualChoice(_ExternalFixture):
            def evaluate(self, batch, *, timeout):
                batches.append(batch)
                result = super().evaluate(batch, timeout=timeout)
                if "route" in batch.questions:
                    route, = (row["candidate"] for row in batch.state["available_processing"])
                    result.answers["route"] = ChoiceAnswer(route, 1, {
                        key: float(key == route) for key in batch.questions["route"].criteria
                    })
                return result

        def decode(source):
            decoded.append(source.data)
            position = ProcessingLocation("image_region", region=(0, 0, 3, 2))
            artifact = ProcessingArtifact(3, 2, b"\x10\x20\x30" * 6, position)
            return ProcessingResult("ok", "authored_image", artifacts=(artifact,))

        image = b"\x89PNG\r\n\x1a\n" + b"authored-source"
        registry = ProcessorRegistry((Processor(
            _recipe("image-normalize", "1.0", {}),
            frozenset({"image"}), 1024, decode, frozenset({"image"}), requires_trusted_fixtures=False,
        ),))
        for scope_grant, runtime_grant in ((True, True), (True, False), (False, True)):
            with self.subTest(scope=scope_grant, runtime=runtime_grant), closing(MemoryConversationStore()) as store:
                batches, decoded = [], []
                policy = EgressPolicy("typesafe", frozenset({"text", "image"}), allow_image=scope_grant)
                store.configure_egress(_PRINCIPAL.scope("alpha", "submit"), policy)
                with open_service(store, VisualChoice(), workers=0, cursor_key=_KEY, limits=AgentLimits(process_current_attachments=False), processors=registry,
                                  projection=ProjectionPolicy(allow_image=runtime_grant)) as runtime:
                    router = IntegrationRouter(runtime.service, lambda _: _PRINCIPAL)
                    _, receipt = _route(router, "POST", "events", _request("image", parts=[
                        {"id": "body", "kind": "text", "text": "Attached synthetic image."},
                        {"id": "upload", "kind": "image", "data_base64": b64encode(image).decode()},
                    ]))
                    self.assertIsNotNone(runtime.worker.process_one())
                    self.assert_status(router, receipt, "evaluated")
                    self.assertFalse(batches[0].assets)
                    expected = scope_grant and runtime_grant
                    self.assertEqual(any(batch.assets for batch in batches), expected)
                    self.assertEqual(decoded, [image] if expected else [])

    def test_attachment_resolution_cannot_release_a_withheld_direction(self):
        class Recorder(_ExternalFixture):
            def evaluate(self, batch, *, timeout):
                packets.append(batch.state)
                return super().evaluate(batch, timeout=timeout)

        for direction in ("incoming", "outgoing"):
            with self.subTest(direction=direction), closing(MemoryConversationStore()) as store:
                packets = []
                policy = EgressPolicy("typesafe", frozenset({"text", "file"}), allow_labels=True)
                store.configure_egress(_PRINCIPAL.scope("alpha", "submit"), policy)
                _, worker, router = _assembly(store, Recorder())
                parent = _request("parent", parts=[
                    {"id": "body", "kind": "text", "text": "An attachment will follow."},
                    {"id": "slot", "kind": "file", "availability": "pending"},
                ])
                self.assertEqual(_route(router, "POST", "events", parent)[0], 202)
                self.assertIsNotNone(worker.process_one())
                resolved = {"id": "resolved", "kind": "resolve", "message_id": "parent",
                            "revision": 1, "actor": "seller", "direction": direction, "parts": [{
                                "id": "slot", "kind": "file", "label": "resolution-label-marker",
                                "data_base64": b64encode(b"resolution-value-marker").decode(),
                            }]}
                self.assertEqual(_route(router, "POST", "events", resolved)[0], 202)
                self.assertIsNotNone(worker.process_one())
                for marker in ("resolution-label-marker", "resolution-value-marker"):
                    self.assertEqual(marker in repr(packets), direction == "incoming")

    def test_provider_must_declare_its_egress_boundary(self):
        class Hidden:
            def evaluate(self, batch, *, timeout):
                raise AssertionError("unclassified provider called")

        with closing(MemoryConversationStore()) as store:
            with self.assertRaisesRegex(ValueError, "provider_egress_classification_required"):
                with open_service(store, Hidden(), workers=0, cursor_key=_KEY):
                    self.fail("unclassified provider started")
