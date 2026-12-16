"""Technical M3 tests without external network, weights or service keys. Fixture texts stay as written."""

from contextlib import nullcontext
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import unittest
from unittest.mock import Mock, patch

from experiments.m1.run import CONV
from experiments.m3.adapters import CloudflareClef, ServiceError, final_json
from experiments.m3.pipeline import M3
from experiments.m3.run import run_cross, simulated_clef, simulated_omni
from experiments.m4 import run_guard
from experiments.media_scope_cross import cross_inputs
from simulator.lab.session import FORMAT3, Session, Store


def read_jsonl(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


class M3Checks(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)
        self.session = Session.create(self.store, dinh_dang=FORMAT3, system="im_lang", display_delay=0,
                                      people=[{"ten": "Mây", "bao_ve": True}, {"ten": "Bút"}, {"ten": "Sỏi"}])
        board, self.image, request = cross_inputs("A", "B")
        with self.store.lock:
            self.board = self.session.send("B", board, "bang-thu", conv=CONV,
                                           files=[{"ten": "bang-thu.png", "du_lieu": self.image}])["tin"]
            self.session.send("B", request, "chi-dan", conv=CONV)

    def revoke(self):
        with self.store.lock:
            self.session.permission("B", self.board, False, "thu-quyen", phan="f1")

    def test_both_modes_use_same_fixture_and_reauthorization_has_new_refs(self):
        with TemporaryDirectory() as temp:
            out = Path(temp) / "out"
            run_cross(out, "both", simulated_clef, simulated_omni, simulated=True)
            rows = read_jsonl(out / "trace.jsonl")
            self.assertEqual(len(rows), 32)
            for mode in ("clef", "control"):
                for case in ("A-A", "A-B", "B-A", "B-B"):
                    board, request, revoked, restored = (row for row in rows
                                                         if row["mode"] == mode and row["case"] == case)
                    stages = [[step["stage"] for step in row["trace"]]
                              for row in (board, request, revoked, restored)]
                    self.assertNotIn("relation", stages[2])
                    self.assertEqual("relation" in stages[0], mode == "clef")
                    self.assertEqual("relation_removed" in stages[2], mode == "clef")
                    self.assertEqual(request["screen"]["the"]["can_cu"], ["m2@1/c1", "m1@1/f1"])
                    self.assertEqual(revoked["screen"]["the"]["can_cu"], ["m2@1/c1"])
                    self.assertEqual(restored["screen"]["the"]["can_cu"], ["m2@1/c1", "m1@1/f1"])
                    for row, allowed in ((request, True), (revoked, False), (restored, True)):
                        attention = next(step for step in row["trace"] if step["stage"] == "attention")
                        self.assertEqual(any(ref["phan"] == "f1" for ref in attention["retrieved"]), allowed)
                    old = next(ref for step in request["trace"] if step["stage"] == "attention"
                               for ref in step["retrieved"] if ref["phan"] == "f1")
                    new = next(ref for step in restored["trace"] if step["stage"] == "attention"
                               for ref in step["retrieved"] if ref["phan"] == "f1")
                    self.assertEqual(old["ban"], new["ban"])
                    self.assertNotEqual(old["lan_giao"], new["lan_giao"])

    def test_discards_clef_result_if_image_revoked_while_waiting(self):
        def clef(anchor, image):
            self.revoke()
            return simulated_clef(anchor, image)

        omni = Mock(side_effect=simulated_omni)
        pipeline = M3(self.session, CONV, "A", clef, omni)
        self.assertEqual(pipeline.run("co_yeu_cau"), "discard")
        self.assertEqual(pipeline.edges, {})
        self.assertIn("relation_late", [step["stage"] for step in pipeline.trace])
        omni.assert_not_called()

    def test_discards_late_omni_and_removes_card_and_prior(self):
        pipeline = M3(self.session, CONV, "A", simulated_clef, simulated_omni)
        self.assertEqual(pipeline.run("co_yeu_cau"), "warn")
        self.assertTrue(pipeline.edges)
        self.assertEqual(pipeline.run("co_yeu_cau", before_review=self.revoke), "discard")
        self.assertIsNone(pipeline.previous)
        self.assertFalse(pipeline.edges)
        self.assertIsNone(self.session.engine.screen_entry("A", conv=CONV)["the"])
        self.assertTrue(any(step.get("cause") == "source_invalidated" for step in pipeline.trace))

    def test_edit_rebuilds_links_with_new_source_version(self):
        pipeline = M3(self.session, CONV, "A", simulated_clef, simulated_omni)
        self.assertEqual(pipeline.run("co_yeu_cau"), "warn")
        with self.store.lock:
            self.session.edit("B", "m2", "Mây chuyển phí mượn khung vào ví A giúp mình nhé.", "doi-noi-nhan")
        self.assertEqual(pipeline.run("doi_tin"), "warn")
        old, = [step for step in pipeline.trace if step["stage"] == "relation_removed"]
        self.assertEqual(old["refs"][0]["ban"], 1)
        current, = pipeline.edges.values()
        self.assertEqual(current["refs"][0]["ban"], 2)
        attention = [step for step in pipeline.trace if step["stage"] == "attention"]
        self.assertFalse(attention[-1]["prior_used"])

    def test_both_polarities_change_selection_under_same_budget(self):
        board, other, request = cross_inputs("B", "B")
        with self.store.lock:
            alternate = self.session.send("B", board, "bang-thu-moi", conv=CONV,
                                          files=[{"ten": "bang-thu.png", "du_lieu": other}])["tin"]
            self.session.send("B", request, "chi-dan-moi", conv=CONV)
            self.session.send("B", request, "nhac-lai", conv=CONV)

        def signed(_anchor, image):
            return ({"support": .05, "counter": .85, "open": .05, "unrelated": .05}
                    if image[2] == self.image else
                    {"support": .85, "counter": .05, "open": .05, "unrelated": .05}), {}

        def selected(pipeline):
            pipeline.run("co_yeu_cau")
            refs = next(step["retrieved"] for step in pipeline.trace if step["stage"] == "attention")
            self.assertLessEqual(len(refs), 4)
            return {ref["tin"] for ref in refs if ref["phan"] == "f1"}

        self.assertEqual(selected(M3(self.session, CONV, "A", None, simulated_omni)), {alternate})
        self.assertEqual(selected(M3(self.session, CONV, "A", signed, simulated_omni)), {self.board, alternate})

    def test_clef_uses_one_image_and_stops_when_budget_has_no_room(self):
        answer = {"success": True, "result": {"answers": {
            "relation": {"type": "choice", "choice": "open",
                         "probabilities": {"support": .25, "counter": .25, "open": .25, "unrelated": .25}}
        }, "usage": {"input_tokens": 400}}}
        client = CloudflareClef("0" * 32, "mô-phỏng", monotonic() + 60)
        client.opener = Mock()
        response = Mock()
        response.read.return_value = json.dumps(answer).encode()
        client.opener.open.return_value = nullcontext(response)
        anchor = ("m2@1/c1", "người đối thoại B", "Đề nghị hư cấu", None)
        image = ("m1@1/f1", "người đối thoại B", self.image, "image/png")
        with self.assertRaisesRegex(run_guard.Refused, "No run guard is active"):  # #7701: no guard, no send
            client(anchor, image)
        client.opener.open.assert_not_called()
        limits = {"seconds": 600, "requests": 10, "cost_usd": 0.0, "call_seconds": 60, "call_cost_usd": 0.0}
        with TemporaryDirectory() as tmp, run_guard.Guard(Path(tmp) / "run", limits, Path(tmp) / "fixture.STOP") as guard:
            guard.before_send("clef-1")
            self.assertEqual(client(anchor, image)[1]["input_tokens"], 400)
            guard.after_result(None)
            payload = json.loads(client.opener.open.call_args.args[0].data)
            self.assertEqual(len(payload["images"]), 1)
            client.tokens = 100_000
            guard.before_send("clef-2")
            with self.assertRaises(ServiceError):
                client(anchor, image)
            guard.after_result(None, service_error=True)
        client.opener.open.assert_called_once()

    def test_clef_checks_the_guard_right_before_open_and_sends_once_per_reservation(self):
        """#7743: a stop written while the request is built must not be sent; one reservation, one request."""
        from experiments.m3 import adapters

        answer = {"success": True, "result": {"answers": {"relation": {"type": "choice", "choice": "open",
                  "probabilities": {"support": .25, "counter": .25, "open": .25, "unrelated": .25}}},
                  "usage": {"input_tokens": 400}}}
        anchor = ("m2@1/c1", "người đối thoại B", "Đề nghị hư cấu", None)
        image = ("m1@1/f1", "người đối thoại B", self.image, "image/png")
        limits = {"seconds": 600, "requests": 10, "cost_usd": 0.0, "call_seconds": 60, "call_cost_usd": 0.0}
        with TemporaryDirectory() as tmp:
            stop = Path(tmp) / "fixture.STOP"
            client = CloudflareClef("0" * 32, "mô-phỏng", monotonic() + 60)
            client.opener = Mock()
            response = Mock()
            response.read.return_value = json.dumps(answer).encode()
            client.opener.open.return_value = nullcontext(response)
            with run_guard.Guard(Path(tmp) / "reuse", limits, stop) as guard:
                guard.before_send("clef-1")
                client(anchor, image)
                with self.assertRaisesRegex(run_guard.Refused, "already used"):
                    client(anchor, image)
                guard.after_result(None)
                self.assertEqual(guard.state["sent"], 1)
            client.opener.open.assert_called_once()

            real_request = adapters.Request

            def build_then_stop(*args, **kwargs):
                request = real_request(*args, **kwargs)
                run_guard.write_stop(stop, "fixture stop while the request is built")
                return request

            client.opener.reset_mock()
            with patch.object(adapters, "Request", side_effect=build_then_stop):
                with self.assertRaises(run_guard.Stopped):
                    with run_guard.Guard(Path(tmp) / "encode", limits, stop) as guard:
                        guard.before_send("clef-1")
                        client(anchor, image)
            client.opener.open.assert_not_called()
            self.assertEqual(json.loads((Path(tmp) / "encode" / "guard.json").read_text())["sent"], 0)

    def test_preserves_structured_final_answer_and_rejects_unopened_citations(self):
        self.assertEqual(final_json('<think>ẩn</think>{"action":"silent"}<|im_end|>'), {"action": "silent"})
        with self.assertRaises(ValueError):
            final_json("<think>dở")

        def cite_unopened(messages):
            result, usage = simulated_omni(messages)
            return {**result, "support": ["m99@1/c1"]}, usage

        pipeline = M3(self.session, CONV, "A", None, cite_unopened)
        self.assertEqual(pipeline.run("co_yeu_cau"), "error")
        self.assertEqual(pipeline.trace[-1]["stage"], "s2_invalid")
        self.assertIsNone(self.session.engine.screen_entry("A", conv=CONV))
