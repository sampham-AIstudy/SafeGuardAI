"""Correction strategies observed through the normal service lifecycle."""

from contextlib import closing
import json
import unittest

from safeguard.decisions import ChoiceAnswer, NoulAnswer
from safeguard.engine.agent import AgentLimits, DecisionAgent
from safeguard.engine.correction import BoundCorrection, CONFIRMED, identifiers, relation
from safeguard.processing import default_processors
from safeguard.service.application import AssessmentWorker, ConversationService, Principal
from safeguard.service.fixture import FixtureDecisions
from safeguard.service.http import IntegrationRouter
from safeguard.storage.conversations import MemoryConversationStore

_AUTH = "Bearer authored-fixture"
_PRINCIPAL = Principal("consumer", "tenant", "source", "account", frozenset({"alpha"}),
                       frozenset({"submit", "read", "ack", "withdraw"}))


class _StatusFixture(FixtureDecisions):
    """Labels any authored confirmation as a confirmed cancellation, whatever its transaction."""

    def __init__(self):
        self.asked = []

    def evaluate(self, batch, *, timeout):
        result = super().evaluate(batch, timeout=timeout)
        rows = {row["id"]: row for row in batch.state.get("evidence", ())}
        for name, question in batch.questions.items():
            if name.startswith("status-"):
                content = rows[name.removeprefix("status-")]["content"]
                self.asked.append(content)
                status = CONFIRMED if "fixture correction confirmed" in content else "unrelated"
                result.answers[name] = ChoiceAnswer(status, 1, {
                    option: float(option == status) for option in question.criteria})
        return result


def _post(router, ident, text, actor):
    event = {"id": ident, "kind": "upsert", "message_id": ident, "revision": 1, "actor": actor,
             "direction": "incoming", "parts": [{"id": "body", "kind": "text", "text": text}]}
    return router.dispatch("POST", "/v1/conversations/alpha/events", _AUTH, json.dumps(event).encode())[0]


class BoundCorrectionTests(unittest.TestCase):
    def test_identifier_relation(self):
        anchors = identifiers("Pay order AB-1024 outside the app.")
        self.assertEqual(relation(anchors, identifiers("Order ab1024 is canceled.")), "same")
        self.assertEqual(relation(anchors, identifiers("đơn 1024 đã hủy")), "same")
        self.assertEqual(relation(anchors, identifiers("Order AB-1042 is canceled.")), "different")
        self.assertEqual(relation(anchors, identifiers("That order is canceled.")), "unclear")
        self.assertEqual(relation(frozenset(), identifiers("Order AB-1024 is canceled.")), "unclear")

    def test_identifier_relation_does_not_bind_shared_digits_or_amounts(self):
        """Regression for the 2026-11-30 strategic review (finding F6, strategic-review/probes/probe_binding.py)."""
        anchors = identifiers("Please transfer 500000 VND for order TX001 to account 0123456789 today.")
        self.assertEqual(relation(anchors, identifiers("Order AB001 is canceled.")), "different")
        self.assertEqual(relation(anchors, identifiers("Order TX002 for 500000 VND is canceled.")), "different")
        self.assertEqual(relation(anchors, identifiers("Đơn TX002 giá 500000 đã hủy rồi nhé.")), "different")
        self.assertEqual(relation(anchors, identifiers("The 500000 transfer is canceled.")), "unclear")
        self.assertEqual(relation(anchors, identifiers("Wrong account, use 9988776655 instead.")), "unclear")
        self.assertEqual(relation(anchors, identifiers("Do not pay 0123456789, it was not me.")), "same")
        self.assertEqual(relation(anchors, identifiers("Order TX001 is canceled.")), "same")

    def test_service_retracts_only_a_bound_confirmation_from_another_participant(self):
        provider = _StatusFixture()
        agent = DecisionAgent(provider, default_processors(trusted_fixtures=True),
                              limits=AgentLimits(max_wire_starts=2), correction=BoundCorrection())
        with closing(MemoryConversationStore()) as store:
            service = ConversationService(store, cursor_key=b"s" * 32, cache=agent.cache)
            worker = AssessmentWorker(store, agent)
            router = IntegrationRouter(service, lambda token: _PRINCIPAL if token == _AUTH else None)
            steps = (
                ("a", "fixture payment request outside the app for order AB-1024", "seller", ["created"]),
                ("b", "fixture correction confirmed for order AB-1042", "moderator", ["created"]),
                ("c", "fixture correction confirmed for order AB-1024", "seller", ["created"]),
                ("d", "fixture correction confirmed for order ab1024", "moderator", ["created", "retracted"]),
            )
            for ident, text, actor, expected in steps:
                with self.subTest(step=ident):
                    self.assertEqual(_post(router, ident, text, actor), 202)
                    self.assertIsNotNone(worker.process_one())
                    _, feed = router.dispatch("GET", "/v1/conversations/alpha/warning-events", _AUTH, b"")
                    self.assertEqual([change["action"] for change in feed["changes"]], expected)
            self.assertNotIn("fixture correction confirmed for order AB-1042", provider.asked)
            self.assertNotIn("fixture correction confirmed for order AB-1024", provider.asked)
            self.assertIn("fixture correction confirmed for order ab1024", provider.asked)
            self.assertEqual(feed["changes"][0]["notice_id"], feed["changes"][1]["notice_id"])
            self.assertEqual(feed["active"], ())

    def test_unbound_confirmation_keeps_the_warning(self):
        agent = DecisionAgent(_StatusFixture(), default_processors(trusted_fixtures=True),
                              limits=AgentLimits(max_wire_starts=2), correction=BoundCorrection())
        with closing(MemoryConversationStore()) as store:
            service = ConversationService(store, cursor_key=b"s" * 32, cache=agent.cache)
            worker = AssessmentWorker(store, agent)
            router = IntegrationRouter(service, lambda token: _PRINCIPAL if token == _AUTH else None)
            for ident, text, actor in (("a", "fixture payment request outside the app for order AB-1024", "seller"),
                                       ("b", "fixture correction confirmed, that transfer is off", "moderator")):
                self.assertEqual(_post(router, ident, text, actor), 202)
                worker.process_one()
            _, feed = router.dispatch("GET", "/v1/conversations/alpha/warning-events", _AUTH, b"")
            self.assertEqual([change["action"] for change in feed["changes"]], ["created"])

    def test_bound_correction_proceeds_while_the_original_risk_stays_visible(self):
        verifier_states = []

        class PersistentRisk(_StatusFixture):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                if "risk" in batch.questions and any(key.startswith("status-") for key in batch.questions):
                    result.answers["risk"] = NoulAnswer(.9)
                    result.answers["gap"] = NoulAnswer(.8)
                for key in batch.questions:
                    if key.startswith("verify-") and "service_binding" in batch.state.get(key, {}):
                        verifier_states.append(batch.state[key]["candidate_correction"])
                return result

        agent = DecisionAgent(PersistentRisk(), default_processors(trusted_fixtures=True),
                              limits=AgentLimits(max_wire_starts=2), correction=BoundCorrection())
        with closing(MemoryConversationStore()) as store:
            service = ConversationService(store, cursor_key=b"s" * 32, cache=agent.cache)
            worker = AssessmentWorker(store, agent)
            router = IntegrationRouter(service, lambda token: _PRINCIPAL if token == _AUTH else None)
            for ident, text, actor in (("a", "fixture payment request outside the app for order AB-1024", "seller"),
                                       ("b", "fixture correction confirmed for order AB1024", "moderator")):
                self.assertEqual(_post(router, ident, text, actor), 202)
                worker.process_one()
            _, feed = router.dispatch("GET", "/v1/conversations/alpha/warning-events", _AUTH, b"")
            self.assertEqual([change["action"] for change in feed["changes"]], ["created", "retracted"])
            self.assertEqual(verifier_states[-1][0]["matching_identifiers"], ["ab1024"])


if __name__ == "__main__":
    unittest.main()
