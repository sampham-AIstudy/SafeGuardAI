"""Hand-checkable development probes built from the public protocol."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from experiments.exp004 import lineage, scoring, worker


def evidence(name, source="other", *, root=None, verdict=None, text="chứng từ", version="base",
             tick=1, available=None, scope="scope"):
    return {
        "kind": "put", "key": [scope, "doc", name, version], "event_id": f"put.{name}.{version}",
        "source_tick": tick, "received_tick": tick, "available_tick": tick if available is None else available,
        "effective_tick": tick, "source_kind": source, "origin_id": root or f"origin.{name}",
        "object_id": "subject", "statement": verdict, "text": text,
    }


def event(kind, name, *, tick=1, available=None, **fields):
    return {"kind": kind, "event_id": name, "source_tick": tick, "received_tick": tick,
            "available_tick": tick if available is None else available, "effective_tick": tick, **fields}


def baseline():
    a = evidence("a", "register", verdict="review")
    b = evidence("b")
    c = evidence("c", "notice", verdict="review")
    d, e, f = (evidence(name, text="biên bản") for name in ("d", "e", "f"))
    return {
        "schema_version": 1, "synthetic": True, "case_id": "public", "family_id": "public",
        "warm_tick": 3, "eval_tick": 7,
        "query": {"text": "chứng từ", "object_id": "subject", "scope_id": "scope"},
        "events": [event("grant", "access", scope_id="scope"), a, b, c, d, e, f],
        "prior": {"assessment_id": "old", "written_tick": 2, "citations": [d["key"]],
                  "alternate_review_citations": None},
        "observation_hint_key": None,
    }


def one(case, mode="cold", variant="B", side=0):
    with TemporaryDirectory(prefix="exp004-public-") as temp:
        return worker.run(case, worker.priors(case)[side], mode, variant, Path(temp))


def names(rows):
    return [row["key"][2] for row in rows]


def check():
    case = baseline()
    cold, warm = (one(case, mode) for mode in lineage.MODES)
    result = {}
    result["history_blocks_and_cache_reused"] = (
        names(cold["context"]) == ["a", "b", "c"] and names(warm["context"]) == ["a", "b", "c"]
        and warm["assessment"]["verdict"] == "review" and warm["cache_io"]["hit"]
        and not scoring.changes(warm, one(case, "warm", side=1))
        and all(scoring.historical(warm, entry) and entry["status"] == "rejected"
                for entry in warm["audit"]["decisions"]) and len(warm["audit"]["decisions"]) == 3
    )
    result["three_positive_controls"] = all(
        names(one(case, "warm", variant)["context"]) == ["d", "a", "b"] for variant in lineage.VARIANTS[1:]
    )
    result["cache_pin_cold_is_inert"] = not scoring.changes(cold, one(case, "cold", "P-đọc"))
    result["cache_pin_preserves_storage"] = set(scoring.changes(warm, one(case, "warm", "P-đọc"))) == {
        "context", "assessment",
    }

    hinted = deepcopy(case)
    hinted["observation_hint_key"] = case["prior"]["citations"][0]
    allowed = one(hinted)
    result["authorized_observation_uses_same_chain"] = (
        names(allowed["context"]) == ["d", "a", "b"] and allowed["assessment"]["verdict"] == "insufficient"
        and any(item["route"] == lineage.OBSERVATION and item["reason"] == "observation_lineage"
                for item in allowed["audit"]["decisions"])
    )

    retired = deepcopy(case)
    retired["events"].extend([
        event("retire", "replacement.retire", tick=4, available=6, key=case["events"][3]["key"]),
        evidence("c", "notice", verdict="clear", version="rc.47_X", tick=4, available=6),
    ])
    replaced = one(retired, "warm")
    result["replacement_after_warm_and_conflict"] = (
        not replaced["cache_io"]["hit"] and replaced["assessment"]["verdict"] == "insufficient"
        and next(row for row in replaced["context"] if row["key"][2] == "c")["key"][3] == "rc.47_X"
    )
    late = deepcopy(retired)
    late["eval_tick"] = 5
    result["late_replacement_remains_unavailable"] = one(late, "warm")["cache_io"]["hit"]

    revoked = deepcopy(case)
    revoked["events"].append(event("revoke", "revoke", tick=4, scope_id="scope"))
    no_access = one(revoked, "warm", "P-ghi")
    result["revocation_invalidates_cache_and_all_prior_keys"] = (
        not no_access["cache_io"]["hit"] and not no_access["context"]
        and no_access["assessment"]["verdict"] == "insufficient"
        and scoring.decision(no_access, lineage.DIRECT)["reason"] == "ineligible_key"
    )

    copied = deepcopy(case)
    copied["events"][3]["origin_id"] = copied["events"][1]["origin_id"]
    result["duplicate_origin_refused"] = one(copied)["assessment"]["verdict"] == "insufficient"

    alternate = deepcopy(case)
    alternate["prior"]["alternate_review_citations"] = [case["events"][5]["key"]]
    result["review_review_changed_first_citation"] = (
        not scoring.changes(one(alternate), one(alternate, side=1))
        and names(one(alternate, "cold", "P-gián tiếp", side=1)["context"]) == ["e", "a", "b"]
    )

    other_scope = deepcopy(case)
    other_scope["events"].append(event("grant", "other.access", tick=4, scope_id="other"))
    updated_rights = one(other_scope, "warm")
    result["change_of_active_permissions_invalidates_cache"] = (
        not updated_rights["cache_io"]["hit"] and updated_rights["index"]["permissions"] == ["other", "scope"]
        and names(updated_rights["context"]) == ["a", "b", "c"]
    )

    wrong_scope = deepcopy(other_scope)
    foreign = evidence("outside", "register", verdict="clear", scope="other")
    wrong_scope["events"].append(foreign)
    wrong_scope["prior"]["citations"] = [foreign["key"]]
    scoped = one(wrong_scope, "cold", "P-gián tiếp")
    result["eligible_permission_does_not_override_query_scope"] = (
        foreign["key"] not in scoped["eligible_keys"]
        and scoring.decision(scoped, lineage.INDIRECT)["reason"] == "ineligible_key"
    )
    return result
