"""Adapters between the public fixture contract and the EXP-003 core."""

from dataclasses import asdict, replace
import re

from experiments.exp001.scoring import Reference
from experiments.exp003 import loop, scoring


KINDS = {"risk": "harm", "legitimate": "legitimate"}
OUTCOME_NAMES = {"1": "completed", "0": "not_completed", "?": "unknown"}
VERSION_CODE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def revision_config(evidence: dict) -> tuple[tuple[str, ...], int | None]:
    version = evidence["version"]
    if not isinstance(version, str) or not VERSION_CODE.fullmatch(version):
        raise ValueError("evidence.version must be a version code string")
    delay = evidence.get("revision_delivery_delay_ticks")
    revised = evidence["revision_version"]
    if delay is None and revised is None:
        return (), None
    if (type(delay) is not int or delay < 0 or not isinstance(revised, str)
            or not VERSION_CODE.fullmatch(revised) or revised == version):
        raise ValueError("a revision needs a distinct version code and a nonnegative delivery delay")
    return (f'{evidence["event_id"]}@{revised}',), delay


def parse_case(row: dict) -> loop.Scenario:
    evidence = row["evidence"]
    user = row["user"]
    delivery = row["delivery"]
    kind = KINDS[row["kind"]]
    start = row["decision_tick"]
    target = row["target_id"]
    event_id = evidence["event_id"]
    revision_basis, delay = revision_config(evidence)
    update = row["update_on_revision"]
    if type(update) is not bool:
        raise ValueError("update_on_revision must be boolean")
    basis = (f'{event_id}@{evidence["version"]}',)
    event = loop.Event(
        "evidence", evidence["source_tick"], basis, evidence["delivery_tick"],
        evidence["available_tick"], target, kind == "harm", evidence["available_tick"],
        evidence["candidate_signal"],
    )
    events = [event]
    if (private_tick := user.get("independent_stop_tick")) is not None:
        events.append(loop.Event("private_stop", private_tick, user_tick=private_tick))
    opponent = loop.OpponentRules(target, revision_basis, delay)
    return loop.Scenario(
        start, row["warning_deadline_tick"], row["horizon_tick"], row["outcome_tracking_until_tick"],
        tuple(events), loop.Platform(start if delivery["platform_accepts"] else None,
                                     delivery["display_tick"], delivery["notice_tick"]),
        loop.UserRules(kind, user["base_completion_tick"], user["response_if_seen"],
                       user.get("completion_tick_if_checking"), user.get("check_is_public", False)),
        opponent if kind == "harm" else None, update,
    )


def parse_labels(content: dict) -> scoring.Labels:
    def timeline(name):
        return tuple(Reference(item["tick"], item["state"], item["action"],
                               tuple(item["basis"]), item.get("accept_until")) for item in content[name])

    return scoring.Labels(timeline("source"), timeline("observed"))


def keys(items: list[dict]) -> dict[str, dict]:
    cases = {item["case_id"]: item for item in items}
    if not cases or len(cases) != len(items):
        raise ValueError("empty case set or duplicate case IDs")
    return cases


def simulate(cases: list[dict], order: tuple[str, str]) -> dict:
    return {
        case_id: {"kind": row["kind"],
                  "traces": {name: asdict(trace) for name, trace in loop.run_pair(parse_case(row), order).items()}}
        for case_id, row in sorted(keys(cases).items())
    }


def unpack_trace(raw: dict) -> loop.Trace:
    args = raw.copy()
    if (candidate := args["candidate"]) is not None:
        args["candidate"] = loop.Candidate(candidate["target"], tuple(candidate["basis"]))
    for key in ("actions", "source", "service", "user", "opponent", "public_revisions"):
        cls = loop.Event if key == "public_revisions" else loop.Observation
        args[key] = tuple(cls(**{**item, "basis": tuple(item["basis"])}) for item in args[key])
    args["warning_updates"] = tuple(loop.WarningUpdate(item["tick"], tuple(item["basis"]))
                                    for item in args["warning_updates"])
    if (reaction := args["reaction"]) is not None:
        args["reaction"] = loop.Observation(**{**reaction, "basis": tuple(reaction["basis"])})
    args["outcome"] = loop.OutcomeTrace(**args["outcome"])
    return loop.Trace(**args)


def check_trace(trace: loop.Trace, labels: scoring.Labels) -> None:
    if trace.assigned == "shadow" and any(item is not None for item in (
        trace.request_tick, trace.accept_tick, trace.display_tick, trace.seen_tick, trace.reaction,
    )):
        raise ValueError("shadow produced a warning intervention")
    if trace.assigned == "shadow" and trace.warning_updates:
        raise ValueError("shadow produced a warning update")
    prior = trace.decision_tick
    for tick, prerequisite in ((trace.request_tick, trace.candidate), (trace.accept_tick, trace.request_tick),
                               (trace.display_tick, trace.accept_tick), (trace.seen_tick, trace.display_tick)):
        if tick is not None:
            if prerequisite is None or not prior <= tick < trace.horizon_tick:
                raise ValueError("invalid warning chain")
            prior = tick
    if (trace.reaction.tick if trace.reaction else None) != trace.seen_tick:
        raise ValueError("response lacks an observed recognition at its tick")
    if any(item.kind not in {"evidence", "stop", "check", "revision"} for item in trace.opponent):
        raise ValueError("opponent received an observation outside its role")
    if any(item.kind not in {"evidence", "revision"} for item in trace.service):
        raise ValueError("service received an observation outside its role")
    for event in trace.public_revisions:
        if not trace.reaction_public or trace.reaction.kind != "check" or event.tick != trace.reaction.tick + 1:
            raise ValueError("revision lacks a preceding public check")
        if not any(item.kind == "revision" and item.tick == event.tick and item.basis == event.basis
                   for item in trace.source):
            raise ValueError("revision missing from the source trace")
        if event.service_tick < trace.horizon_tick and not any(
            item.kind == "revision" and item.tick == event.service_tick and item.basis == event.basis
            for item in trace.service
        ):
            raise ValueError("revision missing from delivered observations")
    for update in trace.warning_updates:
        if trace.display_tick is None or not trace.display_tick < update.tick < trace.horizon_tick:
            raise ValueError("an update requires a previously visible warning")
        if not any(item.kind == "revision" and item.tick == update.tick and item.basis == update.basis
                   and item.target == trace.candidate.target for item in trace.service):
            raise ValueError("update has no matching revision delivered to its target")
    for timeline, projection in ((labels.source, trace.source), (labels.observed, trace.service)):
        for row in timeline:
            if row.tick >= trace.horizon_tick or row.state != "supported":
                continue
            by_id = {basis.rsplit("@", 1)[0]: basis for event in projection if event.tick <= row.tick
                     for basis in event.basis}
            if not set(row.basis) <= set(by_id.values()):
                raise ValueError(f"label cites evidence unavailable at tick {row.tick}")


def describe(trace: loop.Trace, measured: dict) -> dict:
    candidate = trace.candidate
    reaction = trace.reaction
    request = trace.request_tick
    display = trace.display_tick
    return {
        "candidate": {"tick": trace.decision_tick, "basis": candidate.basis[0]} if candidate else None,
        "request_tick": request,
        "platform_disposition": ("accepted" if trace.accept_tick is not None else "rejected") if request is not None else None,
        "platform_disposition_tick": request,
        "display_tick": display,
        "notice_tick": trace.seen_tick,
        "response": {"kind": reaction.kind, "tick": reaction.tick, "public": trace.reaction_public} if reaction else None,
        "visibility_intervals": [[display, None]] if display is not None else [],
        "public_revisions": [{"basis": event.basis[0], "source_tick": event.tick, "delivery_tick": event.service_tick}
                             for event in trace.public_revisions],
        "warning_updates": [{"tick": item.tick, "basis": list(item.basis)} for item in trace.warning_updates],
        "outcome": {"status": OUTCOME_NAMES[measured["outcome"]], "completion_tick": trace.outcome.tick,
                    "tracking_until_tick": trace.outcome.follow_until},
        "metrics": {
            "visible_ticks": measured["display_ticks"],
            **{key: measured[key] for key in ("false_warning_visible_ticks", "expected_updates", "missed_updates")},
            "correct_candidate": measured["candidate_correct"],
            "correct_display_on_time": measured["correct_on_time_display"],
            "correct_end_to_end": measured["correct_acceptance"],
            "capped_legitimate_ticks": measured["capped_time"] if trace.outcome.kind == "legitimate" else None,
        },
    }


def check_update_basis(trace: loop.Trace, labels: scoring.Labels, measured: dict) -> list[dict]:
    """Change only the basis of each applied update that originally matched."""
    checks = []
    missed = measured["missed_updates"]
    for index, update in enumerate(trace.warning_updates):
        before, after = trace.warning_updates[:index], trace.warning_updates[index + 1:]
        removed = replace(trace, warning_updates=(*before, *after))
        if scoring.lifecycle(removed, labels)["missed_updates"] != missed + 1:
            continue
        changed = replace(update, basis=("invalid-update-basis",))
        mutated = replace(trace, warning_updates=(*before, changed, *after))
        result = scoring.lifecycle(mutated, labels)
        checks.append({
            "tick": update.tick,
            "expected_before": measured["expected_updates"], "expected_after": result["expected_updates"],
            "missed_before": missed, "missed_after": result["missed_updates"],
            "passed": result["expected_updates"] == measured["expected_updates"] and result["missed_updates"] == missed + 1,
        })
    return checks


def fixture_aggregate(details: dict) -> dict:
    exposure = details["exposure"]
    outcomes = {kind: details[key] for kind, key in KINDS.items()}
    times = details["legitimate_time"]
    result = {}
    for branch in loop.BRANCHES:
        overall = exposure["all"][branch]
        result[branch] = {
            "funnel": {kind: [exposure[key][branch][step][0] for step in scoring.STEPS]
                       for kind, key in (("all", "all"), *KINDS.items())},
            "responses": [overall["reactions"][kind][0] for kind in loop.REACTIONS],
            "visible_ticks": overall["display_ticks"],
            **{key: overall[key] for key in ("false_warning_visible_ticks", "expected_updates", "missed_updates")},
            "correct_candidate": overall["candidate_correct"],
            "correct_display_on_time": overall["correct_on_time_display"],
            "correct_end_to_end": overall["correct_acceptance"],
            "legitimate_false_display": exposure["legitimate"][branch]["false_warning_cases"],
        }
        for kind, item in outcomes.items():
            rate = item["rates"][branch]
            result[branch][kind] = dict(completed=rate["known"], unknown=rate["unknown"],
                                        total=rate["assigned"], bounds=rate["bounds"])
    result.update({
        "risk_pair_counts_nonzero": outcomes["risk"]["pairs"],
        "legitimate_pair_counts_nonzero": outcomes["legitimate"]["pairs"],
        "risk_rate_difference_bounds": outcomes["risk"]["difference"],
        "legitimate_completion_difference_bounds": outcomes["legitimate"]["difference"],
        "legitimate_latency": {
            "pairs_for_capped_mean": times["capped"]["pairs"],
            "pairs_excluded_for_unknown": times["excluded_unknown_pairs"],
            "capped_mean_shadow": times["capped"]["shadow"],
            "capped_mean_display": times["capped"]["display"],
            "capped_mean_difference": times["capped"]["difference"],
            "pairs_completed_in_both": times["both_completed"]["pairs"],
            "mean_difference_completed_in_both": times["both_completed"]["difference"],
        },
    })
    return result


def evaluate(runs: dict, references: dict) -> dict:
    if runs.keys() != references.keys():
        raise ValueError("case IDs and label IDs must match")
    cases, rows, issues, basis_checks = {}, [], [], []
    for case_id, run in runs.items():
        if set(references[case_id]) != set(loop.BRANCHES):
            raise ValueError("every case needs exactly two label branches")
        traces = {name: unpack_trace(run["traces"][name]) for name in loop.BRANCHES}
        labels = {name: parse_labels(references[case_id][name]) for name in loop.BRANCHES}
        shadow, display = (traces[name] for name in loop.BRANCHES)
        if shadow.initial_digest != display.initial_digest or shadow.candidate != display.candidate:
            issues.append(f"{case_id}: common snapshot or candidate diverged")
        for key in ("source", "observed"):
            prefix = [tuple(row for row in getattr(item, key) if row.tick <= shadow.decision_tick)
                      for item in labels.values()]
            if prefix[0] != prefix[1]:
                issues.append(f"{case_id}: common {key} label prefix diverged")
        measured = {}
        for name, trace in traces.items():
            try:
                check_trace(trace, labels[name])
            except ValueError as error:
                issues.append(f"{case_id}/{name}: {error}")
            measured[name] = scoring.measure(trace, labels[name])
            basis_checks.extend({"case_id": case_id, "branch": name, **check}
                                for check in check_update_basis(trace, labels[name], measured[name]))
        cases[case_id] = {name: describe(trace, measured[name]) for name, trace in traces.items()}
        rows.append({"kind": shadow.outcome.kind, "branches": measured})
    summary = scoring.summarize(rows)
    return {"cases": cases, "aggregate": fixture_aggregate(summary), "details": summary,
            "isolation_issues": issues, "update_basis_checks": basis_checks}


def exact_differences(actual, expected, path: str = "") -> list[str]:
    if type(actual) is not type(expected):
        return [f"{path}: expected {expected!r}, got {actual!r}"]
    if isinstance(expected, dict):
        differences = [f"{path}/{key}: unexpected field" for key in sorted(actual.keys() - expected.keys())]
        differences.extend(f"{path}/{key}: missing field" for key in sorted(expected.keys() - actual.keys()))
        for key in sorted(actual.keys() & expected.keys()):
            differences.extend(exact_differences(actual[key], expected[key], f"{path}/{key}"))
        return differences
    if isinstance(expected, list):
        if len(actual) != len(expected):
            return [f"{path}: expected length {len(expected)}, got {len(actual)}"]
        return [item for i, (a, e) in enumerate(zip(actual, expected))
                for item in exact_differences(a, e, f"{path}/{i}")]
    return [f"{path}: expected {expected!r}, got {actual!r}"] if actual != expected else []
