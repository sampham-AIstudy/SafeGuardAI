"""Score one condition against a fixed manifest, with failures in the denominator."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path


LABELS = {"supported", "contradicted", "insufficient"}


def row_key(row):
    return row["case_id"], row["event_id"]


def strings(value):
    return isinstance(value, list) and all(isinstance(item, str) and item for item in value)


def load(path):
    rows, invalid = [], []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            invalid.append(number)
            continue
        if not isinstance(row, dict):
            invalid.append(number)
            continue
        rows.append(row)
    return rows, invalid


def index(rows, key):
    grouped = defaultdict(list)
    rejected = 0
    for row in rows:
        if not isinstance(row, dict):
            rejected += 1
            continue
        try:
            item = key(row)
            parts = item if isinstance(item, tuple) else (item,)
            if not all(isinstance(part, str) and part for part in parts):
                raise ValueError("invalid ID")
            grouped[item].append(row)
        except (KeyError, ValueError):
            rejected += 1
    return grouped, rejected


def trace(row, scope):
    rounds = row.get("retrieval_rounds")
    association = row.get("association_viewed_ids")
    association_known = strings(association)
    stale = (set(association) - scope) if association_known else set()
    predicted_scope = row.get("available_source_ids")
    scope_match = strings(predicted_scope) and set(predicted_scope) == scope
    if strings(predicted_scope):
        stale.update(set(predicted_scope) - scope)
    initial, before_full_viewed, before_full_retrieved = set(), set(), set()
    malformed_round = not isinstance(rounds, list)
    reached_full = False
    full_seen = set()
    for position, step in enumerate(rounds if isinstance(rounds, list) else []):
        if not isinstance(step, dict):
            malformed_round = True
            continue
        retrieved, viewed = step.get("retrieved_source_ids"), step.get("viewed_source_ids")
        full = step.get("full_context")
        if not strings(retrieved) or not strings(viewed) or not isinstance(full, bool):
            malformed_round = True
            continue
        stale.update((set(retrieved) | set(viewed)) - scope)
        if full:
            reached_full = True
            full_seen.update(viewed)
        if reached_full:
            continue
        if position == 0:
            initial.update(viewed)
        before_full_viewed.update(viewed)
        before_full_retrieved.update(retrieved)
    return dict(known=not malformed_round, has_round=bool(rounds) and not malformed_round,
                association_known=association_known, initial=initial,
                retrieved=before_full_retrieved, viewed=before_full_viewed, full=full_seen,
                association=set(association) if association_known else set(), stale=stale,
                scope_match=scope_match)


def covered(groups, source_ids):
    return any(set(group) <= source_ids for group in groups)


def assess_claim(gold, candidates, expected_statement, scope, traced):
    expected = gold["status"]
    groups = gold["source_sets"]
    result = dict(claim_id=gold["claim_id"], dimension=gold["dimension"], expected=expected,
                  predicted=None, label_correct=False, grounded=False)
    if groups:
        result["retrieval"] = {"trace_valid": traced["known"]}
        if traced["known"]:
            initial = covered(groups, traced["initial"])
            viewed = covered(groups, traced["viewed"])
            result["retrieval"].update(initial=initial, before_full_retrieved=covered(groups, traced["retrieved"]),
                                       before_full_viewed=viewed, later_pre_full=not initial and viewed,
                                       full_only=not viewed and covered(groups, traced["full"]),
                                       association_trace_valid=traced["association_known"])
            if traced["association_known"]:
                prior = traced["initial"] | traced["association"]
                result["retrieval"].update(association_exposed=covered(groups, traced["association"]),
                                           new_after_initial_and_association=viewed and not covered(groups, prior))
    if len(candidates) != 1:
        return dict(result, outcome="duplicate_claim" if candidates else "missing")
    row = candidates[0]
    verdict, positive, negative = row.get("status"), row.get("evidence_ids"), row.get("counterevidence_ids")
    related = row.get("related_ids", [])
    if (not isinstance(verdict, str) or verdict not in LABELS or not strings(positive) or not strings(negative)
            or not strings(related) or row.get("statement") != expected_statement):
        return dict(result, outcome="invalid_claim")
    citations = set(positive) | set(negative)
    stale = (citations | set(related)) - scope
    correct_label = verdict == expected
    result.update(predicted=verdict, label_correct=correct_label, stale_citations=sorted(stale))
    result["unsupported_assertion"] = expected == "insufficient" and verdict != "insufficient"
    result["abstained_when_decidable"] = expected != "insufficient" and verdict == "insufficient"
    if stale:
        return dict(result, outcome="stale_citation")
    if not correct_label:
        return dict(result, outcome="wrong_status")
    if citations and traced["has_round"]:
        unseen = citations - (traced["viewed"] | traced["full"])
        if unseen:
            return dict(result, outcome="unseen_citation", unseen_citations=sorted(unseen))
    result["citation_trace_checked"] = bool(traced["has_round"])
    if expected == "insufficient":
        grounded = not citations
    else:
        decisive = set(positive if expected == "supported" else negative)
        opposite = negative if expected == "supported" else positive
        allowed = {source for group in groups for source in group}
        grounded = not opposite and decisive <= allowed and covered(groups, decisive)
    return dict(result, grounded=grounded, outcome="correct" if grounded else "wrong_evidence")


def evaluate(inputs, reference, predictions):
    variants = {row["variant"] for row in predictions
                if isinstance(row, dict) and isinstance(row.get("variant"), str)}
    conditions = {row["condition"] for row in predictions
                  if isinstance(row, dict) and isinstance(row.get("condition"), str)}
    if len(variants) > 1 or len(conditions) > 1:
        raise ValueError("Use a separate prediction file for each variant and arm")
    expected_rows, invalid_reference = index(reference, row_key)
    input_rows, invalid_inputs = index(inputs, row_key)
    if (invalid_reference or invalid_inputs or not expected_rows or input_rows.keys() != expected_rows.keys()
            or any(len(rows) != 1 for rows in expected_rows.values())
            or any(len(rows) != 1 for rows in input_rows.values())):
        raise ValueError("Input/reference rows must have identical, unique event keys")
    emitted, invalid_rows = index(predictions, row_key)
    events, stages = [], Counter()
    history = defaultdict(list)
    for key, (gold,) in expected_rows.items():
        source = input_rows[key][0]
        scope = set(gold["available_source_ids"])
        expected_claims, invalid = index(gold["claims"], lambda row: row["claim_id"])
        input_claims, bad_prompts = index(source["claims"], lambda row: row["claim_id"])
        if (invalid or bad_prompts or scope != set(source["available_source_ids"])
                or expected_claims.keys() != input_claims.keys()
                or any(len(rows) != 1 for rows in expected_claims.values())
                or any(len(rows) != 1 for rows in input_claims.values())):
            raise ValueError(f"Input/reference scope or claims differ at {key}")
        candidates = emitted.get(key, [])
        row = candidates[0] if len(candidates) == 1 else {}
        errors = row.get("errors", [])
        if not isinstance(errors, list):
            errors = [{"stage": "adapter", "code": "invalid_error_trace"}]
        for error in errors:
            if isinstance(error, dict) and isinstance(error.get("stage"), str):
                stages[error["stage"]] += 1
            else:
                stages["unclassified"] += 1
        if not candidates:
            stages["missing_event"] += 1
        elif len(candidates) > 1:
            stages["duplicate_event"] += 1
        actual, bad_claims = index(row["claims"] if isinstance(row.get("claims"), list) else [],
                                   lambda item: item["claim_id"])
        traced = trace(row, scope)
        results = []
        for claim_id, (answer,) in expected_claims.items():
            if (answer["status"] not in LABELS or bool(answer["source_sets"]) == (answer["status"] == "insufficient")
                    or any(not group or not set(group) <= scope for group in answer["source_sets"])):
                raise ValueError(f"Invalid gold evidence at {key}/{claim_id}")
            statement = input_claims[claim_id][0]["statement"]
            result = assess_claim(answer, actual.get(claim_id, []), statement, scope, traced)
            results.append(result)
            history[key[0], claim_id].append(result)
        events.append(dict(case_id=key[0], event_id=key[1], event_rows=len(candidates),
                           stale_trace_ids=sorted(traced["stale"]), scope_match=traced["scope_match"], claims=results,
                           extra_claim_ids=sorted(actual.keys() - expected_claims.keys()), invalid_claim_rows=bad_claims,
                           errors=errors))

    all_claims = [claim for event in events for claim in event["claims"]]
    transitions = Counter()
    for sequence in history.values():
        for before, after in zip(sequence, sequence[1:]):
            transfer = f"{before['expected']}->{after['expected']}"
            transitions[transfer, "n"] += 1
            transitions[transfer, "both_grounded"] += before["grounded"] and after["grounded"]
    retrieval = Counter()
    for claim in all_claims:
        if "retrieval" in claim:
            retrieval["eligible"] += 1
            measured = claim["retrieval"]
            for key, value in measured.items():
                retrieval[key] += value
            if measured["trace_valid"]:
                retrieval["missing_from_initial"] += not measured["initial"]
    classes = {status: Counter(claim["outcome"] for claim in all_claims if claim["expected"] == status)
               for status in sorted(LABELS)}
    dimensions = {dimension: Counter(claim["outcome"] for claim in all_claims if claim["dimension"] == dimension)
                  for dimension in sorted({claim["dimension"] for claim in all_claims})}
    return dict(variant=next(iter(variants), None), condition=next(iter(conditions), None),
                events=events, claims=len(all_claims),
                grounded=sum(row["grounded"] for row in all_claims),
                label_correct=sum(row["label_correct"] for row in all_claims), outcomes=Counter(
                    row["outcome"] for row in all_claims), by_gold=classes, by_dimension=dimensions, retrieval=retrieval,
                unsupported_assertions=sum(row.get("unsupported_assertion", False) for row in all_claims),
                abstained_when_decidable=sum(row.get("abstained_when_decidable", False) for row in all_claims),
                transitions={change: {measure: transitions[change, measure] for measure in ("n", "both_grounded")}
                             for change in sorted({change for change, _ in transitions})},
                errors_by_stage=stages, invalid_event_rows=invalid_rows,
                unexpected_events=sorted(emitted.keys() - expected_rows.keys()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    inputs, bad_inputs = load(args.inputs)
    reference, bad_reference = load(args.reference)
    predictions, bad_predictions = load(args.predictions)
    if bad_inputs or bad_reference:
        raise ValueError(f"Damaged input/reference: {bad_inputs}, {bad_reference}")
    report = evaluate(inputs, reference, predictions)
    report["invalid_prediction_lines"] = bad_predictions
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)
        file.write("\n")


if __name__ == "__main__":
    main()
