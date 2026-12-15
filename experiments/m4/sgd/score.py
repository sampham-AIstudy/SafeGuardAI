"""Paired endpoint scoring with source labels kept on the evaluator side."""

from collections import Counter

from .data import output_value


STATES = {"active_intent", "requested_slots", "slot_values"}
FAILURES = {"missing", "truncated", "invalid", "service_error"}
FIELD_KINDS = ("changed", "kept", "added", "lost")
JOINTS = ("slots", "full_state", "active_intent", "requested_slots", "mixed_change_and_keep")


def parse_endpoint(payload, service):
    if payload is None:
        return "missing", None
    if not isinstance(payload, dict):
        return "invalid", None
    status = payload.get("status")
    if isinstance(status, str) and status in FAILURES and set(payload) == {"status"}:
        return status, None
    state = payload.get("state")
    if status != "ok" or set(payload) != {"status", "state"}:
        return "invalid", None
    if not isinstance(state, dict) or set(state) != STATES:
        return "invalid", None
    slots = {slot["name"] for slot in service["slots"]}
    intents = {intent["name"].lower() for intent in service["intents"]} | {"none"}
    intent, requested, values = (state[key] for key in ("active_intent", "requested_slots", "slot_values"))
    if not isinstance(intent, str) or intent.lower() not in intents:
        return "invalid", None
    if not isinstance(requested, list) or any(
        not isinstance(slot, str) or slot not in slots for slot in requested
    ) or len(set(requested)) != len(requested):
        return "invalid", None
    if not isinstance(values, dict) or any(
        slot not in slots or not isinstance(value, str) or not value.strip()
        for slot, value in values.items()
    ):
        return "invalid", None
    return "ok", state


def correct_field(prediction, field, gold):
    if prediction is None:
        return False
    value = prediction["slot_values"].get(field.name)
    if value is None:
        return not gold
    return output_value(value, field.categorical) in gold


def endpoint_scores(prediction, reference, field_results):
    if prediction is None:
        return dict.fromkeys(JOINTS[:-1], False)
    slots = prediction["slot_values"].keys() == reference["slot_values"].keys()
    slots = slots and all(field_results)
    intent = prediction["active_intent"].lower() == reference["active_intent"].lower()
    requested = set(prediction["requested_slots"]) == set(reference["requested_slots"])
    return {"slots": slots, "full_state": slots and intent and requested,
            "active_intent": intent, "requested_slots": requested}


def score_case(case, payload, service):
    if payload is None:
        payload = {}
    elif not isinstance(payload, dict) or payload.keys() - {"before", "after"}:
        payload = {"before": {"status": "invalid"}, "after": {"status": "invalid"}}
    before_status, before = parse_endpoint(payload.get("before"), service)
    after_status, after = parse_endpoint(payload.get("after"), service)
    fields = [
        {
            "slot": field.name, "kind": field.kind, "categorical": field.categorical,
            "dontcare": field.dontcare,
            "before": correct_field(before, field, field.before),
            "after": correct_field(after, field, field.after),
        }
        for field in case.fields
    ]
    before_joint = endpoint_scores(before, case.before, [field["before"] for field in fields])
    after_joint = endpoint_scores(after, case.after, [field["after"] for field in fields])
    joint = {name: [before_joint[name], after_joint[name]] for name in before_joint}
    if {"changed", "kept"} <= case.kinds:
        shared = [field for field in fields if field["kind"] in {"changed", "kept"}]
        joint["mixed_change_and_keep"] = [all(field[end] for field in shared) for end in ("before", "after")]
    return {"pointer": case.pointer, "intent_changed": case.intent_changed,
            "requested_changed": case.requested_changed, "before_status": before_status,
            "after_status": after_status, "fields": fields, "joint": joint}


def copy_gold_before(case):
    """Privileged baseline: a single published alias per slot, chosen before the update."""
    before = case.before
    state = {**before, "slot_values": {slot: aliases[0] for slot, aliases in before["slot_values"].items()}}
    return {end: {"status": "ok", "state": state} for end in ("before", "after")}


class Scores:
    def __init__(self):
        self.counts = Counter()
        self.before_status = Counter()
        self.after_status = Counter()
        self.fields = {kind: Counter() for kind in FIELD_KINDS}
        self.field_strata = {}
        self.joint = {name: Counter() for name in JOINTS}

    @staticmethod
    def record(counts, before, after, after_available):
        counts.update({
            "n": 1,
            "before_correct": before,
            "after_correct": after,
            "both_correct": before and after,
            "wrong_after_a_correct_before": before and after_available and not after,
            "unavailable_after_a_correct_before": before and not after_available,
        })

    def add(self, result):
        self.counts["transitions"] += 1
        self.before_status[result["before_status"]] += 1
        self.after_status[result["after_status"]] += 1
        after_available = result["after_status"] == "ok"
        for field in result["fields"]:
            kind = field["kind"]
            slot_type = "categorical" if field["categorical"] else "noncategorical"
            intent = "intent_changed" if result["intent_changed"] else "intent_stable"
            stratum = f"{kind}/{slot_type}/{field['dontcare']}/{intent}"
            for counts in (self.fields[kind], self.field_strata.setdefault(stratum, Counter())):
                self.record(counts, field["before"], field["after"], after_available)
        for name, (before, after) in result["joint"].items():
            self.record(self.joint[name], before, after, after_available)

    def as_dict(self):
        return {
            "n": self.counts["transitions"],
            "before_status": self.before_status,
            "after_status": self.after_status,
            "fields": self.fields,
            "field_strata": self.field_strata,
            "joint": self.joint,
        }
