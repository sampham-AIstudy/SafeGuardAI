"""Independent controls. All records are technical fixtures, never predictions on user data."""

import ast
import contextlib
import hashlib
import io
import json
import runpy
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from .. import contract
from ..registry import Registry
from .fixtures import HERE, MARK, PATH_MARK, make_media, make_text, store


def registry():
    r = Registry()
    if r.errors:
        raise AssertionError(r.errors)
    if not r.benchmarks:
        raise unittest.SkipTest("no benchmark modules delivered yet")
    return r.benchmarks.values()


def original_hotpot(directory, rows):
    """Execute only the reviewed scorer, with a tiny generated pair of JSON files."""
    script = HERE.parents[2] / ".local/evaluation/hotpotqa-dev/hotpot_evaluate_v1.py"
    if hashlib.sha256(script.read_bytes()).hexdigest() != (
        "d35fc91a6db21d791dbdda11daf3856e9359f5701d54e3eefba20d88fecc02c0"
    ):
        raise ValueError("unrecognized original HotpotQA scorer")
    preds = {"answer": {}, "sp": {}}
    gold = []
    for row in rows:
        key, ref = row["item_id"], row["reference"]
        gold.append(dict(_id=key, answer=ref["answer"], supporting_facts=ref["supporting_facts"]))
        if row["status"] == "ok":
            preds["answer"][key] = row["output"]["answer"]
            preds["sp"][key] = row["output"]["supporting_facts"]
    store(directory, "pred.json", preds)
    store(directory, "ref.json", gold)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        runpy.run_path(str(script))["eval"](directory / "pred.json", directory / "ref.json")
    return ast.literal_eval(stdout.getvalue().splitlines()[-1])


def record(key, reference, output=None, status="ok"):
    return dict(item_id=key, status=status, reference=reference, output=output)


def hotpot_records():
    # Answer precision 1/2 and recall 1. Evidence precision 1 and recall 1/2.
    # Joint F1 is 1/2 here, not the product 4/9 of the two F1 scores.
    return [
        record("p", dict(answer="The blue", supporting_facts=[["x", 0], ["y", 1]]),
               dict(answer="blue ORANGE", supporting_facts=[["x", 0], ["x", 0]])),
        record("n", dict(answer="no", supporting_facts=[["z", 2]]),
               dict(answer="no way", supporting_facts=[["z", 2]])),
        record("m", dict(answer="z", supporting_facts=[["u", 3]]), status="missing")
    ]


class Reference(unittest.TestCase):
    def test_reviewed_script(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            original = original_hotpot(Path(tmp), hotpot_records())
        self.assertAlmostEqual(original["joint_f1"], 1/6)
        self.assertAlmostEqual(original["f1"], 2/9)
        self.assertAlmostEqual(original["sp_em"], 1/3)


class Readers(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        make_text(self.root)
        make_media(self.root)

    def test_public_surface(self):
        seen = set()
        for b in registry():
            self.assertNotIn(b.id, seen)
            seen.add(b.id)
            self.assertFalse(contract.check_benchmark(b))
            for cid, condition in b.conditions.items():
                with self.subTest(benchmark=b.id, condition=cid):
                    cache = self.root / "cache" / b.id / cid
                    cache.mkdir(parents=True)
                    ctx = contract.DataContext(self.root, cache, frozenset(condition.files))
                    ids = b.population(ctx, cid)
                    self.assertEqual(len(ids), 1)
                    task, = b.tasks(ctx, cid, ids)
                    self.assertEqual(task.item_id, ids[0])
                    self.assertFalse(contract.leaked_keys(task.payload, b.reference_fields))
                    public = json.dumps([task.payload, list(map(asdict, task.attachments)),
                                         condition.output_schema])
                    for reserved in (MARK, PATH_MARK, "secret_abs", "answer_8360",
                                     "has_answer", "answer_session_ids", str(self.root)):
                        self.assertNotIn(reserved, public)
                    for a in task.attachments:
                        content = b.attachment(ctx, cid, task.item_id, a.name)
                        self.assertEqual(len(content), a.size)
                        self.assertEqual(hashlib.sha256(content).hexdigest(), a.sha256)
        self.assertEqual(len(seen), 7)

    def test_missing_without_judge(self):
        for b in registry():
            for cid, condition in b.conditions.items():
                with self.subTest(benchmark=b.id, condition=cid):
                    cache = self.root / "cache" / b.id / cid
                    cache.mkdir(parents=True)
                    ctx = contract.DataContext(self.root, cache, frozenset(condition.files))
                    key, = b.population(ctx, cid)
                    ref = b.references(ctx, cid, [key])[key]
                    result = b.score(ctx, cid, [record(key, ref, status="missing")])
                    item, = result["per_item"]
                    self.assertEqual(item["item_id"], key)
                    self.assertEqual(result["scorer"], condition.scorer)
                    for name in condition.metrics:
                        metric = result["metrics"][name]
                        if metric["value"] is None:
                            self.assertTrue(metric.get("reason"))
                        else:
                            self.assertGreater(metric["denominator"], 0)
                            self.assertAlmostEqual(metric["value"], metric["numerator"] / metric["denominator"])
                            if name in condition.higher_is_better:
                                self.assertEqual(metric["value"], 0, "credit for silence")

    def test_declared_files(self):
        # Check declarations against the user's local inventory, not the datasets themselves.
        data = HERE.parents[2] / ".local/evaluation"
        visited = set()
        for b in registry():
            visited.add(b.id)
            for entry in b.files:
                path = data / entry.path
                with self.subTest(entry=entry.path):
                    sums = (path.parent / "SHA256SUMS").read_text().splitlines()
                    self.assertIn([entry.sha256, path.name], [line.split() for line in sums])
                    self.assertEqual(path.stat().st_size, entry.size)
        self.assertEqual(len(visited), 7)


class Arithmetic(unittest.TestCase):
    """Small independent examples for the scorer, bypassing the adapters."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.benchmarks = {b.id: b for b in registry()}
        self.ctx = contract.DataContext(self.root, self.root / "cache")

    def score(self, name, rows):
        b = self.benchmarks[name]
        cid = next(iter(b.conditions))
        result = b.score(self.ctx, cid, rows)
        self.assertEqual([p["item_id"] for p in result["per_item"]], [r["item_id"] for r in rows])
        self.assertEqual(result["scorer"], b.conditions[cid].scorer)
        return result["metrics"]

    def test_hotpot(self):
        rows = hotpot_records()
        expected = original_hotpot(self.root, rows)
        actual = self.score("hotpotqa", rows)
        for metric in ("em", "f1", "sp_em", "sp_f1", "joint_em", "joint_f1"):
            with self.subTest(metric=metric):
                self.assertAlmostEqual(actual[metric]["value"], expected[metric])
                self.assertEqual(actual[metric]["denominator"], len(rows))

    def test_fever(self):
        ref = {"label": "SUPPORTS", "evidence": [[[1, 1, "A", 1], [1, 2, "B", 2]], [[2, 3, "C", 3]]]}
        outputs = [[["C", 3]], [["A", 1]], [["Z", i] for i in range(5)] + [["C", 3]]]
        rows = [record(str(i), ref, {"label": "SUPPORTS", "evidence": x}) for i, x in enumerate(outputs)]
        rows.append(record("u", dict(label="NOT ENOUGH INFO", evidence=[[[3, 4, None, None]]]),
                           dict(label="NOT ENOUGH INFO", evidence=[])))
        rows.append(record("m", ref, status="timeout"))
        metrics = self.score("fever", rows)
        self.assertAlmostEqual(metrics["strict"]["value"], 2/5)
        self.assertAlmostEqual(metrics["label_accuracy"]["value"], 4/5)

    def test_docvqa(self):
        ref = {"answers": ["abcdef", "xyzt"]}
        # Best alias, one digit-like substitution, distance above 1/2, and a missing answer.
        rows = [record(str(i), ref, {"answer": a}) for i, a in enumerate(["XYZT", "xyzu", "x123"])]
        rows.append(record("m", ref, status="invalid_output"))
        metrics = self.score("spdocvqa", rows)
        self.assertAlmostEqual(metrics["anls"]["value"], (1 + .75)/4)

    def test_fleurs(self):
        rows = [record("0", {"transcription": "a"}, {"transcription": "aa"}),
                record("1", {"transcription": "xyz"}, {"transcription": "xyz"}),
                record("m", {"transcription": "xy"}, status="error")]
        metrics = self.score("fleurs-vi", rows)
        self.assertEqual(metrics["cer"]["denominator"], 6)
        self.assertAlmostEqual(metrics["cer"]["value"], 3/6)
