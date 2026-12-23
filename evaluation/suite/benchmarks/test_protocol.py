"""Small technical controls for protocol/1, with no real system predictions."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from ..contract import ContractError, DataContext, leaked_keys
from ..registry import Registry
from ..replay import generic_single, validate
from . import averitec, fever, fleurs, locomo, longmemeval, spdocvqa
from ._media import stage, staged_bytes


def record(item_id, reference, prediction=None, status="ok"):
    return {"item_id": item_id, "status": status, "reference": reference, "output": prediction}


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ctx = DataContext(self.root, self.root / "cache")

    def test_registry_has_ten_benchmarks_and_fifteen_conditions(self):
        registry = Registry()
        self.assertFalse(registry.errors)
        self.assertEqual(len(registry.benchmarks), 10)
        self.assertEqual(sum(len(b.conditions) for b in registry.benchmarks.values()), 15)

    def test_document_exact_case_spaces_and_boundary(self):
        rows = [
            record("1", {"answers": ["XY", "abcde"]}, {"answer": "abcDE"}),
            record("2", {"answers": ["xy"]}, {"answer": "xz"}),
            record("3", {"answers": ["abc"]}, {"answer": "abc "}),
            record("4", {"answers": ["abc"]}, status="timeout"),
        ]
        scored = spdocvqa.BENCHMARK.score(self.ctx, "val-image", rows)
        self.assertEqual([p["scores"]["anls"] for p in scored["per_item"]], [1, 0, 0.75, 0])
        self.assertEqual(scored["metrics"]["case_insensitive_exact"]["numerator"], 1)
        self.assertEqual(scored["metrics"]["anls"]["denominator"], 4)

    def test_fleurs_character_weighting_and_nfc(self):
        rows = [
            record("1", {"transcription": "đi về"}, {"transcription": "ĐI VE\u0302\u0300!"}),
            record("2", {"transcription": "a"}, {"transcription": "bbbb"}),
            record("3", {"transcription": "xy"}, status="invalid_output"),
        ]
        metric = fleurs.BENCHMARK.score(self.ctx, "test", rows)["metrics"]["cer"]
        self.assertEqual(metric, {"value": 6 / 8, "numerator": 6, "denominator": 8})

    def test_memory_top_k_and_abstention(self):
        gold = {"answer_session_ids": ["s1", "s4"], "available_sessions": 6,
                "abstention": False, "absent_gold": False}
        rows = [
            record("q", gold, {"answer": "", "ranked_sessions": ["s2", "s1", "s3", "s5", "s6", "s4"]}),
            record("dup", gold, {"answer": "", "ranked_sessions": ["s1", "s4", "s1"]}),
            record("abs", {**gold, "abstention": True}, status="missing"),
            record("m", gold, status="timeout"),
        ]
        scored = longmemeval.BENCHMARK.score(self.ctx, "s", rows)
        self.assertEqual(scored["metrics"]["recall_all@5"]["value"], 0)
        self.assertEqual(scored["metrics"]["recall_all@10"]["value"], 1/3)
        self.assertEqual(scored["metrics"]["recall_all@10"]["denominator"], 3)
        self.assertIsNone(scored["metrics"]["qa_accuracy"]["value"])
        self.assertIsNone(scored["per_item"][2]["scores"]["ndcg_any@5"])

    def test_memory_stream_keeps_large_row_in_order(self):
        path = self.root / "array.json"
        values = [{"question_id": "one", "text": "ư" * 300_000},
                  {"question_id": "two", "text": "]},['"}]
        path.write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(list(longmemeval._stream_array(path)), values)
        path.write_text('[{"question_id":"one"},]', encoding="utf-8")
        with self.assertRaises(ContractError):
            list(longmemeval._stream_array(path))

    def test_locomo_diagnostic_does_not_stand_in_for_original_qa(self):
        rows = [
            record("1", {"answer": "The day", "evidence": ["D1:1", "D1:2"], "category": 2},
                   {"answer": "day", "abstain": False, "evidence": ["D1:2", "D1:2"]}),
            record("2", {"answer": None, "evidence": ["D2:1"], "category": 5},
                   {"answer": "", "abstain": True, "evidence": ["D2:1"]}),
            record("3", {"answer": "A day", "evidence": ["D1:1"], "category": 2}, status="error"),
        ]
        scores = locomo.BENCHMARK.score(self.ctx, "text-qa", rows)["metrics"]
        self.assertEqual(scores["diagnostic_exact_or_abstain"]["value"], 2/3)
        self.assertEqual(scores["diagnostic_evidence_recall"]["value"], 0.25)
        self.assertIsNone(scores["original_qa"]["value"])

    def test_averitec_only_verdict_is_measured(self):
        rows = [record("1", {"gold_label": "Refuted"}, {"label": "Refuted"}),
                record("2", {"gold_label": "Supported"}, status="missing")]
        scores = averitec.BENCHMARK.score(self.ctx, "dev", rows)["metrics"]
        self.assertEqual(scores["label_accuracy"]["value"], 0.5)
        for label in ("averitec_meteor_at_0_25", "averitec_ev2r"):
            self.assertIsNone(scores[label]["value"])
            self.assertTrue(scores[label]["reason"])

    def test_event_metadata_label_does_not_collide_with_private_verdict(self):
        task = {"task_key": "technical", "payload": {"question": "A claim."}}
        for benchmark in (fever.BENCHMARK, averitec.BENCHMARK):
            stream = generic_single(task, benchmark.id, "dev")
            self.assertFalse(validate(stream))
            self.assertFalse(leaked_keys(stream, benchmark.reference_fields))
            self.assertTrue(leaked_keys({"gold_label": "REFUTES"}, benchmark.reference_fields))

    def test_staged_media_blocks_byte_mutation_and_discards_cache(self):
        content = b"small technical media"
        with stage(self.ctx, "check") as batch:
            batch.store("source", "page", "image/png", content)
            batch.alias("opaque", "source")
            self.assertEqual(batch.metadata("source").sha256, hashlib.sha256(content).hexdigest())
            self.assertEqual(staged_bytes(self.ctx, "check", "opaque"), content)
            batch.files["source"][1].write_bytes(b"changed")
            with self.assertRaises(ContractError):
                staged_bytes(self.ctx, "check", "opaque")
        self.assertEqual(list(self.ctx.cache.iterdir()), [])
