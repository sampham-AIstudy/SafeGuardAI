"""Score observed exposure and outcomes under the originally assigned branch."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from experiments.exp001.scoring import Reference, score
from experiments.exp003.loop import BRANCHES, REACTIONS, OutcomeTrace, Trace
from simulator.replay import DisplayChange


STEPS = ("candidate", "request", "accepted", "displayed", "seen")
OUTCOMES = ("0", "1", "?")


@dataclass(frozen=True)
class Labels:
    source: tuple[Reference, ...]
    observed: tuple[Reference, ...]

    def __post_init__(self):
        for rows in (self.source, self.observed):
            if not rows or rows[0].tick != 0 or any(a.tick >= b.tick for a, b in zip(rows, rows[1:])):
                raise ValueError("label timelines must start at zero and increase strictly")
            if any(row.state == "supported" and not row.basis for row in rows):
                raise ValueError("supported labels require versioned evidence")


def reference_at(rows: tuple[Reference, ...], tick: int) -> Reference:
    return next(row for row in reversed(rows) if row.tick <= tick)


def lifecycle(trace: Trace, labels: Labels) -> dict:
    # The platform's actual visibility starts at display, not at acceptance.
    visible = [] if trace.display_tick is None else [(trace.display_tick, None)]
    updates = tuple(DisplayChange(item.tick, "update", item.basis, True) for item in trace.warning_updates)
    metrics = score(list(labels.source), list(labels.observed), trace.horizon_tick, visible, updates=updates)
    return {key: metrics[key] for key in ("false_warning_visible_ticks", "expected_updates", "missed_updates")}


def outcome_status(outcome: OutcomeTrace, start: int, end: int) -> str:
    if not start <= outcome.follow_until <= end:
        raise ValueError("invalid outcome follow-up cutoff")
    if outcome.tick is not None:
        if not start <= outcome.tick < min(end, outcome.follow_until):
            raise ValueError("recorded outcome falls outside observed window")
        return "1"
    return "0" if outcome.follow_until == end else "?"


def measure(trace: Trace, labels: Labels) -> dict:
    candidate = trace.candidate
    seen_tick = trace.seen_tick
    display_tick = trace.display_tick
    start, end = trace.decision_tick, trace.horizon_tick
    status = outcome_status(trace.outcome, start, end)
    before = reference_at(labels.observed, start)
    opportunity = before.state == "supported"
    candidate_correct = opportunity and candidate is not None and set(candidate.basis) == set(before.basis)
    on_time_display = display_tick is not None and display_tick <= trace.deadline_tick
    on_time_seen = seen_tick is not None and seen_tick <= trace.deadline_tick
    reference = reference_at(labels.source, display_tick) if display_tick is not None else None
    correct_display = bool(
        opportunity and on_time_display and candidate and reference
        and reference.state == "supported" and set(reference.basis) == set(candidate.basis)
    )
    reaction = trace.reaction
    harm_tick = trace.outcome.tick if trace.outcome.kind == "harm" else None
    before_harm = reaction is not None and (
        reaction.tick <= harm_tick if harm_tick is not None else reaction.tick < trace.outcome.follow_until
    )
    correct_acceptance = bool(
        candidate_correct and correct_display and trace.accept_tick is not None and on_time_seen
        and reaction is not None and reaction.kind in {"stop", "check"} and before_harm
    )
    capped = (trace.outcome.tick - start if status == "1"
              else end - start if status == "0" else None)
    return {
        "candidate": candidate is not None, "request": trace.request_tick is not None,
        "accepted": trace.accept_tick is not None, "displayed": display_tick is not None, "seen": seen_tick is not None,
        "display_ticks": end - display_tick if display_tick is not None else 0,
        "reaction": reaction.kind if reaction is not None else None,
        "opportunity": opportunity, "candidate_correct": candidate_correct,
        "display_on_time": on_time_display, "seen_on_time": on_time_seen,
        "correct_on_time_display": correct_display, "correct_acceptance": correct_acceptance,
        "outcome": status, "outcome_tick": trace.outcome.tick, "capped_time": capped,
        **lifecycle(trace, labels),
    }


def exact(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def bounds(known: int, unknown: int, sample: int) -> tuple[Fraction, Fraction] | None:
    if min(known, unknown, sample) < 0 or known + unknown > sample:
        raise ValueError("outcome counts exceed the assigned sample")
    return (Fraction(known, sample), Fraction(known + unknown, sample)) if sample else None


def difference(
    hidden: tuple[Fraction, Fraction] | None, shown: tuple[Fraction, Fraction] | None,
) -> tuple[Fraction, Fraction] | None:
    if hidden is None or shown is None:
        return None
    return shown[0] - hidden[1], shown[1] - hidden[0]


def rate(rows: list[dict]) -> dict:
    known = sum(row["outcome"] == "1" for row in rows)
    unknown = sum(row["outcome"] == "?" for row in rows)
    size = len(rows)
    return {"known": known, "unknown": unknown, "assigned": size,
            "bounds": [[known, size], [known + unknown, size]] if size else None}


def exposure(rows: list[dict]) -> dict:
    opportunities = sum(row["opportunity"] for row in rows)
    summary = {step: [sum(row[step] for row in rows), len(rows)] for step in STEPS}
    summary["reactions"] = {r: [sum(row["reaction"] == r for row in rows), len(rows)] for r in REACTIONS}
    for metric in ("candidate_correct", "correct_on_time_display", "correct_acceptance"):
        summary[metric] = [sum(row[metric] for row in rows), opportunities]
    for metric in ("display_on_time", "seen_on_time"):
        summary[metric] = [sum(row[metric] for row in rows), len(rows)]
    for metric in ("display_ticks", "false_warning_visible_ticks", "expected_updates", "missed_updates"):
        summary[metric] = sum(row[metric] for row in rows)
    summary["false_warning_cases"] = [sum(row["false_warning_visible_ticks"] > 0 for row in rows), len(rows)]
    return summary


def paired_outcomes(pairs: list[dict]) -> dict:
    rows = {branch: [pair[branch] for pair in pairs] for branch in BRANCHES}
    statuses = {f"{left},{right}": 0 for left, right in product(OUTCOMES, repeat=2)}
    for pair in pairs:
        key = ",".join(pair[name]["outcome"] for name in BRANCHES)
        statuses[key] += 1
    rates = {branch: rate(rows[branch]) for branch in BRANCHES}
    shadow, display = (bounds(item["known"], item["unknown"], item["assigned"]) for item in rates.values())
    delta = difference(shadow, display)
    count = len(pairs)
    return {"rates": rates, "difference": [[int(point * count), count] for point in delta] if delta else None,
            "pairs": {key: value for key, value in statuses.items() if value}}


def paired_times(pairs: list[dict]) -> dict:
    known = [pair for pair in pairs if all(pair[name]["capped_time"] is not None for name in BRANCHES)]
    completed = [pair for pair in known if all(pair[name]["outcome"] == "1" for name in BRANCHES)]

    def means(rows):
        if not rows:
            return {**dict.fromkeys(BRANCHES), "difference": None, "pairs": 0}
        shadow, display = (Fraction(sum(row[name]["capped_time"] for row in rows), len(rows)) for name in BRANCHES)
        return {"shadow": exact(shadow), "display": exact(display), "difference": exact(display - shadow),
                "pairs": len(rows)}

    return {"capped": means(known), "excluded_unknown_pairs": len(pairs) - len(known),
            "both_completed": means(completed)}


def summarize(rows: list[dict]) -> dict:
    by_kind = {kind: [row["branches"] for row in rows if row["kind"] == kind]
               for kind in ("harm", "legitimate")}
    groups = {"all": [row["branches"] for row in rows], **by_kind}
    return {
        "exposure": {group: {branch: exposure([pair[branch] for pair in pairs]) for branch in BRANCHES}
                     for group, pairs in groups.items()},
        "harm": paired_outcomes(by_kind["harm"]),
        "legitimate": paired_outcomes(by_kind["legitimate"]),
        "legitimate_time": paired_times(by_kind["legitimate"]),
    }
