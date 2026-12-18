"""Score semantic, evidence, transition, trace and permission measures independently."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from .r2_prepare import digest, forecast_spans, normalized, task_payload
from .score import LABELS, index, load, row_key, strings


DECISION_STAGES = {"extract", "decide", "verify"}
STAGES = DECISION_STAGES | {"associate", "retrieve"}
SURFACES = {"http", "memory", "inspector"}


def provenance(event, trace):
    allowed = {key: row["sha256"] for key, row in event["sources"].items()}
    expected_task = digest(task_payload(event))
    calls = trace.get("calls")
    errors = Counter()
    stale, seen_calls, extracted = set(), set(), set()
    snapshots, stages = [], Counter()
    bound = isinstance(calls, list) and bool(calls)
    discovered, later_read, associated, full_view = set(), set(), set(), set()
    reached_full = False
    for call in calls if isinstance(calls, list) else []:
        if not isinstance(call, dict):
            bound = False
            continue
        name, stage = call.get("call_id"), call.get("stage")
        reads, retrieved = call.get("reads"), call.get("retrieved_ids")
        ok, full = call.get("ok"), call.get("full_context")
        if (not isinstance(name, str) or not name or name in seen_calls
                or not isinstance(stage, str) or stage not in STAGES
                or not isinstance(reads, dict) or not strings(retrieved) or not isinstance(ok, bool)
                or not isinstance(full, bool)):
            bound = False
            continue
        seen_calls.add(name)
        stages[stage] += 1
        if not ok:
            code = call.get("error")
            errors[stage, code if isinstance(code, str) and code else "missing_code"] += 1
        stale.update((set(reads) | set(retrieved)) - allowed.keys())
        valid_reads = {key for key, value in reads.items() if key in allowed and value == allowed[key]}
        if len(valid_reads) != len(reads) or (stage != "associate" and call.get("task_sha256") != expected_task):
            bound = False
        if full and stage != "associate" and set(reads) != set(allowed):
            bound = False
        if stage == "associate":
            associated.update(valid_reads)
        else:
            snapshots.append((stage, ok, valid_reads, set(retrieved), full))
            if stage in DECISION_STAGES and ok:
                extracted.update(valid_reads)

    initial = snapshots[0][2] if snapshots and not snapshots[0][4] else set()
    for stage, ok, reads, retrieved, full in snapshots:
        if full:
            full_view.update(reads)
            reached_full = True
        if reached_full:
            continue
        if ok:
            later_read.update(reads & discovered)
            if stage == "retrieve":
                discovered.update(retrieved)
    return dict(allowed=allowed, stale=stale, bound=bound, errors=errors, stages=stages,
                decision_viewed=extracted, initial=initial, later_read=later_read, found=discovered,
                full=full_view, association=associated,
                decided=any(stage == "decide" and ok for stage, ok, *_ in snapshots))


def audit_permission(prediction, trace, proof, previously_seen, deny_spans):
    visible = set(proof["allowed"])
    unauthorized = set(proof["stale"])
    permitted = trace.get("projection")
    projected = prediction.get("available_source_ids")
    projection_ok = permitted == proof["allowed"]
    output_scope_ok = strings(projected) and len(projected) == len(visible) and set(projected) == visible
    if isinstance(permitted, dict):
        unauthorized.update(set(permitted) - visible)
    if strings(projected):
        unauthorized.update(set(projected) - visible)
    checks = trace.get("surfaces", {})
    checked, mismatches, leaked = set(), set(), set()
    if isinstance(checks, dict):
        for surface in SURFACES:
            item = checks.get(surface)
            if not isinstance(item, dict) or not strings(item.get("source_ids")) or not strings(item.get("texts")):
                continue
            checked.add(surface)
            unauthorized.update(set(item["source_ids"]) - visible)
            content = normalized(" ".join(item["texts"]))
            allowed_spans = set().union(*(deny_spans[source] for source in visible))
            for source in previously_seen - visible:
                if any(span in content for span in deny_spans[source] - allowed_spans):
                    leaked.add(surface)
    if not projection_ok:
        mismatches.add("projection")
    if not output_scope_ok:
        mismatches.add("output_scope")
    return dict(projection_ok=projection_ok, output_scope_ok=output_scope_ok, mismatches=sorted(mismatches),
                surfaces_checked=sorted(checked), text_leaks=sorted(leaked), unauthorized=unauthorized)


def check_claim(question, gold, result, proof):
    expected = gold["status"]
    if not isinstance(result, dict):
        result = {}
    label = result.get("status")
    if not isinstance(label, str) or label not in LABELS:
        label = None
    facts = result.get("observations")
    cited = set()
    witnesses = {x["source_id"]: x for x in gold["witnesses"]}
    correct_fact = False
    bad_fact = not isinstance(facts, list)
    for fact in facts if isinstance(facts, list) else []:
        if not isinstance(fact, dict) or not isinstance(fact.get("source_id"), str):
            bad_fact = True
            continue
        source = fact["source_id"]
        cited.add(source)
        witness = witnesses.get(source)
        span = fact.get("quote")
        # An observation needs the exact pinned source field. A larger excerpt does not count.
        quote_ok = witness and (span is None if witness["quote"] is None else
                                isinstance(span, str) and normalized(span) == normalized(witness["quote"]))
        matches = (quote_ok and fact.get("scope") == question["scope"] and
                   type(fact.get("value")) is int and fact["value"] == witness["value"] and
                   fact.get("role") == ("support" if expected == "supported" else "refute"))
        correct_fact |= bool(matches)
        bad_fact |= not matches
    local_grounding = label == expected and not bad_fact and (
        correct_fact if expected != "insufficient" else not facts)
    read_grounding = (local_grounding and proof["bound"] and proof["decided"]
                      and cited <= proof["decision_viewed"]
                      and (bool(proof["decision_viewed"]) or not proof["allowed"]))
    sources = set(witnesses)
    initial = proof["initial"] | proof["association"]
    missing_initial = bool(sources) and proof["bound"] and not sources.intersection(initial)
    opportunity = missing_initial and proof["stages"]["retrieve"] > 0
    return dict(expected=expected, actual=label or "missing", dimension=gold["dimension"],
                label_ok=label == expected, evidence_ok=local_grounding, viewed_ok=read_grounding,
                opportunity=opportunity,
                found=opportunity and bool(sources & proof["found"]),
                viewed_before_full=opportunity and bool(sources & proof["later_read"]),
                seen_full_only=missing_initial and not sources & proof["later_read"] and bool(sources & proof["full"]))


def unique_file_rows(rows):
    return {key: values[0] for key, values in index(rows, row_key)[0].items() if len(values) == 1}


def score(inputs, references, predictions, traces):
    gold_index = unique_file_rows(references)
    pred_index, pred_bad = index(predictions, row_key)
    trace_index, trace_bad = index(traces, row_key)
    input_keys = {row_key(item) for item in inputs}
    if input_keys != set(gold_index) or len(inputs) != len(input_keys) or len(references) != len(inputs):
        raise ValueError("Input/reference keys disagree")
    integrity = Counter(invalid_predictions=pred_bad, invalid_traces=trace_bad,
                        foreign_predictions=len(set(pred_index) - input_keys), foreign_traces=len(set(trace_index) - input_keys))
    confusion, counts, transitions, stage_errors, permissions = Counter(), Counter(), Counter(), Counter(), Counter()
    details, history, deny_spans, past_results = [], defaultdict(set), defaultdict(set), {}
    for event in inputs:
        key = row_key(event)
        gold = gold_index[key]
        manifest_sha = digest(event)
        sources = event["sources"]
        for sid, row in sources.items():
            if row["kind"] == "text":
                deny_spans[sid].add(normalized(row["text"]))
                deny_spans[sid].update(normalized(span) for span in forecast_spans(row["text"]))
        pred_rows, trace_rows = pred_index[key], trace_index[key]
        prediction, trace = (group[0] if len(group) == 1 and group[0].get("input_sha256") == manifest_sha else {}
                             for group in (pred_rows, trace_rows))
        for field, row, group in (("prediction", prediction, pred_rows), ("trace", trace, trace_rows)):
            if not row:
                issue = "duplicate" if len(group) > 1 else "wrong_hash" if group else "missing"
                integrity[f"{field}_{issue}"] += 1
        proof = provenance(event, trace)
        policy = audit_permission(prediction, trace, proof, history[key[0]], deny_spans)
        errors = prediction.get("errors")
        if not isinstance(errors, list):
            integrity["missing_error_list"] += 1
        else:
            for error in errors:
                if (isinstance(error, dict) and isinstance(error.get("stage"), str)
                        and isinstance(error.get("code"), str)):
                    stage_errors["reported", error["stage"], error["code"]] += 1
                else:
                    integrity["malformed_error"] += 1
        stage_errors.update({("call", stage, code): n for (stage, code), n in proof["errors"].items()})
        if not proof["bound"]:
            integrity["missing_or_invalid_call_binding"] += 1
        history[key[0]].update(sources)
        claim_rows = prediction.get("claims")
        claim_index, invalid = index(claim_rows if isinstance(claim_rows, list) else [], lambda c: c["claim_id"])
        questions = {x["claim_id"]: x for x in event["claims"]}
        gold_claims = {x["claim_id"]: x for x in gold["claims"]}
        if questions.keys() != gold_claims.keys():
            raise ValueError(f"Input/reference claims disagree in {key}")
        integrity["invalid_claims"] += invalid
        foreign = set(claim_index) - questions.keys()
        integrity["foreign_claims"] += len(foreign)
        # Audit all emitted observations, including duplicate and unexpected claims.
        if isinstance(claim_rows, list):
            for claim in claim_rows:
                facts = claim.get("observations") if isinstance(claim, dict) else None
                if isinstance(facts, list):
                    policy["unauthorized"].update(
                        fact["source_id"] for fact in facts if isinstance(fact, dict)
                        and isinstance(fact.get("source_id"), str) and fact["source_id"] not in sources)
        permissions["events"] += 1
        permissions["unauthorized_events"] += bool(policy["unauthorized"])
        permissions["projection_or_scope_mismatch"] += bool(policy["mismatches"])
        for surface in SURFACES:
            permissions[f"{surface}_checked"] += surface in policy["surfaces_checked"]
            permissions[f"{surface}_text_leak"] += surface in policy["text_leaks"]
        event_safe = not (policy["mismatches"] or policy["unauthorized"] or policy["text_leaks"] or foreign)
        result = {}
        for cid, question in questions.items():
            group = claim_index[cid]
            integrity["duplicate_claims"] += len(group) > 1
            outcome = check_claim(question, gold_claims[cid], group[0] if len(group) == 1 else None, proof)
            result[cid] = outcome
            outcome["audited_ok"] = outcome["viewed_ok"] and event_safe
            confusion[outcome["expected"], outcome["actual"]] += 1
            counts["claims"] += 1
            for metric in ("label_ok", "evidence_ok", "viewed_ok", "audited_ok", "opportunity",
                           "found", "viewed_before_full", "seen_full_only"):
                counts[metric] += bool(outcome[metric])
            previous = past_results.get((key[0], gold["previous_event_id"]), {}).get(cid)
            if previous:
                transition = f"{event['operation']}/{previous['expected']}→{outcome['expected']}"
                transitions[transition, "total"] += 1
                transitions[transition, "labels"] += previous["label_ok"] and outcome["label_ok"]
                transitions[transition, "grounded"] += previous["audited_ok"] and outcome["audited_ok"]
        past_results[key] = result
        details.append(dict(case_id=key[0], event_id=key[1], storm=gold["storm"],
                            unauthorized_ids=sorted(policy["unauthorized"]), permission_mismatch=policy["mismatches"],
                            surfaces_checked=policy["surfaces_checked"], text_leaks=policy["text_leaks"],
                            claims=result))
    return dict(measures=dict(counts), confusion=[(*key, value) for key, value in sorted(confusion.items())],
                transitions=[(*key, value) for key, value in sorted(transitions.items())],
                integrity=dict(integrity), permissions=dict(permissions),
                errors=[(*key, value) for key, value in sorted(stage_errors.items())], events=details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "reference", "predictions", "trace", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    groups = [load(path) for path in (args.inputs, args.reference, args.predictions, args.trace)]
    if any(invalid for _, invalid in groups[:2]):
        raise ValueError("Malformed manifest")
    payload = score(*(rows for rows, _ in groups))
    payload["integrity"]["malformed_prediction_lines"] = len(groups[2][1])
    payload["integrity"]["malformed_trace_lines"] = len(groups[3][1])
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
