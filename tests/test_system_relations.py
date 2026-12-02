"""Application-provided message relations: contract, storage, retrieval and correction binding."""

from contextlib import closing
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from types import SimpleNamespace

from safeguard.domain import Assessment, Claim, Event, EvidenceRef, Part, Relation, Scope, event_digest
from safeguard.engine.policy import EvidenceWarningPolicy
from safeguard.engine.agent import AgentLimits, DecisionAgent
from safeguard.engine.context import ReferenceContext
from safeguard.processing import default_processors
from safeguard.service.application import AssessmentWorker, ConversationService, Principal
from safeguard.service.http import IntegrationRouter, canonical_event
from safeguard.storage.conversations import MemoryConversationStore, SQLiteConversationStore
from safeguard.decisions import ChoiceAnswer
from safeguard.engine.correction import CONFIRMED
from safeguard.service.fixture import FixtureDecisions


class _StatusFixture(FixtureDecisions):
    """Labels any authored confirmation as a confirmed cancellation, whatever it refers to."""

    def evaluate(self, batch, *, timeout):
        result = super().evaluate(batch, timeout=timeout)
        rows = {row["id"]: row for row in batch.state.get("evidence", ())}
        for name, question in batch.questions.items():
            if name.startswith("status-"):
                status = (CONFIRMED if "fixture correction confirmed" in rows[name.removeprefix("status-")]["content"]
                          else "unrelated")
                result.answers[name] = ChoiceAnswer(status, 1, {o: float(o == status) for o in question.criteria})
        return result

_AUTH = "Bearer authored-fixture"
_PRINCIPAL = Principal("consumer", "tenant", "source", "account", frozenset({"alpha"}),
                       frozenset({"submit", "read", "ack", "withdraw"}))
_SCOPE = Scope("tenant", "source", "account", "alpha")


def _event(ident, text, actor, relations=()):
    return {"id": ident, "kind": "upsert", "message_id": ident, "revision": 1, "actor": actor,
            "direction": "incoming", "parts": [{"id": "body", "kind": "text", "text": text}],
            **({"relations": [dict(kind=k, message_id=m) for k, m in relations]} if relations else {})}


def _service(store):
    provider = _StatusFixture()
    agent = DecisionAgent(provider, default_processors(trusted_fixtures=True), limits=AgentLimits(max_wire_starts=2))
    service = ConversationService(store, cursor_key=b"s" * 32, cache=agent.cache)
    worker = AssessmentWorker(store, agent)
    router = IntegrationRouter(service, lambda token: _PRINCIPAL if token == _AUTH else None)
    return provider, worker, router


def _feed(router):
    _, feed = router.dispatch("GET", "/v1/conversations/alpha/warning-events", _AUTH, b"")
    return [change["action"] for change in feed["changes"]]


class RelationContractTests(unittest.TestCase):
    def test_validation_and_digest_stability(self):
        plain = Event("a", "upsert", "a", 1, "seller", parts=(Part("body", "text", "hi"),))
        linked = Event("a", "upsert", "a", 1, "seller", parts=(Part("body", "text", "hi"),),
                       relations=(Relation("reply_to", "m0"),))
        self.assertEqual(event_digest(plain), event_digest(canonical_event(_event("a", "hi", "seller"))))
        self.assertNotEqual(event_digest(plain), event_digest(linked))
        for bad in (lambda: Relation("thread", "m0"), lambda: Relation("forwards", "m0"),
                    lambda: Relation("reply_to", None),
                    lambda: Event("a", "upsert", "a", 1, "seller", relations=(Relation("reply_to", "a"),)),
                    lambda: Event("a", "upsert", "a", 1, "seller",
                                  relations=(Relation("quotes", "m0"), Relation("quotes", "m0"))),
                    lambda: Event("a", "delete", "a", 2, relations=(Relation("forwards"),)),
                    lambda: canonical_event({**_event("a", "hi", "seller"), "relations": [{"kind": "reply_to",
                                             "message_id": "m0", "extra": 1}]})):
            with self.assertRaises(ValueError):
                bad()

    def test_relations_persist_across_reopen(self):
        with TemporaryDirectory() as scratch:
            path = Path(scratch) / "state"
            for factory, reopen in ((MemoryConversationStore, False), (lambda: SQLiteConversationStore(path), True)):
                with self.subTest(reopen=reopen):
                    store = factory()
                    store.admit(_SCOPE, canonical_event(_event("m1", "order AB-1024", "seller")))
                    store.admit(_SCOPE, canonical_event(_event("m2", "ok", "buyer", [("reply_to", "m1")])))
                    store.admit(_SCOPE, canonical_event(_event("m3", "fwd", "buyer", [("forwards", None)])))
                    if reopen:
                        store.close()
                        store = factory()
                    with closing(store):
                        observations = _last_view(store)
                    relations = {item.message_id: item.relations for item in observations}
                    self.assertEqual(relations, {"m1": (), "m2": (Relation("reply_to", "m1"),),
                                                 "m3": (Relation("forwards"),)})


def _last_view(store, **selection):
    """Settle queued jobs in order and return the view of the last one."""
    observations = None
    while (job := store.claim_next()) is not None:
        observations = store.view(job, recent=8, **selection)
        store.finish(job, Assessment("evaluated", "no_supported_risk"))
    return observations


class RelationServiceTests(unittest.TestCase):
    def test_reply_binds_a_correction_without_an_identifier(self):
        with closing(MemoryConversationStore()) as store:
            provider, worker, router = _service(store)
            steps = (
                (_event("a", "fixture payment request outside the app for order AB-1024", "seller"), ["created"]),
                (_event("b", "fixture correction confirmed, that one is canceled", "moderator"), ["created"]),
                (_event("c", "fixture correction confirmed, this is canceled", "moderator", [("reply_to", "a")]),
                 ["created", "retracted"]),
            )
            for event, expected in steps:
                self.assertEqual(router.dispatch("POST", "/v1/conversations/alpha/events", _AUTH,
                                                 json.dumps(event).encode())[0], 202)
                worker.process_one()
                self.assertEqual(_feed(router), expected)

    def test_a_corrected_warning_is_not_reasserted_from_the_same_evidence(self):
        with closing(MemoryConversationStore()) as store:
            _, worker, router = _service(store)
            steps = (
                (_event("a", "fixture payment request outside the app for order AB-1024", "seller"), ["created"]),
                (_event("b", "fixture correction confirmed for order AB-1024", "moderator"), ["created", "retracted"]),
                (_event("c", "Thanks, I will pay in the app.", "buyer"), ["created", "retracted"]),
            )
            for event, expected in steps:
                self.assertEqual(router.dispatch("POST", "/v1/conversations/alpha/events", _AUTH,
                                                 json.dumps(event).encode())[0], 202)
                worker.process_one()
                self.assertEqual(_feed(router), expected)
            self.assertEqual([claim.refs[0].message_id for claim in store.defeated(_SCOPE)], ["a"])

    def test_policy_still_warns_on_new_evidence_after_a_correction(self):
        def claim(message_id):
            return Claim("off_platform_payment", "seller", "object", (EvidenceRef(message_id, 1, "body"),), "")

        policy, job = EvidenceWarningPolicy(), SimpleNamespace(id="job")
        evaluated = lambda *claims: Assessment("evaluated", "supported_risk", claims=claims)
        self.assertIsNone(policy.evaluate(job, evaluated(claim("a")), None, (claim("a"),)))
        proposal = policy.evaluate(job, evaluated(claim("a"), claim("d")), None, (claim("a"),))
        self.assertEqual((proposal.action, [c.refs[0].message_id for c in proposal.claims]), ("created", ["d"]))

    def test_forward_or_reply_to_another_order_keeps_the_warning(self):
        cases = (
            [("x", "fixture correction confirmed for order AB-1024", "moderator", [("forwards", None)])],
            [("o", "Order CD-2048 also needs a payment link.", "buyer", ()),
             ("x", "fixture correction confirmed, that one is canceled", "moderator", [("reply_to", "o")])],
        )
        for later in cases:
            with self.subTest(later=later[-1][0:2]), closing(MemoryConversationStore()) as store:
                _, worker, router = _service(store)
                events = [_event("a", "fixture payment request outside the app for order AB-1024", "seller")]
                events += [_event(ident, text, actor, links) for ident, text, actor, links in later]
                for event in events:
                    self.assertEqual(router.dispatch("POST", "/v1/conversations/alpha/events", _AUTH,
                                                     json.dumps(event).encode())[0], 202)
                    worker.process_one()
                self.assertEqual(_feed(router), ["created"])

    def test_reference_context_looks_up_an_identifier_found_in_derived_text(self):
        with closing(MemoryConversationStore()) as store:
            store.admit(_SCOPE, canonical_event(_event("m1", "For order HD-5521 pay Lakeview Bank.", "seller")))
            for number in range(2, 12):
                store.admit(_SCOPE, canonical_event(_event(f"m{number}", f"Chat line {number}.", "buyer")))
            store.admit(_SCOPE, canonical_event(_event("m12", "Invoice attached.", "seller")))
            found = None
            while (job := store.claim_next()) is not None:
                context = ReferenceContext(recent=4)
                found = context.lookup(store, job, "INVOICE HD-5521 pay to Orchard Bank")
                named = context.lookup(store, job, "Payee: Lakeview")
                empty = context.lookup(store, job, "ok, so be it")
                store.finish(job, Assessment("evaluated", "no_supported_risk"))
            # The job's own message is always part of a view; the lookup adds only the identifier match.
            self.assertEqual([item.message_id for item in found.observations], ["m1", "m12"])
            self.assertEqual([item.message_id for item in named.observations], ["m1", "m12"])
            self.assertEqual(empty.observations, ())

    def test_reference_context_loads_an_old_reply_target(self):
        with closing(MemoryConversationStore()) as store:
            store.admit(_SCOPE, canonical_event(_event("m1", "Deposit for the cabin is due.", "host")))
            for number in range(2, 12):
                store.admit(_SCOPE, canonical_event(_event(f"m{number}", f"Chat line {number}.", "guest")))
            store.admit(_SCOPE, canonical_event(_event("m12", "Yes, send it there.", "host", [("reply_to", "m1")])))
            window = None
            while (job := store.claim_next()) is not None:
                window = ReferenceContext(recent=4).load(store, job, None)
                store.finish(job, Assessment("evaluated", "no_supported_risk"))
            self.assertIn("m1", {item.message_id for item in window.observations})
            self.assertNotIn("m3", {item.message_id for item in window.observations})


if __name__ == "__main__":
    unittest.main()
