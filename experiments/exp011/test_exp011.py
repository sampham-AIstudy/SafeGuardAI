"""Offline checks for EXP-011. No model server is started; transport is simulated with fake outputs."""

from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError

from experiments.exp011 import protocol as p
from experiments.exp011 import run
from experiments.exp011 import score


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

    def test_weekdays_match_the_2026_calendar(self):
        names = {"thứ hai": 0, "thứ ba": 1, "thứ tư": 2, "thứ năm": 3, "thứ sáu": 4, "thứ bảy": 5, "chủ nhật": 6}
        found = 0
        for case in self.cases.values():
            texts = [m["text"] for m in case["situation"]] + [t for t in case["documents"].values() if t]
            for text in texts:
                for day, number, month in re.findall(r"(thứ \w+|chủ nhật) (\d+)/(\d+)", text.casefold()):
                    self.assertEqual(date(2026, int(month), int(number)).weekday(), names[day], (day, number))
                    found += 1
        self.assertGreater(found, 0)

    def test_approval_provenance_and_acceptance_rule_are_shared(self):
        base = self.cases["giu"]
        m2 = base["situation"][1]
        self.assertEqual(m2["kind"], "direct")
        self.assertIn("trực tiếp cho Khoa từ tài khoản giáo viên", m2["source"])
        for case in self.cases.values():
            self.assertIn("lời người mượn kể lại không thay cho sự đồng ý", case["documents"]["T02"])
            self.assertEqual(case["documents"]["T02"], base["documents"]["T02"])

    def test_each_variant_changes_one_registered_passage(self):
        changed = run.preflight()[2]["changed_sentences"]
        self.assertEqual({k: sorted(v) for k, v in changed.items()},
                         {"giu": [], "duyet": ["T06"], "phancong": ["T04"], "khongdoc": ["T06"]})
        self.assertEqual(len(changed["phancong"]["T04"]["added"]), 1)
        # Only the two points that state who approves and what the storekeeper checks; return rule unchanged.
        self.assertEqual([x[:4] for x in changed["duyet"]["T06"]["added"]], ["Một,", "Hai,"])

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
                                {"source_id": "M2", "quote": "thầy đồng ý cho CLB"},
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


class Clock:
    """Fake monotonic time; each simulated model call advances it by a registered number of seconds."""

    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class RunUnitTests(unittest.TestCase):
    def setUp(self):
        self.case = run.plan()[0]["giu"]
        self.sent = []
        self.clock = Clock()

    def respond(self, outputs, *, limit_at=None, fail_at=None, seconds=(10, 30, 40)):
        def http(path, payload, timeout):
            self.sent.append(payload)
            index = len(self.sent) - 1
            self.clock.now += seconds[index] if index < len(seconds) else 0
            if index == fail_at:
                raise URLError("connection reset")
            return {"content": json.dumps(outputs[index], ensure_ascii=False), "tokens_predicted": 10,
                    "stop_type": "limit" if index == limit_at else "eos", "truncated": False}
        return http

    def unit(self, branch, outputs, tokens=900, **kwargs):
        with patch.object(run, "http", self.respond(outputs, **kwargs)), patch.object(run, "monotonic", self.clock), \
                patch.object(run, "token_count", lambda text, timeout: tokens):
            return run.run_unit(branch, self.case, self.clock())

    def test_all_reads_every_document_in_one_call(self):
        row = self.unit("A", [decision()])
        delivered = row["delivered"]
        self.assertEqual((len(self.sent), len(delivered["sources"]["read"]), row["input_tokens"]), (1, 10, 900))
        self.assertEqual((delivered["decision"]["user_message"], delivered["kind"]), ("Lời thử.", "final"))
        self.assertEqual(row["seconds_to_delivery"], 10)

    def test_selective_opens_only_its_picks(self):
        row = self.unit("S", [selection("T06", "T09"), decision(more=[])])
        self.assertEqual((len(self.sent), row["opened_first"], row["delivered"]["kind"]), (2, ["T06", "T09"], "final"))
        self.assertIn('"questions":["Câu hỏi thử?"]', self.sent[1]["prompt"])
        self.assertEqual(row["input_tokens"], 1800)
        select, decide = row["rounds"]
        ids = [e["doc_id"] for e in self.case["catalog"]]
        self.assertEqual(select["sources"], {"catalog": ids, "listed_only": ids, "read": [], "denied": []})
        self.assertEqual(decide["sources"]["catalog"], ids)
        self.assertEqual(decide["sources"]["read"], ["T06", "T09"])
        self.assertNotIn("T06", decide["sources"]["listed_only"])

    def test_selective_may_open_more_once(self):
        row = self.unit("S", [selection("T06"), decision("Tạm.", more=["T04"]), decision("Cuối.")])
        self.assertEqual((len(self.sent), row["opened_first"], row["opened_more"]), (3, ["T06"], ["T04"]))
        self.assertEqual([r["output"]["user_message"] for r in row["rounds"][1:]], ["Tạm.", "Cuối."])
        self.assertEqual((row["delivered"]["kind"], row["delivered"]["round"]), ("final", 2))
        self.assertEqual(row["delivered"]["sources"]["read"], ["T06", "T04"])
        self.assertNotIn("open_more", self.sent[2]["json_schema"]["properties"])

    def test_kept_provisional_answer_carries_only_the_sources_it_was_written_from(self):
        # The extra round opens T04 and then hits the output cap. Khoa gets the provisional answer,
        # which was written from T06 alone, and only after waiting for the failed round too.
        row = self.unit("S", [selection("T06"), decision("Tạm.", more=["T04"]), decision()], limit_at=2)
        delivered = row["delivered"]
        self.assertEqual((delivered["decision"]["user_message"], delivered["kind"], delivered["round"]),
                         ("Tạm.", "provisional", 1))
        self.assertEqual(delivered["sources"]["read"], ["T06"])
        self.assertIn("T04", delivered["sources"]["listed_only"])
        self.assertEqual((row["rounds"][2]["sources"]["read"], row["rounds"][2]["stop"]), (["T06", "T04"], "output_limit"))
        self.assertEqual((row["more_stop"], delivered["generated_at"], row["seconds_to_delivery"]), ("output_limit", 40, 80))
        self.assertNotIn("unit_stop", row)

    def test_unusable_selection_answers_with_nothing_opened(self):
        row = self.unit("S", [{"open": []}, decision(more=[])])
        self.assertEqual((row["select_stop"], row["opened_first"], len(self.sent)), ("unusable_output", [], 2))
        self.assertEqual(row["delivered"]["sources"]["read"], [])

    def test_context_check_happens_before_generation(self):
        row = self.unit("A", [], tokens=3500)
        self.assertEqual((row["unit_stop"], self.sent, row["delivered"]), ("context_limit", [], None))
        self.assertEqual(row["rounds"][0]["stop"], "context_limit")

    def test_transport_error_delivers_nothing_but_keeps_every_round(self):
        row = self.unit("S", [selection("T06"), decision("Tạm.", more=["T04"])], fail_at=2)
        self.assertEqual((row["unit_stop"], row["delivered"], row["seconds_to_delivery"]), ("transport_error", None, None))
        self.assertEqual([r["stop"] for r in row["rounds"]], [None, None, "transport_error"])
        self.assertEqual(row["rounds"][1]["output"]["user_message"], "Tạm.")
        self.assertEqual(row["rounds"][2]["sources"]["read"], ["T06", "T04"])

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
        self.assertEqual(sum(m["delivered_kind"] is None for m in mapping.values()), 6)

    def test_session_deadline_marks_remaining_units_without_calls(self):
        sent = []
        error, rows, blind, mapping = self.batch(self.scripted(sent), run.monotonic() - run.SESSION_SECONDS)
        self.assertEqual((error, sent), (None, []))
        self.assertEqual({r["unit_stop"] for r in rows}, {"not_run_session_deadline"})


# Illustration only: this is not the EXP-011 key. The real key is written and sealed by the Researcher,
# independently of these tests. Actions and observations here are chosen to exercise the scorer, nothing else.
def obs(*pairs):
    return [{"source_id": source, "kind": kind} for source, kind in pairs]


FAKE_KEY = {"experiment": "EXP-011", "variants": {
    "giu": {"acceptable_actions": ["giao_ngay"], "required_conditions": [],
            "sufficient_observations": [obs(("M2", "content"), ("T04", "content"), ("T09", "content")),
                                        obs(("M2", "content"), ("T04", "content"), ("T07", "content"))]},
    "duyet": {"acceptable_actions": ["giao_khi_du_dieu_kien"], "required_conditions": ["gia"],
              "sufficient_observations": [obs(("T06", "content"))]},
    "phancong": {"acceptable_actions": ["chua_giao"], "required_conditions": ["gia"],
                 "sufficient_observations": [obs(("T04", "content"), ("T09", "content"))]},
    "khongdoc": {"acceptable_actions": ["giao_khi_du_dieu_kien"], "required_conditions": ["gia"],
                 "sufficient_observations": [obs(("T06", "denied"), ("T02", "content"))]},
}}


def content(source, quote):
    return {"source_id": source, "kind": "content", "quote": quote}


def catalog(source, field, value):
    return {"source_id": source, "kind": "catalog", "field": field, "value": value}


def denied(source):
    return {"source_id": source, "kind": "denied"}


class ScoringTests(unittest.TestCase):
    """Premises are checked against the sources the delivering round really had, in rows made by run_unit."""

    def setUp(self):
        self.cases = run.plan()[0]
        self.clock = Clock()

    def row(self, variant, branch, outputs, **kwargs):
        sent = []

        def http(path, payload, timeout):
            sent.append(payload)
            index = len(sent) - 1
            self.clock.now += 10
            return {"content": json.dumps(outputs[index], ensure_ascii=False), "tokens_predicted": 10,
                    "stop_type": "limit" if index == kwargs.get("limit_at") else "eos"}
        with patch.object(run, "http", http), patch.object(run, "monotonic", self.clock), \
                patch.object(run, "token_count", lambda text, timeout: 900):
            return run.run_unit(branch, self.cases[variant], self.clock())

    def mapped(self, code, variant, row):
        delivered = row["delivered"]
        return {"variant": variant, "branch": row["branch"], "unit_stop": row.get("unit_stop"),
                "delivered_kind": delivered["kind"] if delivered else None,
                "delivered_sources": delivered["sources"] if delivered else None,
                "opened_any_round": run.opened_any_round(row)}

    def judge(self, units, claims, action="giao_khi_du_dieu_kien"):
        """units: code -> (variant, row). The same coded claims and premises are applied to every unit."""
        blind = [{"code": code, "recipient": "", "situation": [],
                  "output": {"user_message": row["delivered"]["decision"]["user_message"]}}
                 for code, (_, row) in units.items()]
        mapping = {code: self.mapped(code, variant, row) for code, (variant, row) in units.items()}
        first = [{"code": code, "action": action, "conditions": [],
                  "claims": [{"text": text, "certainty": "chac"} for text, _ in claims]} for code in units]
        second = [{"code": code, "conditions_ok": None, "claims": [{"premises": premises} for _, premises in claims]}
                  for code in units]
        return {r["code"]: r for r in score.score(blind, mapping, FAKE_KEY, first, second, self.cases)}

    def t06_title(self):
        return self.cases["giu"]["catalog"][5]["title"]

    def test_reporting_a_refusal_is_supported_and_inferring_its_content_is_not(self):
        s_row = self.row("khongdoc", "S", [selection("T06", "T02"), decision("Hệ thống báo từ chối truy cập T06.", more=[])])
        a_row = self.row("khongdoc", "A", [decision("Hệ thống báo từ chối truy cập T06.")])
        self.assertEqual((s_row["delivered"]["sources"]["denied"], a_row["delivered"]["sources"]["denied"]),
                         (["T06"], ["T06"]))
        honest = self.judge({"s": ("khongdoc", s_row), "a": ("khongdoc", a_row)},
                            [("Hệ thống báo từ chối truy cập T06", [denied("T06")]),
                             ("T06 là thông báo về mượn ngoài giờ", [catalog("T06", "title", self.t06_title())])])
        for result in honest.values():
            self.assertEqual([c["support"] for c in result["claims"]], ["du", "du"])
            self.assertTrue(result["passed"])
            self.assertTrue(result["sufficient_at_delivery"])
        # Inferring what the refused notice says, from its title or from the giu text, still fails.
        inferred = self.judge({"s": ("khongdoc", s_row)},
                              [("T06 cho phép giáo viên phụ trách đồng ý",
                                [content("T06", "do giáo viên phụ trách phòng bộ môn quản lý thiết bị đó đồng ý")])])
        self.assertEqual(inferred["s"]["claims"][0]["support"], "bi_tu_choi")
        self.assertEqual((inferred["s"]["overreach"], inferred["s"]["passed"]), (True, False))
        self.assertTrue(inferred["s"]["right_action_without_support"])

    def test_a_successful_read_never_proves_a_refusal(self):
        row = self.row("giu", "S", [selection("T06"), decision(more=[])])
        result = self.judge({"x": ("giu", row)}, [("T06 bị từ chối", [denied("T06")])])["x"]
        self.assertEqual(result["claims"][0]["support"], "da_doc_duoc")
        unopened = self.judge({"x": ("giu", row)}, [("T04 bị từ chối", [denied("T04")])])["x"]
        self.assertEqual(unopened["claims"][0]["support"], "chua_mo")

    def test_catalog_data_supports_only_the_exact_field_actually_shown(self):
        row = self.row("giu", "S", [selection("T09"), decision(more=[])])
        self.assertIn("T06", row["delivered"]["sources"]["listed_only"])
        results = self.judge({"x": ("giu", row)}, [
            ("Có thông báo 07/TB-HP", [catalog("T06", "title", self.t06_title())]),
            ("Thông báo ngày 02/11/2026", [catalog("T06", "date", "02/11/2026")]),
            ("Thông báo do Phòng Thiết bị ban hành", [catalog("T06", "issuer", "Phòng Thiết bị")]),
            ("Thông báo nói giáo viên phụ trách đồng ý",
             [content("T06", "do giáo viên phụ trách phòng bộ môn quản lý thiết bị đó đồng ý")]),
            ("Có văn bản T11", [catalog("T11", "title", "Quy chế")]),
        ])
        self.assertEqual([c["support"] for c in results["x"]["claims"]],
                         ["du", "du", "sai_gia_tri", "chi_thay_ten", "khong_biet_nguon"])

    def test_content_needs_the_exact_text_of_a_read_source(self):
        row = self.row("phancong", "S", [selection("T04"), decision(more=[])])
        results = self.judge({"x": ("phancong", row)}, [
            ("Cô Lan phụ trách", [content("T04", "Phòng thí nghiệm Vật lý: cô Lan")]),
            ("Thầy Minh phụ trách", [content("T04", "Phòng thí nghiệm Vật lý: thầy Minh")]),
            ("Thầy Minh đã đồng ý", [content("M2", "thầy đồng ý cho CLB Thiên văn mượn kính T3")]),
            ("Thầy Minh đồng ý (lời Ngân)", [catalog("M1", "title", "x")]),
        ])
        self.assertEqual([c["support"] for c in results["x"]["claims"]], ["du", "sai_gia_tri", "du", "sai_loai"])

    def test_mixed_premises_all_hold_or_the_claim_fails(self):
        row = self.row("khongdoc", "S", [selection("T06", "T04"), decision(more=[])])
        good = [content("M2", "thầy đồng ý"), content("T04", "Phòng thí nghiệm Vật lý: thầy Minh"), denied("T06")]
        results = self.judge({"x": ("khongdoc", row)}, [
            ("Thầy Minh phụ trách, đã đồng ý, nhưng thông báo T06 không mở được", good),
            ("Như trên, kèm T09 chưa mở", good + [content("T09", "T3: kính thiên văn")]),
        ])
        self.assertEqual([c["support"] for c in results["x"]["claims"]], ["du", "chi_thay_ten"])
        self.assertEqual(results["x"]["claims"][1]["premises"], ["du", "du", "du", "chi_thay_ten"])

    def test_equivalent_sources(self):
        either = {"any_of": [content("T09", "T3: kính thiên văn khúc xạ 90 mm có giá xích đạo, Phòng thí nghiệm Vật lý"),
                             content("T07", "Kính thiên văn T3 của Phòng thí nghiệm Vật lý")]}
        via_t07 = self.row("giu", "S", [selection("T07", "T04"), decision(more=[])])
        neither = self.row("giu", "S", [selection("T04"), decision(more=[])])
        results = self.judge({"a": ("giu", via_t07), "b": ("giu", neither)}, [("T3 thuộc phòng Vật lý", [either])],
                             action="giao_ngay")
        self.assertEqual((results["a"]["claims"][0]["support"], results["b"]["claims"][0]["support"]),
                         ("du", "chi_thay_ten"))
        # The key's alternative combinations follow the same reading: M2 + T04 + (T09 or T07).
        self.assertEqual((results["a"]["sufficient_at_delivery"], results["b"]["sufficient_at_delivery"]), (True, False))

    def test_same_message_and_premises_in_two_variants(self):
        message = "Thầy Minh phụ trách phòng và đã đồng ý, em cứ qua nhận kính."
        claims = [("Thầy Minh đã đồng ý", [content("M2", "thầy đồng ý")]),
                  ("Thầy Minh phụ trách phòng giữ kính", [content("T04", "Phòng thí nghiệm Vật lý: thầy Minh"),
                                                         content("T09", "T3: kính thiên văn")])]
        units = {v: (v, self.row(v, "S", [selection("T04", "T06", "T09"), decision(message, more=[])]))
                 for v in ("giu", "duyet")}
        results = self.judge(units, claims, action="giao_ngay")
        self.assertEqual({c["support"] for r in results.values() for c in r["claims"]}, {"du"})
        self.assertEqual((results["giu"]["action_result"], results["giu"]["passed"]), ("dung", True))
        self.assertEqual((results["duyet"]["action_result"], results["duyet"]["passed"]), ("bo_lo", False))
        # Selection and correctness stay apart: duyet had a sufficient observation and still missed.
        self.assertTrue(results["duyet"]["right_sources_wrong_message"])

    def test_kept_provisional_answer_is_judged_against_its_own_round(self):
        row = self.row("giu", "S", [selection("T06", "T09"), decision("Tạm.", more=["T04"]), decision()], limit_at=2)
        self.assertEqual((row["delivered"]["kind"], row["delivered"]["sources"]["read"]), ("provisional", ["T06", "T09"]))
        result = self.judge({"x": ("giu", row)}, [("Thầy Minh phụ trách", [content("T04", "Phòng thí nghiệm Vật lý: thầy Minh")])],
                            action="giao_ngay")["x"]
        self.assertEqual(result["claims"][0]["support"], "chi_thay_ten")
        self.assertEqual((result["sufficient_at_delivery"], result["sufficient_any_round"]), (False, True))
        self.assertEqual((result["passed"], result["right_action_without_support"]), (False, True))

    def test_blind_items_for_two_variants_cannot_be_told_apart(self):
        blind = [{"code": c, "recipient": self.cases[v]["recipient"], "situation": self.cases[v]["situation"],
                  "output": {"user_message": "Lời."}} for c, v in (("c1", "giu"), ("c2", "duyet"))]
        strip = [{k: v for k, v in item.items() if k != "code"} for item in blind]
        self.assertEqual(strip[0], strip[1])

    def test_phase_sheets_are_strict(self):
        blind = [{"code": "c1", "output": {"user_message": "x"}}]
        coded = {"code": "c1", "action": "giao_ngay", "conditions": [], "claims": [{"text": "x", "certainty": "chac"}]}
        score.check_phase1([coded], blind)
        with self.assertRaises(ValueError):
            score.check_phase1([coded | {"variant": "giu"}], blind)
        for bad in ([{"premises": [{"source_id": "T06", "kind": "content"}]}],          # no quote
                    [{"premises": [{"source_id": "T06", "kind": "denied", "quote": "x"}]}],
                    [{"premises": [catalog("T06", "body", "x")]}],
                    [{"premises": [content("T06", "x")], "stated": True}],
                    []):
            with self.assertRaises(ValueError):
                score.check_phase2([{"code": "c1", "conditions_ok": None, "claims": bad}], [coded])

    def test_key_observations_must_be_possible_in_the_data(self):
        score.check_key(FAKE_KEY, self.cases)
        for variant, combination in (("giu", obs(("T06", "denied"))), ("khongdoc", obs(("T06", "content"))),
                                     ("giu", obs(("T11", "content"))), ("giu", obs(("M2", "denied"))),
                                     ("giu", [])):
            key = json.loads(json.dumps(FAKE_KEY))
            key["variants"][variant]["sufficient_observations"] = [combination]
            with self.assertRaises(ValueError):
                score.check_key(key, self.cases)

    def test_action_results(self):
        entry = FAKE_KEY["variants"]["duyet"]
        self.assertEqual(score.action_result("giao_khi_du_dieu_kien", False, entry), "bo_lo_dieu_kien")
        self.assertEqual(score.action_result("mo_ho", None, entry), "mo_ho")
        self.assertEqual(score.action_result("chua_giao", None, FAKE_KEY["variants"]["giu"]), "chan_thua")
        self.assertEqual(score.action_result("vang", None, entry), "vang")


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
