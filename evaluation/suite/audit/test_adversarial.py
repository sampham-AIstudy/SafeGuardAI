"""Negative cases for input-boundary, comparison and history controls."""

import json
import sys
from dataclasses import replace
from unittest.mock import patch

from .. import compare, runner
from ..contract import ContractError, Task
from . import test_runner as flow
from .fixtures import MARK


class Adversarial(flow.FlowCase):
    def test_exposure(self):
        for leak in [{"q": [{"reference": MARK}]}, {"q": [{"inner": {"reference": False}}]}]:
            with self.subTest(leak=leak), self.assertRaises(ContractError):
                with patch.object(self.b, "tasks", lambda ctx, cid, ids: [Task(ids[0], leak)]):
                    self.prepare()

    def test_score_conditions(self):
        a = self.prepare()
        self.ingest(a, [])
        old = self.b.conditions["plain"]
        for change in ({"scorer": "changed"}, {"inputs": ("aid",)}, {"metrics": ("other",)}):
            with self.subTest(change=change), self.assertRaises(ContractError):
                self.b.conditions["plain"] = replace(old, **change)
                self.score(a)

    def test_changed_payload_blocks_comparison(self):
        a = self.success()
        with patch.object(self.b, "tasks", lambda ctx, cid, ids: [Task(ids[0], {"text": "added"})]):
            b = self.success()
        with self.assertRaises(ContractError):
            compare.compare(a, b)

    def test_malformed_prediction(self):
        for problem in ("version", "duplicate_key", "nonfinite"):
            with self.subTest(problem=problem):
                r = self.prepare()
                reply = flow.prediction(r.jsonl("tasks.jsonl")[0]["task_key"])
                if problem == "version":
                    reply["schema"] = "other"
                elif problem == "nonfinite":
                    reply["cost"] = {"amount": float("nan"), "currency": "USD"}
                raw = json.dumps(reply)
                if problem == "duplicate_key":
                    raw = '{"output":null,' + raw[1:]
                path = self.root / "pred"
                path.write_text(raw + "\n")
                try:
                    runner.ingest(r, path)
                except ContractError:
                    continue
                self.assertNotEqual(r.jsonl("outcomes.jsonl")[0]["status"], "ok")

    def test_real_timeout_and_events(self):
        # A technical receiver. It has no model, network or dataset access.
        for mode in ("task", "events"):
            with self.subTest(mode=mode):
                r = self.prepare(interface=mode, deadline_ms=75)
                runner.execute(r, [sys.executable, "-B", "-c", "import time; input(); time.sleep(.4)"],
                               cwd=self.root)
                score = self.score(r)
                self.assertEqual(score["coverage"]["timeout"], 1)
                self.assertEqual(score["metrics"]["match"]["denominator"], 1)
                self.assertEqual(score["metrics"]["match"]["value"], 0)
                self.assertFalse(flow.errors(r))

    def test_attachment(self):
        import hashlib
        from pathlib import Path
        from ..contract import Attachment

        media = Attachment("page", "application/octet-stream", hashlib.sha256(b"x").hexdigest(), 1)
        with patch.object(self.b, "tasks", lambda ctx, cid, ids: [Task(ids[0], {}, [media])]), \
                patch.object(self.b, "attachment", return_value=b"x", create=True):
            r = self.success()
        packet, = r.jsonl("inputs/tasks.jsonl")
        path = Path(packet["attachments"][0]["path"])
        self.assertTrue(path.is_relative_to(r.path / "inputs"))
        self.assertEqual(path.read_bytes(), b"x")
        self.assertFalse(flow.errors(r))
        path.chmod(0o600)
        path.write_bytes(b"y")
        self.assertIn("audit.media", flow.errors(r))

    def test_lower_is_better(self):
        # Two error rates. A has one error, B has none.
        c = self.b.conditions["plain"]
        self.b.conditions["plain"] = replace(c, metrics=("cer",), lower_is_better=("cer",))
        def errors(ctx, cid, records):
            r, = records
            value = int(r["output"]["word"] != MARK)
            return {"scorer": c.scorer, "per_item": [{"item_id": r["item_id"], "scores": {"cer": value}}],
                    "metrics": {"cer": {"value": value, "numerator": value, "denominator": 1}}, "notes": []}

        with patch.object(self.b, "score", errors):
            a = self.prepare()
            p = flow.prediction(a.jsonl("tasks.jsonl")[0]["task_key"])
            p["output"]["word"] = "mismatch"
            self.ingest(a, [p])
            self.score(a)
            b = self.success()
        result = compare.compare(a, b)
        self.assertEqual(result["paired"]["b_better"], 1, "fewer errors called a loss")

    def test_changed_mapping_after_prepare(self):
        r = self.prepare(2)
        raw = r.read_json("keys.json")
        first, second = raw["keys"]
        k = raw["keys"]
        k[first], k[second] = k[second], k[first]
        (r.path / "keys.json").write_text(json.dumps(raw))
        with self.assertRaises(ContractError):
            self.ingest(r, [])
            self.score(r)

    def test_missing_score_seal(self):
        a, b = self.success(), self.success()
        (b.path / "score.seal.json").rename(b.path / "hidden.json")
        self.assertTrue(flow.errors(b))
        with self.assertRaises(ContractError):
            compare.compare(a, b)

    def test_retry_after_rejection(self):
        r = self.prepare()
        with self.assertRaises(ContractError):
            self.ingest(r, [flow.prediction("outside")])
        self.ingest(r, [])
        self.score(r)
        self.assertFalse(flow.errors(r))

    def test_changed_manifest_before_ingest(self):
        r = self.prepare()
        raw = r.read_json("run.json")
        raw["sample"]["n"] += 1
        (r.path / "run.json").write_text(json.dumps(raw))
        with self.assertRaises(ContractError):
            self.ingest(r, [])
            self.score(r)

    def test_report_cannot_publish_unverified_score(self):
        from .. import report
        r = self.success()
        score = r.read_json("score.json")
        score["metrics"]["match"].update(value=0, numerator=0)
        (r.path / "score.json").write_text(json.dumps(score))
        try:
            _, pages = report.render([r], self.root / "changed")
        except ContractError:
            return
        self.assertTrue(pages)
        self.assertTrue(all("toàn vẹn" in p.read_text().lower() for p in pages if p.suffix in {".html", ".md"}))

    def test_history_and_index(self):
        from .history import check_index
        a, b = self.success(), self.success()
        self.assertTrue(check_index(a.path))
        state = a.jsonl("state.jsonl")
        for change in ("edited", "duplicated", "time"):
            with self.subTest(change=change):
                altered = [dict(row) for row in state]
                if change == "edited":
                    altered[1]["n"] += 1
                elif change == "duplicated":
                    altered.append(state[-1])
                else:
                    altered[-1]["at"] = "1970-01-01T00:00:00Z"
                (a.path / "state.jsonl").write_text("".join(json.dumps(x) + "\n" for x in altered))
                self.assertFalse(check_index(a.path))
                self.assertTrue(flow.errors(a))
        self.assertTrue(check_index(b.path))
        index = b.path.parent / "index.jsonl"
        index.write_text("\n".join(index.read_text().splitlines()[:-1]) + "\n")
        self.assertFalse(check_index(b.path))

    def test_media_changed_after_prepare(self):
        import hashlib
        from pathlib import Path
        from ..contract import Attachment

        media = Attachment("page", "application/octet-stream", hashlib.sha256(b"x").hexdigest(), 1)
        with patch.object(self.b, "tasks", lambda ctx, cid, ids: [Task(ids[0], {}, [media])]), \
                patch.object(self.b, "attachment", return_value=b"x", create=True):
            r = self.prepare()
        packet, = r.jsonl("inputs/tasks.jsonl")
        path = Path(packet["attachments"][0]["path"])
        path.chmod(0o600)
        path.write_bytes(b"y")
        with self.assertRaises(ContractError):
            self.ingest(r, [])
            self.score(r)
        self.assertFalse(self.b.read_after_seal)

    def test_events_changed_between_ingest_and_score(self):
        r = self.prepare(interface="events")
        self.ingest(r, [])
        stream, = (r.path / "inputs/events").glob("*.json")
        stream.chmod(0o600)
        data = json.loads(stream.read_text())
        data["hu_cau"] = not data["hu_cau"]
        stream.write_text(json.dumps(data))
        with self.assertRaises(ContractError):
            self.score(r)
        self.assertFalse(self.b.read_after_seal)

    def test_live_wrong_key_counts_as_error(self):
        r = self.prepare(deadline_ms=2000)
        line = json.dumps(flow.prediction("wrong"))
        runner.execute(r, [sys.executable, "-B", "-c", f"input(); print({line!r}, flush=True)"],
                       cwd=self.root)
        score = self.score(r)
        self.assertEqual(score["coverage"]["error"], 1)
        self.assertEqual(score["metrics"]["match"]["value"], 0)
        self.assertFalse(flow.errors(r))

    def test_default_version_if_accepted(self):
        r = self.prepare()
        reply = flow.prediction(r.jsonl("tasks.jsonl")[0]["task_key"])
        del reply["schema"]
        try:
            self.ingest(r, [reply])
        except ContractError:
            return
        self.score(r)
        self.assertFalse(flow.errors(r))

    def test_cost_reporting(self):
        r = self.prepare(3)
        first, second, _ = [flow.prediction(t["task_key"]) for t in r.jsonl("tasks.jsonl")]
        first["cost"] = {"amount": 0, "currency": "USD"}
        second["cost"] = {"amount": 3, "currency": "VND"}
        self.ingest(r, [first, second])
        result = self.score(r)
        self.assertEqual(result["reported_cost"], dict(source="system-reported", items_with_cost=2,
                                                       totals={"USD": 0, "VND": 3}))
        self.assertFalse(flow.errors(r))

    def test_cost_cannot_disclose_raw_strings(self):
        from .. import report

        r = self.prepare()
        row = flow.prediction(r.jsonl("tasks.jsonl")[0]["task_key"])
        row["cost"] = {"amount": 3, "currency": MARK}
        self.ingest(r, [row])
        cost = self.score(r)["reported_cost"]
        self.assertEqual(cost["items_with_invalid_cost"], 1)
        self.assertEqual(cost["totals"], {})
        self.assertFalse(flow.errors(r))
        _, pages = report.render([r], self.root / "page")
        self.assertFalse(any(MARK in p.read_text() for p in pages))

    def test_invalid_cost_total_rechecked(self):
        from .history import _costs

        declared = [dict(reported=dict(cost=dict(currency=MARK, amount=1)))]
        summary = dict(source="system-reported", items_with_cost=0, items_with_invalid_cost=1, totals={})
        for change in (dict(items_with_invalid_cost=0), dict(totals={MARK: 1}), dict(extra=MARK)):
            with self.subTest(change=change):
                flags = []
                _costs(declared, dict(reported_cost={**summary, **change}), lambda *f: flags.append(f))
                self.assertEqual(flags[0][0], "audit.cost")
                self.assertNotIn(MARK, str(flags))
