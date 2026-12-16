"""Dev-only dataset counts and the carry-forward baseline."""

import hashlib
import json
from collections import Counter

from .data import LOCK, dialogues, output_value, transitions, user_frames
from .score import Scores, copy_gold_before, score_case


def transcript_digest(dialogue):
    text = [(turn["speaker"], turn["utterance"]) for turn in dialogue["turns"]]
    return hashlib.sha256(json.dumps(text).encode()).hexdigest()


def check_reference(state, service):
    slots = {slot["name"]: slot for slot in service["slots"]}
    intents = {intent["name"] for intent in service["intents"]} | {"NONE"}
    if state["active_intent"] not in intents or set(state["requested_slots"]) - slots.keys():
        raise ValueError("Intent or requested slot outside the SGD schema")
    if len(state["requested_slots"]) != len(set(state["requested_slots"])):
        raise ValueError("Repeated requested slot")
    for name, values in state["slot_values"].items():
        slot = slots[name]
        if not values or any(not isinstance(value, str) or not value for value in values):
            raise ValueError("Canonical value list is empty or of the wrong type")
        if slot["is_categorical"]:
            allowed = {output_value(value, True) for value in slot["possible_values"]} | {"dontcare"}
            if len(values) != 1 or output_value(values[0], True) not in allowed:
                raise ValueError("Categorical value outside the SGD schema")


def load_transitions(root, schema):
    counts = Counter(dict.fromkeys(("duplicate_dialogue_ids", "exact_duplicate_transcripts"), 0))
    ids, transcripts = set(), set()
    cases = []
    for shard, dialogue in dialogues(root):
        dialogue_id = dialogue["dialogue_id"]
        digest = transcript_digest(dialogue)
        counts.update({
            "dialogues": 1,
            "duplicate_dialogue_ids": dialogue_id in ids,
            "exact_duplicate_transcripts": digest in transcripts,
        })
        ids.add(dialogue_id)
        transcripts.add(digest)
        for turn in dialogue["turns"]:
            if turn["speaker"] != "USER":
                continue
            counts["user_turns"] += 1
            frames = user_frames(turn)
            counts["user_service_frames"] += len(frames)
            for service, state in frames.items():
                check_reference(state, schema[service])
        cases.extend(transitions(shard, dialogue, schema))
    if counts["duplicate_dialogue_ids"]:
        raise ValueError("Duplicate SGD dev dialogue id")
    return counts, cases


def profile(cases):
    frame_counts = Counter()
    field_counts = Counter()
    changed_slices = Counter()
    mixed_dialogues, mixed_services = set(), set()
    for case in cases:
        kinds = case.kinds
        changed = [field for field in case.fields if field.kind == "changed"]
        mixed = {"changed", "kept"} <= kinds
        frame_counts.update({
            "n": 1,
            **{kind: kind in kinds for kind in ("changed", "kept", "added", "lost")},
            "mixed": mixed,
            "hold_only_slots": kinds == {"kept"},
            "hold_control_eligible": case.stratum == "hold",
            "intent_changed": case.intent_changed,
            "requested_changed": case.requested_changed,
            "changed_categorical": any(field.categorical for field in changed),
            "changed_noncategorical": any(not field.categorical for field in changed),
            "changed_dontcare": any(field.dontcare != "ordinary" for field in changed),
            "has_dontcare": any(field.dontcare != "ordinary" for field in case.fields),
        })
        if changed:
            changed_slices["intent_changed" if case.intent_changed else "intent_stable"] += 1
            changed_slices[f"mixed/{case.stratum}" if mixed else "without_kept_slots"] += 1
        if mixed:
            mixed_dialogues.add(case.dialogue_id)
            mixed_services.add(case.service)
        for field in case.fields:
            slot_type = "categorical" if field.categorical else "noncategorical"
            intent = "intent_changed" if case.intent_changed else "intent_stable"
            field_counts[f"{field.kind}/{slot_type}/{field.dontcare}/{intent}"] += 1
            if field.kind == "kept" and field.before != field.after:
                field_counts["kept/aliases_partially_overlap"] += 1
    frame_counts["mixed_dialogues"] = len(mixed_dialogues)
    frame_counts["mixed_services"] = len(mixed_services)
    return {"frames": frame_counts, "slot_strata": field_counts, "changed_frame_strata": changed_slices}


def baseline(cases_by_group, schema):
    summaries = {}
    for group, cases in cases_by_group.items():
        summary = Scores()
        for case in cases:
            summary.add(score_case(case, copy_gold_before(case), schema[case.service]))
        summaries[group] = summary.as_dict()
    return summaries


def report(counts, cases, selected, schema):
    consecutive = [case for case in cases if case.consecutive]
    gaps = [case for case in cases if not case.consecutive]
    manifest_groups = {group: [] for group, _ in selected.values()}
    for group, case in selected.values():
        manifest_groups[group].append(case)
    groups = {
        "dev_consecutive": consecutive,
        "dev_consecutive_mixed": [case for case in consecutive if {"changed", "kept"} <= case.kinds],
        "dev_consecutive_hold_control": [case for case in consecutive if case.stratum == "hold"],
        "development_sample": [case for _, case in selected.values()],
        "sample_mixed": [case for group, case in selected.values() if group != "hold"],
        **{f"sample_{group}": rows for group, rows in manifest_groups.items()},
    }
    return {
        "source": {key: LOCK[key] for key in ("repository", "commit", "split", "license")},
        "corpus": {**counts, "schema_services": len(schema)},
        "comparison_profiles": {"consecutive_user_turns": profile(consecutive),
                                "skipped_user_turns": profile(gaps),
                                "previous_same_service": profile(cases)},
        "oracle_previous_state_carry_forward": baseline(groups, schema),
    }
