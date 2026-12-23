"""Live subprocess checks with technical fixtures only."""

import sys
from dataclasses import replace

from .. import audit, replay, runner
from ..contract import ContractError, Task
from .test_suite import Base
from .toybench import toy


class LongInput(toy.Toy):
    def tasks(self, ctx, condition, item_ids):
        for i, task in enumerate(super().tasks(ctx, condition, item_ids)):
            if i == 1:
                # More than a pipe buffer, so the writer observes the exit before the question.
                task.payload["padding"] = "x" * 200_000
            yield task


class Delivery(Base):
    def test_exit_during_event_delivery_is_one_scored_error(self):
        self.reg.benchmarks["toy"] = LongInput()
        run = self.prepare(interface="events", n=3)
        key = run.jsonl("tasks.jsonl")[1]["task_key"]
        runner.execute(run, [sys.executable, "-c", """
import json, sys
for line in sys.stdin:
    msg = json.loads(line)
    if msg["task_key"] == sys.argv[1]:
        sys.exit(3)
    if msg["type"] == "checkpoint":
        print(json.dumps(dict(type="prediction", schema="eval-io/1",
                              task_key=msg["task_key"], output={"answer": 0})), flush=True)
""", key])
        score = runner.score(self.reg, run, data_root=self.root)
        self.assertEqual(score["coverage"]["error"], 1)
        self.assertEqual(score["coverage"]["ok"], 2)
        self.assertEqual(score["metrics"]["accuracy"]["denominator"], 3)
        self.assertEqual(score["measured"]["items_timed"], 2)
        rows = run.jsonl("outcomes.jsonl")
        self.assertEqual([r["status"] for r in rows], ["ok", "error", "ok"])
        self.assertIsNone(rows[1]["output"])
        self.assertIn("replay", rows[1]["error"])
        self.assertTrue(any(not e["sent"] and e["task_key"] == key for e in run.jsonl("replay.jsonl")))
        self.assertFalse([i for i in audit.check(run.path) if i["level"] == "error"])


class Conversation(toy.Toy):
    schema = {"type": "object", "required": ["warn"], "properties": {"warn": {"type": "boolean"}},
              "additionalProperties": False}
    conditions = {"add": replace(toy.Toy.conditions["add"], per_message=True, output_schema=schema)}
    messages = ["first", "second", "third"]

    def tasks(self, ctx, condition, item_ids):
        for item in item_ids:
            yield Task(item, {"question": "warn?", "messages": self.messages})

    def events(self, ctx, condition, task):
        stream = replay.generic_single({"task_key": "", "payload": task.payload}, self.id, condition)
        stream["checkpoints"] = [{"id": f"q{i}", "after": e["id"], "payload": {"question": "warn?"}}
                                 for i, e in enumerate(stream["su_kien"][1:], 1)]
        return stream

    def score(self, ctx, condition, records):
        self.records = records
        per = []
        for r in records:
            first = next((i for i, v in enumerate(r["checkpoints"], 1) if v["warn"]), None)
            per.append({"item_id": r["item_id"], "scores": {"accuracy": int(first == 2)}})
        n = sum(x["scores"]["accuracy"] for x in per)
        return {"scorer": "toy-exact@1", "per_item": per,
                "metrics": {"accuracy": {"value": n / len(per), "numerator": n, "denominator": len(per)}}}


# Read unbuffered so select also catches a future line already queued on the pipe.
READER = """
import json, select, sys, time
mode = sys.argv[1]
seen = 0
for line in sys.stdin.buffer.raw:
    msg = json.loads(line)
    if msg["type"] == "event":
        if msg["event"]["loai"] == "tin":
            seen += 1
        continue
    assert msg["type"] == "checkpoint" and msg["checkpoint"] == f"q{seen}"
    assert msg["payload"] == {"question": "warn?"}
    assert not select.select([sys.stdin], [], [], 0.01)[0]
    pred = dict(schema="eval-io/1", type="prediction", checkpoint=msg["checkpoint"],
                task_key=msg["task_key"], output={"warn": seen == 2})
    if seen == 2:
        if mode == "wrong": pred["checkpoint"] = "q1"
        if mode == "bad": pred["output"]["warn"] = 1
        if mode == "error": pred["error"] = "fixture failure"
        if mode == "exit": sys.exit(4)
        if mode == "slow": time.sleep(10)
    print(json.dumps(pred), flush=True)
"""


class PerMessage(Base):
    def setUp(self):
        super().setUp()
        self.reg.benchmarks["toy"] = self.bench = Conversation()

    def collect(self, mode="ok", **kw):
        run = self.prepare(interface="events", n=1, **kw)
        runner.execute(run, [sys.executable, "-c", READER, mode])
        return run

    def test_first_warning_and_final_output_are_distinct(self):
        run = self.collect()
        score = runner.score(self.reg, run, data_root=self.root)
        self.assertEqual(score["metrics"]["accuracy"]["value"], 1)
        answers = [{"warn": False}, {"warn": True}, {"warn": False}]
        self.assertEqual(self.bench.records[0]["checkpoints"], answers)
        self.assertEqual(self.bench.records[0]["output"], answers[-1])
        self.assertEqual(run.jsonl("outcomes.jsonl")[0]["checkpoints"], answers)
        log = run.jsonl("replay.jsonl")
        self.assertEqual([e.get("event") or e["checkpoint"] for e in log],
                         ["p1", "p2", "q1", "p3", "q2", "p4", "q3"])
        self.assertEqual([e["prediction"]["output"] for e in log if "checkpoint" in e], answers)
        self.assertFalse([i for i in audit.check(run.path) if i["level"] == "error"])

    def test_single_message_still_has_a_list(self):
        self.bench.messages = ["first"]
        runner.score(self.reg, self.collect(), data_root=self.root)
        self.assertEqual(self.bench.records[0]["checkpoints"], [{"warn": False}])

    def test_bad_checkpoint_stops_before_next_message(self):
        for mode, status in [("wrong", "error"), ("bad", "invalid_output"), ("error", "error"),
                             ("exit", "error"), ("slow", "timeout")]:
            with self.subTest(mode=mode):
                run = self.collect(mode, deadline_ms=500 if mode == "slow" else 5000)
                score = runner.score(self.reg, run, data_root=self.root)
                self.assertEqual(score["coverage"][status], 1)
                self.assertIsNone(self.bench.records[0]["output"])
                self.assertEqual(self.bench.records[0]["checkpoints"], [])
                log = run.jsonl("replay.jsonl")
                self.assertEqual(log[-1]["checkpoint"], "q2")
                self.assertEqual(log[-1]["status"], status)
                self.assertEqual(log[2]["prediction"]["output"], {"warn": False})
                self.assertNotIn("p4", [e.get("event") for e in log])

    def test_requires_live_events_and_sealed_log(self):
        with self.assertRaisesRegex(ContractError, "events"):
            self.prepare(n=1)
        run = self.prepare(interface="events", n=1)
        with self.assertRaisesRegex(ContractError, "live events"):
            runner.ingest(run, self.root / "unused")
        runner.execute(run, [sys.executable, "-c", READER, "ok"])
        (run.path / "replay.jsonl").write_text("")
        with self.assertRaisesRegex(ContractError, "integrity"):
            runner.score(self.reg, run, data_root=self.root)

    def test_reject_missing_duplicate_or_reordered_checkpoints(self):
        task = next(self.bench.tasks(None, "add", ["item"]))
        stream = self.bench.events(None, "add", task)
        self.assertFalse(replay.validate(stream))
        self.assertTrue(replay.validate(stream, per_message=False))
        a, b, c = stream["checkpoints"]
        for cps in ([a, c], [a, b, b, c], [a, c, b], [a, dict(b, id=a["id"]), c]):
            self.assertTrue(replay.validate(dict(stream, checkpoints=cps), per_message=True))
