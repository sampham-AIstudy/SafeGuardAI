"""Integration checks of the eval-suite/1 runner with fixture benchmarks and fake systems.

Minimal technical tests: no model, no Core, no benchmark data.
Run from the project root: python -m unittest discover -s evaluation/suite/tests -t .
"""

import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import contextmanager, redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from evaluation.suite import compare, data, identity, replay, report, runner, sampling
from evaluation.suite.cli import main as cli
from evaluation.suite.contract import ContractError, leaked_keys, validate_output
from evaluation.suite.registry import Registry
from evaluation.suite.runs import Run, history
from evaluation.suite.tests.toybench import toy

HERE = Path(__file__).resolve().parent
PKG = "evaluation.suite.tests.toybench"


@contextmanager
def without_designer_reports():
    """Make `import evaluation.suite.reports` fail with ModuleNotFoundError for this block only."""
    with mock.patch.dict(sys.modules, {"evaluation.suite.reports": None}):
        yield


def html_is_offline_and_answer_free(case, html, run_dirs):
    case.assertRegex(html, r"(?i)^\s*<!doctype html>")
    case.assertNotRegex(html, r"(?i)<script|https?:|file:|@import|url\(")
    case.assertIn("Chưa nghiệm thu Core", html)
    for d in run_dirs:
        case.assertNotIn(str(d), html)
        for line in (d / "keys.json", ):
            for task_key in json.loads(line.read_text()):
                case.assertNotIn(task_key, html)
    for row in toy.ROWS:
        case.assertNotIn(f'"{row["id"]}"', html)


def fake(mode):
    return [sys.executable, str(HERE / "fake_system.py"), mode]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "data"
        self.runs = Path(self.tmp.name) / "runs"
        toy.write_data(self.root)
        self.reg = Registry(PKG)

    def tearDown(self):
        self.tmp.cleanup()

    def prepare(self, **kw):
        kw.setdefault("seed", "s1")
        kw.setdefault("deadline_ms", 5000)
        return runner.prepare(self.reg, kw.pop("bench", "toy"), "add", data_root=self.root, runs_root=self.runs, **kw)


class Sampling(unittest.TestCase):
    def test_deterministic_prefix_and_order_free(self):
        pop = [f"x{i}" for i in range(100)]
        a = sampling.sample(pop, 10, "seed", benchmark="b", benchmark_version="1", condition="c")
        b = sampling.sample(list(reversed(pop)), 20, "seed", benchmark="b", benchmark_version="1", condition="c")
        self.assertEqual(a["item_ids"], b["item_ids"][:10])
        c = sampling.sample(pop, 10, "other", benchmark="b", benchmark_version="1", condition="c")
        self.assertNotEqual(a["item_ids"], c["item_ids"])
        with self.assertRaises(ContractError):
            sampling.sample(pop + ["x1"], 5, "s", benchmark="b", benchmark_version="1", condition="c")


class Contract(unittest.TestCase):
    def test_leak_paths_and_schema(self):
        self.assertEqual(leaked_keys({"a": [{"answer": 1}]}, {"answer"}), ["payload.a[0].answer"])
        schema = toy.OUTPUT
        self.assertEqual(validate_output({"answer": 3}, schema), [])
        self.assertTrue(validate_output({"answer": "3"}, schema))
        self.assertTrue(validate_output({"answer": True}, schema))
        self.assertTrue(validate_output({"answer": 3, "x": 1}, schema))


class Verify(Base):
    def test_ok_tamper_and_cache(self):
        b = self.reg.get("toy")
        cache = data.VerifyCache(self.root / "cache" / "verify.json")
        r = data.verify(b.files, self.root, cache=cache)
        self.assertTrue(r["ok"])
        r2 = data.verify(b.files, self.root, cache=data.VerifyCache(self.root / "cache" / "verify.json"))
        self.assertEqual({f["method"] for f in r2["files"]}, {"stat_cache"})
        p = self.root / "toy/note.txt"
        p.write_bytes(b"toy attachment bytes\r")  # same size, different content
        r3 = data.verify(b.files, self.root, cache=data.VerifyCache(self.root / "cache" / "verify.json"))
        self.assertFalse(r3["ok"])
        self.assertEqual(r3["files"][1]["status"], "sha256_mismatch")
        p.write_bytes(b"short")
        self.assertEqual(data.verify(b.files, self.root)["files"][1]["status"], "size_mismatch")
        p.unlink()
        self.assertEqual(data.verify(b.files, self.root)["files"][1]["status"], "missing")

    def test_prepare_refuses_bad_data_and_keeps_failed_run(self):
        (self.root / "toy/items.jsonl").write_bytes(b"x")
        with self.assertRaises(ContractError):
            self.prepare()
        self.assertEqual([h["state"] for h in history(self.runs)], ["failed"])


class Prepare(Base):
    def test_inputs_are_answer_free_and_keyed(self):
        run = self.prepare(n=8)
        lines = [json.loads(l) for l in (run.path / "inputs/tasks.jsonl").read_text().splitlines()]
        self.assertEqual(len(lines), 8)
        keys = run.read_json("keys.json")["keys"]
        for line in lines:
            self.assertNotIn("answer", json.dumps(line["payload"]))
            self.assertTrue(line["task_key"].startswith("t-"))
            self.assertNotIn(keys[line["task_key"]], json.dumps(line))
        with_att = [l for l in lines if l["attachments"]]
        for l in with_att:
            self.assertEqual(Path(l["attachments"][0]["path"]).read_bytes(), toy.NOTE)
        self.assertEqual(runner.state_of(run), "prepared")

    def test_leak_is_rejected(self):
        with self.assertRaises(ContractError) as e:
            self.prepare(bench="leaky")
        self.assertIn("payload.meta.answer", str(e.exception))

    def test_sample_file_must_match_population(self):
        b = self.reg.get("toy")
        s = sampling.sample(b.population(runner.context(b, self.root), "add"), 5, "s",
                            benchmark="toy", benchmark_version="1", condition="add")
        f = Path(self.tmp.name) / "s.json"
        f.write_text(json.dumps(s))
        run = self.prepare(sample_file=f, seed=None)
        self.assertEqual(run.read_json("run.json")["sample"]["sha256"], s["sha256"])
        s["item_ids"] = s["item_ids"][::-1]
        s["sha256"] = sampling.ids_sha256(s["item_ids"])
        f.write_text(json.dumps(s))
        with self.assertRaises(ContractError):
            self.prepare(sample_file=f, seed=None)


class Live(Base):
    def test_good_system(self):
        run = self.prepare()
        runner.execute(run, fake("good"))
        doc = runner.score(self.reg, run, data_root=self.root)
        self.assertEqual(doc["metrics"]["accuracy"]["value"], 1.0)
        self.assertEqual(doc["coverage"]["ok"], 12)
        self.assertEqual(doc["measured"]["items_timed"], 12)
        self.assertEqual(doc["reported_cost"]["totals"], {"USD": 0.0})
        self.assertEqual(run.integrity(), [])
        self.assertGreaterEqual(doc["references_loaded_at"], run.read_json("seal.json")["sealed_at"])
        states = [h["state"] for h in history(self.runs)]
        self.assertEqual(states, ["scored"])

    def test_failures_stay_in_denominator(self):
        cases = {"slow": "timeout", "crash": "error", "badschema": "invalid_output", "error": "error"}
        for mode, status in cases.items():
            with self.subTest(mode=mode):
                run = self.prepare(n=4, deadline_ms=1500)
                runner.execute(run, fake(mode))
                doc = runner.score(self.reg, run, data_root=self.root)
                self.assertEqual(doc["n"], 4)
                self.assertEqual(doc["metrics"]["accuracy"]["denominator"], 4)
                self.assertEqual(doc["coverage"][status], 1, doc["coverage"])
                self.assertEqual(doc["coverage"]["ok"], 3)
                self.assertEqual(doc["metrics"]["accuracy"]["numerator"], 3)

    def test_noise_lines_are_logged_not_parsed(self):
        run = self.prepare(n=3)
        runner.execute(run, fake("noise"))
        self.assertEqual(runner.score(self.reg, run, data_root=self.root)["coverage"]["ok"], 3)
        self.assertIn("loading model", (run.path / "stdout-extra.log").read_text())

    def test_tampered_outcomes_block_scoring_and_audit(self):
        run = self.prepare(n=3)
        runner.execute(run, fake("good"))  # execute seals at collection
        with (run.path / "outcomes.jsonl").open("a") as f:
            f.write("{}\n")
        with self.assertRaises(ContractError):
            runner.score(self.reg, run, data_root=self.root)
        self.assertIn("integrity.changed", {f["code"] for f in run.integrity()})

    def test_empty_run_reference_is_refused(self):
        from evaluation.suite.runs import resolve
        run = self.prepare(n=2)
        self.assertEqual(resolve(self.runs, run.path.name[:20]).path, run.path)
        for ref in ("", "  "):
            with self.assertRaises(ContractError):
                resolve(self.runs, ref)

    def test_cannot_execute_twice(self):
        run = self.prepare(n=2)
        runner.execute(run, fake("good"))
        with self.assertRaises(ContractError):
            runner.execute(run, fake("good"))


class Unmeasured(Base):
    def test_null_metric_needs_reason(self):
        b = self.reg.get("toy")
        original = b.score

        def partial(ctx, cid, records):
            out = original(ctx, cid, records)
            out["metrics"]["judge"] = {"value": None, "reason": "cần giám khảo ngoài chưa duyệt"}
            return out

        # The replacement scorer is installed before prepare, so it is the one locked and run.
        b.score = partial
        try:
            run = self.prepare(n=2)
            runner.execute(run, fake("good"))
            doc = runner.score(self.reg, run, data_root=self.root)
        finally:
            del b.score
        self.assertIsNone(doc["metrics"]["judge"]["value"])
        b.score = lambda ctx, cid, rec: {**original(ctx, cid, rec), "metrics": {
            "accuracy": {"value": None}}}
        try:
            run2 = self.prepare(n=2)
            runner.execute(run2, fake("good"))
            with self.assertRaisesRegex(ContractError, "no value and no reason"):
                runner.score(self.reg, run2, data_root=self.root)
        finally:
            del b.score

    def test_comparison_page_without_designer_module(self):
        a, b = self.prepare(seed="p", n=3), self.prepare(seed="p", n=3)
        for r in (a, b):
            runner.execute(r, fake("good"))
            runner.score(self.reg, r, data_root=self.root)
        result = compare.compare(a, b)
        self.assertEqual(result["direction"], "higher_is_better")
        # Hide only the Designer package so the real optional_hook takes its "module absent" branch.
        with without_designer_reports():
            kind, files = report.render_comparison(a, b, result, Path(self.tmp.name) / "cmp")
            run_kind, run_files = report.render([a], Path(self.tmp.name) / "run")
        self.assertEqual(kind, "minimal")
        self.assertEqual([f.suffix for f in files], [".json"])
        self.assertEqual(json.loads(files[0].read_text())["n"], 3)
        self.assertEqual((run_kind, [f.name for f in run_files]), ("minimal", ["summary.md"]))
        self.assertIn("accuracy", run_files[0].read_text())


class FileMode(Base):
    def _preds(self, run, rows):
        p = Path(self.tmp.name) / f"{run.path.name}.jsonl"
        p.write_text("".join(json.dumps(r) + "\n" for r in rows))
        return p

    def test_missing_stays_and_duplicates_reject(self):
        run = self.prepare(n=5)
        lines = [json.loads(l) for l in (run.path / "inputs/tasks.jsonl").read_text().splitlines()]
        rows = [{"type": "prediction", "task_key": l["task_key"],
                 "output": {"answer": l["payload"]["a"] + l["payload"]["b"]}} for l in lines[:4]]
        dup = rows + [dict(rows[0], output={"answer": -1})]
        with self.assertRaises(ContractError):
            runner.ingest(run, self._preds(run, dup))
        unknown = rows + [{"type": "prediction", "task_key": "t-unknown", "output": {"answer": 1}}]
        with self.assertRaises(ContractError):
            runner.ingest(run, self._preds(run, unknown))
        runner.ingest(run, self._preds(run, rows), system_name="file-test")
        doc = runner.score(self.reg, run, data_root=self.root)
        self.assertEqual(doc["coverage"]["missing"], 1)
        self.assertEqual(doc["metrics"]["accuracy"]["value"], 0.8)
        self.assertIsNone(doc["measured"]["wall_ms_mean"])

    def test_reported_cost_accepts_only_currency_codes(self):
        run = self.prepare(n=3)
        lines = [json.loads(l) for l in (run.path / "inputs/tasks.jsonl").read_text().splitlines()]
        costs = [{"amount": 0.5, "currency": "USD"},
                 {"amount": 1.0, "currency": "secret answer text"},
                 {"amount": True, "currency": "EUR"}]
        rows = [{"type": "prediction", "task_key": l["task_key"], "output": {"answer": 0}, "cost": c}
                for l, c in zip(lines, costs)]
        runner.ingest(run, self._preds(run, rows))
        doc = runner.score(self.reg, run, data_root=self.root)
        cost = json.dumps(doc)
        self.assertNotIn("secret answer text", json.dumps(doc.get("reported_cost", doc)))
        found = [v for v in _walk(doc) if isinstance(v, dict) and v.get("source") == "system-reported"]
        self.assertEqual(len(found), 1, cost)
        self.assertEqual(found[0]["totals"], {"USD": 0.5})
        self.assertEqual(found[0]["items_with_invalid_cost"], 2)


def _walk(node):
    yield node
    if isinstance(node, dict):
        for v in node.values():
            yield from _walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from _walk(v)


class Compare(Base):
    def test_same_conditions_paired(self):
        a, b = self.prepare(seed="cmp"), self.prepare(seed="cmp")
        runner.execute(a, fake("good"))
        runner.execute(b, fake("wrong"))
        for r in (a, b):
            runner.score(self.reg, r, data_root=self.root)
        out = compare.compare(a, b)
        self.assertEqual(out["paired"]["a_better"], 6)
        self.assertEqual(out["paired"]["b_better"], 0)
        self.assertEqual(out["paired"]["equal"], 6)
        self.assertAlmostEqual(out["paired"]["sign_test_p_two_sided"], 2 / 64)

    def test_different_conditions_refused(self):
        a, b = self.prepare(seed="x", n=4), self.prepare(seed="y", n=4)
        for r in (a, b):
            runner.execute(r, fake("good"))
            runner.score(self.reg, r, data_root=self.root)
        with self.assertRaises(ContractError):
            compare.compare(a, b)


class Events(Base):
    def test_generic_replay_in_order(self):
        run = self.prepare(n=4, interface="events", pace="fixed:1")
        m = run.read_json("run.json")
        self.assertEqual(m["interface"], {"kind": "events", "adapter": "generic-single/1"})
        for p in (run.path / "inputs/events").iterdir():
            stream = json.loads(p.read_text())
            self.assertEqual(replay.validate(stream), [])
            self.assertEqual(stream["adaptation"]["label"], "bản chuyển thể")
        runner.execute(run, fake("events"))
        doc = runner.score(self.reg, run, data_root=self.root)
        self.assertEqual(doc["metrics"]["accuracy"]["value"], 1.0)
        log = run.jsonl("replay.jsonl")
        by_key = {}
        for e in log:
            by_key.setdefault(e["task_key"], []).append(int(e["event"][1:]))
        for seq in by_key.values():
            self.assertEqual(seq, sorted(seq))
        self.assertEqual(run.read_json("system.json")["worker_starts"], 4)

    def test_task_and_events_runs_are_not_comparable(self):
        a = self.prepare(seed="z", n=3)
        b = self.prepare(seed="z", n=3, interface="events")
        self.assertNotEqual(a.read_json("run.json")["fingerprint"], b.read_json("run.json")["fingerprint"])

    def test_validator_catches_order(self):
        task = {"task_key": "t-1", "payload": {"question": "q", "x": "y", "z": "w"}, "attachments": []}
        s = replay.generic_single(task, "toy", "add")
        self.assertEqual(replay.validate(s), [])
        s["su_kien"][2]["gio_phat"] = s["su_kien"][2]["gio_giao"] = 0
        self.assertTrue(any("nondecreasing" in p for p in replay.validate(s)))


class FakeModel(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        body = json.dumps({"choices": [], "usage": {"prompt_tokens": 7, "completion_tokens": 2}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class Trace(Base):
    def test_proxy_records_model_boundary(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), FakeModel)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            run = self.prepare(n=3)
            runner.execute(run, fake("http"), trace_upstream=f"http://127.0.0.1:{srv.server_address[1]}")
        finally:
            srv.shutdown()
            srv.server_close()
        trace = run.jsonl("trace.jsonl")
        keys = [o["task_key"] for o in run.jsonl("outcomes.jsonl")]
        self.assertEqual([t["task_key"] for t in trace], keys)
        t = trace[0]
        self.assertEqual(t["usage"], {"prompt_tokens": 7, "completion_tokens": 2})
        self.assertEqual(t["images"][0]["sha256"],
                         "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824")
        self.assertEqual(t["text_chars"], 3)

    def test_remote_upstream_refused(self):
        from evaluation.suite.trace import TraceProxy
        with self.assertRaises(ValueError):
            TraceProxy("http://192.0.2.1:8080", Path(self.tmp.name) / "t.jsonl")


class Cli(Base):
    def test_end_to_end_cli_and_report(self):
        common = ["--data-root", str(self.root), "--runs-root", str(self.runs), "--benchmarks-package", PKG]
        self.assertEqual(cli(common + ["verify", "toy", "--full"]), 0)
        sample = Path(self.tmp.name) / "sample.json"
        self.assertEqual(cli(common + ["sample", "toy", "--condition", "add", "--seed", "k", "-n", "6",
                                       "--out", str(sample)]), 0)
        self.assertEqual(cli(common + ["run", "toy", "--condition", "add", "--sample", str(sample), "--",
                                       *fake("good")]), 0)
        rid = history(self.runs)[-1]["run_id"]
        out = Path(self.tmp.name) / "report"
        self.assertEqual(cli(common + ["report", rid, "--out", str(out)]), 0)
        files = list(out.iterdir())
        self.assertTrue(files)
        text = "".join(f.read_text() for f in files if f.suffix in (".md", ".html", ".json"))
        self.assertIn("accuracy", text)
        self.assertNotIn('"answer"', text)
        self.assertEqual(cli(common + ["audit", rid]), 0)
        self.assertEqual(cli(common + ["run", "nope", "--condition", "add", "--seed", "1", "--",
                                       *fake("good")]), 2)


_WS = re.compile(r"\s+$")


def _norm(text):
    return _WS.sub("", text)


class _Probe:
    """Identity fixture: a scorer that reaches a helper and a normalization pattern."""

    def __init__(self):
        self.received = None

    def score(self, ctx, condition, records):
        self.received = records
        return [_norm(r) for r in records]


class ScorerIdentity(Base):
    """eval-suite/1 scorer lock: the executable scorer, not its declared name, decides pairing."""

    def _scored(self, mode, seed="lock", n=4):
        run = self.prepare(seed=seed, n=n)
        runner.execute(run, fake(mode))
        runner.score(self.reg, run, data_root=self.root)
        return run

    def _rule_with_same_name(self):
        b = self.reg.get("toy")
        original = type(b).score

        def lenient(ctx, cid, records):  # same scorer name, different rule
            out = original(b, ctx, cid, records)
            out["per_item"] = [dict(p, scores={"accuracy": 1}) for p in out["per_item"]]
            out["metrics"]["accuracy"] = {"value": 1.0, "numerator": len(records), "denominator": len(records)}
            return out
        return b, lenient

    def test_lock_is_recorded_at_prepare_and_score(self):
        run = self._scored("good")
        locked = run.read_json("run.json")["scorer_identity"]
        self.assertEqual(locked["scheme"], identity.SCHEME)
        self.assertEqual(run.read_json("score.json")["scorer_identity"], locked["digest"])
        self.assertEqual(history(self.runs)[-1]["scorer_identity"], locked["digest"])

    def test_same_name_rule_changed_after_prepare_is_not_scored(self):
        run = self.prepare(seed="lock", n=4)
        runner.execute(run, fake("wrong"))
        b, lenient = self._rule_with_same_name()
        with mock.patch.object(b, "score", lenient):
            with self.assertRaisesRegex(ContractError, "executable scorer changed"):
                runner.score(self.reg, run, data_root=self.root)
        self.assertFalse((run.path / "score.json").exists())
        self.assertEqual(run.jsonl("state.jsonl")[-1]["state"], "score_failed")

    def test_same_name_rule_changed_before_prepare_is_not_paired(self):
        a = self._scored("wrong")
        b, lenient = self._rule_with_same_name()
        with mock.patch.object(b, "score", lenient):
            c = self._scored("wrong")
        self.assertEqual(a.read_json("score.json")["scorer"], c.read_json("score.json")["scorer"])
        self.assertEqual(a.read_json("run.json")["fingerprint"], c.read_json("run.json")["fingerprint"])
        with self.assertRaisesRegex(ContractError, "mã chấm thực thi khác nhau"):
            compare.compare(a, c)
        with self.assertRaises(ContractError):
            report.render_comparison(a, c, {"metric": "accuracy"}, Path(self.tmp.name) / "no")
        self.assertFalse((Path(self.tmp.name) / "no").exists())

    def test_rule_changed_during_score_is_caught(self):
        run = self.prepare(seed="lock", n=2)
        runner.execute(run, fake("good"))
        b = self.reg.get("toy")
        original = type(b).score

        def swapping(self_, ctx, cid, records):
            self_.score = lambda *a: None  # replaces the bound scorer while scoring
            return original(self_, ctx, cid, records)
        try:
            with mock.patch.object(type(b), "score", swapping):
                locked = self.prepare(seed="lock", n=2)
            runner.execute(locked, fake("good"))
            with mock.patch.object(type(b), "score", swapping):
                with self.assertRaisesRegex(ContractError, r"executable scorer changed .*after score"):
                    runner.score(self.reg, locked, data_root=self.root)
        finally:
            b.__dict__.pop("score", None)
        self.assertFalse((locked.path / "score.json").exists())
        runner.score(self.reg, run, data_root=self.root)  # the untouched scorer still scores

    def test_undeclared_metric_is_refused_declared_metric_kept(self):
        a, b = self._scored("good"), self._scored("wrong")
        for bad in ("undeclared_metric", "ACCURACY", "accuracy "):
            with self.assertRaisesRegex(ContractError, "không thuộc danh sách"):
                compare.compare(a, b, bad)
        result = compare.compare(a, b, "accuracy")
        self.assertEqual(result, compare.compare(a, b))
        self.assertEqual(result["scorer_identity"], a.read_json("run.json")["scorer_identity"]["digest"])
        self.assertEqual((result["value"], result["paired"]["a_better"], result["paired"]["unscored"]),
                         ({"a": 1.0, "b": 0.5}, 2, 0))
        kind, files = report.render_comparison(a, b, result, Path(self.tmp.name) / "ok")
        self.assertEqual((kind, [f.suffix for f in files]), ("reports", [".html"]))

    def test_pair_without_lock_is_refused(self):
        a, b = self._scored("good"), self._scored("good")
        A, B = compare._load(a), compare._load(b)
        legacy = {**A, "run": {k: v for k, v in A["run"].items() if k != "scorer_identity"}}
        with mock.patch.object(compare, "_load", side_effect=[legacy, B]):
            with self.assertRaisesRegex(ContractError, "thiếu khóa nhận dạng"):
                compare.compare(a, b)
        rescored = {**B, "score": {**B["score"], "scorer_identity": "0" * 64}}
        with mock.patch.object(compare, "_load", side_effect=[A, rescored]):
            with self.assertRaisesRegex(ContractError, "chấm bằng mã khác mã đã khóa"):
                compare.compare(a, b)

    def test_score_refuses_unlocked_manifest_even_if_resealed(self):
        run = self.prepare(seed="lock", n=2)
        runner.execute(run, fake("good"))
        m = run.read_json("run.json")
        m.pop("scorer_identity")
        with mock.patch.object(run, "read_json", side_effect=lambda name: m if name == "run.json"
                               else Run.read_json(run, name)), \
                mock.patch.object(run, "integrity", return_value=[]):
            with self.assertRaisesRegex(ContractError, "without a scorer identity lock"):
                runner.score(self.reg, run, data_root=self.root)

    def test_digest_follows_helpers_constants_and_ignores_state(self):
        mod = sys.modules[__name__]
        probe = _Probe()
        base = identity.scorer_identity(probe)["digest"]
        probe.received = ["state", "changes"]
        self.assertEqual(identity.scorer_identity(probe)["digest"], base)
        with mock.patch.object(mod, "_WS", re.compile(r"\s+")):
            self.assertNotEqual(identity.scorer_identity(probe)["digest"], base)
        with mock.patch.object(mod, "_norm", lambda t: t.strip()):
            self.assertNotEqual(identity.scorer_identity(probe)["digest"], base)
        with mock.patch.object(probe, "score", lambda ctx, c, r: r):
            self.assertNotEqual(identity.scorer_identity(probe)["digest"], base)
        self.assertEqual(identity.scorer_identity(probe)["digest"], base)

    def test_digest_is_stable_across_processes(self):
        code = ("from evaluation.suite.registry import Registry; from evaluation.suite.identity import "
                f"scorer_identity; print(scorer_identity(Registry({PKG!r}).get('toy'))['digest'])")
        env = {**os.environ, "PYTHONHASHSEED": "random"}
        outs = {subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, check=True,
                               cwd=HERE.parents[2], env=env).stdout.strip() for _ in range(2)}
        self.assertEqual(outs, {identity.scorer_identity(self.reg.get("toy"))["digest"]})

class DesignerReports(Base):
    """The real Designer renderer reached through the runner and the CLI (technical fixture only)."""

    def setUp(self):
        super().setUp()
        import evaluation.suite.reports as designer  # must exist on the integrated tree
        self.assertTrue(callable(designer.render_run) and callable(designer.render_compare))
        self.common = ["--data-root", str(self.root), "--runs-root", str(self.runs), "--benchmarks-package", PKG]

    def _runs(self):
        sample = Path(self.tmp.name) / "s.json"
        self.assertEqual(cli(self.common + ["sample", "toy", "--condition", "add", "--seed", "h", "-n", "4",
                                            "--out", str(sample)]), 0)
        for mode in ("good", "wrong"):
            self.assertEqual(cli(self.common + ["run", "toy", "--condition", "add", "--sample", str(sample),
                                                "--", *fake(mode)]), 0)
        return [Run(self.runs / h["run_id"]) for h in history(self.runs)[-2:]]

    def test_run_report_cli_uses_html_renderer(self):
        a, b = self._runs()
        out = Path(self.tmp.name) / "rep"
        self.assertEqual(cli(self.common + ["report", a.path.name, b.path.name, "--out", str(out)]), 0)
        files = sorted(out.iterdir())
        self.assertEqual([f.name for f in files], sorted(f"{r.path.name}.html" for r in (a, b)))
        for f in files:
            html_is_offline_and_answer_free(self, f.read_text(), [a.path, b.path])

    def test_compare_cli_uses_html_renderer(self):
        a, b = self._runs()
        out = Path(self.tmp.name) / "cmp"
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli(self.common + ["compare", a.path.name, b.path.name, "--report-out", str(out)]), 0)
        doc = json.loads(buf.getvalue())
        self.assertEqual(doc["report"]["renderer"], "reports")
        self.assertEqual(doc["paired"]["b_higher"] + doc["paired"]["a_higher"] + doc["paired"]["equal"]
                         + doc["paired"]["unscored"], 4)
        [page] = list(out.iterdir())
        self.assertEqual(page.name, f"compare-{a.path.name}-{b.path.name}.html")
        html_is_offline_and_answer_free(self, page.read_text(), [a.path, b.path])

    def test_stale_comparison_is_refused_before_html(self):
        a, b = self._runs()
        result = compare.compare(a, b)
        stale = {**result, "n": result["n"] + 1}
        with self.assertRaises(ContractError):
            report.render_comparison(a, b, stale, Path(self.tmp.name) / "stale")
        self.assertFalse((Path(self.tmp.name) / "stale").exists())


if __name__ == "__main__":
    unittest.main()
