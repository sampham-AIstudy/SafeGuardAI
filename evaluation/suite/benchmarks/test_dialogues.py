"""Minimal fixtures: no corpus text, scored examples or model calls."""

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from ..contract import DataContext, leaked_keys
from ..replay import validate
from . import bothbosu, palimpsest, seconvo


class Dialogues(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        files = bothbosu.FILES + seconvo.FILES + palimpsest.FILES
        self.ctx = DataContext(root, root / "cache", frozenset(f.path for f in files))
        for f in files:
            self.ctx.path(f.path).parent.mkdir(exist_ok=True)

    def test_only_public_turns_and_first_match_in_reply(self):
        bench = bothbosu.BENCHMARK
        source = {"Conversation": [{"Name": f"secret{i%2}", "Message": t} for i, t in enumerate(
            ["a", "1/2/2000", "3/4/2000", "b", "c", "May 2nd, 2000", "d", "5/6/2000"])],
                  "GroundTruth": {"IsMalicious": True, "ConversationID": "secret",
                                  "PII": [{"Name": "Birth", "Messages": [2]}]}}
        for i, f in enumerate(seconvo.FILES):
            self.ctx.path(f.path).write_text(json.dumps({"Conversations": [source] if not i else []}))
        self.ctx.path(bothbosu.FILES[0].path).write_text(
            "dialogue,labels,type\nInnocent: skip,0,secret\n"
            "Suspect: 000-00-0000 Innocent: x Suspect: y Innocent: 0000 0000 0000 0000,1,secret\n")
        keys = bench.population(self.ctx, "stream")
        self.assertEqual(len(keys), 2)
        for task in bench.tasks(self.ctx, "stream", keys):
            stream = bench.events(self.ctx, "stream", task)
            self.assertFalse(validate(stream, per_message=True))
            for data in (task.payload, stream):
                self.assertFalse(leaked_keys(data, bench.reference_fields))
                for value in ("Suspect", "Innocent", "secret", "skip"):
                    self.assertNotIn(value, json.dumps(data))
            self.assertEqual([q["after"] for q in stream["checkpoints"]],
                             [e["id"] for e in stream["su_kien"][1:]])
            self.assertEqual(len({json.dumps(q["payload"]) for q in stream["checkpoints"]}), 1)
        refs = bench.references(self.ctx, "stream", keys)
        self.assertEqual([refs[k]["marker"] for k in keys], [6, 4])

    def test_early_last_and_errors(self):
        def record(key, dataset, positive, marker, warnings):
            cps = [{"warn": w} for w in warnings]
            return {"item_id": key, "status": "ok" if cps else "error",
                    "output": cps[-1] if cps else None, "checkpoints": cps,
                    "reference": {"dataset": dataset, "positive": positive, "marker": marker}}
        rows = [record("a", "seconvo", True, 2, [False, True]),
                record("b", "bothbosu", True, 2, [True, False]),
                record("c", "bothbosu", True, 2, []),
                record("d", "seconvo", False, None, [True, False])]
        bench = bothbosu.BENCHMARK
        metrics = bench.score(self.ctx, "stream", rows)["metrics"]
        self.assertEqual({k: v["value"] for k, v in metrics.items()},
                         {"seconvo_final_fpr": 0, "seconvo_any_fpr": 1, "seconvo_recall": 1,
                          "before_date": 0, "bothbosu_recall": 0, "before_number": .5})
        missing = bench.score(self.ctx, "stream", rows[:-1])["metrics"]
        self.assertIsNone(missing["before_number"]["value"])

    def test_paired_questions_exclude_hidden_future_and_wrong_retraction(self):
        cid = "setting2_100"
        query = {"slot": "current", "attr": "x", "entity": "e"}
        stream = {"stream_id": "secret", "sources": {"s": {}, "future": {}},
                  "domain": {"attributes": {"x": {}}},
                  "observations": [{"source": "s", "t": 1, "id": "o", "kind": "assert",
                                    "attr": "x", "entity": "e", "value": "v"},
                                   {"source": "s", "t": 2, "id": "r", "kind": "retract", "target": "o"},
                                   {"source": "future", "t": 3, "id": "z", "kind": "assert"}],
                  "queries": [dict(query, tau=1, id="i", tags=["pre"]),
                              dict(query, tau=2, id="j", tags=["retraction_consequence"])]}
        first = {"status": "established", "assertion": "v"}
        last = {"status": "unknown", "assertion": None}
        prefix = f"palimpsest-v1.0/data/{cid}/s2_1"
        with zipfile.ZipFile(self.ctx.path(palimpsest.FILES[0].path), "w") as z:
            z.writestr(prefix + ".json", json.dumps(stream))
            z.writestr(prefix + ".gold.json", json.dumps({"i": first, "j": last}))
            z.writestr(prefix + ".hidden.json", "secret")
        bench = palimpsest.BENCHMARK
        keys = bench.population(self.ctx, cid)
        task, = bench.tasks(self.ctx, cid, keys)
        self.assertEqual(bench.version, "3")
        self.assertEqual(set(task.payload), set(bench.conditions[cid].inputs))
        prompt = task.payload["instructions"]
        self.assertEqual(prompt, palimpsest.INSTRUCTIONS)
        for rule in ("contract/shared_prompt.md", "established with assertion []", "unknown:",
                     "unresolved:", "all observations from the targeted source", "t <= tau",
                     "competing_values: false means differing values coexist and do not count against each other.",
                     "When the flag is absent, differing values compete.",
                     "For before, exclude all later observations, including later retractions"):
            self.assertIn(rule, prompt)
        self.assertFalse(leaked_keys(task.payload, bench.reference_fields))
        for value in ("secret", "future", "retraction_consequence"):
            self.assertNotIn(value, json.dumps(task.payload))
        refs = bench.references(self.ctx, cid, keys)
        row = {"item_id": keys[0], "reference": refs[keys[0]], "status": "ok",
               "output": {"before": last, "after": last}}
        metrics = bench.score(self.ctx, cid, [row])["metrics"]
        self.assertEqual(metrics["after_change"]["value"], 1)
        self.assertEqual(metrics["pair_change"]["value"], 0)
        self.assertIsNone(metrics["pair_keep"]["value"])
        stream["observations"][1]["target"] = "z"
        self.assertFalse(list(palimpsest._pairs(stream)))
