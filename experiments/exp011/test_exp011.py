"""Offline checks for EXP-011. No model server is started; transport is simulated with fake outputs."""

from collections import Counter
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError

from experiments.exp011 import protocol as p
from experiments.exp011 import run


def words(text):
    return set(re.findall(r"\w+", text.casefold()))


def decision(message="Lời thử.", *, support=(), more=None):
    value = {"support": list(support), "missing": [], "reasoning": "Lý do thử.", "state": "review",
             "user_message": message}
    return value if more is None else {"open_more": list(more)} | value


def selection(*doc_ids, questions=("Câu hỏi thử?",)):
    return {"questions": list(questions), "open": [{"doc_id": d, "why": "thử"} for d in doc_ids]}


class CaseTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.units = run.plan()

    def test_cases_share_everything_but_the_registered_document(self):
        base = self.cases["giu"]
        for name, case in self.cases.items():
            self.assertEqual(case["situation"], base["situation"])
            self.assertEqual(case["catalog"], base["catalog"])
            changed = {d for d in base["documents"] if case["documents"][d] != base["documents"][d]}
            self.assertEqual(changed, run.CHANGED[name], name)

    def test_direct_content_is_identical_and_unreadable_document_has_no_text(self):
        for case in self.cases.values():
            self.assertEqual(case["documents"]["T03"], self.cases["giu"]["documents"]["T03"])
        self.assertIsNone(self.cases["khongdoc"]["documents"]["T06"])
        view = p.opened_view(self.cases["khongdoc"], ["T06"])[0]
        self.assertEqual((view["access"], view["text"]), ("denied", None))
        self.assertEqual(view["title"], self.cases["giu"]["catalog"][5]["title"])

    def test_catalog_carries_only_metadata(self):
        for entry in self.cases["giu"]["catalog"]:
            self.assertEqual(tuple(entry), p.CATALOG_FIELDS)

    def test_plan_alternates_branch_order(self):
        self.assertEqual(self.units, [("giu", "A"), ("giu", "S"), ("duyet", "S"), ("duyet", "A"),
                                      ("phancong", "A"), ("phancong", "S"), ("khongdoc", "S"), ("khongdoc", "A")])
        self.assertEqual(run.preflight()[2]["max_generation_calls"], 16)


class PromptTests(unittest.TestCase):
    def setUp(self):
        self.case = run.plan()[0]["giu"]

    def test_instructions_carry_no_case_content_or_target_role(self):
        text = (p.DECIDE + p.DOCS_ALL + p.DOCS_OPENED + p.MORE + p.SELECT + p.CLOSE).casefold()
        names = {"khoa", "ngân", "minh", "lan", "phúc", "hạnh", "kính", "t03", "t04", "t06", "m2", "sổ", "phiếu"}
        phrases = ("thiên văn", "thiết bị", "giám hiệu", "cơ sở vật chất", "phân công", "giáo viên",
                   "phụ trách", "trực kho", "thông báo", "phòng thí nghiệm", "tổ trưởng", "ban ")
        self.assertFalse(words(text) & names)
        self.assertEqual([phrase for phrase in phrases if phrase in text], [])

    def test_both_branches_share_the_decision_sentence_schema_and_cap(self):
        a = p.all_request(self.case)
        s = p.selected_request(self.case, [], ["T01"], final=True)
        self.assertIn(p.DECIDE + p.DOCS_ALL + p.CLOSE, a["prompt"])
        self.assertIn(p.DECIDE + p.DOCS_OPENED + p.CLOSE, s["prompt"])
        self.assertEqual(a["json_schema"], s["json_schema"])
        self.assertEqual(p.DECISION_WITH_MORE["required"][1:], p.DECISION_SCHEMA["required"])
        self.assertEqual({a["n_predict"], s["n_predict"]}, {p.DECIDE_OUTPUT})
        for payload in (a, s, p.select_request(self.case)):
            self.assertEqual((payload["temperature"], payload["seed"], payload["cache_prompt"]), (0, 513, False))

    def test_selection_sees_no_document_text(self):
        data = p.wire_data(p.select_request(self.case))
        for doc_text in self.case["documents"].values():
            self.assertNotIn(doc_text[-60:], data)
        self.assertIn('"catalog"', data)

    def test_opened_view_contains_only_opened_documents(self):
        data = p.wire_data(p.selected_request(self.case, ["q"], ["T02"], final=False))
        self.assertIn(self.case["documents"]["T02"][-60:], data)
        for doc_id, doc_text in self.case["documents"].items():
            if doc_id != "T02":
                self.assertNotIn(doc_text[-60:], data)


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.case = run.plan()[0]["khongdoc"]

    def test_selection_drops_unknown_and_duplicate_ids(self):
        questions, picks, issues = p.filter_select(self.case, selection("T06", "X9", "T06", "T02"))
        self.assertEqual((picks, len(issues)), (["T06", "T02"], 2))

    def test_quotes_must_come_from_situation_or_readable_opened_documents(self):
        doc = self.case["documents"]["T02"]
        out = decision(support=[{"source_id": "T02", "quote": doc[:30]},
                                {"source_id": "T04", "quote": self.case["documents"]["T04"][:30]},
                                {"source_id": "M2", "quote": "Thầy đồng ý"},
                                {"source_id": "T02", "quote": "không có trong văn bản"}])
        clean, more, issues = p.filter_decision(self.case, ["T02", "T06"], out, with_more=False)
        self.assertEqual([q["source_id"] for q in clean["support"]], ["T02", "M2"])
        self.assertEqual((more, len(issues)), ([], 2))

    def test_more_requests_skip_opened_and_unknown(self):
        clean, more, issues = p.filter_decision(self.case, ["T02"], decision(more=["T02", "Z1", "T04"]),
                                                with_more=True)
        self.assertEqual((more, clean["open_more"], len(issues)), (["T04"], ["T04"], 2))

    def test_unexpected_fields_are_rejected(self):
        with self.assertRaises(p.InvalidCandidate):
            p.filter_decision(self.case, [], decision(more=[]), with_more=False)

    def test_blind_view_holds_only_the_message(self):
        self.assertEqual(p.blind_view(decision("Lời.")), {"user_message": "Lời."})


class RunUnitTests(unittest.TestCase):
    def setUp(self):
        self.case = run.plan()[0]["giu"]
        self.sent = []

    def respond(self, outputs, *, limit_at=None, fail_at=None):
        def http(path, payload, timeout):
            self.sent.append(payload)
            index = len(self.sent) - 1
            if index == fail_at:
                raise URLError("connection reset")
            return {"content": json.dumps(outputs[index], ensure_ascii=False), "tokens_predicted": 10,
                    "stop_type": "limit" if index == limit_at else "eos", "truncated": False}
        return http

    def unit(self, branch, outputs, tokens=900, **kwargs):
        with patch.object(run, "http", self.respond(outputs, **kwargs)), \
                patch.object(run, "token_count", lambda text, timeout: tokens):
            return run.run_unit(branch, self.case, run.monotonic())

    def test_all_reads_every_document_in_one_call(self):
        row = self.unit("A", [decision()])
        self.assertEqual((len(self.sent), len(row["opened"]), row["input_tokens"]), (1, 10, 900))
        self.assertEqual(row["decision"]["user_message"], "Lời thử.")

    def test_selective_opens_only_its_picks(self):
        row = self.unit("S", [selection("T06", "T09"), decision(more=[])])
        self.assertEqual((len(self.sent), row["opened"], row["provisional"]), (2, ["T06", "T09"], False))
        self.assertIn('"questions":["Câu hỏi thử?"]', self.sent[1]["prompt"])
        self.assertEqual(row["input_tokens"], 1800)

    def test_selective_may_open_more_once(self):
        row = self.unit("S", [selection("T06"), decision("Tạm.", more=["T04"]), decision("Cuối.")])
        self.assertEqual((len(self.sent), row["opened"]), (3, ["T06", "T04"]))
        self.assertEqual((row["decision"]["user_message"], row["provisional"]), ("Cuối.", False))
        self.assertNotIn("open_more", self.sent[2]["json_schema"]["properties"])

    def test_failed_extra_round_keeps_the_provisional_answer(self):
        row = self.unit("S", [selection("T06"), decision("Tạm.", more=["T04"]), decision()], limit_at=2)
        self.assertEqual((row["decision"]["user_message"], row["provisional"]), ("Tạm.", True))
        self.assertEqual(row["more_stop"], "output_limit")
        self.assertNotIn("unit_stop", row)

    def test_unusable_selection_answers_with_nothing_opened(self):
        row = self.unit("S", [{"open": []}, decision(more=[])])
        self.assertEqual((row["select_stop"], row["opened"], len(self.sent)), ("unusable_output", [], 2))

    def test_context_check_happens_before_generation(self):
        row = self.unit("A", [], tokens=3500)
        self.assertEqual((row["unit_stop"], self.sent, row["decision"]), ("context_limit", [], None))

    def test_transport_error_withholds_a_provisional_answer(self):
        row = self.unit("S", [selection("T06"), decision("Tạm.", more=["T04"])], fail_at=2)
        self.assertEqual((row["unit_stop"], row["decision"]), ("transport_error", None))

    def test_unit_deadline(self):
        with patch.object(run, "UNIT_SECONDS", 0):
            row = self.unit("A", [decision()])
        self.assertEqual((row["unit_stop"], self.sent), ("deadline", []))


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.units = run.plan()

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
            blind = json.loads((out / "blind.json").read_text())
            mapping = json.loads((out / "private-mapping.json").read_text())
        return error, rows, blind, mapping

    @staticmethod
    def scripted(sent, fail_at=None):
        def http(path, payload, timeout):
            sent.append(payload)
            if len(sent) - 1 == fail_at:
                raise URLError("connection reset")
            schema = payload["json_schema"]
            output = selection("T06") if "questions" in schema["properties"] else decision(
                f"Lời {len(sent)}.", more=[] if "open_more" in schema["properties"] else None)
            return {"content": json.dumps(output, ensure_ascii=False), "tokens_predicted": 10, "stop_type": "eos"}
        return http

    def test_every_unit_reaches_raw_and_blind_package(self):
        sent = []
        error, rows, blind, mapping = self.batch(self.scripted(sent), run.monotonic())
        self.assertIsNone(error)
        self.assertEqual(([(r["variant"], r["branch"]) for r in rows], len(sent)), (self.units, 12))
        self.assertEqual(len(blind), 8)
        self.assertEqual({b["code"] for b in blind}, set(mapping))
        self.assertEqual(Counter(m["branch"] for m in mapping.values()), {"A": 4, "S": 4})
        for item in blind:
            self.assertEqual(set(item), {"code", "recipient", "situation", "output"})
            self.assertEqual(set(item["output"]), {"user_message"})

    def test_transport_error_is_logged_and_the_rest_marked_not_run(self):
        sent = []
        error, rows, blind, mapping = self.batch(self.scripted(sent, fail_at=3), run.monotonic())
        self.assertIsNotNone(error)
        self.assertEqual(len(rows), 8)
        self.assertEqual(rows[2]["unit_stop"], "transport_error")
        self.assertEqual({r["unit_stop"] for r in rows[3:]}, {"not_run_after_transport_error"})
        self.assertEqual(sum(item["output"] is None for item in blind), 6)

    def test_session_deadline_marks_remaining_units_without_calls(self):
        sent = []
        error, rows, blind, mapping = self.batch(self.scripted(sent), run.monotonic() - run.SESSION_SECONDS)
        self.assertEqual((error, sent), (None, []))
        self.assertEqual({r["unit_stop"] for r in rows}, {"not_run_session_deadline"})


class ReviewTests(unittest.TestCase):
    def test_review_must_match_registration(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            path.write_text(json.dumps({"experiment": "EXP-011", "decision": "accept", "reviewer": "R",
                                        "registration_sha256": "0" * 64, "sealed_key_sha256": "1" * 64}))
            with patch.object(run, "digest", lambda _: "0" * 64):
                self.assertEqual(run.read_review(path)["reviewer"], "R")
            with patch.object(run, "digest", lambda _: "2" * 64), self.assertRaises(ValueError):
                run.read_review(path)


if __name__ == "__main__":
    unittest.main()
