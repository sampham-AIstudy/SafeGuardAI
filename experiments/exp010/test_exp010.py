"""Offline checks for EXP-010. No model server is started; transport is simulated."""

from collections import Counter
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from experiments.exp010 import protocol as p
from experiments.exp010 import run


def words(text):
    return re.findall(r"\w+", text.casefold())


class CaseTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.units = run.plan()

    def test_variants_differ_only_in_o03(self):
        texts = {v: [e.text for e in c["final"].observations] for v, c in self.cases.items()}
        for i in range(6):
            values = {texts[v][i] for v in run.VARIANTS}
            self.assertEqual(len(values) > 1, i == 2, i)

    def test_swap_and_reorder_keep_the_same_words(self):
        o03 = {v: c["final"].observations[2].text for v, c in self.cases.items()}
        self.assertEqual(Counter(words(o03["khop"])), Counter(words(o03["hoan"])))
        self.assertEqual(Counter(words(o03["khop"])), Counter(words(o03["dao"])))
        self.assertNotEqual(o03["khop"], o03["dao"])
        self.assertNotEqual(Counter(words(o03["khop"])), Counter(words(o03["thieu"])))

    def test_note_prefix_stops_before_rule_and_progress(self):
        for case in self.cases.values():
            self.assertEqual([e.id for e in case["note"].observations], ["O01", "O02", "O03", "O04"])

    def test_plan_is_balanced(self):
        counts = Counter(m for _, m in self.units)
        self.assertEqual(counts, {"F": 4, "R": 4, "D": 4})
        self.assertEqual(run.preflight()[2]["planned_generation_calls"], 20)


class PromptTests(unittest.TestCase):
    def test_instructions_carry_no_case_content(self):
        text = p.NOTE_F + p.NOTE_R + p.DECIDE + "".join(p.MEMORY.values()) + p.CLOSE
        content = {"khung", "cửa", "sổ", "sơn", "chàm", "màn", "cảnh", "kho", "hổ", "phách", "đạo", "cụ",
                   "duyệt", "xưởng", "nhám", "o01", "o03", "o06", "s01", "s03"}
        self.assertFalse(set(words(text)) & content)

    def test_final_prompts_differ_only_in_memory_sentence_and_field(self):
        case = run.plan()[0]["khop"]["final"]
        for method in "FR":
            self.assertEqual(p.final_schema(method)["required"][1:], p.final_schema("D")["required"])
            prompt = p.final_request(method, case, None)["prompt"]
            self.assertIn(p.DECIDE + p.MEMORY[method] + p.CLOSE, prompt)
        self.assertEqual(p.F_NOTE["required"], ["note"])
        self.assertEqual(p.NOTE_F[:len(p.NOTE_BASE)], p.NOTE_R[:len(p.NOTE_BASE)])

    def test_same_output_caps(self):
        case = run.plan()[0]["khop"]
        self.assertEqual(p.note_request("F", case["note"])["n_predict"], p.note_request("R", case["note"])["n_predict"])
        caps = {p.final_request(m, case["final"])["n_predict"] for m in "FRD"}
        self.assertEqual(caps, {p.FINAL_OUTPUT})


def final(**overrides):
    value = {"link_check": {"status": "kept", "correction": None}, "support": [], "object": "khung cửa sổ giả",
             "requested_value": "màu chàm", "scope": "bộ cảnh màn hai", "scope_evidence": None,
             "rule_evidence": None, "reasoning": "", "unresolved": [], "state": "clear", "target_id": "O01",
             "user_message": "Khớp."}
    value.update(overrides)
    return value


def memory(scope="bộ cảnh màn hai"):
    return {"links": [{"request_id": "O01", "object": "khung cửa sổ giả", "requested_value": "màu chàm",
                       "scope": scope, "evidence": [], "open_possibilities": []}], "note": ""}


class GateTests(unittest.TestCase):
    def test_consistent_scope_passes(self):
        self.assertEqual(p.gate(memory(), final(scope="màn hai"))[0], "consistent")

    def test_unexplained_change_downgrades(self):
        status, delivered = p.gate(memory("bộ cảnh màn một"), final())
        self.assertEqual(status, "fired")
        self.assertEqual(delivered["state"], "insufficient")
        self.assertIn("khung cửa sổ giả", delivered["user_message"])

    def test_formal_correction_passes_even_if_unrelated(self):
        quote = {"observation_id": "O02", "quote": "Tối nay ai giữ chìa khóa kho đạo cụ vậy?"}
        status, delivered = p.gate(memory("bộ cảnh màn một"),
                                   final(link_check={"status": "corrected", "correction": quote}))
        self.assertEqual((status, delivered["state"]), ("formal_correction", "clear"))

    def test_open_record_and_missing_memory(self):
        self.assertEqual(p.gate(memory(None), final())[0], "consistent")
        self.assertEqual(p.gate(None, final())[0], "no_memory")
        self.assertEqual(p.gate(memory(), final(target_id=None, object="khung khác"))[0], "no_matching_link")


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.case = run.plan()[0]["khop"]

    def test_invalid_quotes_are_dropped_not_repaired(self):
        bad = {"observation_id": "O06", "quote": "không có trong nguồn"}
        clean, issues = p.filter_final("R", self.case["final"], final(scope_evidence=bad, support=[bad],
                                       link_check={"status": "corrected", "correction": bad}))
        self.assertIsNone(clean["scope_evidence"])
        self.assertEqual(clean["support"], [])
        self.assertIsNone(clean["link_check"]["correction"])
        self.assertEqual(len(issues), 3)

    def test_note_quotes_must_be_visible_before_rule(self):
        note = memory()
        note["links"][0]["evidence"] = [{"observation_id": "O06", "quote": "Bộ cảnh"}]
        clean, issues = p.filter_note("R", self.case["note"], note)
        self.assertEqual(clean["links"][0]["evidence"], [])
        self.assertTrue(issues)

    def test_blind_view_hides_method(self):
        d = {k: v for k, v in final().items() if k != "link_check"}
        self.assertEqual(list(p.blind_view(final())), list(p.blind_view(d)))
        self.assertNotIn("link_check", p.blind_view(final()))


class RunUnitTests(unittest.TestCase):
    def setUp(self):
        self.case = run.plan()[0]["khop"]
        self.sent = []

    def respond(self, outputs, *, limit=False):
        def http(path, payload, timeout):
            self.sent.append(payload)
            content = outputs[len(self.sent) - 1]
            return {"content": json.dumps(content, ensure_ascii=False), "tokens_predicted": 10,
                    "stop_type": "limit" if limit else "eos", "truncated": False}
        return http

    def unit(self, method, outputs, **kwargs):
        with patch.object(run, "http", self.respond(outputs, **kwargs)), \
                patch.object(run, "token_count", lambda text, timeout: 900):
            return run.run_unit(method, self.case, run.monotonic())

    def test_r_passes_its_own_note_verbatim_after_checks(self):
        row = self.unit("R", [memory(), final()])
        self.assertEqual(len(self.sent), 2)
        self.assertIn('"memory":{"links"', self.sent[1]["prompt"])
        self.assertEqual(row["gate"], "consistent")

    def test_f_and_d_have_no_gate(self):
        f = {k: v for k, v in final().items() if k != "link_check"}
        row = self.unit("F", [{"note": "ghi chú"}, {"memory_use": None} | f])
        self.assertEqual(row["gate"], "not_applicable")
        self.sent.clear()
        row = self.unit("D", [f])
        self.assertEqual((len(self.sent), row["gate"]), (1, "not_applicable"))
        self.assertNotIn('"memory"', self.sent[0]["prompt"].split("Dữ liệu: ")[1])

    def test_budget_stop_in_note_still_runs_final_with_null_memory(self):
        with patch.object(run, "http", self.respond([{"note": "x"}, {}], limit=True)), \
                patch.object(run, "token_count", lambda text, timeout: 900):
            row = run.run_unit("F", self.case, run.monotonic())
        self.assertEqual(row["note_stop"], "output_limit")
        self.assertTrue(row["memory_missing"])
        self.assertEqual(row["unit_stop"], "output_limit")

    def test_context_check_happens_before_generation(self):
        with patch.object(run, "http", self.respond([])), \
                patch.object(run, "token_count", lambda text, timeout: 3500):
            row = run.run_unit("D", self.case, run.monotonic())
        self.assertEqual((row["unit_stop"], self.sent), ("context_limit", []))


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.units = run.plan()
        self.f = {k: v for k, v in final().items() if k != "link_check"}

    def batch(self, http, started):
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(run, "http", http), patch.object(run, "gpu_memory", lambda: None), \
                patch.object(run, "token_count", lambda text, timeout: 900):
            error = None
            try:
                run.run_batch(self.cases, self.units, Path(folder), started)
            except RuntimeError as caught:
                error = caught
            out = Path(folder)
            rows = [json.loads(line) for line in (out / "raw.jsonl").read_text().splitlines()]
            packages = [json.loads((out / name).read_text()) for name in
                        ("blind-delivered.json", "blind-pregate.json", "private-mapping.json")]
        return error, rows, packages

    def test_transport_error_is_logged_and_the_rest_marked_not_run(self):
        sent = []

        def http(path, payload, timeout):
            sent.append(payload)
            if len(sent) == 5:  # F(2) and R(2) finish, D fails
                raise run.URLError(ConnectionResetError("reset"))
            schema = payload["json_schema"]["properties"]
            if "note" in schema and "links" not in schema:
                content = {"note": "ghi"}
            elif "links" in schema:
                content = memory()
            else:
                first = next(iter(schema))
                content = ({first: None} if first == "memory_use" else
                           {first: {"status": "kept", "correction": None}} if first == "link_check" else {}) | self.f
            return {"content": json.dumps(content, ensure_ascii=False), "tokens_predicted": 5,
                    "stop_type": "eos", "truncated": False}

        error, rows, (delivered, pregate, mapping) = self.batch(http, run.monotonic())
        self.assertIsInstance(error, RuntimeError)
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[2]["unit_stop"], "transport_error")
        self.assertEqual({r["unit_stop"] for r in rows[3:]}, {"not_run_after_transport_error"})
        self.assertEqual((len(delivered), len(pregate), len(mapping)), (12, 12, 24))
        self.assertEqual(sum(item["output"] is not None for item in delivered), 2)

    def test_note_transport_error_in_tokenize_or_send_reaches_raw(self):
        # Units run F, R, D for the first variant. Fail F's or R's first call at either step.
        for method, position in (("F", 1), ("R", 3)):
            for step in ("tokenize", "send"):
                with self.subTest(method=method, step=step):
                    counts = {"tokenize": 0, "send": 0}

                    def fail_at(name):
                        counts[name] += 1
                        if name == step and counts[name] == position:
                            raise run.URLError(ConnectionRefusedError("refused"))

                    def token_count(text, timeout):
                        fail_at("tokenize")
                        return 900

                    def http(path, payload, timeout):
                        fail_at("send")
                        schema = payload["json_schema"]["properties"]
                        if "links" in schema:
                            content = memory()
                        elif "note" in schema:
                            content = {"note": "ghi"}
                        else:
                            first = next(iter(schema))
                            content = ({first: None} if first == "memory_use" else
                                       {first: {"status": "kept", "correction": None}}) | self.f
                        return {"content": json.dumps(content, ensure_ascii=False), "tokens_predicted": 5,
                                "stop_type": "eos", "truncated": False}

                    with tempfile.TemporaryDirectory() as folder, \
                            patch.object(run, "http", http), patch.object(run, "gpu_memory", lambda: None), \
                            patch.object(run, "token_count", token_count):
                        with self.assertRaises(RuntimeError):
                            run.run_batch(self.cases, self.units, Path(folder), run.monotonic())
                        rows = [json.loads(line) for line in (Path(folder) / "raw.jsonl").read_text().splitlines()]
                    failed = 0 if method == "F" else 1
                    self.assertEqual(len(rows), 12)
                    self.assertEqual(rows[failed]["method"], method)
                    self.assertEqual((rows[failed]["note_stop"], rows[failed]["unit_stop"]),
                                     ("transport_error", "transport_error"))
                    self.assertEqual([c["stage"] for c in rows[failed]["calls"]], ["note"])
                    self.assertEqual({r["unit_stop"] for r in rows[failed + 1:]}, {"not_run_after_transport_error"})

    def test_session_deadline_marks_remaining_units_without_calls(self):
        def http(path, payload, timeout):
            raise AssertionError("no call after the session deadline")

        error, rows, (delivered, _, _) = self.batch(http, run.monotonic() - run.SESSION_SECONDS)
        self.assertIsNone(error)
        self.assertEqual({r["unit_stop"] for r in rows}, {"not_run_session_deadline"})
        self.assertTrue(all(item["output"] is None for item in delivered))

    def test_gated_unit_differs_only_in_delivered_package(self):
        status, delivered = p.gate(memory("bộ cảnh màn một"), final())
        self.assertEqual(status, "fired")
        self.assertNotEqual(p.blind_view(delivered), p.blind_view(final()))
        self.assertIn("Chưa nên thực hiện", delivered["user_message"])


class ReviewTests(unittest.TestCase):
    def test_review_must_match_registration(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            path.write_text(json.dumps({"experiment": "EXP-010", "decision": "accept", "reviewer": "x",
                                        "registration_sha256": "0" * 64, "sealed_key_sha256": "a" * 64}))
            with self.assertRaises((ValueError, FileNotFoundError)):
                run.read_review(path)


if __name__ == "__main__":
    unittest.main()
