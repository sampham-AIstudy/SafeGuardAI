"""Metrics and paired resampling for labeled synthetic retrieval cases."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from random import Random
from statistics import mean


KS = (1, 3, 5, 10)
SEED = 2002
RESAMPLES = 10_000
BRANCHES = ("typed", "vector", "hybrid")


@dataclass(frozen=True)
class Scores:
    recall: tuple[int, int]
    wrong_merge: tuple[int, int]
    no_answer_proposal: tuple[int, int]
    stale: tuple[int, int]
    hard_decoy_ahead: tuple[int, int]
    errors: tuple[str, ...]


def score_query(ranked, accepted, *, gold, observable_gold, wrong_entity, stale_known,
                hard_pairs=(), extraction_error=False, unobservable=False) -> Scores:
    """IDs refer to observed evidence versions, with gold kept on the scoring side."""
    top = set(ranked)
    chosen = set(accepted)
    correct = set(observable_gold)
    missed = correct - top
    errors = []
    if unobservable or set(gold) - correct:
        errors.append("unobservable")
    if extraction_error:
        errors.append("extraction")
    if missed:
        errors.append("retrieval")
    if (correct & top) - chosen or chosen - set(gold):
        errors.append("verification")

    rank = {item: i for i, item in enumerate(ranked)}
    comparable = [(decoy, target) for decoy, target in hard_pairs if target in correct]
    ahead = sum(decoy in rank and (target not in rank or rank[decoy] < rank[target])
                for decoy, target in comparable)
    return Scores(
        recall=(len(correct & top), len(correct)),
        wrong_merge=(int(bool(chosen & set(wrong_entity))), 1),
        no_answer_proposal=(int(bool(chosen)) if not gold else 0, int(not gold)),
        stale=(len(top & set(stale_known)), len(top)),
        hard_decoy_ahead=(ahead, len(comparable)),
        errors=tuple(errors),
    )


METRICS = ("recall", "wrong_merge", "no_answer_proposal", "stale", "hard_decoy_ahead")


def counts(rows):
    return {name: tuple(sum(numbers) for numbers in zip(*(getattr(row, name) for row in rows)))
            if rows else (0, 0) for name in METRICS}


def ratio(value):
    numerator, denominator = value
    return numerator / denominator if denominator else None


def summarize(scored):
    totals = counts(scored)
    return {
        "queries": len(scored),
        **{metric: {"numerator": n, "denominator": d, "rate": ratio((n, d))}
           for metric, (n, d) in totals.items()},
        "errors": dict(sorted(Counter(error for row in scored for error in row.errors).items())),
    }


def percentile(sorted_values, fraction):
    point = fraction * (len(sorted_values) - 1)
    lower = int(point)
    upper = min(lower + 1, len(sorted_values) - 1)
    return sorted_values[lower] + (point - lower) * (sorted_values[upper] - sorted_values[lower])


def summarize_case_macro(rows, metric):
    eligible = [rate for row in rows if (rate := ratio(getattr(row, metric))) is not None]
    return mean(eligible) if eligible else None


def paired_bootstrap(cases, metric, comparison, *, repeats=RESAMPLES, seed=SEED):
    """Re-sample whole families; recompute the strongest comparator in every draw.

    Cases supply (family_id, {branch: [query scores]}). The point estimator gives
    equal weight to each eligible case, using its eligible-query mean.
    """
    groups = defaultdict(list)
    names = ("hybrid", *comparison)
    for family, by_branch in cases:
        rates = tuple(summarize_case_macro(by_branch[name], metric) for name in names)
        if all(rate is not None for rate in rates):
            groups[family].append(rates)
        elif any(rate is not None for rate in rates):
            raise ValueError("paired metric eligibility differs among branches")
    clusters = sorted(groups.items())
    if not clusters:
        return {"estimate": None, "ci95": None, "families": 0, "cases": 0, "resamples": 0}
    sums = [tuple(map(sum, zip(*rows))) for _, rows in clusters]
    sizes = [len(rows) for _, rows in clusters]

    def difference(indices):
        weighted = [0.0] * len(names)
        size = 0
        for index in indices:
            size += sizes[index]
            for position, total in enumerate(sums[index]):
                weighted[position] += total
        return (weighted[0] - max(weighted[1:])) / size

    indices = range(len(clusters))
    point = difference(indices)
    rng = Random(seed)
    draws = sorted(difference(rng.choices(indices, k=len(clusters))) for _ in range(repeats))
    return {"estimate": point, "ci95": [percentile(draws, p) for p in (0.025, 0.975)] if draws else None,
            "families": len(clusters), "cases": sum(sizes), "resamples": len(draws)}
