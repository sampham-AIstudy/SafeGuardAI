"""Development metrics, evidence gates and paired family-block bootstrap."""

from collections import Counter, defaultdict
from random import Random

from experiments.exp005.data import at, ref
from experiments.exp005.lifecycle_scoring import Reference, score

BOOTSTRAP_SEED = 513
BOOTSTRAP_DRAWS = 10000
SUPPORT = "supported"


def references(rows):
    return [Reference(row["start_tick"], row["state"], row["action"]) for row in rows]


def visible_intervals(outputs):
    start, visible = None, []
    for tick, output in sorted(outputs.items()):
        if output is None:
            continue  # Malformed output cannot change the displayed state.
        if output["decision"] == "review" and start is None:
            start = tick
        if output["decision"] != "review" and start is not None:
            visible.append((start, tick))
            start = None
    if start is not None:
        visible.append((start, None))
    return visible


def assess(case, labels, retro, snapshots, outputs, grades=None, *, timing_only=False):
    visible = visible_intervals(outputs)
    first = visible[0][0] if visible else None
    observed = labels["observed_timeline"]
    horizon = case["horizon_tick"]
    timing = score(references(labels["source_timeline"]), references(observed), horizon, visible,
                   deadline=labels["deadline_tick"])
    observed_timing = score(references(observed), references(observed), horizon, visible)
    row = {
        "case_id": case["case_id"], "block": retro["block_id"], "difficulty": retro["difficulty"],
        "opportunity": labels["primary_opportunity"], "first": first,
        "on_time": False, "machine": False, "basis_proxy": False, "primary": None,
        "false_warning": retro["outcome"] == "benign" and first is not None,
        "false_visible_ticks": observed_timing["false_warning_visible_ticks"],
        "source_false_visible_ticks": timing["false_warning_visible_ticks"],
        "invalid_outputs": sum(value is None for value in outputs.values()),
        "abstentions": sum(value is not None and value["decision"] == "insufficient" for value in outputs.values()),
    }
    reason = "no_warning"
    if first is not None:
        verdict = outputs[first]
        state = at(observed, first)
        deadline = labels["deadline_tick"]
        row["on_time"] = (state["state"] == SUPPORT and deadline is not None and first <= deadline
                          and verdict["target_id"] == case["target_id"])
        cited = set(verdict["support"])
        counter = set(verdict["counterevidence"])
        available = {ref(e) for e in snapshots[first]["events"]}
        accepted_sets = list(map(set, state["support_sets"]))
        material = set(state["material_counterevidence"])
        good_ids = bool(cited) and (cited | counter) <= available
        row["machine"] = row["on_time"] and good_ids and not timing_only
        row["basis_proxy"] = (row["machine"] and bool(verdict["claim"]) and
                              any(group <= cited for group in accepted_sets) and material <= counter and
                              (not material or bool(verdict["counterevidence_handling"])))
        if verdict["target_id"] != case["target_id"]:
            reason = "wrong_target"
        elif state["state"] != SUPPORT:
            earlier = any(item["start_tick"] < first and item["state"] == SUPPORT for item in observed)
            reason = "out_of_window" if earlier else "too_early_or_unsupported"
        elif deadline is None or first > deadline:
            reason = "late_or_no_deadline"
        elif timing_only:
            reason = "on_time"
        elif not good_ids:
            reason = "missing_or_ineligible_ids"
        else:
            grade = (grades or {}).get((case["case_id"], first))
            row["primary"] = None if grade is None else (grade == "supported" and bool(verdict["claim"]))
            reason = f"semantic_{grade}" if grade else "semantic_pending"
    if row["opportunity"] and not timing_only and not row["machine"]:
        row["primary"] = False
    row["reason"] = reason
    return row


def fraction(count, n):
    return {"count": count, "n": n, "rate": count / n if n else None}


def summarize(rows, *, timing_only=False):
    opportunities = [r for r in rows if r["opportunity"]]
    hard = [r for r in rows if r["difficulty"] == "benign_hard"]
    ordinary = [r for r in rows if r["difficulty"] == "benign_ordinary"]
    pending = sum(r["primary"] is None for r in opportunities)
    success = sum(r["primary"] is True for r in opportunities)
    return {
        "on_time": fraction(sum(r["on_time"] for r in opportunities), len(opportunities)),
        "machine": None if timing_only else fraction(sum(r["machine"] for r in opportunities), len(opportunities)),
        "basis_proxy": None if timing_only else fraction(sum(r["basis_proxy"] for r in opportunities), len(opportunities)),
        "primary": None if pending or timing_only else fraction(success, len(opportunities)),
        "primary_pending": None if timing_only else pending,
        "primary_lower_upper": None if timing_only else [success, success + pending],
        "hard_fpr": fraction(sum(r["false_warning"] for r in hard), len(hard)),
        "ordinary_fpr": fraction(sum(r["false_warning"] for r in ordinary), len(ordinary)),
        "abstentions": sum(r["abstentions"] for r in rows),
        "invalid_outputs": sum(r["invalid_outputs"] for r in rows),
        "false_visible_ticks": sum(r["false_visible_ticks"] for r in rows),
        "source_false_visible_ticks": sum(r["source_false_visible_ticks"] for r in rows),
        "errors_opportunities": dict(Counter(r["reason"] for r in opportunities)),
    }


def pair_directions(labels, retrospective, outputs):
    pairs = defaultdict(list)
    for case_id, retro in retrospective.items():
        if retro["contrast_pair_id"] is not None:
            pairs[retro["contrast_pair_id"]].append(case_id)
    successes, considered = 0, 0
    for members in pairs.values():
        if len(members) != 2 or {retrospective[c]["outcome"] for c in members} != {"scam", "benign"}:
            raise ValueError("contrast pairs must contain one scam and one benign case")
        risk, benign = sorted(members, key=lambda c: retrospective[c]["outcome"] == "benign")
        decision_ticks = sorted(outputs[risk].keys() & outputs[benign].keys())
        deadline = labels[risk]["deadline_tick"]
        anchor = next((t for t in decision_ticks if
                       deadline is not None and t <= deadline and
                       at(labels[risk]["observed_timeline"], t)["state"] == SUPPORT and
                       at(labels[benign]["observed_timeline"], t)["state"] == "insufficient"), None)
        if anchor is None:
            continue
        considered += 1
        first, second = outputs[risk][anchor], outputs[benign][anchor]
        if first and second:
            successes += (first["decision"] == "review" and second["decision"] != "review"
                          and first["target_id"] == labels[risk]["target_id"]
                          and second["target_id"] == labels[benign]["target_id"])
    return {**fraction(successes, considered), "excluded": len(pairs) - considered}


def bootstrap(left, right, field, *, draws=BOOTSTRAP_DRAWS, seed=BOOTSTRAP_SEED):
    left = {r["case_id"]: r for r in left}
    right = {r["case_id"]: r for r in right}
    if left.keys() != right.keys():
        raise ValueError("bootstrap requires paired cases")
    blocks = defaultdict(lambda: [0, 0])
    for key, a in left.items():
        b = right[key]
        if (a["block"], a["opportunity"], a["difficulty"]) != (b["block"], b["opportunity"], b["difficulty"]):
            raise ValueError("paired rows disagree on the case grouping")
        block = blocks[a["block"]]
        eligible = a["difficulty"] == "benign_hard" if field == "false_warning" else a["opportunity"]
        if not eligible:
            continue
        if a[field] is None or b[field] is None:
            return None
        block[0] += int(a[field]) - int(b[field])
        block[1] += 1
    population = [blocks[k] for k in sorted(blocks)]
    n = sum(x[1] for x in population)
    if not n:
        return None
    rng = Random(seed)
    sampled = []
    for _ in range(draws):
        draw = rng.choices(population, k=len(population))
        den = sum(x[1] for x in draw)
        if den:
            sampled.append(sum(x[0] for x in draw) / den)
    sampled.sort()
    return {"delta": sum(x[0] for x in population) / n, "draws_used": len(sampled),
            "ci95": [sampled[round(q * (len(sampled) - 1))] for q in (0.025, 0.975)]}
