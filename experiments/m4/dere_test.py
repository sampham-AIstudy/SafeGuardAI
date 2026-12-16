"""Kiểm thử thăm dò DeReLab. Chạy: python3 -B -m unittest experiments.m4.dere_test"""

import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from experiments.m3_diagnostic import runner
from experiments.m4 import dere_data, dere_run, dere_score

HAVE_RELEASE = (dere_data.UPSTREAM / "datasets").is_dir()


@unittest.skipUnless(HAVE_RELEASE, "Cần bản phát hành tại .local/m4/dere-input/upstream")
class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.release, cls.hashes = dere_data.load_release()

    def test_counts_match_d49(self):
        counts = dere_data.label_counts(self.release)
        self.assertEqual(sum(v["change"] for v in counts.values()), 2436)
        self.assertEqual(sum(v["keep"] for v in counts.values()), 9246)
        self.assertEqual(sum(v["keep_weaken"] for v in counts.values()), 1621)
        self.assertEqual(sum(v["conversations"] for v in counts.values()), 900)

    def test_tampered_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(dere_data.UPSTREAM / "datasets", root / "datasets")
            shutil.copy(dere_data.UPSTREAM / "LICENSE", root / "LICENSE")
            path = root / "datasets" / "linear_inheritance_easy.json"
            path.write_bytes(path.read_bytes().replace(b'"yes"', b'"no"', 1))
            with self.assertRaises(ValueError):
                dere_data.load_release(root)

    def test_no_label_words_in_any_prompt(self):
        scan = dere_data.scan_sources(self.release)
        self.assertEqual(scan["hits"], {})
        self.assertEqual(scan["prompts_scanned"], 1586 + 2436 + 9246)

    def test_steps_reset_and_exclude_effect_questions(self):
        conversation = next(c for s in self.release["default_reasoning_hard"]["samples"]
                            for c in s["conversations"] if len(c["turns"]) > 60)
        items = dere_data.steps(conversation)
        initials = [i for i in items if i["label"]["kind"] == "initial"]
        self.assertGreater(len(initials), 1)
        for item in initials:
            self.assertIsNone(item["label"]["previous_gold"])
        for item in items:
            text = "\n".join(item["source"]["blocks"])
            self.assertNotIn("strengthen, weaken", text)
            self.assertNotIn("Question:", text)
        self.assertEqual([i["segment"] for i in initials], list(range(len(initials))))

    def test_groups_and_selection_ignore_labels(self):
        index = dere_data.groups(self.release)
        self.assertEqual(len(index), 900)
        selection = dere_data.probe_selection(index)
        self.assertEqual({len(v) for v in selection.values()}, {dere_data.PROBE_PER_TIER})
        for gids in selection.values():
            self.assertTrue(all(index[gid]["split"] == "dev" for gid in gids))
        flipped = copy.deepcopy(self.release)
        for payload in flipped.values():
            for sample in payload["samples"]:
                for conversation in sample["conversations"]:
                    for turn in conversation["turns"]:
                        if "ground_truth" in turn:
                            turn["ground_truth"] = "no" if turn["ground_truth"] == "yes" else "yes"
        self.assertEqual(dere_data.probe_selection(dere_data.groups(flipped)), selection)


class Prompt(unittest.TestCase):
    SOURCE = {"blocks": ["Pretext: A are B.", "Information update: X is not B."],
              "question": "Question: Given all the information so far, does the information support the hypothesis?"}

    def test_carry_differs_by_one_sentence(self):
        reread = dere_data.build_messages(self.SOURCE)[1]["content"][0]["text"].split("\n\n")
        carry = dere_data.build_messages(self.SOURCE, "no")[1]["content"][0]["text"].split("\n\n")
        self.assertEqual(len(carry), len(reread) + 1)
        extra = [part for part in carry if part not in reread]
        self.assertEqual(extra, [dere_data.PRIOR_NOTE.format(prior="no")])
        self.assertEqual(carry[-1], self.SOURCE["question"])

    def test_parse(self):
        self.assertEqual(dere_run.parse('<think>a</think>\n{"answer": "No"}'), ("no", None))
        self.assertIsNone(dere_run.parse('<think>{"answer": "yes"}')[0])
        self.assertIsNone(dere_run.parse('<think>x</think>{"answer":"yes"} {"answer":"no"}')[0])
        self.assertIsNone(dere_run.parse('<think>{"answer": "yes"}</think> maybe')[0])


def fake_calls():
    source = Prompt.SOURCE
    calls = []
    for step in range(3):
        base = {"tier": "t", "gid": "t:1", "conversation": 0, "step": step, "segment": 0, "source": source,
                "first_in_segment": step == 0}
        calls.append({**base, "arm": "reread", "key": dere_run.key("t:1", 0, step, "reread")})
        if step:
            calls.append({**base, "arm": "carry", "key": dere_run.key("t:1", 0, step, "carry"),
                          "prior_from": dere_run.key("t:1", 0, step - 1, "reread")})
    return calls


class Runner(unittest.TestCase):
    def test_prior_comes_from_reread_and_resume_sends_once(self):
        answers = iter(['</think>{"answer": "yes"}', "</think>no json", '</think>{"answer": "no"}',
                        '</think>{"answer": "no"}', '</think>{"answer": "yes"}'])
        seen = []

        def generate(messages, remaining):
            seen.append(messages[1]["content"][0]["text"])
            return {"raw": next(answers), "usage": {"output_tokens": 3, "generation_ms": 1}}

        with tempfile.TemporaryDirectory() as tmp:
            summary = dere_run.run(tmp, fake_calls(), generate, 60, {"test": True})
            rows = [json.loads(line) for line in (Path(tmp) / "trace.jsonl").read_text().splitlines()]
            self.assertEqual(summary["recorded"], 5)
            by_key = {row["key"]: row for row in rows}
            self.assertEqual(by_key["t:1|c0|s1|carry"]["prior"], "yes")
            self.assertEqual(by_key["t:1|c0|s1|reread"]["status"], "format_error")
            self.assertEqual(by_key["t:1|c0|s2|carry"]["prior"], dere_data.NO_PRIOR)
            again = dere_run.run(tmp, fake_calls(), lambda *_: self.fail("Gửi lại"), 60, {"test": True})
            self.assertEqual(again["recorded"], 5)
            self.assertEqual(len(json.loads((Path(tmp) / "manifest.json").read_text())["runs"]), 2)

    def test_stops_after_two_service_errors(self):
        def broken(messages, remaining):
            raise runner.ServiceError("down")

        with tempfile.TemporaryDirectory() as tmp:
            summary = dere_run.run(tmp, fake_calls(), broken, 60, {})
            self.assertEqual(summary["recorded"], 2)
            self.assertIn("hai lỗi", summary["stopped"])


def record(kind, gold, previous, reread, carry, prior, gid="g:1"):
    return {"tier": "t", "gid": gid, "kind": kind, "gold": gold, "previous_gold": previous, "prior": prior,
            "effect": None, "update_type": None, "status": {"reread": "ok", "carry": "ok"},
            "pred": {"reread": reread, "carry": carry, "keep": prior}}


class Scoring(unittest.TestCase):
    def test_change_keep_and_missing(self):
        items = [record("change", "no", "yes", "no", "yes", "yes"),
                 record("keep", "yes", "yes", "yes", None, "yes"),
                 record("keep", "no", "no", "yes", "no", "yes", gid="g:2")]
        result = dere_score.block(items)
        self.assertEqual(result["reread"]["change"]["correct"], 1)
        self.assertEqual(result["carry"]["keep"]["correct"], 1)  # thiếu đầu ra tính sai
        self.assertEqual(result["keep"]["change"]["correct"], 0)
        self.assertEqual(result["keep"]["keep_both_steps"]["correct"], 1)
        self.assertEqual(result["reread"]["balanced"], 0.75)
        pair = dere_score.paired(items)["all"]
        self.assertEqual((pair["carry_better"], pair["carry_worse"]), (1, 2))
        anchor = dere_score.anchoring(items)
        self.assertEqual(anchor["prior_correct"]["n"], 2)
        self.assertEqual(anchor["prior_wrong"]["carry_equals_prior"], 0)


if __name__ == "__main__":
    unittest.main()
