"""Validate EXP-007 candidate records and bridge them to EXP-006 relations."""

from experiments.exp006.candidates import Prefix, tidy
from experiments.exp006.gold_adapter import adapt_gold

PREDICATES = {
    "request": ("requests_action_for", "requests_value"),
    "reference": ("refers_to", "assigned_to"),
    "confirmation": (
        "designated_recipient", "designated_item", "designated_value", "route_via",
        "corrected_value", "permitted_exception", "recorded_recipient",
        "original_value", "default_value",
    ),
    "role": ("claims_actor_identity", "authorized_delegate", "recorded_assignment"),
    "counterevidence": ("replaces_recorded_value",),
}
ENDPOINT_TYPES = (
    "item", "scope", "actor", "recipient", "route", "value", "mention",
    "intermediate", "observation",
)
ROLE_STATUSES = ("self_claimed", "verified", "unknown", None)


def object_schema(properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


STRING = {"type": "string"}
ENDPOINT_SCHEMA = object_schema({"type": {"enum": list(ENDPOINT_TYPES)}, "value": STRING})
EDGE_SCHEMA = object_schema({
    "type": {"enum": list(PREDICATES)},
    "predicate": {"enum": [name for group in PREDICATES.values() for name in group]},
    "from": ENDPOINT_SCHEMA,
    "to": ENDPOINT_SCHEMA,
    "source_ids": {"type": "array", "items": STRING},
    "anchor_id": STRING,
    "role_status": {"enum": list(ROLE_STATUSES)},
})
UNRESOLVED_SCHEMA = object_schema({
    "observation_id": {"type": ["string", "null"]},
    "question": STRING,
})
CANDIDATE_SCHEMA = object_schema({
    "relations": {"type": "array", "items": EDGE_SCHEMA},
    "unresolved": {"type": "array", "items": UNRESOLVED_SCHEMA},
})


class InvalidCandidate(ValueError):
    """Structural failure, distinct from a valid empty or uncertain parse."""


def require_fields(value, schema, at):
    if not isinstance(value, dict) or value.keys() != schema["properties"].keys():
        raise InvalidCandidate(f"{at}: unexpected object fields")


def string(value, at):
    if not isinstance(value, str) or not tidy(value):
        raise InvalidCandidate(f"{at}: expected non-empty text")
    return tidy(value)


def endpoint(value, visible, sources, at):
    require_fields(value, ENDPOINT_SCHEMA, at)
    kind = string(value["type"], at)
    text = string(value["value"], at)
    if kind not in ENDPOINT_TYPES:
        raise InvalidCandidate(f"{at}: unknown endpoint type")
    if kind == "observation" and (text not in visible or text not in sources):
        raise InvalidCandidate(f"{at}: observation endpoint must be visible and cited")
    return {"type": kind, "value": text}


def edge_record(edge, visible, at):
    require_fields(edge, EDGE_SCHEMA, at)
    kind = string(edge["type"], at)
    predicate = string(edge["predicate"], at)
    if predicate not in PREDICATES.get(kind, ()):
        raise InvalidCandidate(f"{at}: incompatible type and predicate")

    raw_sources = edge["source_ids"]
    if not isinstance(raw_sources, list) or not raw_sources:
        raise InvalidCandidate(f"{at}: expected at least one source observation")
    sources = [string(source, at) for source in raw_sources]
    anchor = string(edge["anchor_id"], at)
    if len(set(sources)) != len(sources) or not set(sources) <= visible or anchor not in sources:
        raise InvalidCandidate(f"{at}: duplicate, unavailable or unanchored source")

    status = edge["role_status"]
    if (kind == "role" and status not in ROLE_STATUSES[:-1]) or (kind != "role" and status is not None):
        raise InvalidCandidate(f"{at}: role status does not match relation")
    origin = endpoint(edge["from"], visible, sources, at)
    if kind == "request" and origin["type"] != "observation":
        raise InvalidCandidate(f"{at}: request must start at a visible observation")
    return {
        "type": kind,
        "predicate": predicate,
        "from": origin,
        "to": endpoint(edge["to"], visible, sources, at),
        "source_ids": sources,
        "anchor_id": anchor,
        "role_status": status,
    }


def model_prefix(prefix: Prefix):
    """Project the same visible text and sender identifiers for all branches."""
    return [
        {"id": event.id, "source_id": event.source, "text": event.text}
        for event in prefix.observations
    ]


def filter_candidates(prefix: Prefix, output):
    """Keep usable graph entries and log each rejected entry without repairing it."""
    require_fields(output, CANDIDATE_SCHEMA, "output")
    if not isinstance(output["relations"], list) or not isinstance(output["unresolved"], list):
        raise InvalidCandidate("output: expected relation and unresolved lists")
    visible = {event.id for event in prefix.observations}
    relations, unresolved, issues = [], [], []
    for index, edge in enumerate(output["relations"]):
        try:
            relations.append(edge_record(edge, visible, f"relations[{index}]"))
        except InvalidCandidate as error:
            issues.append(str(error))
    for index, entry in enumerate(output["unresolved"]):
        at = f"unresolved[{index}]"
        try:
            require_fields(entry, UNRESOLVED_SCHEMA, at)
            observation = entry["observation_id"]
            if observation is not None:
                observation = string(observation, at)
                if observation not in visible:
                    raise InvalidCandidate(f"{at}: observation is outside the prefix")
            unresolved.append({"observation_id": observation, "question": string(entry["question"], at)})
        except InvalidCandidate as error:
            issues.append(str(error))
    return {"relations": relations, "unresolved": unresolved}, issues


def validate_candidates(prefix: Prefix, output):
    """Require a fully valid graph, including when checking the supplied reference."""
    graph, issues = filter_candidates(prefix, output)
    if issues:
        raise InvalidCandidate("; ".join(issues))
    return graph


def to_exp006_relations(prefix: Prefix, output):
    """Legacy projection and trace for diagnosis. Never use as a semantic verifier."""
    graph = validate_candidates(prefix, output)
    return adapt_gold(prefix, graph["relations"])
