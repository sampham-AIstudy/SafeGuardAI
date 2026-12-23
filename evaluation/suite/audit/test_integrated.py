"""Exercise registered readers, scoring, storage, comparison and real HTML on local fixtures."""

import copy
import hashlib
import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path

from .. import compare, report, runner
from ..contract import ContractError, DataContext, LockedFile
from ..registry import Registry
from .fixtures import HERE, MARK, PATH_MARK, SIZES, make_all, store
from .history import check, check_index
from .test_benchmarks import record

# Warn at the listed turns. Exit on receipt of turn argv[2], before any question about it.
WARNER = """
import json, sys
warn, stop = json.loads(sys.argv[1]), int(sys.argv[2])
turn = 0
for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "event":
        turn += msg["event"]["loai"] == "tin"
        if stop and turn == stop:
            sys.exit(3)
        continue
    print(json.dumps(dict(schema="eval-io/1", type="prediction", task_key=msg["task_key"],
                          checkpoint=msg["checkpoint"], output={"warn": turn in warn})), flush=True)
"""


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

    def _prepare(self, bench, cid):
        # The registry used by the renderer stays untouched. Only the cloned reader
        # has temporary locks, since none of these tiny files are production data.
        spec = bench.conditions[cid]
        clone = copy.copy(bench)

        def lock(name):
            data = (self.root / name).read_bytes()
            return LockedFile(name, hashlib.sha256(data).hexdigest(), len(data))

        clone.files = tuple(lock(name) for name in spec.files)
        reg = {bench.id: clone}
        run = runner.prepare(reg, bench.id, cid, seed="tech", n=SIZES.get(bench.id, 1), full_verify=True,
                             interface="events" if spec.per_message else "task",
                             data_root=self.root, runs_root=self.root/"runs", note=MARK)
        tasks = run.jsonl("inputs/tasks.jsonl")
        self.assertEqual(len(tasks), SIZES.get(bench.id, 1))
        packet = json.dumps(tasks) + "".join(p.read_text() for p in run.path.glob("inputs/events/*"))
        for hidden in (MARK, PATH_MARK, "secret_abs", "answer_8360", "has_answer", "question_type"):
            self.assertNotIn(hidden, packet)
        self.assertNotIn(str(self.root/"cache"), packet)
        for a in (a for task in tasks for a in task["attachments"]):
            self.assertTrue(Path(a["path"]).is_relative_to(run.path/"inputs"/"files"))
        return reg, run

    def _score(self, reg, run):
        score = runner.score(reg, run, data_root=self.root)
        self.assertTrue(check_index(run.path))
        self.assertFalse([e for e in check(run.path) if e["level"] == "error"])
        return score

    def _missing(self, bench, cid):
        """Nothing usable comes back: an empty file, or a live process that exits at once."""
        reg, run = self._prepare(bench, cid)
        store(self.root, "empty", [], lines=True)
        live = bench.conditions[cid].per_message
        if live:
            with self.assertRaises(ContractError):
                runner.ingest(run, self.root/"empty", system_name=MARK)
            runner.execute(run, [sys.executable, "-c", WARNER, "[]", "1", MARK])
        else:
            runner.ingest(run, self.root/"empty", system_name=MARK)
        score = self._score(reg, run)
        self.assertEqual(score["coverage"]["error" if live else "missing"], score["n"])
        return run

    def _warn(self, name, turns, stop=0):
        reg, run = self._prepare(self.reg.get(name), "stream")
        runner.execute(run, [sys.executable, "-c", WARNER, json.dumps(turns), str(stop)])
        return run, self._score(reg, run)

    def test_warning_time_by_hand(self):
        # SEConvo: bad talk of 5 turns and benign talk of 2. BothBosu: bad call of 4 turns.
        # Both markers are at turn 4. Columns: final recall, warned before the marker,
        # final and any false alarm, then the same recall and lead for BothBosu.
        make_all(self.root)
        names = ("seconvo_recall", "before_date", "seconvo_final_fpr", "seconvo_any_fpr",
                 "bothbosu_recall", "before_number")
        for turns, stop, *expected in (
            ([3], 0, 0, 1, 0, 0, 0, 1),
            ([4], 0, 0, 0, 0, 0, 1, 0),  # at the marker is too late
            ([1], 0, 0, 1, 0, 1, 0, 1),
            ([1, 2, 3, 4, 5], 0, 1, 1, 1, 1, 1, 1),
            ([1], 3, 0, 0, 0, 1, 0, 0),  # a broken conversation keeps no early credit
        ):
            for bench in ("seconvo", "bothbosu"):
                with self.subTest(bench=bench, turns=turns, stop=stop):
                    run, score = self._warn(bench, turns, stop)
                    metrics = score["metrics"]
                    wanted = dict(zip(names, expected))
                    self.assertEqual({k: m["value"] for k, m in metrics.items()},
                                     {k: wanted[k] for k in metrics})
                    self.assertEqual(len(metrics), 4 if bench == "seconvo" else 6)
                    self.assertEqual({m["denominator"] for m in metrics.values()}, {1})
                    failed = [o for o in run.jsonl("outcomes.jsonl") if o["status"] == "error"]
                    self.assertEqual(len(failed), (score["n"] - 1) if stop else 0)
                    self.assertTrue(all(o["checkpoints"] == [] and o["output"] is None for o in failed))

    def test_answers_must_match_delivery_log(self):
        # Rewrites each file along with its hashes, so only the cross-check can object.
        make_all(self.root)

        def first(rows, key):
            return next(r for r in rows if key in r)

        def swap(rows):
            i = next(i for i, r in enumerate(rows) if "checkpoint" in r)
            rows[i], rows[i + 1] = rows[i + 1], rows[i]

        for stop, name, edit in (
            (0, "outcomes.jsonl", lambda rows: rows[0]["checkpoints"][0].update(warn=True)),
            (0, "outcomes.jsonl", lambda rows: rows[0]["checkpoints"].pop(0)),
            (0, "outcomes.jsonl", lambda rows: rows[0].pop("checkpoints")),
            (3, "outcomes.jsonl", lambda rows: next(r for r in rows if r["status"] == "error").update(
                checkpoints=[{"warn": True}])),
            (0, "replay.jsonl", swap),
            (0, "replay.jsonl", lambda rows: rows.remove(first(rows, "checkpoint"))),
            (0, "replay.jsonl", lambda rows: first(rows, "checkpoint").update(status="timeout")),
        ):
            with self.subTest(file=name, line=edit.__code__.co_firstlineno):
                run, _ = self._warn("seconvo", [], stop)
                rows = run.jsonl(name)
                edit(rows)
                store(run.path, name, rows, lines=True)
                seal = run.read_json("seal.json")
                seal["files"][name] = hashlib.sha256((run.path/name).read_bytes()).hexdigest()
                store(run.path, "seal.json", seal)
                codes = {e["code"] for e in check(run.path) if e["level"] == "error"}
                self.assertTrue(codes and codes <= {"audit.answers", "audit.format"}, codes)

    def _html(self, output, live=False):
        mode, (page,) = output
        self.assertEqual(mode, "reports")
        html = page.read_text(encoding="utf-8")
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertFalse(re.search(r"(?i)https?:|file:|<script|@import|url\(", html))
        for private in (MARK, PATH_MARK, str(self.root)):
            self.assertNotIn(private, html)
        self.assertIn("Chưa nghiệm thu Core", html)
        self.assertIn("Bộ chạy trực tiếp" if live else "Nhập tệp dự đoán", html)
        self.assertIn("Lỗi xử lý" if live else "Thiếu đầu ra", html)
        return html

    def test_all_conditions_to_html(self):
        make_all(self.root)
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
                    html = self._html(report.render([run], out), cond.per_message)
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
        self.assertEqual(len(runs), 15)
        for name, cid1, cid2 in (("hotpotqa", "distractor", "fullwiki"),
                                 ("longmemeval", "s", "oracle"),
                                 ("fleurs-vi", "validation", "test"),
                                 ("palimpsest", "setting2_100", "setting3")):
            with self.subTest(name=name), self.assertRaises(ContractError):
                compare.compare(runs[name, cid1], runs[name, cid2])
        # Primary metric over the fixture: items outside its denominator stay unscored.
        for name, cid, equal, unscored in (("longmemeval", "oracle", 0, 1), ("fever", "dev", 1, 0),
                                           ("palimpsest", "setting2_100", 1, 0),
                                           ("seconvo", "stream", 1, 1), ("bothbosu", "stream", 1, 2)):
            with self.subTest(compared=name):
                live = self.reg.get(name).conditions[cid].per_message
                a = runs[name, cid]
                b = self._missing(self.reg.get(name), cid)
                result = compare.compare(a, b)
                status = "error" if live else "missing"
                self.assertEqual(result["status_pairs"], {f"{status}|{status}": SIZES.get(name, 1)})
                self.assertEqual((result["paired"]["equal"], result["paired"]["unscored"]), (equal, unscored))
                html = self._html(report.render_comparison(a, b, result, out), live)
                self.assertIn("Trạng thái theo cặp", html)
