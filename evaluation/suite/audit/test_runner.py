"""Real local run lifecycle with only tiny contract doubles and temporary files."""

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from .. import compare, replay, report, runner
from ..contract import ContractError
from .fixtures import HERE, MARK, Wire, store
from .history import check


class FlowCase(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.b = Wire(self.root)
        self.reg = {self.b.id: self.b}

    def prepare(self, n=1, **kw):
        return runner.prepare(self.reg, self.b.id, "plain", seed="audit", n=n, full_verify=True,
                              data_root=self.root, runs_root=self.root / "runs", **kw)

    def ingest(self, run, replies):
        store(self.root, "outputs", replies, lines=True)
        runner.ingest(run, self.root / "outputs", system_name="technical")

    def score(self, run):
        return runner.score(self.reg, run, data_root=self.root)

    def success(self):
        r = self.prepare()
        self.ingest(r, [prediction(r.jsonl("tasks.jsonl")[0]["task_key"])])
        self.score(r)
        return r


class Flow(FlowCase):
    def test_order_and_denominator(self):
        with patch.object(runner.secrets, "token_hex", return_value="a" * 32):
            run = self.prepare(4)
        tasks = run.jsonl("inputs/tasks.jsonl")
        for reserved in [MARK, *self.b.ids, str(self.root)]:
            self.assertNotIn(reserved, json.dumps(tasks))
        a, b, c, _ = [prediction(t["task_key"]) for t in tasks]
        b["output"] = {"word": 1}
        c["error"] = MARK
        self.ingest(run, [c, a, b])
        self.assertEqual([o["status"] for o in run.jsonl("outcomes.jsonl")],
                         ["ok", "invalid_output", "error", "missing"])
        result = self.score(run)
        self.assertTrue(self.b.read_after_seal)
        self.assertEqual(result["metrics"]["match"]["value"], .25)
        self.assertEqual(result["measured"]["items_timed"], 0)
        self.assertEqual(result["reported_cost"]["items_with_cost"], 0)
        self.assertFalse(errors(run))

    def test_import_rejects_duplicate_unknown(self):
        for duplicate in [True, False]:
            with self.subTest(duplicate=duplicate):
                run = self.prepare()
                key, = run.read_json("keys.json")["keys"]
                with self.assertRaises(ContractError):
                    self.ingest(run, [prediction(key), prediction(key if duplicate else "unknown")])
                self.assertFalse((run.path / "score.json").exists())
                self.assertFalse((run.path / "outcomes.jsonl").exists())


    def test_hook_clean_malformed_and_edited(self):
        r = self.success()
        self.assertFalse(errors(r))
        self.assertFalse([i for i in report.audit(r) if i["level"] == "error"])
        for name, edit in [
            ("run.json", lambda m: m.update(deadline_ms=1)),
            ("score.json", lambda s: s.update(primary_metric="changed")),
            ("score.json", lambda s: s["metrics"]["match"].update(numerator=0, value=0)),
            ("score.json", lambda s: s["metrics"]["match"].update(denominator=0)),
            ("seal.json", lambda s: s.update(files={})),
            ("keys.json", lambda k: k.update(keys={})),
        ]:
            with self.subTest(file=name):
                path = r.path / name
                saved = path.read_bytes()
                data = r.read_json(name)
                edit(data)
                store(r.path, name, data)
                self.assertTrue(errors(r))
                self.assertNotIn(MARK, str(check(r.path)))
                path.write_bytes(saved)
        for bad in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":1e400}', '[]', '{'):
            (r.path / "run.json").write_text(bad)
            self.assertTrue(errors(r))

    def test_compare_controls(self):
        a, b = self.success(), self.success()
        self.assertEqual(compare.compare(a, b)["paired"]["equal"], 1)
        c = self.prepare(deadline_ms=200)
        self.ingest(c, [])
        self.score(c)
        with self.assertRaises(ContractError):
            compare.compare(a, c)

    def test_tampering_blocks_comparison(self):
        a = self.success()
        for name, change in [
            ("run.json", lambda m: m.update(deadline_ms=1)),
            ("score.json", lambda s: s["metrics"]["match"].update(value=0, numerator=0)),
            ("score.json", lambda s: s.update(n=3)),
            ("score.json", lambda s: s.update(per_item=s["per_item"] * 2)),
            ("outcomes.jsonl", lambda o: o.update(status="missing")),
            ("inputs/tasks.jsonl", lambda t: t.update(payload={"text": MARK})),
        ]:
            with self.subTest(file=name, change=change.__code__.co_firstlineno):
                b = self.success()
                original = b.read_json(name)
                change(original)
                store(b.path, name, original)
                self.assertTrue(errors(b))
                with self.assertRaises(ContractError):
                    compare.compare(a, b)

    def test_outcome_changed_before_seal(self):
        r = self.prepare()
        self.ingest(r, [prediction(r.jsonl("tasks.jsonl")[0]["task_key"])])
        raw = r.jsonl("outcomes.jsonl")
        raw[0]["output"]["word"] = "edited"
        store(r.path, "outcomes.jsonl", raw, lines=True)
        with self.assertRaises(ContractError):
            self.score(r)

    def test_changed_data_before_references(self):
        r = self.prepare()
        self.ingest(r, [])
        (self.root / "marker").write_bytes(b"y")
        with self.assertRaises(ContractError):
            self.score(r)

    def test_event_cutoff(self):
        from unittest.mock import Mock
        t = {"task_key": "k", "payload": {"question": "q", "x": "a", "y": MARK}}
        stream = replay.generic_single(t, "audit", "plain")
        self.assertFalse(stream["hu_cau"])
        self.assertEqual(stream["adaptation"]["label"], "bản chuyển thể")
        stream["checkpoints"][0]["after"] = stream["su_kien"][1]["id"]
        worker = Mock()
        worker.ask.return_value = {}
        log = []
        replay.play(stream, worker, run_id="unit", deadline_s=1, pace="sync", log=log.append)
        self.assertEqual([e["event"] for e in log], [e["id"] for e in stream["su_kien"][:2]])
        self.assertNotIn(MARK, str(worker.mock_calls))
        self.assertEqual(json.loads(worker.ask.call_args.args[0])["payload"], {"question": "q"})

    def test_private_report(self):
        r = self.success()
        _, paths = report.render([r], self.root / "report")
        self.assertTrue(paths)
        for path in paths:
            html = path.read_text()
            for token in [MARK, *self.b.ids, str(self.root)]:
                self.assertNotIn(token, html)
            self.assertNotRegex(html, r'(?i)(?:src|href)\s*=\s*["\x27]?(?:https?:|//|file:)')


def errors(run):
    return [i["code"] for i in check(run.path) if i["level"] == "error"]


def prediction(key):
    return dict(schema="eval-io/1", type="prediction", task_key=key, output={"word": MARK})


class Report(FlowCase):
    def test_stale_comparison(self):
        a, b = self.success(), self.success()
        previous = compare.compare(a, b)
        c = self.prepare(deadline_ms=123)
        self.ingest(c, [])
        self.score(c)
        with self.assertRaises(ContractError):
            compare.compare(a, c)
        with self.assertRaises(ContractError):
            report.render_comparison(a, c, previous, self.root / "mixed")

    def test_offline_report_hides_private_fields(self):
        from ..registry import optional_hook
        one = optional_hook("evaluation.suite.reports", "render_run")
        two = optional_hook("evaluation.suite.reports", "render_compare")
        if not one or not two:
            self.skipTest("report hooks not delivered")
        a = self.success()
        b = self.prepare()
        self.ingest(b, [])
        self.score(b)
        left, right = report.bundle(a), report.bundle(b)
        left["run"]["note"] = MARK
        left["outcomes"][0]["error"] = MARK
        left["score"]["per_item"][0]["debug"] = MARK
        pages = (one(left), one(right), two(compare.compare(a, b), left, right))
        for index, html in enumerate(pages):
            with self.subTest(page=index):
                for token in [MARK, *self.b.ids, str(self.root)]:
                    self.assertFalse(token in html, "private marker in report")
                self.assertFalse(re.search(
                    r"(?i)(?:src|href)\s*=\s*['\x22]?(?:https?:|//|file:)", html))
                self.assertIn("match", html.lower())
                self.assertTrue(any(token in html.lower() for token in
                                    ("chưa đo", "không đo", "không khai", "chưa có", "không có")))
