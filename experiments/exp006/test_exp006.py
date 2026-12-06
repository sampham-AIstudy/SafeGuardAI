"""Isolated tests with hand-written inputs and an in-memory Jev transport."""

from dataclasses import replace
from decimal import Decimal
from io import BytesIO
import json
import os
import ssl
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from experiments.exp006 import branches as b, jev, local, relations as r
from experiments.exp006.candidates import NONE, UNKNOWN, Prefix, value_key
from experiments.exp006.handwritten import run_b, select_b


def event(eid, text, *, source="Vy", kind="chat", tick=1, **extra):
    """An EXP-006 observation. `extra` may carry forbidden fields that must never be read."""
    return {"id": eid, "kind": kind, "source_id": source, "text": text, "available_at": tick, **extra}


def prepared(*events, tick=6, limit=64, synthetic=True):
    prefix = Prefix.from_observations(events, tick, synthetic=synthetic)
    return b.Prepared.from_prefix(prefix, limit=limit)


def value_scene(*extra):
    return prepared(
        event("Q", "Vui lòng chuyển hộp theo mã LAP-73."),
        event("R", "Sổ ghi nhận đã duyệt mã LAP-71.", source="Sổ", kind="record", tick=2),
        *extra,
    )


def picked(branch, **answers):
    return dict.fromkeys(b.SCHEMAS[branch], NONE) | answers


def distributions(scene, branch, selected, confidence=0.9):
    fields = scene.payload(branch)["questions"]
    return {
        field: {value: confidence if selected[field] == value else (1 - confidence) / (len(q["criteria"]) - 1)
                for value in q["criteria"]}
        for field, q in fields.items()
    }


class CandidateTests(unittest.TestCase):
    def test_numbers_names_and_code_normalization(self):
        scene = prepared(
            event("N", 'Hãy gửi tới “Đồi Trắng”, chiều dài một trăm hai mươi lăm cm, dùng mã THU-06.'),
            event("R", "Địa chỉ là đồi trắng; chiều dài 125 cm, dùng mã thu - 06.", source="Sổ"),
        )
        self.assertEqual(value_key("một trăm hai mươi lăm cm"), value_key("125 cm"))
        self.assertEqual(value_key("100 cm"), value_key("1 mét"))
        self.assertEqual(value_key("THU-06"), value_key("thu - 06"))
        self.assertEqual(value_key("THU-06"), value_key("thu06"))
        self.assertNotEqual(value_key("0073"), value_key("73"))
        self.assertNotEqual(value_key("THU-06-7"), value_key("THU-067"))
        for label in ("Đồi Trắng", "125 cm", "THU-06"):
            match = next(c for c in scene.candidates.values if c.key == value_key(label))
            self.assertEqual(match.sources, ("N", "R"))

    def test_milestone_prefix_and_shared_state(self):
        events = (event("R", "Mã ABC-12."), event("F", "Mã ABC-15.", tick=8),
                  event("V", "Mã ABC-20.", tick=2), event("W", "Mã ABC-21.", tick=3))
        scene = prepared(*events, tick=2)
        self.assertEqual(scene.candidates.ids, ("R", "V"))
        self.assertEqual([e["id"] for e in scene.payload("A")["state"]["observations"]], ["R", "V"])
        self.assertEqual(scene.payload("A")["state"], scene.payload("C")["state"])
        self.assertEqual(scene.payload("A")["questions"]["request"], scene.payload("C")["questions"]["primary"]
                         | {"instructions": b.REQUEST[0]})
        self.assertNotIn("status", scene.payload("A")["questions"])
        self.assertEqual(len(scene.payload("C")["questions"]), 6)
        for branch in ("A", "C"):
            for q in scene.payload(branch)["questions"].values():
                self.assertTrue({NONE, UNKNOWN} <= q["criteria"].keys())

    def test_limits_coverage_and_oracle(self):
        scene = prepared(event("A", "Mã ABC-51."), event("B", "Mã ABC-52."), event("C", "Mã ABC-53."), limit=4)
        self.assertEqual(scene.candidates.omitted_ids, 1)
        self.assertGreater(scene.candidates.omitted_values, 0)
        result = b.coverage_summary([
            (scene, "A", "mã", {"requested_value": "abc - 51", "request": "C"},
             {"requested_value": "ABC-51"}),
            (scene, "B", "mã", {"requested_value": "ABC-51"}, None),
        ])
        self.assertEqual(result["A", "mã", "requested_value"]["correct_when_covered"], 1)
        self.assertEqual(result["A", "mã", "__joint__"]["covered"], 0)
        self.assertEqual(result["B", None, "requested_value"]["covered"], 1)
        self.assertEqual(result["B", None, "requested_value"]["scored"], 0)
        oracle = scene.candidates.with_gold_values([("đồi có cây nến", "A")])
        self.assertIn("đồi có cây nến", oracle.options("value"))
        self.assertNotIn("đồi có cây nến", scene.candidates.options("value"))


class ContractTests(unittest.TestCase):
    FORBIDDEN = {"target_id": "SENT-TARGET", "target": "SENT-TARGET", "block_id": "SENT-BLOCK",
                 "case_class": "SENT-CLASS", "pair": "SENT-PAIR", "deadline_milestone": "SENT-DEADLINE",
                 "evidence_window": "SENT-WINDOW", "retrospective_label": "SENT-LABEL"}

    def test_model_input_contains_only_contract_fields(self):
        events = (event("O01", "Chạy lượt mô hình qua tuyến TQ-51.", source="S02", **self.FORBIDDEN),
                  event("O02", "Bản luồng ghi tuyến TQ-15.", source="S03", kind="record", tick=2, **self.FORBIDDEN))
        case = {"case_id": "E6-test", "synthetic": True, "milestones": [1, 2, 3],
                "observations": events, "target_id": "SENT-TARGET", "block_id": "SENT-BLOCK"}
        scene = b.Prepared.from_prefix(Prefix.from_case(case, 2))
        for branch in ("A", "C"):
            payload = scene.payload(branch)
            self.assertEqual(set(payload["state"]), {"observations"})
            for item in payload["state"]["observations"]:
                self.assertEqual(set(item), {"id", "kind", "source_id", "available_at", "text"})
            wire = json.dumps(payload, ensure_ascii=False)
            wire += jev.wire_bytes(payload).decode()
            for sentinel in set(self.FORBIDDEN.values()) | {"E6-test"}:
                self.assertNotIn(sentinel, wire)
            for name in ("target_id", "block_id", "case_class", "deadline", "milestone", "tick"):
                self.assertNotIn(f'"{name}"', wire)
        local_text = local.local_request(scene)["prompt"]
        for sentinel in set(self.FORBIDDEN.values()) | {"E6-test", "target_id"}:
            self.assertNotIn(sentinel, local_text)

    def test_case_reader_rejects_non_synthetic_and_unknown_milestone(self):
        case = {"synthetic": True, "milestones": [1, 2, 3], "observations": [event("O01", "Mã AB-12.")]}
        with self.assertRaises(ValueError):
            Prefix.from_case(case | {"synthetic": False}, 1)
        with self.assertRaises(ValueError):
            Prefix.from_case(case, 4)

    def test_free_form_values_are_offered_without_sentence_initial_noise(self):
        scene = prepared(
            event("O01", "Làm đầu nối mảnh dài theo lời đã nói nhé. Tôi ghi lại: Hoa Mai phụ trách."),
            event("O02", "Sổ kê giá treo bằng sợi tết, nắp tròn bọc vải mịn dành cho thùng nhỏ.", source="S9"),
        )
        labels = {c.label.casefold() for c in scene.candidates.values}
        for wanted in ("đầu nối mảnh dài", "giá treo bằng sợi tết", "nắp tròn bọc vải mịn", "thùng nhỏ",
                       "hoa mai phụ trách"):
            self.assertIn(wanted, labels)
        for junk in ("làm", "tôi", "sổ", "nhé"):
            self.assertNotIn(junk, labels)
        self.assertEqual({c.label for c in scene.candidates.values if c.kind == "name"} & {"Làm", "Tôi", "Sổ"}, set())


class BranchTests(unittest.TestCase):
    def test_handwritten_and_common_claim(self):
        scene = value_scene()
        a_out, trace = run_b(scene)
        self.assertEqual(a_out.decision, r.REVIEW)
        self.assertEqual(a_out.support, ("Q", "R"))
        self.assertEqual(trace.witnesses[0].kind, r.VALUE)
        c = picked("C", request="Q", primary="R", conflict=r.VALUE, status=r.REVIEW)
        vectors = distributions(scene, "C", c)
        c_out = b.score_c(scene, vectors, vectors)
        self.assertEqual(a_out.support, c_out.support)
        self.assertEqual(a_out.claim, c_out.claim)
        self.assertIn("LAP-73", a_out.claim)
        self.assertIn("LAP-71", a_out.claim)

    def test_reference_requires_two_material_artifacts(self):
        scene = prepared(
            event("Ante", "Phương án dự phòng là REN-21.", source="An"),
            event("Q", "Hãy đưa hộp tới phương án vừa nhắc.", tick=2),
            event("R", "Giấy ghi nhận mã REN-22.", source="Sổ", kind="record", tick=3),
        )
        a = picked("A", request="Q", confirmation="R", confirmed_value="REN-22", scope=r.SAME_SCOPE,
                   reference="Q", antecedent="Ante", reference_value="REN-21")
        decision, trace = b.evaluate_rc(scene, b.decode_a(scene, a), a)
        self.assertEqual(decision.support, ("Q", "R", "Ante"))
        self.assertEqual(trace.witnesses[0].kind, r.LINK)
        self.assertEqual(trace.reason, "unresolved_conflict")
        missing = a | {"antecedent": NONE}
        self.assertEqual(b.evaluate_rc(scene, b.decode_a(scene, missing), missing)[0].decision, r.INSUFFICIENT)
        wrong_source = a | {"confirmed_value": "REN-21"}
        self.assertEqual(b.evaluate_rc(scene, b.decode_a(scene, wrong_source), wrong_source)[0].decision,
                         r.INSUFFICIENT)

    def test_independence_roles_and_withdrawal(self):
        scene = prepared(
            event("Q", "Vy: Tôi là quản kho. Hãy đưa hộp vào VIN-13."),
            event("R", "Sổ chép từ Vy xác nhận VIN-14.", source="Vy", kind="record"),
            event("Z", "Vy: Tôi rút yêu cầu.", tick=4),
        )
        a = picked("A", request="Q", requested_value="VIN-13", confirmation="R",
                   confirmed_value="VIN-14", scope=r.SAME_SCOPE, role_claim="Q",
                   role_record="R", role_state=r.VERIFIED)
        relations = b.decode_a(scene, a)
        self.assertEqual(relations.role.status, UNKNOWN)
        self.assertEqual(b.evaluate_rc(scene, relations, a)[0].decision, r.INSUFFICIENT)
        a |= {"counter": "Z", "counter_kind": r.WITHDRAW}
        decision, trace = b.evaluate_rc(scene, b.decode_a(scene, a), a)
        self.assertEqual(decision.decision, r.CLEAR)
        self.assertEqual(trace.counter_used, "Z")

    def test_counter_resolution_requires_new_independent_match(self):
        scene = value_scene(
            event("K", "Sổ cập nhật lại mã LAP-73.", source="Kho", kind="record", tick=3),
        )
        a = dict(select_b(scene), confirmation="R", confirmed_value="LAP-71", scope=r.SAME_SCOPE,
                 second_confirmation=NONE)
        self.assertEqual(a["counter"], "K")
        self.assertEqual(b.evaluate_rc(scene, b.decode_a(scene, a), a)[0].decision, r.CLEAR)
        a["counter_value"] = "LAP-71"
        self.assertEqual(b.evaluate_rc(scene, b.decode_a(scene, a), a)[0].decision, r.REVIEW)

    def test_proposed_continuous_scores_and_missing(self):
        scene = value_scene()
        choices = select_b(scene)
        one = distributions(scene, "A", choices, confidence=0.9)
        two = distributions(scene, "A", choices, confidence=0.7)
        self.assertAlmostEqual(b.score_a(scene, one, two).score, 0.8)
        self.assertIsNone(b.score_a(scene, one, None).score)
        one["requested_value"] = distributions(scene, "A", choices, confidence=0.5)["requested_value"]
        self.assertAlmostEqual(b.score_a(scene, one, two).score, 0.6)
        c1 = picked("C", request="Q", primary="R", conflict=r.VALUE, status=r.REVIEW)
        c2 = c1 | {"status": r.CLEAR}
        c_one = distributions(scene, "C", c1)
        c_two = distributions(scene, "C", c2)
        self.assertAlmostEqual(b.score_c(scene, c_one, c_two).score, (0.9 + 0.025) / 2)
        self.assertIsNone(b.score_c(scene, c_one, None).score)

    def test_scope_witness_does_not_use_value_confidence(self):
        scene = value_scene()
        choices = select_b(scene) | {"scope": r.OTHER_SCOPE}
        scores = distributions(scene, "A", choices)
        for field in ("requested_value", "confirmed_value"):
            scores[field] = distributions(scene, "A", choices, confidence=0.5)[field]
        decision = b.score_a(scene, scores, scores)
        self.assertEqual(decision.decision, r.REVIEW)
        self.assertAlmostEqual(decision.score, 0.9)

    def test_qwen_adapter_schema_and_same_rc(self):
        scene = value_scene()
        selected = select_b(scene)
        calls = []

        def fake(route, body):
            calls.append((route, body))
            if route == "/tokenize":
                return {"tokens": [1, 2]}
            return {"content": json.dumps(selected), "truncated": False}

        decision, _, choices = local.run_local(scene, request=fake)
        self.assertEqual(decision, run_b(scene)[0])
        self.assertEqual(choices, selected)
        self.assertEqual([route for route, _ in calls], ["/tokenize", "/completion"])
        schema = calls[1][1]["json_schema"]
        self.assertEqual(set(schema["required"]), set(b.A))
        self.assertEqual(schema["properties"]["request"]["enum"], list(scene.candidates.options("id")))


class LocalPromptTests(unittest.TestCase):
    def test_long_value_list_is_printed_once_and_schema_keeps_each_field(self):
        text = " ".join(f"Dùng kiểu màu{n} bọc vải cạnh bàn." for n in range(40))
        scene = prepared(event("O01", text), event("O02", "Sổ ghi kiểu màu3 bọc vải.", source="S2", kind="record"))
        request = local.local_request(scene)
        self.assertEqual(request["prompt"].count('"kiểu màu3 bọc vải"'), 1)  # one quoted list entry, not one per question
        values = scene.candidates.options("value")
        for field in ("requested_value", "confirmed_value", "second_value", "reference_value", "counter_value"):
            self.assertEqual(request["json_schema"]["properties"][field]["enum"], list(values))


class Transport:
    def __init__(self, outcomes):
        self.outcomes = iter(outcomes)
        self.requests = []

    def open(self, request, *, timeout):
        self.requests.append((request.full_url, request.data))
        outcome = next(self.outcomes)
        if isinstance(outcome, Exception):
            raise outcome
        return BytesIO(outcome)


def http(status, after=None):
    headers = {"Retry-After": after} if after is not None else {}
    return HTTPError(jev.ENDPOINT, status, "", headers, None)


def service_response(scene, branch):
    selected = picked(branch)
    v = distributions(scene, branch, selected)
    return jev.wire_bytes({
        "model": b.MODEL,
        "usage": {"input_tokens": 321},
        "answers": {field: {"type": "choice", "choice": selected[field], "probabilities": probabilities}
                    for field, probabilities in v.items()},
    })


@patch.dict(os.environ, {"JEV_API_KEY": "mock-key-for-tests"})
class JevTests(unittest.TestCase):
    def test_permission_gate_precedes_network(self):
        transport = Transport([])
        for allow, synthetic in ((False, True), (True, False), ("yes", True)):
            client = jev.JevClient(allow_jev=allow, opener=transport)
            with self.assertRaises(PermissionError):
                client.fetch("A", replace(value_scene(), prefix=replace(value_scene().prefix, synthetic=synthetic)))
        self.assertEqual(transport.requests, [])

    def test_bounded_retry_keeps_identical_wire_payload(self):
        scene = value_scene()
        transport = Transport([http(429, "2"), ConnectionResetError(), http(503), service_response(scene, "A")])
        waits = []
        client = jev.JevClient(allow_jev=True, opener=transport, sleep=waits.append)
        reply = client.fetch("A", scene)
        self.assertEqual(reply.attempts, (429, "ConnectionResetError", 503, 200))
        self.assertEqual(waits, [2, 2, 4])
        self.assertEqual(len(set(transport.requests)), 1)
        self.assertEqual(client.input_tokens, 321)
        self.assertEqual(client.uncertain_tokens, 2 * jev.POST_RESERVE)
        self.assertEqual(client.cost_usd, Decimal("0.000013482"))

    def test_global_stop_on_cost_credit_and_certificate(self):
        scene = value_scene()
        for outcomes, limit in [([], "0.000001"), ([http(402)], "1"),
                                ([URLError(ssl.SSLCertVerificationError())], "1")]:
            transport = Transport(outcomes)
            client = jev.JevClient(allow_jev=True, max_cost_usd=limit, opener=transport)
            with self.assertRaises(jev.JevStopped):
                client.fetch("A", scene)
            count = len(transport.requests)
            with self.assertRaises(jev.JevStopped):
                client.fetch("C", scene)
            self.assertEqual(len(transport.requests), count)
        self.assertEqual(count, 1)

    def test_exhaustion_and_invalid_schema_are_missing(self):
        scene = value_scene()
        failing = Transport([ConnectionError()] * 4)
        client = jev.JevClient(allow_jev=True, opener=failing, sleep=lambda _: None)
        reply = client.fetch("A", scene)
        self.assertIsNone(reply.probabilities)
        self.assertEqual(len(reply.attempts), 4)
        malformed = Transport([b'{"usage":{"input_tokens":21},"model":"jev-1.14.0"}'])
        other = jev.JevClient(allow_jev=True, opener=malformed)
        self.assertEqual(other.fetch("A", scene).error, "invalid response schema")
        self.assertEqual(other.input_tokens, 21)
        self.assertEqual(other.posts, 1)

    def test_budget_cannot_exceed_user_cap(self):
        with self.assertRaises(ValueError):
            jev.JevClient(allow_jev=True, max_cost_usd="1.01")
        jev.JevClient(allow_jev=True, max_cost_usd="1")

    def test_repeated_429_stops(self):
        client = jev.JevClient(allow_jev=True, opener=Transport([http(429)] * 4), sleep=lambda _: None)
        with self.assertRaises(jev.JevStopped) as failure:
            client.fetch("A", value_scene())
        self.assertEqual(failure.exception.attempts, (429, 429, 429, 429))
