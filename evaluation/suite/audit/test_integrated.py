"""Exercise registered readers, scoring, storage, comparison and real HTML on local fixtures."""

import copy
import hashlib
import json
import math
import re
import tempfile
import unittest
from pathlib import Path

from .. import compare, report, runner
from ..contract import ContractError, DataContext, LockedFile
from ..registry import Registry
from .fixtures import HERE, MARK, PATH_MARK, make_media, make_text, store
from .history import check, check_index
from .test_benchmarks import record


class Integrated(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ctx = DataContext(self.root, self.root / "cache")
        self.reg = Registry()
        self.assertFalse(self.reg.errors)

    def test_longmem_original_discount(self):
        # Author implementation, eval_utils.py::dcg: r1 + sum(r_i/log2(i), i=2..k).
        # One relevant session makes the ideal DCG exactly one, independently of k.
        b = self.reg.get("longmemeval")
        gold = dict(answer_session_ids=["s1"], available_sessions=3, abstention=False, absent_gold=False)
        rows = []
        for i in range(3):
            order = ["s2", "s3"]
            order.insert(i, "s1")
            rows.append(record(str(i), gold, dict(answer="", ranked_sessions=order)))
        rows.append(record("excluded", dict(gold, abstention=True), status="missing"))
        rows.append(record("late", gold, status="timeout"))
        for cid in ("s", "m"):
            result = b.score(self.ctx, cid, rows)
            two_gold = dict(gold, answer_session_ids=["s2", "s3"])
            pair = record("pair", two_gold, dict(answer="", ranked_sessions=["s1", "s2", "s3"]))
            pair_result = b.score(self.ctx, cid, [pair])
            for k in (5, 10):
                with self.subTest(cid=cid, k=k):
                    key = f"ndcg_any@{k}"
                    self.assertEqual(result["metrics"][key]["denominator"], 4)
                    self.assertEqual(result["metrics"][f"recall_all@{k}"]["value"], .75)
                    self.assertIsNone(result["metrics"]["qa_accuracy"]["value"])
                    values = [r["scores"][key] for r in result["per_item"]]
                    self.assertEqual(values[3:], [None, 0])
                    if b.conditions[cid].scorer_status == "original":
                        actual = [*values[:3], pair_result["metrics"][key]["value"]]
                        third = 1 / math.log2(3)
                        expected = [1, 1, third, (1 + third) / 2]
                        self.assertTrue(all(math.isclose(v, e) for v, e in zip(actual, expected, strict=True)),
                                        msg=f"{cid} {key}: {actual} != {expected}")
                    else:
                        self.assertEqual(b.conditions[cid].scorer_status, "diagnostic")
                        self.assertNotEqual(result["scorer"], "longmemeval-session-rank/1")

    def test_locomo_and_averitec(self):
        loc = self.reg.get("locomo")
        ref = dict(category=1, evidence=["D1:1", "D1:2"], answer="yes")
        output = dict(answer="yes", abstain=False, evidence=["D1:1", "D1:1"])
        rows = [record("1", ref, output), record("2", ref, status="invalid_output"),
                record("3", dict(ref, category=5), dict(output, answer="", abstain=True))]
        m = loc.score(self.ctx, "text-qa", rows)["metrics"]
        self.assertEqual(m["diagnostic_exact_or_abstain"]["value"], 2/3)
        self.assertEqual(m["diagnostic_evidence_recall"]["denominator"], 2)
        self.assertEqual(m["diagnostic_evidence_recall"]["value"], .25)
        self.assertIsNone(m["original_qa"]["value"])
        ref = dict(gold_label="Refuted")
        rows = [record("1", ref, dict(label="Refuted")), record("2", ref, dict(label="Supported")),
                record("3", ref, status="missing")]
        m = self.reg.get("averitec").score(self.ctx, "dev", rows)["metrics"]
        self.assertEqual(m["label_accuracy"]["value"], 1/3)
        for name in ("averitec_meteor_at_0_25", "averitec_ev2r"):
            self.assertIsNone(m[name]["value"])
            self.assertTrue(m[name]["reason"])

    def _missing(self, bench, cid):
        # The registry used by the renderer stays untouched. Only the cloned reader
        # has temporary locks, since none of these tiny files are production data.
        spec = bench.conditions[cid]
        clone = copy.copy(bench)

        def lock(name):
            data = (self.root / name).read_bytes()
            return LockedFile(name, hashlib.sha256(data).hexdigest(), len(data))

        clone.files = tuple(lock(name) for name in spec.files)
        reg = {bench.id: clone}
        run = runner.prepare(reg, bench.id, cid, seed="tech", n=1, full_verify=True,
                             data_root=self.root, runs_root=self.root/"runs", note=MARK)
        task, = run.jsonl("inputs/tasks.jsonl")
        packet = json.dumps(task)
        for hidden in (MARK, PATH_MARK, "secret_abs", "answer_8360", "has_answer", "question_type"):
            self.assertNotIn(hidden, packet)
        self.assertNotIn(str(self.root/"cache"), packet)
        for a in task["attachments"]:
            self.assertTrue(Path(a["path"]).is_relative_to(run.path/"inputs"/"files"))
        store(self.root, "empty", [], lines=True)
        runner.ingest(run, self.root/"empty", system_name=MARK)
        score = runner.score(reg, run, data_root=self.root)
        self.assertEqual(score["coverage"]["missing"], 1)
        self.assertTrue(check_index(run.path))
        self.assertFalse([e for e in check(run.path) if e["level"] == "error"])
        return run

    def _html(self, output):
        mode, (page,) = output
        self.assertEqual(mode, "reports")
        html = page.read_text(encoding="utf-8")
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertFalse(re.search(r"(?i)https?:|file:|<script|@import|url\(", html))
        for private in (MARK, PATH_MARK, str(self.root)):
            self.assertNotIn(private, html)
        self.assertIn("Chưa nghiệm thu Core", html)
        self.assertIn("Nhập tệp dự đoán", html)
        self.assertIn("Thiếu đầu ra", html)
        return html

    def test_eleven_conditions_to_html(self):
        make_text(self.root)
        make_media(self.root)
        # Second locked Hotpot file is used for release integrity only, never read by tasks().
        import pyarrow as pa
        import pyarrow.parquet as pq
        for mode in ("distractor", "fullwiki"):
            pq.write_table(pa.table({"marker": [MARK]}), self.root/"hotpotqa-dev"/(mode+".parquet"))
        out = self.root / "html"
        runs = {}
        for name, b in self.reg.benchmarks.items():
            for cid, cond in b.conditions.items():
                with self.subTest(name=name, condition=cid):
                    run = runs[name, cid] = self._missing(b, cid)
                    html = self._html(report.render([run], out))
                    for metric in cond.metrics:
                        self.assertIn(metric, html)
                    if name == "hotpotqa":
                        self.assertIn("cấp sẵn đoạn văn", html)
                    if name == "longmemeval" and cid == "oracle":
                        self.assertIn("Không đo tự tìm", html)
                        self.assertNotIn("recall_all@", html)
                    if name in {"longmemeval", "averitec", "locomo"}:
                        self.assertIn('class="warn">Chưa đo', html)
                    if name == "fleurs-vi":
                        self.assertIn("Thấp hơn tốt hơn", html)
                        chars = len(MARK.replace("_", ""))
                        self.assertIn(f"{chars} / {chars} ký tự", html)
        self.assertEqual(len(runs), 11)
        for name, cid1, cid2 in (("hotpotqa", "distractor", "fullwiki"),
                                 ("longmemeval", "s", "oracle"),
                                 ("fleurs-vi", "validation", "test")):
            with self.subTest(name=name), self.assertRaises(ContractError):
                compare.compare(runs[name, cid1], runs[name, cid2])
        for name, cid in (("longmemeval", "oracle"), ("fever", "dev")):
            a = runs[name, cid]
            b = self._missing(self.reg.get(name), cid)
            result = compare.compare(a, b)
            self.assertEqual(result["status_pairs"], {"missing|missing": 1})
            html = self._html(report.render_comparison(a, b, result, out))
            self.assertIn("Trạng thái theo cặp", html)
            self.assertEqual(result["paired"]["unscored"], int(name == "longmemeval"))
            self.assertEqual(result["paired"]["equal"], int(name == "fever"))
