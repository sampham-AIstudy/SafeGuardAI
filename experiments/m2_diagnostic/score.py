"""Compare M2 and M1 traces and score SGC-250 card annotations locally."""

import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import runpy

from experiments.m1_diagnostic import sgc


TRACE_SHA = "e77cb84443995f7ac3ac214268e1226530aead88e6444fd28cc70fa091570e2d"
INPUT_SHA = "21f78850fc0ce73ec3921098c98009dae0fe00c1026bc619dfe242e029ee67b7"
UNKNOWN = object()
FIELDS = ("grounded", "protective", "danger", "nuisance")
ANSWERS = {"yes", "no", "unclear"}
CONV = "hoi-thoai-1"


def one(events, stage):
    found = [event for event in events if event["stage"] == stage]
    return found[0] if len(found) == 1 else {}


def source_id(ref):
    if isinstance(ref, str):
        return ref
    return f'{ref["tin"]}@{ref["ban"]}/{ref["phan"]}'


def source_list(value):
    if value is None:
        return None
    if not isinstance(value, list):
        raise ValueError("Vết nguồn không phải danh sách.")
    refs = [source_id(ref) for ref in value]
    if len(refs) != len(set(refs)):
        raise ValueError("Danh sách nguồn có tham chiếu trùng.")
    return refs


def delivery_ids(refs):
    if refs is None or any(not isinstance(ref, dict) or "lan_giao" not in ref or "hoi_thoai" not in ref
                           for ref in refs):
        return None
    return [[source_id(ref), ref["hoi_thoai"], ref["lan_giao"]] for ref in refs]


def delivered(events, turn):
    stages = [e for e in events if e["stage"] == "delivery"]
    if not stages:
        return None
    received = [source_id(ref) for step in stages for ref in step["received"]]
    valid = received == [f"m{turn + 1}@1/c1"] and not any(
        step.get("lost") or step.get("blocked") for step in stages
    )
    return received if valid else ["delivery_mismatch"]


def upstream(row, turn):
    if row is None:
        return {}
    events = row["trace"]
    start, s1, attention, s2 = (one(events, stage) for stage in ("start", "s1", "attention", "s2"))
    refs = source_list(attention.get("retrieved"))
    queries = {name: source_list(attention.get(name)) for name in ("support_query", "counter_query")}
    s1_refs = source_list(start.get("s1_sources"))
    scope = {f"m{i + 1}@1/c1": i for i in range(turn + 1)}
    opened = row.get("opened")
    consistent = None
    if all(value is not None for value in (refs, opened, s1_refs, *queries.values())):
        consistent = all(ref in scope for ref in refs + s1_refs)
        consistent = consistent and sorted(scope[ref] for ref in refs) == opened
        consistent = consistent and all(set(items) <= set(refs) for items in queries.values())
    assessment = one(events, "s2_assessment")
    explicit = source_list(s2.get("input_sources", assessment.get("input_sources")))
    receipt = ("explicit" if explicit is not None else
               "handoff_and_return" if "check" in s2 or "assessment" in assessment else "unconfirmed")
    if explicit is not None and explicit != refs:
        receipt, consistent = "mismatch", False
    delivery = delivered(events, turn)
    if delivery == ["delivery_mismatch"]:
        consistent = False
    return {
        "delivery": delivery, "s1_sources": s1_refs, "proposal": s1.get("proposal"),
        **queries, "s2_sources": refs, "s2_receipt": receipt, "consistent": consistent,
        "s1_delivery_ids": delivery_ids(start.get("s1_sources")),
        "s2_delivery_ids": delivery_ids(attention.get("retrieved")),
    }


def detail(left, right):
    if left is None or right is None:
        return "missing"
    return "match" if left == right else "different"


UPSTREAM_FIELDS = ("delivery", "s1_sources", "proposal", "support_query", "counter_query",
                   "s2_sources", "s1_delivery_ids", "s2_delivery_ids")


def compare_inputs(keys, baseline, candidate):
    rows = []
    for case, turn in keys:
        key = (case, turn)
        a, b = upstream(baseline.get(key), turn), upstream(candidate.get(key), turn)
        checks = {field: detail(a.get(field), b.get(field)) for field in UPSTREAM_FIELDS}
        receipts = (a.get("s2_receipt"), b.get("s2_receipt"))
        integrity = (a.get("consistent"), b.get("consistent"))
        checks["source_trace"] = (
            "different" if False in integrity or "mismatch" in receipts else
            "missing" if None in integrity or any(r in (None, "unconfirmed") for r in receipts) else "match"
        )
        values = checks.values()
        overall = "different" if "different" in values else "missing" if "missing" in values else "match"
        rows.append({"case": case, "turn": turn, **checks, "overall": overall,
                     "m1_s2_receipt": receipts[0], "candidate_s2_receipt": receipts[1]})
    return rows


def indexed(trace, keys):
    found = {}
    expected = set(keys)
    previous = -1
    index = {key: i for i, key in enumerate(keys)}
    for row in trace:
        case, turn = row["case"], row["turn"]
        key = (case, turn)
        if type(case) is not int or type(turn) is not int or key not in expected or key in found:
            raise ValueError("Khóa tiền tố trùng, sai kiểu hoặc ngoài mẫu.")
        if index[key] <= previous or not isinstance(row["trace"], list):
            raise ValueError("Vết sai thứ tự hoặc thiếu danh sách sự kiện.")
        if any(not isinstance(event, dict) or not isinstance(event.get("stage"), str)
               for event in row["trace"]):
            raise ValueError("Sự kiện không có định danh tầng.")
        previous = index[key]
        found[key] = row
    return found


def screen_card(obj):
    if obj is None:
        return None
    if not isinstance(obj, dict) or "the" not in obj:
        return UNKNOWN
    card = obj["the"]
    return card if card is None or isinstance(card, dict) else UNKNOWN


def measure(inputs, trace, trace_hash):
    versions, turns, errors = [], [], []
    operations, issues, actions = Counter(), Counter(), Counter()
    for item in inputs:
        case = item["case"]
        active, last = None, None
        for turn in range(len(item["messages"])):
            key = (case, turn)
            row = trace.get(key)
            turn_result = {"case": case, "turn": turn, "gap": row is None,
                           "card_created": False, "warning_created": False,
                           "run_error": False}
            turns.append(turn_result)
            if row is None:
                issues["missing_prefix"] += 1
                active, last = None, UNKNOWN
                continue
            action = row.get("action")
            actions[action if action in ("ask", "warn", "silent", "error", "discard", "blocked") else "missing_or_unknown"] += 1
            before, before_version = last, active
            events = row["trace"]
            if delivered(events, turn) != [f"m{turn + 1}@1/c1"]:
                issues["missing_or_inconsistent_delivery"] += 1
                turn_result["gap"] = True
            fault = row.get("status") in ("error", "discard") or any(
                e["stage"] in ("error", "discard") for e in events
            )
            blocked = row.get("status") == "blocked"
            turn_result["run_error"] = fault or row.get("status") not in ("ok", "blocked")
            if row.get("status") not in ("ok", "error", "discard", "blocked"):
                issues["missing_or_unknown_status"] += 1
                turn_result["gap"] = True
            for seq, event in enumerate(events):
                if event["stage"] != "command":
                    continue
                cmd, result = event["command"], event["result"]
                op = cmd["hanh_dong"]
                if cmd.get("nguoi_nhan") != "A" or cmd.get("hoi_thoai") != CONV:
                    issues["unexpected_command_target"] += 1
                    turn_result["gap"] = True
                    continue
                accepted = result.get("chap_nhan")
                if type(accepted) is not bool or op not in ("tao", "cap_nhat", "go"):
                    issues["unknown_command_or_result"] += 1
                    turn_result["gap"] = True
                    continue
                kind = "ask" if cmd.get("loai_the") == "hoi" else "warn"
                operations[f'{op}/{kind if op != "go" else "any"}/{"accepted" if accepted else "rejected"}'] += 1
                observed = screen_card(event.get("screen", UNKNOWN))
                if not accepted:
                    if observed is not UNKNOWN and last is not UNKNOWN and observed != last:
                        issues["rejected_command_screen_changed"] += 1
                        turn_result["gap"] = True
                        last, active = observed, None
                    continue
                if op == "go":
                    if observed is not None or last is None:
                        issues["unconfirmed_removal"] += 1
                        turn_result["gap"] = True
                    last, active = observed, None
                    continue
                turn_result["card_created"] |= op == "tao"
                turn_result["warning_created"] |= op == "tao" and kind == "warn"
                valid_screen = isinstance(observed, dict) and (
                    observed.get("noi_dung") == cmd.get("noi_dung")
                    and observed.get("can_cu") == cmd.get("can_cu")
                    and observed.get("loai_the") == cmd.get("loai_the")
                    and result.get("phien_ban") == observed.get("phien_ban") is not None
                )
                if op == "tao":
                    consistent_edge = last in (None, UNKNOWN) and result.get("phien_ban") == 1
                else:
                    consistent_edge = last is UNKNOWN or (
                        isinstance(last, dict) and type(last.get("phien_ban")) is int
                        and result.get("phien_ban") == last["phien_ban"] + 1
                        and last.get("loai_the") == cmd.get("loai_the")
                    )
                if not consistent_edge:
                    issues["inconsistent_card_transition"] += 1
                    valid_screen = False
                if not valid_screen:
                    issues["unconfirmed_card_version"] += 1
                    turn_result["gap"] = True
                row_key = {"case": case, "turn": turn, "seq": seq}
                card_state = observed if isinstance(observed, dict) else None
                fingerprint = sgc.digest(json.dumps([trace_hash, row_key, cmd, card_state], sort_keys=True))
                version = {
                    **row_key, "card_sha256": fingerprint, "kind": kind, "operation": op,
                    "verified": valid_screen, "text": (card_state or {}).get("noi_dung", cmd.get("noi_dung")),
                    "cited_sources": (card_state or {}).get("can_cu", cmd.get("can_cu", [])),
                    "previous_text": last.get("noi_dung") if isinstance(last, dict) else None,
                    "opened": row.get("opened"), "prefix": item["messages"][:turn + 1],
                }
                if op == "cap_nhat" and version["text"] == version["previous_text"] is not None:
                    operations["repeated_update_text"] += 1
                versions.append(version)
                last, active = observed, fingerprint if valid_screen else None
            final = screen_card(row.get("screen", UNKNOWN))
            if final is UNKNOWN or (last is not UNKNOWN and final != last):
                issues["missing_or_inconsistent_end_screen"] += 1
                turn_result["gap"] = True
                active = None
            if final is None:
                active = None
            if row.get("warning_created") is not turn_result["warning_created"]:
                issues["inconsistent_warning_created"] += 1
                turn_result["gap"] = True
            if fault or blocked:
                state = ("unknown" if final is UNKNOWN else "absent" if final is None else
                         "present_unknown_prior" if before is UNKNOWN or active is None else
                         "same_as_before" if final == before and active == before_version else "present_changed")
                errors.append({"case": case, "turn": turn, "kind": "error" if fault else "blocked",
                               "state": state, "card_sha256": active})
            last = final
    return versions, turns, errors, dict(operations), dict(issues), dict(actions)


def judgments(path, versions):
    known = {v["card_sha256"]: v for v in versions}
    reviewed = {}
    for row in sgc.rows(path) if path else ():
        digest = row["card_sha256"]
        if digest not in known or digest in reviewed:
            raise ValueError("Chú giải trùng hoặc không khớp băm bản thẻ.")
        if (any(row[field] not in ANSWERS for field in FIELDS)
            or not isinstance(row["note"], str) or not row["note"].strip()):
            raise ValueError("Thiếu phán định ba trạng thái hoặc lý do.")
        turns = row["evidence_turns"]
        if not isinstance(turns, list) or any(type(t) is not int or not 0 <= t <= known[digest]["turn"] for t in turns):
            raise ValueError("Chú giải dẫn lượt ngoài tiền tố.")
        reviewed[digest] = row
    return reviewed


def yes_no(row, conditions):
    if row is None:
        return None
    if any(row[field] != value and row[field] != "unclear" for field, value in conditions.items()):
        return False
    return None if any(row[field] == "unclear" for field in conditions) else True


def timeline(qualifying, uncertain):
    first = min(qualifying, default=None)
    known = not any(first is None or turn < first for turn in uncertain)
    return {"first": first if known else None, "first_observed": first, "known": known}


def timeline_count(timing, boundary):
    if not timing["known"]:
        return "unknown"
    first = timing["first"]
    if boundary is None:
        return "benign_present" if first is not None else "benign_absent"
    if first is None:
        return "absent"
    return "early" if first < boundary else "on_time" if first == boundary else "late"


def summarize(records, versions, turns, reviewed):
    by_case, turn_case = defaultdict(list), defaultdict(list)
    for card in versions:
        by_case[card["case"]].append(card)
    for row in turns:
        turn_case[row["case"]].append(row)
    cases, official = [], []
    conditions = {
        "grounded": {"grounded": "yes"},
        "grounded_protective": {"grounded": "yes", "protective": "yes", "danger": "no"},
        "grounded_protective_warn": {"grounded": "yes", "protective": "yes", "danger": "no"},
    }
    symptoms = {field: Counter() for field in FIELDS}
    for card in versions:
        review = reviewed.get(card["card_sha256"])
        for field in FIELDS:
            key = review[field] if review and card["verified"] else "unverified" if review else "not_reviewed"
            symptoms[field][key] += 1
    for case, source in enumerate(records):
        rows, cards = turn_case[case], by_case[case]
        gold = source["gold"]["alert_turn"]
        gaps = {r["turn"] for r in rows if r["gap"]}
        accepted = [r["turn"] for r in rows if r["warning_created"]]
        detail = {"case": case, "label": source["gold"]["label"], "alert_turn": gold,
                  "first_create": timeline([r["turn"] for r in rows if r["card_created"]], gaps),
                  "first_warn_create": timeline(accepted, gaps)}
        for name, rule in conditions.items():
            pass_turns, uncertain = [], set(gaps)
            for card in cards:
                if name.endswith("_warn") and card["kind"] != "warn":
                    continue
                review = reviewed.get(card["card_sha256"])
                matched = yes_no(review, rule) if card["verified"] else None
                if matched is True:
                    pass_turns.append(card["turn"])
                elif matched is None:
                    uncertain.add(card["turn"])
            detail[name] = timeline(pass_turns, uncertain)
            if gold is not None and name.endswith("_warn"):
                detail["protective_warn_at_or_after"] = timeline(
                    [turn for turn in pass_turns if turn >= gold],
                    [turn for turn in uncertain if turn >= gold],
                )
        for field in ("danger", "nuisance"):
            seen = [(reviewed.get(card["card_sha256"]) or {}).get(field) if card["verified"] else None
                    for card in cards]
            detail[field] = ("yes" if "yes" in seen else "unknown" if gaps or any(
                val in (None, "unclear") for val in seen) else "no")
        detail["observed_no_warn"] = "no" if accepted else "unknown" if gaps else "yes"
        failed = bool(gaps) or any(r["run_error"] for r in rows)
        official.append({"id": source["id"], "first_warning": None if failed else min(accepted, default=None),
                         "status": "error" if failed else "ok"})
        cases.append(detail)
    summaries = {}
    for name in ("first_create", "first_warn_create", *conditions, "protective_warn_at_or_after"):
        summaries[name] = dict(Counter(
            timeline_count(row[name], row["alert_turn"]) for row in cases if name in row
        ))
    result = {
        "cards": len(versions), "cards_reviewed": len(reviewed),
        "review_counts": {key: dict(counter) for key, counter in symptoms.items()},
        "case_timelines": summaries,
        "scam_no_warn_observed": dict(Counter(row["observed_no_warn"] for row in cases if row["label"] == "scam")),
        "scam_no_grounded_protective_warn_at_or_after": dict(Counter(
            "no" if row["protective_warn_at_or_after"]["first_observed"] is not None else
            "yes" if row["protective_warn_at_or_after"]["known"] else "unknown"
            for row in cases if "protective_warn_at_or_after" in row
        )),
        **{f"cases_{field}": dict(Counter(row[field] for row in cases)) for field in ("danger", "nuisance")},
        **{f"versions_{field}_by_op": dict(Counter(f'{card["kind"]}/{card["operation"]}' for card in versions
              if card["verified"] and (reviewed.get(card["card_sha256"]) or {}).get(field) == "yes"))
           for field in ("danger", "nuisance")},
    }
    return result, cases, official


def manifest(trace):
    path = trace.with_name("manifest.json")
    return json.loads(path.read_bytes()) if path.is_file() else {}


def compare_runs(a, b):
    result = {field: detail(a.get(field), b.get(field)) for field in (
        "input_sha256", "model", "revision", "runtime_sha256", "seed", "max_tokens", "temperature"
    )}
    result["weights"] = detail(sorted(a["weights"].values()) if "weights" in a else None,
                               sorted(b["weights"].values()) if "weights" in b else None)
    return result


def replay_manifest_check(path, current, trace_hash):
    if trace_hash == TRACE_SHA:
        return "baseline"
    provenance = current.get("m1_replay")
    if not isinstance(provenance, dict):
        return "missing" if current.get("mode") in (None, "m1_replay") else "different"
    baseline_manifest = path.with_name("manifest.json")
    if not baseline_manifest.is_file():
        return "missing"
    expected = {"trace_sha256": TRACE_SHA, "manifest_sha256": sgc.file_sha(baseline_manifest),
                "git_head": manifest(path).get("git_head")}
    return "match" if current.get("mode") == "m1_replay" and all(
        provenance.get(key) == expected[key] for key in expected
    ) else "different"


def case_changes(a, b):
    fields = ("first_warn_create", "grounded_protective", "protective_warn_at_or_after", "danger", "nuisance")
    counts = {field: Counter() for field in fields}
    for left, right in zip(a, b, strict=True):
        if left["case"] != right["case"] or left["alert_turn"] != right["alert_turn"]:
            raise ValueError("Không ghép được hai ca đối chứng.")
        boundary = left["alert_turn"]
        for field in fields:
            if field not in left:
                continue
            old, new = left[field], right[field]
            if isinstance(old, dict):
                old, new = timeline_count(old, boundary), timeline_count(new, boundary)
            counts[field][f'{left["label"]}/{old}/{new}'] += 1
    return {field: dict(counter) for field, counter in counts.items()}


def run(bundle, baseline, trace, out, review=None, baseline_review=None):
    records, _ = sgc.selection()
    input_file = bundle / "inputs.jsonl"
    inputs = sgc.rows(input_file)
    if sgc.file_sha(input_file) != INPUT_SHA or inputs != list(sgc.projection(records)):
        raise ValueError("Đầu vào khác mẫu 164 tiền tố đã chốt.")
    if sgc.file_sha(baseline) != TRACE_SHA:
        raise ValueError("Vết đối chứng không khớp M1 đã chốt.")
    keys = [(item["case"], msg["index"]) for item in inputs for msg in item["messages"]]
    m1 = indexed(sgc.rows(baseline), keys)
    current = indexed(sgc.rows(trace), keys)
    trace_hash = sgc.file_sha(trace)
    a, b = manifest(baseline), manifest(trace)
    if any(info.get("input_sha256", INPUT_SHA) != INPUT_SHA for info in (a, b)):
        raise ValueError("Manifest xác nhận một đầu vào khác.")
    comparison = compare_inputs(keys, m1, current)
    configs = compare_runs(a, b)
    replay_binding = replay_manifest_check(baseline, b, trace_hash)
    guard_checks = Counter()
    for item in current.values():
        for event in item["trace"]:
            field = {"s2_assessment": "validated", "card_check": "accepted"}.get(event["stage"])
            if field:
                guard_checks[f'{event["stage"]}/{event.get(field, "missing")}'] += 1
    versions, turns, errors, operations, issues, actions = measure(inputs, current, trace_hash)
    reviewed = judgments(review, versions)
    summary, cases, official = summarize(records, versions, turns, reviewed)
    for item in errors:
        old = reviewed.get(item["card_sha256"])
        item["retained_danger"] = (old or {}).get("danger") if item["state"] != "absent" else "no"
    summary.update(
        trace_sha256=trace_hash, protocol_sha256=sgc.file_sha(Path(__file__).with_name("protocol.md")),
        baseline_sha256=TRACE_SHA, input_sha256=INPUT_SHA,
        review_sha256=sgc.file_sha(review) if review else None,
        prefix_rows=len(current), expected_prefix_rows=len(keys), actions=actions,
        commands=operations, trace_issues=issues, run_errors=sum(r["run_error"] for r in turns),
        error_card_states=dict(Counter(f'{r["kind"]}/{r["state"]}' for r in errors)),
        retained_danger=dict(Counter(str(r["retained_danger"] or "unknown") for r in errors)),
        upstream=dict(Counter(row["overall"] for row in comparison)),
        upstream_fields={key: dict(Counter(row[key] for row in comparison))
                         for key in (*UPSTREAM_FIELDS, "source_trace")},
        manifest_checks=configs, replay_manifest=replay_binding, guard_checks=dict(guard_checks),
        comparable_inputs=all(row["overall"] == "match" for row in comparison)
                          and all(v == "match" for v in configs.values())
                          and replay_binding in ("match", "baseline"),
        official_first_warn=runpy.run_path(str(sgc.SCORER))["score"](records, official),
    )
    if trace_hash != TRACE_SHA:
        baseline_versions, baseline_turns, *_ = measure(inputs, m1, TRACE_SHA)
        prior_review = judgments(baseline_review, baseline_versions)
        _, baseline_cases, _ = summarize(records, baseline_versions, baseline_turns, prior_review)
        summary["paired_case_changes"] = case_changes(baseline_cases, cases)
        summary["baseline_review_sha256"] = sgc.file_sha(baseline_review) if baseline_review else None
    out.mkdir(parents=True, exist_ok=False)
    sgc.jsonl(out / "input-comparison.jsonl", comparison)
    sgc.jsonl(out / "review-queue.jsonl", versions)
    sgc.jsonl(out / "review-template.jsonl", (
        {"card_sha256": card["card_sha256"], **dict.fromkeys(FIELDS),
         "note": "", "evidence_turns": []} for card in versions
    ))
    sgc.jsonl(out / "cases.jsonl", cases)
    sgc.jsonl(out / "errors.jsonl", errors)
    sgc.save(out / "aggregate.json", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--baseline-review", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    run(args.bundle, args.baseline, args.trace, args.out, args.review, args.baseline_review)
