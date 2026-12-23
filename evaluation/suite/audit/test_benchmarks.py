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

from .. import contract, replay
from ..registry import Registry
from .fixtures import HERE, MARK, PATH_MARK, SIZES, make_all, store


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
        make_all(self.root)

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
                    self.assertEqual(len(ids), SIZES.get(b.id, 1))
                    tasks = list(b.tasks(ctx, cid, ids))
                    self.assertEqual([task.item_id for task in tasks], ids)
                    for task in tasks:
                        public = [task.payload, list(map(asdict, task.attachments)), condition.output_schema]
                        if condition.per_message:
                            public.append(self.stream(b, ctx, cid, task))
                        self.assertFalse(contract.leaked_keys(public[:2] + public[3:], b.reference_fields))
                        for reserved in (MARK, PATH_MARK, "secret_abs", "answer_8360", "Suspect", "Innocent",
                                         "has_answer", "answer_session_ids", str(self.root)):
                            self.assertNotIn(reserved, json.dumps(public))
                        for a in task.attachments:
                            content = b.attachment(ctx, cid, task.item_id, a.name)
                            self.assertEqual(len(content), a.size)
                            self.assertEqual(hashlib.sha256(content).hexdigest(), a.sha256)
        self.assertEqual(len(seen), 10)

    def stream(self, b, ctx, cid, task):
        """What a system receives up to turn k must not depend on anything after turn k."""
        def sent(turns):
            events = b.events(ctx, cid, contract.Task(task.item_id, dict(task.payload, turns=turns)))
            self.assertFalse(replay.validate(events, per_message=True))
            return events["su_kien"], events["checkpoints"]

        turns = task.payload["turns"]
        events, checkpoints = sent(turns)
        self.assertEqual(len(checkpoints), len(turns))
        for k in range(1, len(turns)):
            self.assertEqual(sent(turns[:k]), (events[:k + 1], checkpoints[:k]))
        return b.events(ctx, cid, task)

    def test_missing_without_judge(self):
        for b in registry():
            for cid, condition in b.conditions.items():
                with self.subTest(benchmark=b.id, condition=cid):
                    cache = self.root / "cache" / b.id / cid
                    cache.mkdir(parents=True)
                    ctx = contract.DataContext(self.root, cache, frozenset(condition.files))
                    keys = b.population(ctx, cid)
                    refs = b.references(ctx, cid, keys)
                    # A live conversation cannot be missing. A failed one carries no partial answers.
                    rows = [record(k, refs[k], status="error") | {"checkpoints": []} if condition.per_message
                            else record(k, refs[k], status="missing") for k in keys]
                    result = b.score(ctx, cid, rows)
                    self.assertEqual([item["item_id"] for item in result["per_item"]], keys)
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
        self.assertEqual(len(visited), 10)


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

    def test_retraction(self):
        def answer(status, assertion):
            return dict(status=status, assertion=assertion)

        old, gone = answer("established", ["b", "a"]), answer("unknown", None)
        change = dict(before=("established", ["a", "b"]), after=("unknown", None))
        keep = dict(before=("established", ["a", "b"]), after=("established", ["a", "b"]))
        rows = [record("0", change, dict(before=old, after=gone)),
                record("1", change, dict(before=gone, after=gone)),  # right today, never held the old value
                record("2", change, dict(before=old, after=old)),    # ignored the retraction
                record("3", change, status="timeout"),
                record("4", keep, dict(before=old, after=old)),
                record("5", keep, dict(before=old, after=gone))]     # dropped a supported value
        metrics = self.score("palimpsest", rows)
        self.assertEqual({k: (m["numerator"], m["denominator"]) for k, m in metrics.items()},
                         dict(pair_change=(1, 4), after_change=(2, 4), pair_keep=(1, 2), after_keep=(1, 2)))
