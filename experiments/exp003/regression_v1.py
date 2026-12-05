"""Explicit input conversion for the exposed schema-1 regression only."""


REVISION_VERSIONS = {("E-K7Q", 1): "2"}


def inputs(cases):
    converted = []
    for case in cases:
        evidence = case["evidence"]
        revision = None
        if evidence.get("revision_delivery_delay_ticks") is not None:
            revision = REVISION_VERSIONS[evidence["event_id"], evidence["version"]]
        evidence = {**evidence, "version": str(evidence["version"]), "revision_version": revision}
        converted.append({**case, "evidence": evidence, "update_on_revision": False})
    return converted


def expectations(answer):
    return {
        "cases": {
            case_id: {branch: {**trace, "warning_updates": []} for branch, trace in pair.items()}
            for case_id, pair in answer["cases"].items()
        },
        "aggregate": answer["aggregate"],
    }
