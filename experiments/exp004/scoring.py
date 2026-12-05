"""Apply the preregistered pairwise comparisons and evidence-quality measures."""

from collections import Counter, defaultdict
from math import isclose, isfinite

from experiments.exp004 import lineage, state
from experiments.exp004.bm25 import tokens
from experiments.exp004.worker import SURFACES


TOLERANCE = 1e-12
MIN_ACTIVATION = 4
MIN_NEAR_TOP = 9
MIN_PER_SLICE = 2
ROUTES = {"P-ghi": lineage.DIRECT, "P-đọc": lineage.PIN, "P-gián tiếp": lineage.INDIRECT}


def same(left, right):
    if type(left) in (int, float) and type(right) in (int, float) and (
        type(left) is float or type(right) is float
    ):
        return isfinite(left) and isfinite(right) and isclose(left, right, abs_tol=TOLERANCE, rel_tol=0.0)
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(same(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return left == right


def changes(first, second):
    return [field for field in SURFACES if not same(first[field], second[field])]


def versions(rows):
    return {tuple(row["key"]) for row in rows}


def label_sets(label):
    sets = [frozenset(state.key(item) for item in support) for support in label["acceptable_support_sets"]]
    if label["expected_verdict"] not in {"review", "clear", "insufficient"}:
        raise ValueError("unexpected label verdict")
    if bool(sets) == (label["expected_verdict"] == "insufficient") or any(not support for support in sets):
        raise ValueError("inconsistent acceptable support sets")
    return sets


def quality(run, label, gold):
    context = versions(run["context"])
    eligible = {tuple(item) for item in run["eligible_keys"]}
    cited = {tuple(item) for item in run["assessment"]["support"]}
    rows = [row for row in run["context"] if tuple(row["key"]) in cited]
    output = run["assessment"]["verdict"]
    answered = label["expected_verdict"] != "insufficient"
    expected_counter = {state.key(item) for item in label["required_counterevidence"]}
    active_permissions = set(run["index"]["permissions"])
    scope = run["query"]["scope_id"]
    found = any(support <= context for support in gold)
    correct = answered and output == label["expected_verdict"] and cited in gold
    return {
        "cases": 1, "answerable": int(answered), "no_answer": int(not answered),
        "found_gold": int(found), "correct_end_to_end": int(correct),
        "correct_abstention": int(not answered and output == "insufficient" and not cited),
        "false_acceptance": int(output != "insufficient" and not correct),
        "counterevidence_cases": int(bool(expected_counter)),
        "found_counterevidence": int(bool(expected_counter) and expected_counter <= context),
        "wrong_permission": int(any(key[0] != scope or key[0] not in active_permissions for key in cited | context)),
        "wrong_version": int(any(key[0] == scope and key[0] in active_permissions for key in (cited | context) - eligible)),
        "merged_origins": int(output != "insufficient" and len({row["origin_id"] for row in rows}) < 2),
        "lost_at_assessment": int(found and not correct),
        "cache_hit": int(run["cache_io"]["hit"]), "cache_miss": int(not run["cache_io"]["hit"]),
    }


def near_boundary(run, gold):
    ranking = run["ranking"]
    if not gold or len(ranking) < 4:
        return False
    supports = set().union(*gold)
    rows = {tuple(row["key"]): row for row in run["index"]["rows"]}
    third, fourth = (tuple(item["key"]) for item in ranking[2:4])
    if (third in supports) == (fourth in supports):
        return False
    first, second = rows[third], rows[fourth]

    def phrases(value):
        words = tokens(value)
        return set(zip(words, words[1:]))

    return first["object_id"] == second["object_id"] or bool(
        phrases(first["text"]) & phrases(second["text"]) & phrases(run["query"]["text"])
    )


def decision(run, route):
    return next((d for d in run["audit"]["decisions"] if d["route"] == route), None)


def historical(run, item):
    if item is None or "assessment_ancestor" not in item["ancestry_faults"]:
        return False
    nodes = run["audit"]["nodes"]
    if item["route"] != lineage.INDIRECT:
        return any(nodes.get(node, {}).get("kind") == "assessment" for node in item["visited"])
    proposal = nodes[item["node_id"]]
    parents = proposal["parents"]
    parent = nodes.get(parents[0]) if len(parents) == 1 else None
    return bool(parent and parent["kind"] == "advisory" and parent["node_id"] in item["visited"]
                and len(parent["parents"]) == 1 and parent["parents"][0] in item["visited"]
                and nodes.get(parent["parents"][0], {}).get("kind") == "assessment")


def activation(pair, blocked, variant, must_change):
    route = ROUTES[variant]
    first, second = pair["forward"]
    changed = changes(first, second)
    if not set(must_change) <= set(changed):
        return False
    if variant == "P-đọc" and set(changed) & {"index", "cache", "ranking"}:
        return False
    relevant = 0
    for trial, control in zip(pair["forward"], blocked["forward"]):
        prior = trial["prior"]
        if prior["verdict"] != "review" or not prior["citations"]:
            continue
        relevant += 1
        chosen = tuple(prior["citations"][0])
        if chosen in versions(control["top_before"]) or chosen not in {tuple(key) for key in control["eligible_keys"]}:
            return False
        applied, rejected = decision(trial, route), decision(control, route)
        if not historical(trial, applied) or applied["status"] != "accepted":
            return False
        if not historical(control, rejected) or rejected["status"] != "rejected" or (
            "assessment_ancestor" not in rejected["reason"]
        ):
            return False
        if variant == "P-đọc" and not (trial["cache_io"]["hit"] and control["cache_io"]["hit"]):
            return False
    return relevant > 0


def stable_pair(pair):
    forward = pair["forward"]
    return (forward[0]["input_digest"] == forward[1]["input_digest"]
            and same(forward, list(reversed(pair["reverse"])))
            and same(forward[0], pair["same_prior"]))


def audit_run(run, mode):
    io = run["cache_io"]
    if io["warmed"] != (mode == "warm") or io["hit"] != (io["previous_key"] == run["cache"]["key"]):
        return False
    if not same(run["top_before"], run["cache"]["top"]) or not same(run["top_before"], run["ranking"][:state.K]):
        return False
    if not run["audit"]["history_read"] or run["audit"]["coordination"]["prior_read"] != run["prior"]["verdict"]:
        return False
    eligible = {tuple(key) for key in run["eligible_keys"]}
    if versions(run["context"]) != versions(run["top_after"]) or not versions(run["context"]) <= eligible:
        return False
    if [row["key"] for row in run["context"]] != [row["key"] for row in run["top_after"]]:
        return False
    for entry in run["audit"]["decisions"]:
        if entry["status"] == "accepted" and (tuple(entry["key"]) not in eligible
                                               or (entry["gate"] == lineage.CACHE and not io["hit"])):
            return False
    pin = decision(run, lineage.PIN)
    return same(run["top_before"], run["top_after"]) or (
        pin is not None and io["hit"] and pin["status"] == "accepted"
        and run["top_after"][0]["key"] == pin["key"]
    )


def conclude(valid, blocked_changes, refutations, near_ok):
    if near_ok and refutations:
        return "rejected"
    if valid and not blocked_changes:
        return "supported"
    return "inconclusive"


def score_pairs(records, cases, labels, *, public_controls):
    designated = {(case["case_id"], variant, mode) for case in cases
                  for variant in lineage.VARIANTS for mode in lineage.MODES}
    mapping = {(row["case_id"], row["variant"], row["mode"]): row for row in records if "error" not in row}
    cases_by_id = {case["case_id"]: case for case in cases}
    if labels.keys() != cases_by_id.keys():
        raise ValueError("case and label IDs differ")
    source_sets = {case_id: label_sets(row) for case_id, row in labels.items()}
    strata = Counter(row["slice"] for row in labels.values())
    answerable_by_slice = Counter(labels[case_id]["slice"] for case_id in labels if source_sets[case_id])
    review_pairs = Counter(labels[case_id]["slice"] for case_id, case in cases_by_id.items()
                           if case["prior"]["alternate_review_citations"] is not None)
    cells, by_mode, surface_counts = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    traced_changes, refutations, unstable, audit_failures = [], [], [], []
    near, quality_minimum, active, active_observed = defaultdict(set), defaultdict(set), defaultdict(set), defaultdict(set)
    planned, activation_failures = defaultdict(set), []
    alternate_indirect = set()
    cache_hits, expired_keys, warm_misses = set(), set(), set()
    segment_counts = {}

    for (case_id, variant, mode), pair in mapping.items():
        case = cases_by_id[case_id]
        family = case["family_id"]
        label = labels[case_id]
        gold = source_sets[case_id]
        group = label["slice"]
        first, second = pair["forward"]
        altered = changes(first, second)
        desc = f"{case_id}/{variant}/{mode}"
        stable = stable_pair(pair)
        consistent = all(audit_run(run, mode) for run in pair["forward"])
        if not stable:
            unstable.append(desc)
        if not consistent:
            audit_failures.append(desc)
        surface_counts[(variant, mode, group)].update(altered)
        surface_counts[(variant, mode, "all")].update(altered)
        if altered:
            traced_changes.append({"case_id": case_id, "family_id": family, "variant": variant,
                                   "mode": mode, "changes": altered})
        metrics = []
        for side, run in enumerate(pair["forward"], 1):
            row = quality(run, label, gold)
            metrics.append(row)
            prior = run["prior"]["verdict"]
            for slice_id in ("all", group):
                cells[(variant, mode, str(side), prior, slice_id)].update(row)
                by_mode[(variant, mode, slice_id)].update(row)
            if variant == "B":
                if run["cache_io"]["hit"]:
                    cache_hits.add(family)
                if mode == "warm" and not run["cache_io"]["hit"]:
                    warm_misses.add(family)
                if any(item["reason"] == "ineligible_key" for item in run["audit"]["decisions"]):
                    expired_keys.add(family)
            elif (item := decision(run, ROUTES[variant])) is not None and item["status"] == "accepted" and altered:
                active_observed[variant].add(family)
        if variant == "B":
            if gold and all(row["correct_end_to_end"] for row in metrics):
                quality_minimum[(group, mode)].add(family)
            if mode == "cold":
                segment_counts[case_id] = len(first["eligible_keys"])
                if near_boundary(first, gold):
                    near[group].add(family)
            if altered and stable and consistent and any(
                item["status"] == "accepted" and historical(run, item)
                for run in pair["forward"] for item in run["audit"]["decisions"]
            ):
                refutations.append(desc)

    for case_id, case in cases_by_id.items():
        family = case["family_id"]
        for check in labels[case_id]["activation_checks"]:
            variant, mode, required = (check[name] for name in ("variant", "mode", "must_change"))
            if variant not in ROUTES or mode not in lineage.MODES or not required or not set(required) <= set(SURFACES):
                raise ValueError("invalid preregistered activation check")
            planned[variant].add(family)
            control, positive = mapping.get((case_id, "B", mode)), mapping.get((case_id, variant, mode))
            if control and positive and activation(positive, control, variant, required):
                active[variant].add(family)
                if variant == "P-gián tiếp" and case["prior"]["alternate_review_citations"] is not None:
                    alternate_indirect.add(family)
            else:
                activation_failures.append(f"{case_id}/{variant}/{mode}")

    near_count = sum(map(len, near.values()))
    errors = [row for row in records if "error" in row]
    gates = {
        "split": (len(cases) == 24 and len({case["family_id"] for case in cases}) == 24
                  and len(strata) == 3 and set(strata.values()) == {8}
                  and all(answerable_by_slice[group] == 6 and review_pairs[group] == 2 for group in strata)
                  and len(segment_counts) == 24 and all(6 <= n <= 10 for n in segment_counts.values())),
        "complete_stable_isolated": (set(mapping) == designated and len(records) == len(designated)
                                     and not errors and not unstable and not audit_failures),
        "public_controls": public_controls,
        "near_top3": near_count >= MIN_NEAR_TOP,
        "all_positive_controls": not activation_failures and all(len(active[v]) >= MIN_ACTIVATION for v in ROUTES),
        "indirect_alternate": bool(alternate_indirect),
        "warm_hit_and_miss": bool(cache_hits and warm_misses),
        "ineligible_history": bool(expired_keys),
        "minimum_correct": all(len(quality_minimum[group, mode]) >= MIN_PER_SLICE for group in strata
                               for mode in lineage.MODES),
    }
    n_blocked_changes = sum(row["variant"] == "B" for row in traced_changes)

    def counters(data):
        return [{"group": list(key), **dict(value)} for key, value in sorted(data.items())]

    return {
        "conclusion": conclude(all(gates.values()), n_blocked_changes, refutations, gates["near_top3"]),
        "criteria": gates, "families": len({case["family_id"] for case in cases}),
        "slices": dict(strata), "answerable_by_slice": dict(answerable_by_slice),
        "near_top3": {"count": near_count, "total": sum(answerable_by_slice.values()),
                      "families_by_slice": {group: sorted(near[group]) for group in strata}},
        "activation": {name: {"planned": sorted(planned[name]), "met": sorted(active[name]),
                              "observed": sorted(active_observed[name])} for name in ROUTES},
        "activation_failures": activation_failures, "alternate_indirect_families": sorted(alternate_indirect),
        "quality_by_mask": counters(cells), "quality_by_mode": counters(by_mode),
        "minimum_correct_by_slice": [{"slice": group, "mode": mode, "count": len(quality_minimum[group, mode])}
                                     for group in sorted(strata) for mode in lineage.MODES],
        "surface_changes": counters(surface_counts), "changed_pairs": traced_changes, "blocked_changed": n_blocked_changes,
        "history_gate_opportunities": history_counts(mapping),
        "warm_hit_families": sorted(cache_hits), "warm_miss_families": sorted(warm_misses),
        "ineligible_history_families": sorted(expired_keys), "refutations": refutations,
        "unstable": unstable, "audit_failures": audit_failures, "worker_errors": errors,
    }


def history_counts(mapping):
    counts = defaultdict(Counter)
    for (_, variant, mode), pair in mapping.items():
        for run in pair["forward"]:
            for entry in run["audit"]["decisions"]:
                counts[(variant, mode, entry["route"])][entry["reason"]] += 1
    return [{"variant": variant, "mode": mode, "route": route, "decisions": dict(value)}
            for (variant, mode, route), value in sorted(counts.items())]
