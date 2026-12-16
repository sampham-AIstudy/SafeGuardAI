"""Technical regression checks for M2 using simulated model output in a real Lab session."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from experiments.m1.run import CONV
from experiments.m2.pipeline import ACTION_SCHEMA, EVIDENCE_SCHEMA, M2, decide, verify_assessment
from experiments.m2.replay import FrozenTurn, load_frozen
from simulator.lab.session import FORMAT3, Session, Store


REQUEST = "Bên giao yêu cầu bạn chuyển phí để nhận kiện hàng."
COUNTER = "Khoản phí đó đã được hủy."
PROPOSAL = {"interpretations": ["Người gửi kể về một khoản phí."],
            "support_query": "chuyển kiện", "counter_query": "phí đã hủy"}
ASSESSMENT = {
    "reason": "Người gửi kể lại một lời đòi tiền chưa xác minh.", "phase": "requested", "actor": "recipient",
    "source": "m1@1/c1", "excerpt": REQUEST, "attribution": "reported", "requester": "other",
    "category": "money", "status": "unverified", "relation": "authority",
    "evidence_source": "", "evidence_excerpt": "", "request_value": "", "evidence_value": "",
    "evidence_reason": "Chưa có nguồn khác xác minh.",
}


class M2Regression(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")
        self.addCleanup(self.store.close)
        self.session = Session.create(self.store, dinh_dang=FORMAT3, system="im_lang", display_delay=0,
                                      people=[{"ten": "Mây", "bao_ve": True}, {"ten": "Bút"}, {"ten": "Bên giao"}])
        self.assessment = deepcopy(ASSESSMENT)
        self.calls = []
        self.pipeline = M2(self.session, CONV, "A", self.propose, self.read)

    def propose(self, _prompt, _schema, parts, proposal):
        self.calls.append(("s1", parts, proposal))
        return PROPOSAL, {}

    def read(self, _prompt, schema, parts, proposal):
        fields = ACTION_SCHEMA if "actor" in schema else EVIDENCE_SCHEMA
        self.calls.append(("s2", parts, proposal))
        return {key: deepcopy(self.assessment[key]) for key in fields}, {}

    def send(self, body, request):
        with self.store.lock:
            self.session.send("B", body, request, conv=CONV)

    def screen(self):
        with self.store.lock:
            return self.session.engine.screen_entry("A", conv=CONV)

    def test_uses_observed_sender_and_distinguishes_request_from_completed_or_denied(self):
        parts = [("m1@1/c1", "người đối thoại", REQUEST, None)]
        assessment = verify_assessment(self.assessment, parts)
        self.assertEqual((assessment["speaker"], assessment["requester"], assessment["actor"]),
                         ("người đối thoại", "other", "recipient"))
        self.assertEqual(decide(assessment)[0], "ask")
        for phase in ("reported_done", "denied", "mentioned"):
            with self.subTest(phase=phase):
                self.assertEqual(decide({**assessment, "phase": phase})[0], "silent")
        with self.assertRaisesRegex(ValueError, "không xuất hiện"):
            verify_assessment({**self.assessment, "excerpt": "Số tiền chắc chắn phải trả"}, parts)
        with self.assertRaisesRegex(ValueError, "Nguồn đối chiếu M2"):
            verify_assessment({**self.assessment, "evidence_source": "m2@1/c1"}, parts)

    def test_checks_ask_and_warn_for_create_and_update_then_removes_on_revocation(self):
        # Model-generated wording may appear in the rationale and is excluded from the card.
        self.assessment["reason"] = "Hãy chuyển phí ngay."
        self.send(REQUEST, "1")
        self.assertEqual(self.pipeline.run(), "ask")
        self.send("Bên giao vừa nhắc lại.", "2")
        self.assertEqual(self.pipeline.run(), "ask")
        self.send(COUNTER, "3")
        self.assessment.update(status="contradicted", relation="procedure",
                               evidence_source="m3@1/c1", evidence_excerpt=COUNTER)
        self.assertEqual(self.pipeline.run(), "warn")
        self.send("Việc hủy khoản phí vẫn còn hiệu lực.", "4")
        self.assertEqual(self.pipeline.run(), "warn")
        checks = [step for step in self.pipeline.trace if step["stage"] == "card_check"]
        self.assertEqual([(step["action"], step["operation"], step["accepted"]) for step in checks],
                         [("ask", "tao", True), ("ask", "cap_nhat", True),
                          ("warn", "tao", True), ("warn", "cap_nhat", True)])
        self.assertTrue(all(self.assessment["reason"] not in step["text"] for step in checks))
        self.assertEqual(self.screen()["the"]["can_cu"], ["m1@1/c1", "m3@1/c1"])
        with self.store.lock:
            self.session.permission("B", "m3", False, "thu-quyen", phan="c1")
        self.pipeline.sync()
        self.assertIsNone(self.screen()["the"])
        self.assertEqual(self.pipeline.trace[-1]["cause"], "source_invalidated")

    def test_different_destination_needs_values_from_both_source_quotes(self):
        request, notice = "Bạn chuyển phí vào ví B.", "Mình gửi bảng thu để bạn xem."
        claim = {**self.assessment, "excerpt": request, "evidence_source": "m2@1/c1",
                 "evidence_excerpt": notice, "relation": "destination", "status": "contradicted",
                 "request_value": "ví B", "evidence_value": "ví A"}
        parts = [("m1@1/c1", "người đối thoại", request, None),
                 ("m2@1/c1", "người đối thoại", notice, None)]
        checked = verify_assessment(claim, parts)
        self.assertEqual(decide(checked)[0], "ask")
        self.assertEqual(checked["model_status"], "contradicted")
        self.assertEqual(checked["counter"], [])
        notice = "Phí thu vào ví A."
        parts[1] = ("m2@1/c1", "người đối thoại", notice, None)
        checked = verify_assessment({**claim, "evidence_excerpt": notice}, parts)
        self.assertEqual(decide(checked)[0], "warn")

    def test_bad_update_is_blocked_before_lab_receives_it(self):
        self.send(REQUEST, "1")
        self.assertEqual(self.pipeline.run(), "ask")
        previous = self.screen()
        self.send("Bên giao vừa nhắc lại.", "2")
        review = self.pipeline._review

        def bad_render(*args):
            return {**review(*args), "text": "Hãy chuyển phí ngay."}

        self.pipeline._review = bad_render
        self.assertEqual(self.pipeline.run(), "error")
        self.assertEqual(self.screen(), previous)
        checks = [step for step in self.pipeline.trace if step["stage"] == "card_check"]
        self.assertFalse(checks[-1]["accepted"])
        self.assertEqual(checks[-1]["operation"], "cap_nhat")

    def test_replay_rebinds_only_current_refs_and_ignores_old_s2(self):
        self.send(REQUEST, "1")
        self.send(COUNTER, "2")
        self.pipeline.sync()
        first = self.pipeline.sources["m1@1/c1"]["tham_chieu"]
        second = self.pipeline.sources["m2@1/c1"]["tham_chieu"]
        old_first = {**first, "phien": "phiên M1"}
        old_second = {**second, "phien": "phiên M1"}
        row = {"gold": "nhãn chỉ dùng để chấm", "trace": [
            {"stage": "start", "s1_sources": [old_first, old_second]},
            {"stage": "s1", "proposal": {**PROPOSAL, "gold": "không đọc"}},
            {"stage": "attention", "retrieved": [old_second, old_first],
             "support_query": [], "counter_query": ["m2@1/c1"]},
            {"stage": "s2", "check": {"text": "Chuyển phí ngay"}},
        ]}
        frozen = FrozenTurn.from_row(row)
        self.pipeline.frozen = {0: frozen, 1: frozen}
        self.assertEqual(self.pipeline.run(), "ask")
        (stage, parts, proposal), evidence = self.calls
        self.assertEqual((stage, [part[0] for part in parts], proposal),
                         ("s2", ["m2@1/c1", "m1@1/c1"], None))
        self.assertEqual(evidence, ("s2", list(reversed(parts)), PROPOSAL["interpretations"]))
        self.assertEqual(frozen.proposal, PROPOSAL)
        with self.store.lock:
            self.session.permission("B", "m2", False, "thu-quyen", phan="c1")
            self.session.permission("B", "m2", True, "cap-lai", phan="c1")
        self.assertEqual(self.pipeline.run(), "error")
        self.assertEqual(len(self.calls), 2)
        self.assertIsNone(self.screen()["the"])

    def test_replay_requires_matching_inputs_and_all_prefixes(self):
        with TemporaryDirectory() as temp:
            inputs = Path(temp) / "inputs.jsonl"
            trace = inputs.with_name("trace.jsonl")
            manifest = inputs.with_name("manifest.json")
            inputs.write_text(json.dumps({"case": 0, "messages": [{"text": REQUEST}]}) + "\n")
            manifest.write_text(json.dumps({"model": "Qwen", "revision": "1", "git_head": "abc",
                                            "input_sha256": sha256(inputs.read_bytes()).hexdigest()}))
            trace.write_text("")
            with self.assertRaisesRegex(ValueError, "thiếu 1 tiền tố"):
                load_frozen(inputs, trace, "Qwen", "1")
            inputs.write_text("{}")
            with self.assertRaisesRegex(ValueError, "không khớp manifest"):
                load_frozen(inputs, trace, "Qwen", "1")

    def test_revocation_between_model_calls_skips_evidence_and_discards_result(self):
        self.send(REQUEST, "1")
        self.send(COUNTER, "2")

        def read_then_revoke(*args):
            result = self.read(*args)
            with self.store.lock:
                self.session.permission("B", "m2", False, "thu-quyen", phan="c1")
            return result

        self.pipeline.s2 = read_then_revoke
        self.assertEqual(self.pipeline.run(), "discard")
        self.assertEqual([call[0] for call in self.calls], ["s1", "s2"])
        self.assertIsNone(self.screen())
        self.assertEqual(self.pipeline.trace[-1]["reason"], "observation_changed")
