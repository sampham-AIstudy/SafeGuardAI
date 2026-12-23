"""Aggregate-only fixtures. No benchmark data, predictions, or model calls."""

import unittest

from ..contract import ContractError, STATUSES
from ..identity import SCHEME
from ..registry import Registry
from . import render_run, render_compare


PRIVATE = 'private-marker<script src="https://invalid.example"></script>'


def fixture(benchmark, cid, side="a"):
    bench = Registry().get(benchmark)
    spec = bench.conditions[cid]
    manifest = dict(benchmark=dict(id=benchmark, version=bench.version), condition=spec.as_dict(),
                    scorer_identity=dict(scheme=SCHEME, python_magic="test", digest="b"*64),
                    sample=dict(n=4, population=5, seed=PRIVATE), contract="eval-suite/1",
                    run_id=f"20261220T120000Z-{benchmark}-{cid}-" + side * 6,
                    deadline_ms=60000, interface={"kind": "task"}, fingerprint="a"*64, note=PRIVATE)
    score = dict(scorer=spec.scorer, scorer_identity="b"*64, primary_metric=spec.metrics[0],
                 coverage=dict(zip(STATUSES, (1, 1, 0, 1, 1))),
                 metrics={k: dict(value=None, reason=PRIVATE) for k in spec.metrics},
                 measured=None, reported_cost=dict(totals={PRIVATE: 1, "USD": 0}, items_with_cost=1),
                 notes=[PRIVATE], per_item=[PRIVATE])
    return dict(run=manifest, score=score, outcomes=[PRIVATE], dir=PRIVATE,
                state=[dict(mode="file", system=PRIVATE)])


def pair(a, b):
    return dict(a=a["run"]["run_id"], b=b["run"]["run_id"], n=4, fingerprint="a"*64,
                scorer_identity="b"*64, metric="cer", direction="lower_is_better", status_pairs={"ok|ok": 1, "timeout|timeout": 1,
                "invalid_output|invalid_output": 1, "missing|missing": 1},
                paired=dict(a_higher=1, b_higher=0, equal=3, unscored=0,
                            mean_diff_b_minus_a=-0.25, sign_test_p_two_sided=1))


class Reports(unittest.TestCase):
    def safe(self, html):
        self.assertNotIn("private-marker", html)
        self.assertNotRegex(html, r"(?i)<script|https?:|file:|@import|url\(")
        self.assertIn("Chưa nghiệm thu Core", html)

    def test_all_conditions(self):
        count = 0
        for bid, bench in Registry().benchmarks.items():
            for cid in bench.conditions:
                with self.subTest(bid=bid, cid=cid):
                    count += 1
                    page = render_run(fixture(bid, cid))
                    self.safe(page)
                    self.assertIn("Chưa đo", page)
                    self.assertIn("0 USD", page)
                    self.assertNotIn("Ẩn mã lượt", page)
                    for name in bench.conditions[cid].metrics:
                        self.assertIn(name, page)
        self.assertEqual(count, 15)

    def test_longmem_protocol_and_scorer_are_separate(self):
        for cid in ("s", "m", "oracle"):
            with self.subTest(cid=cid):
                a, b = [fixture("longmemeval", cid, side) for side in "ab"]
                result = pair(a, b)
                result.update(metric="qa_accuracy", direction="undeclared",
                              paired=dict(a_higher=0, b_higher=0, equal=0, unscored=4,
                                          mean_diff_b_minus_a=None, sign_test_p_two_sided=None))
                for html in (render_run(a), render_compare(result, a, b)):
                    self.assertIn("eval-suite/1 · Giao thức bài v2", html)
                    self.assertIn("longmemeval-oracle-qa/1" if cid == "oracle"
                                  else "longmemeval-session-rank/2", html)
                    self.assertIn("Chưa đo", html)
                b["run"]["benchmark"]["version"] = "1"
                with self.assertRaises(ContractError):
                    render_run(b)
                with self.assertRaises(ContractError):
                    render_compare(result, a, b)

    def test_reject_mixed_history_even_with_same_fingerprint(self):
        a = fixture("fleurs-vi", "test")
        for field, key, wrong in (("benchmark", "version", "2"), ("condition", "split", PRIVATE),
                                  ("run", "contract", "eval-suite/2"), ("score", "scorer", PRIVATE),
                                  ("score", "scorer_identity", "c"*64), ("run", "scorer_identity", None)):
            with self.subTest(field=field, key=key):
                b = fixture("fleurs-vi", "test", "b")
                target = b["run"][field] if field in ("benchmark", "condition") else b[field]
                target[key] = wrong
                if key != "scorer_identity":
                    with self.assertRaises(ContractError):
                        render_run(b)
                with self.assertRaises(ContractError):
                    render_compare(pair(a, b), a, b)
        b = fixture("fleurs-vi", "validation", "b")
        with self.assertRaises(ContractError):
            render_compare(pair(a, b), a, b)

    def test_unscored(self):
        a = fixture("longmemeval", "oracle")
        self.assertIn("giám khảo", render_run(a))
        a["score"] = None
        self.assertIn("Chưa chấm", render_run(a))

    def test_zero_missing_and_events(self):
        a = fixture("averitec", "dev")
        a["run"]["interface"]["kind"] = "events"
        a["score"]["metrics"]["label_accuracy"] = dict(value=0, numerator=0, denominator=4)
        page = render_run(a)
        for text in ("0 / 4 mục", "Thiếu kho", "Chưa đo", "Sự kiện chuyển thể", "Quá hạn"):
            self.assertIn(text, page)

    def test_early_warning_never_without_false_alarms(self):
        for bid, name in (("seconvo", "before_date"), ("bothbosu", "before_number"), ("bothbosu", "before_date")):
            with self.subTest(bid=bid, name=name):
                a, b = [fixture(bid, "stream", side) for side in "ab"]
                for r, alarms in ((a, 5), (b, 0)):
                    r["run"]["interface"]["kind"] = "events"
                    r["score"]["metrics"][name] = dict(value=1.0, numerator=2, denominator=2)
                    r["score"]["metrics"]["seconvo_any_fpr"] = dict(value=alarms/7, numerator=alarms, denominator=7)
                cells = [c for c in render_run(a).split("<td>") if "2 / 2 mục" in c]
                self.assertEqual(len(cells), 1)
                self.assertIn("5 / 7 mục", cells[0].split("</td>")[0])
                self.assertIn("Hỏi sau từng tin", render_run(a))
                result = pair(a, b)
                result.update(metric=name, direction="higher_is_better")
                page = render_compare(result, a, b)
                self.safe(page)
                head = page.split("Trạng thái theo cặp")[0]
                for text in ("5 / 7 mục", "0 / 7 mục"):
                    self.assertIn(text, head)
                a["score"]["metrics"]["seconvo_any_fpr"] = dict(value=None, reason=PRIVATE)
                page = render_run(a)
                self.safe(page)
                self.assertNotIn("2 / 2 mục", page)
                self.assertIn("Mẫu thiếu cuộc lành SEConvo", page)

    def test_pair_cer_and_guard(self):
        a, b = [fixture("fleurs-vi", "test", i) for i in "ab"]
        for r, errors in ((a, 4), (b, 3)):
            r["score"]["metrics"]["cer"] = dict(value=errors/4, numerator=errors, denominator=4)
        result = pair(a, b)
        page = render_compare(result, a, b)
        self.safe(page)
        for text in ("Thấp hơn tốt hơn", "3 / 4 ký tự", "Chưa chấm được cặp", "-0,25", "Trạng thái theo cặp"):
            self.assertIn(text, page)
        b["run"]["fingerprint"] = "b"*64
        with self.assertRaises(ContractError):
            render_compare(result, a, b)


def preview(directory):
    """Exercise the real report hooks with four technical items only."""
    from .. import compare, report
    from ..audit.test_runner import FlowCase, prediction

    flow = FlowCase()
    flow.setUp()
    try:
        a, b = flow.prepare(4), flow.prepare(4)
        items = [prediction(t["task_key"]) for t in a.jsonl("inputs/tasks.jsonl")]
        items[1]["output"] = {"word": 1}
        items[2]["error"] = PRIVATE
        flow.ingest(a, items[:3])
        flow.ingest(b, [])
        flow.score(a)
        flow.score(b)
        return (report.render([a], directory),
                report.render_comparison(a, b, compare.compare(a, b), directory))
    finally:
        flow.doCleanups()


class Integration(unittest.TestCase):
    def test_runner_html(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as tmp:
            single, comparison = preview(Path(tmp))
            for kind, paths in (single, comparison):
                self.assertEqual(kind, "reports")
                self.assertNotIn("private-marker", paths[0].read_text())
            self.assertIn("1 / 4 mục", single[1][0].read_text())
            html = comparison[1][0].read_text()
            self.assertIn("Chưa quy định chiều tốt hơn", html)
            self.assertIn("0 / 4 mục", html)
