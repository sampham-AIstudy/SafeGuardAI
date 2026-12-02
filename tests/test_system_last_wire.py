"""A recipient mismatch formed on the last wire keeps its source check (strategic review finding F8)."""

from contextlib import closing
import json
import unittest

from safeguard.decisions import (Box, BoxAnswer, BoxCoordinates, Choice, ChoiceAnswer, DecisionResult, Noul,
                                 NoulAnswer, Score, ScoreAnswer)
from safeguard.engine.agent import DEFAULT_RULES, DecisionAgent
from safeguard.processing import default_processors
from safeguard.service.application import AssessmentWorker, ConversationService, Principal
from safeguard.service.http import IntegrationRouter
from safeguard.storage.conversations import MemoryConversationStore

_AUTH = "Bearer authored-fixture"
_PRINCIPAL = Principal("consumer", "tenant", "source", "account", frozenset({"alpha"}),
                       frozenset({"submit", "read", "ack", "withdraw"}))
_MISMATCH = [rule.code for rule in DEFAULT_RULES].index("recipient_mismatch")


class _Scripted:
    """Authored answers: a mismatch between an early and a late destination; optionally always take a route."""

    external_recipient = None

    def __init__(self, take_route):
        self.take_route = take_route
        self.batches = []

    def evaluate(self, batch, *, timeout):
        rows = batch.state.get("evidence", ())
        new = next((row["id"] for row in rows if "999888777" in row["content"]), None)
        old = next((row["id"] for row in rows if "111222333" in row["content"]), None)
        answers = {}
        for name, question in batch.questions.items():
            if isinstance(question, Noul):
                yes = name in ("risk", f"support-{_MISMATCH}") or name.startswith("source-check-")
                answers[name] = NoulAnswer(.95 if yes else .05)
            elif isinstance(question, Choice):
                pick = {f"claim-{_MISMATCH}": new, f"compare-{_MISMATCH}": old}.get(name, "none")
                if name == "route" and self.take_route or name.startswith("processor-"):
                    pick = next((key for key in question.criteria if key != "none"), "none")
                elif name.startswith("verify-"):
                    pick = "supported"
                elif name.startswith("status-"):
                    pick = "unrelated"
                if pick not in question.criteria:
                    pick = next(iter(question.criteria))
                answers[name] = ChoiceAnswer(pick, 1, {key: float(key == pick) for key in question.criteria})
            elif isinstance(question, Score):
                legend = {str(index): text for index, text in enumerate(question.criteria)}
                answers[name] = ScoreAnswer(2.0, 1, legend, {key: float(key == "2") for key in legend})
            elif isinstance(question, Box):
                answers[name] = BoxAnswer(BoxCoordinates(.1, .4, .1, .4), 1)
        self.batches.append(set(batch.questions))
        return DecisionResult("ok", answers=answers, provider="scripted")


def _run(take_route):
    provider = _Scripted(take_route)
    agent = DecisionAgent(provider, default_processors(trusted_fixtures=True))
    messages = [("seller", "For order AB-1024 please pay account 111222333 at Vietcombank.")]
    messages += [("seller" if i % 2 else "helper", f"Note {i}: the item ships in 2 days, size 4{i}.") for i in range(1, 12)]
    messages += [("seller", "Update for order AB-1024: pay account 999888777 instead, today only.")]
    with closing(MemoryConversationStore()) as store:
        service = ConversationService(store, cursor_key=b"s" * 32, cache=agent.cache)
        worker = AssessmentWorker(store, agent)
        router = IntegrationRouter(service, lambda token: _PRINCIPAL if token == _AUTH else None)
        for index, (actor, text) in enumerate(messages, 1):
            event = {"id": f"m{index}", "kind": "upsert", "message_id": f"m{index}", "revision": 1,
                     "actor": actor, "direction": "incoming", "parts": [{"id": "body", "kind": "text", "text": text}]}
            assert router.dispatch("POST", "/v1/conversations/alpha/events", _AUTH, json.dumps(event).encode())[0] == 202
            job = worker.process_one()
        return store.job_status(job.scope, job.id).assessment, provider


class LastWireTests(unittest.TestCase):
    def test_mismatch_survives_when_the_last_wire_is_an_assessment(self):
        verified, _ = _run(take_route=False)
        self.assertEqual([claim.code for claim in verified.claims], ["recipient_mismatch"])
        last, provider = _run(take_route=True)
        self.assertTrue(any(name.startswith(f"source-check-{_MISMATCH}-") for name in provider.batches[-1]))
        self.assertEqual((last.status, [claim.code for claim in last.claims]),
                         ("evaluated", ["recipient_mismatch"]))


if __name__ == "__main__":
    unittest.main()
