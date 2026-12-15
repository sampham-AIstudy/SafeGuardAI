"""Checks pinned SGD dev cases and evaluator failure paths without a model."""

import json
import unittest
from collections import Counter

from .__main__ import score_predictions, unique_keys
from .audit import load_transitions, profile
from .data import (QUOTAS, ROOT, load_schema, model_input, read_locked, sample_cases,
                   select_sample, transition_kind, verify_bytes)
from .score import Scores, copy_gold_before, correct_field, score_case


def published_state(state):
    return {
        **state,
        "slot_values": {slot: values[0] for slot, values in state["slot_values"].items()},
    }


class SgdDevTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = ROOT / "source"
        cls.schema = load_schema(cls.root)
        cls.counts, cls.cases = load_transitions(cls.root, cls.schema)
        cls.selected = sample_cases(cls.cases)
        cls.mixed = next(case for group, case in cls.selected.values() if group != "hold")
        cls.service = cls.schema[cls.mixed.service]

    def test_reconciles_both_denominators(self):
        consecutive = profile(case for case in self.cases if case.consecutive)
        skipped = profile(case for case in self.cases if not case.consecutive)
        self.assertEqual(self.counts["dialogues"], 2482)
        self.assertEqual(self.counts["duplicate_dialogue_ids"], 0)
        self.assertEqual(self.counts["exact_duplicate_transcripts"], 0)
        self.assertEqual(len(self.cases), 21507)
        self.assertEqual(consecutive["frames"]["n"], 21214)
        self.assertEqual(consecutive["frames"]["changed"], 1266)
        self.assertEqual(consecutive["frames"]["mixed"], 1104)
        self.assertEqual(consecutive["frames"]["mixed_dialogues"], 838)
        self.assertEqual(consecutive["frames"]["mixed_services"], 17)
        self.assertEqual(consecutive["frames"]["changed_dontcare"], 32)
        self.assertEqual(consecutive["frames"]["changed_categorical"], 443)
        self.assertEqual(consecutive["changed_frame_strata"]["intent_changed"], 6)
        self.assertEqual(skipped["frames"]["n"], 293)
        self.assertEqual(skipped["frames"]["intent_changed"], 293)
        self.assertEqual(skipped["frames"]["changed"], 0)
        self.assertEqual(skipped["frames"]["lost"], 0)
        self.assertEqual(consecutive["frames"]["lost"], 0)

    def test_frozen_sample_is_unique_and_service_matched(self):
        forward = select_sample(self.cases)
        self.assertEqual(forward, select_sample(reversed(self.cases)))
        self.assertEqual(Counter(group for group, _ in self.selected.values()),
                         Counter({**QUOTAS, "hold": sum(QUOTAS.values())}))
        self.assertEqual(len(self.selected), len({case.dialogue_id for _, case in self.selected.values()}))
        for pair in forward["pairs"]:
            self.assertEqual(pair["mixed"]["service"], pair["hold"]["service"])
            self.assertEqual(set(pair["mixed"]), {"dialogue_id", "shard", "service",
                                                  "before_turn", "after_turn"})

    def test_pair_checks_both_milestones_and_all_fields(self):
        case = self.mixed
        gold = {end: {"status": "ok", "state": published_state(getattr(case, end))}
                for end in ("before", "after")}
        correct = score_case(case, gold, self.service)
        self.assertEqual(correct["joint"]["mixed_change_and_keep"], [True, True])
        self.assertEqual(correct["joint"]["full_state"], [True, True])
        changed = next(field.name for field in case.fields if field.kind == "changed")
        kept = next(field.name for field in case.fields if field.kind == "kept")
        del gold["before"]["state"]["slot_values"][changed]
        del gold["after"]["state"]["slot_values"][kept]
        incorrect = score_case(case, gold, self.service)
        self.assertEqual(incorrect["joint"]["mixed_change_and_keep"], [False, False])
        by_slot = {field["slot"]: field for field in incorrect["fields"]}
        self.assertFalse(by_slot[changed]["before"])
        self.assertTrue(by_slot[changed]["after"])
        self.assertTrue(by_slot[kept]["before"])
        self.assertFalse(by_slot[kept]["after"])
        totals = Scores()
        totals.add(incorrect)
        self.assertEqual(totals.fields["kept"]["wrong_after_a_correct_before"], 1)
        self.assertEqual(totals.fields["kept"]["unavailable_after_a_correct_before"], 0)

    def test_missing_and_truncated_outputs_count_without_guessing_wrong_values(self):
        case = self.mixed
        payload = {"before": copy_gold_before(case)["before"], "after": {"status": "truncated"}}
        result = score_case(case, payload, self.service)
        totals = Scores()
        totals.add(result)
        self.assertEqual(result["after_status"], "truncated")
        self.assertEqual(totals.fields["kept"]["both_correct"], 0)
        self.assertEqual(totals.fields["kept"]["wrong_after_a_correct_before"], 0)
        self.assertEqual(totals.fields["kept"]["unavailable_after_a_correct_before"],
                         sum(field.kind == "kept" for field in case.fields))
        for status in ("missing", "service_error", "invalid"):
            payload["after"] = {"status": status}
            self.assertEqual(score_case(case, payload, self.service)["after_status"], status)
        payload["after"] = {"status": "ok", "state": case.after}  # Raw alias lists are invalid predictions.
        self.assertEqual(score_case(case, payload, self.service)["after_status"], "invalid")
        scores = score_predictions({}, self.selected, self.schema)
        self.assertEqual(scores["totals"]["n"], 32)
        self.assertEqual(scores["totals"]["before_status"], {"missing": 32})
        with self.assertRaises(ValueError):
            score_predictions({"outside": {}}, self.selected, self.schema)

    def test_accepts_published_alias_and_categorical_case(self):
        case, field = next((case, field) for case in self.cases for field in case.fields
                           if not field.categorical and len(field.after) > 1)
        payload = copy_gold_before(case)
        payload["after"] = {"status": "ok", "state": published_state(case.after)}
        alias = next(value for value in case.after["slot_values"][field.name][1:]
                     if value != case.after["slot_values"][field.name][0])
        payload["after"]["state"]["slot_values"][field.name] = alias
        self.assertTrue(score_case(case, payload, self.schema[case.service])["joint"]["slots"][1])
        case, field = next((case, field) for case in self.cases for field in case.fields
                           if field.categorical and any(value.isalpha() for value in field.after))
        payload = copy_gold_before(case)
        payload["after"] = {"status": "ok", "state": published_state(case.after)}
        values = payload["after"]["state"]["slot_values"]
        values[field.name] = values[field.name].upper()
        self.assertTrue(score_case(case, payload, self.schema[case.service])["joint"]["slots"][1])

    def test_added_and_lost_are_distinct_from_dontcare(self):
        case, field = next((case, field) for case in self.cases for field in case.fields
                           if field.kind == "added" and field.dontcare == "to_dontcare")
        result = score_case(case, copy_gold_before(case), self.schema[case.service])
        added = next(item for item in result["fields"] if item["slot"] == field.name)
        self.assertEqual(added["kind"], "added")
        self.assertTrue(added["before"])  # Omission was then correct.
        self.assertFalse(added["after"])  # Omission is different from dontcare.
        self.assertEqual(transition_kind(field.after, field.before), "lost")
        self.assertTrue(correct_field(published_state(case.before), field, field.before))
        self.assertFalse(correct_field(published_state(case.after), field, field.before))

    def test_privileged_carry_forward_on_the_frozen_sample(self):
        summaries = {name: Scores() for name in ("mixed", "hold")}
        for group, case in self.selected.values():
            result = score_case(case, copy_gold_before(case), self.schema[case.service])
            summaries["hold" if group == "hold" else "mixed"].add(result)
        mixed, hold = summaries["mixed"], summaries["hold"]
        self.assertEqual(mixed.fields["changed"]["n"], 17)
        self.assertEqual(mixed.fields["changed"]["both_correct"], 0)
        self.assertEqual(mixed.fields["kept"]["both_correct"], 40)
        self.assertEqual(mixed.joint["mixed_change_and_keep"]["both_correct"], 0)
        self.assertEqual(hold.fields["kept"]["both_correct"], 66)
        self.assertEqual(hold.joint["full_state"]["both_correct"], 16)

    def test_spurious_known_field_fails_whole_state(self):
        case, slot, valid_value = next(
            (case, slot, slot["possible_values"][0])
            for case in self.cases
            for slot in self.schema[case.service]["slots"]
            if slot["is_categorical"] and slot["possible_values"]
            and all(field.name != slot["name"] for field in case.fields)
        )
        payload = {"after": {"status": "ok", "state": published_state(case.after)}}
        payload["after"]["state"]["slot_values"][slot["name"]] = valid_value
        score = score_case(case, payload, self.schema[case.service])
        self.assertEqual(score["after_status"], "ok")
        self.assertFalse(score["joint"]["full_state"][1])

    def test_projection_is_unchanged_when_hidden_fields_and_future_are_removed(self):
        case = self.mixed
        dialogue = next(row for row in read_locked(self.root, case.shard)
                        if row["dialogue_id"] == case.dialogue_id)
        for endpoint in (case.before_turn, case.after_turn):
            original = model_input(dialogue, endpoint, self.service)
            clean = {"turns": [{"speaker": turn["speaker"], "utterance": turn["utterance"]}
                               for turn in dialogue["turns"][:endpoint + 1]]}
            self.assertEqual(original, model_input(clean, endpoint, self.service))
            self.assertEqual(len(original["turns"]), endpoint + 1)
            self.assertEqual(set(original), {"schema", "turns"})
            for turn in original["turns"]:
                self.assertEqual(set(turn), {"speaker", "utterance"})
            public_schema = original["schema"]
            self.assertEqual(set(public_schema), {"service_name", "description", "slots", "intents"})
            for slot in public_schema["slots"]:
                expected = {"name", "description", "is_categorical"}
                if slot["is_categorical"]:
                    expected.add("possible_values")
                self.assertEqual(set(slot), expected)
            for intent in public_schema["intents"]:
                self.assertEqual(set(intent), {"name", "description"})

    def test_lock_detects_modified_artifact_and_duplicate_prediction_keys(self):
        path = "dev/schema.json"
        content = (self.root / path).read_bytes()
        verify_bytes(path, content)
        with self.assertRaises(ValueError):
            verify_bytes(path, content + b" ")
        with self.assertRaises(ValueError):
            json.loads('{"before": null, "before": null}', object_pairs_hook=unique_keys)


if __name__ == "__main__":
    unittest.main()
