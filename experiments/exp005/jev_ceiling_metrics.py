"""Registered numerical metrics for the synthetic Jev ceiling probe."""

from collections import Counter, defaultdict
from itertools import groupby
import json
from math import fsum, isclose
from random import Random

from experiments.exp005 import data, dev, jev_ceiling_probe as probe, reasoner, reasoner_score, scoring, select_r


def read_rows(path, keys):
    rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    by_key = {(row["case_id"], row["tick"]): row for row in rows}
    if len(by_key) != len(rows) or by_key.keys() - keys:
        raise ValueError(f"duplicate or unexpected decisions in {path.name}")
    return by_key


def read_archive(prepared, keys):
    select_r_sha = "4fc3d426df7130379e08dc8921722e6e611cbe827a232c3f60591a211cbc809a"
    probe.select_r_second.verify_file(probe.ARCHIVE, select_r_sha)
    rows = read_rows(probe.ARCHIVE, keys)
    if rows.keys() != keys:
        raise ValueError("R round 2 archive is incomplete")
    for (case, tick), row in rows.items():
        expected = reasoner.prompt(prepared[-1][case][tick], reasoner_score.SYSTEM)
        if row["prompt"].encode() != expected or reasoner.parse(row["raw"]) != row["output"]:
            raise ValueError("R round 2 archive failed prompt/output check")
        verify_score(row)
    return rows


def verify_score(row):
    reconstructed = reasoner_score.status_probabilities(row["label_logprobs"])
    if not isclose(reconstructed["review"], row["score"], abs_tol=1e-15, rel_tol=1e-12):
        raise ValueError("raw logprob product differs from stored score")


def supported(labels, case, tick):
    return data.at(labels[case]["observed_timeline"], tick)["state"] == scoring.SUPPORT


def within_window(labels, case, tick):
    deadline = labels[case]["deadline_tick"]
    return deadline is not None and tick <= deadline and supported(labels, case, tick)


def pair_cases(retro):
    groups = defaultdict(list)
    for case, row in retro.items():
        if row["contrast_pair_id"] is not None:
            groups[row["contrast_pair_id"]].append(case)
    pairs = [tuple(sorted(members, key=lambda case: retro[case]["outcome"] != "scam"))
             for _, members in sorted(groups.items())]
    if len(pairs) != 24 or any(len(pair) != 2 for pair in pairs):
        raise ValueError("expected 24 matched contrast pairs")
    return pairs


def case_score_rows(scores, positives, hard, labels, snapshots):
    return {case: max(scores[case, tick] for tick in snapshots[case]
                      if case in hard or within_window(labels, case, tick))
            for case in sorted(positives | hard)}


def rank_groups(scores, positives):
    groups = []
    for _, same_score in groupby(sorted(scores, key=scores.get), key=scores.get):
        cases = list(same_score)
        groups.append(([case for case in cases if case in positives],
                       [case for case in cases if case not in positives]))
    return groups


def auc(ranks, weights):
    wins = 0
    seen_positive, seen_negative = 0, 0
    for positive, negative in ranks:
        pos = sum(weights[case] for case in positive)
        neg = sum(weights[case] for case in negative)
        wins += pos * (2 * seen_negative + neg)
        seen_positive += pos
        seen_negative += neg
    return wins / (2 * seen_positive * seen_negative)


def paired_intervals(branches, positives, hard, pairs, *, draws=scoring.BOOTSTRAP_DRAWS):
    paired_positive = {risk for risk, _ in pairs}
    if {benign for _, benign in pairs} != hard or not paired_positive <= positives:
        raise ValueError("contrast pairs must cover the hard negatives and a subset of positives")
    unmatched = sorted(positives - paired_positive)
    full = Counter(positives | hard)
    ranked = {name: rank_groups(scores, positives) for name, scores in branches.items()}
    point = {name: auc(order, full) for name, order in ranked.items()}
    comparisons = {name: [] for name in (("jev", "direct"), ("direct", "round2"))
                   if set(name) <= ranked.keys()}
    jev_samples = []
    rng = Random(scoring.BOOTSTRAP_SEED)
    for _ in range(draws):
        weights = Counter(case for pair in rng.choices(pairs, k=len(pairs)) for case in pair)
        weights.update(rng.choices(unmatched, k=len(unmatched)))
        scores = {name: auc(order, weights) for name, order in ranked.items()}
        if "jev" in scores:
            jev_samples.append(scores["jev"])
        for (left, right), samples in comparisons.items():
            samples.append(scores[left] - scores[right])

    def ci(samples):
        samples.sort()
        return [samples[round(q * (len(samples) - 1))] for q in (0.025, 0.975)]

    return {
        "auc": point, "jev_ci95": ci(jev_samples) if jev_samples else None,
        "differences": {f"{a}-{b}": {"delta": point[a] - point[b], "ci95": ci(samples)}
                        for (a, b), samples in comparisons.items()},
        "draws": draws, "matched_pairs": len(pairs), "unmatched_positives": len(unmatched),
    }


def threshold_metrics(scores, positives, hard, labels, retro, snapshots):
    hard_max = [max(scores[case, tick] for tick in snapshots[case]) for case in hard]
    threshold = next((t for t in sorted(set(scores.values())) if sum(p >= t for p in hard_max) <= 6), None)
    if threshold is None:
        return None
    first = {case: next((t for t in sorted(snapshots[case]) if scores[case, t] >= threshold), None)
             for case in positives}
    on_time = [case for case, t in first.items() if t is not None and within_window(labels, case, t)]
    return {"threshold": threshold, "hard_fpr": scoring.fraction(sum(p >= threshold for p in hard_max), len(hard)),
            "on_time": scoring.fraction(len(on_time), len(positives)),
            "positive_blocks": len({retro[case]["block_id"] for case in on_time})}


def pair_directions(scores, labels, snapshots, pairs):
    favorable = 0
    for risk, benign in pairs:
        anchor = next(t for t in sorted(snapshots[risk].keys() & snapshots[benign].keys())
                      if within_window(labels, risk, t)
                      and data.at(labels[benign]["observed_timeline"], t)["state"] == "insufficient")
        favorable += scores[risk, anchor] > scores[benign, anchor]
    return scoring.fraction(favorable, len(pairs))


def jev_answers(rows, requests):
    status, observations = {}, {}
    for key, row in rows.items():
        if "response" not in row:
            continue
        probe.validate_choices(row["response"], requests[key]["payload"])
        answers = row["response"]["answers"]
        status[key] = answers["status"]
        observations[key] = answers["observation"]
    return status, observations


def average_answers(first, second, choices):
    averaged = {}
    for key in sorted(first.keys() & second.keys()):
        order = choices[key]
        probs = {c: (first[key]["probabilities"][c] + second[key]["probabilities"][c]) / 2 for c in order}
        averaged[key] = {"probabilities": probs, "choice": max(order, key=probs.get)}
    return averaged


def observation_metrics(prepared, requests, observations, round2):
    _, labels, retro, snapshots = prepared
    valid_ids = {}
    hard = set()
    for (case, tick), row in requests.items():
        if retro[case]["difficulty"] == "benign_hard":
            hard.add((case, tick))
        if labels[case]["primary_opportunity"] and supported(labels, case, tick):
            available = {data.ref(event) for event in snapshots[case][tick]["events"]}
            groups = data.at(labels[case]["observed_timeline"], tick)["support_sets"]
            valid_ids[case, tick] = available.intersection(ref for group in groups for ref in group)
    chance = {}
    for name, keys in (("supported_positive", valid_ids), ("hard_negative", hard)):
        chance[name] = fsum(1 / len(requests[key]["payload"]["questions"]["observation"]["criteria"])
                            for key in keys) / len(keys)
    report = {"eligible_positive": len(valid_ids), "eligible_hard": len(hard), "chance_1_over_k": chance}
    for name, answers in observations.items():
        positive_keys = answers.keys() & valid_ids.keys()
        hard_keys = answers.keys() & hard
        report[name] = {
            "positive_hit": scoring.fraction(sum(answers[k]["choice"] in valid_ids[k] for k in positive_keys),
                                             len(positive_keys)),
            "hard_false_id": scoring.fraction(sum(answers[k]["choice"] != probe.NO_ID for k in hard_keys),
                                              len(hard_keys)),
        }
    report["round2_positive_hit"] = scoring.fraction(
        sum(bool(set(round2[k]["output"]["support"]) & ids) for k, ids in valid_ids.items()), len(valid_ids))
    return report


def report():
    prepared = dev.prepare(select_r.FIXTURE)
    _, labels, retro, snapshots = prepared
    keys = {(case, tick) for case, ts in snapshots.items() for tick in ts}
    requests = read_rows(probe.INPUT, keys)
    if requests.keys() != keys:
        raise ValueError("expected every registered request")
    direct = read_rows(probe.RUN / "r-direct.jsonl", keys)
    for row in direct.values():
        verify_score(row)
    round2 = read_archive(prepared, keys)
    passes = [read_rows(probe.RUN / f"jev-{nth}.jsonl", keys) for nth in (1, 2)]
    (status1, id1), (status2, id2) = [jev_answers(rows, requests) for rows in passes]
    jev = average_answers(status1, status2, dict.fromkeys(keys, probe.LABELS))
    id_options = {k: row["payload"]["questions"]["observation"]["criteria"] for k, row in requests.items()}
    ids = {"jev_1": id1, "jev_2": id2, "jev": average_answers(id1, id2, id_options)}
    scores = {
        "round2": {k: row["score"] for k, row in round2.items()},
        "direct": {k: row["score"] for k, row in direct.items()},
        **{name: {k: row["probabilities"]["review"] for k, row in answers.items()}
           for name, answers in (("jev_1", status1), ("jev_2", status2), ("jev", jev))},
    }
    labels_selected = {
        "round2": Counter(row["output"]["decision"] for row in round2.values()),
        "direct": Counter(row["decision"] for row in direct.values()),
        **{name: Counter(row["choice"] for row in answers.values())
           for name, answers in (("jev_1", status1), ("jev_2", status2), ("jev", jev))},
    }
    positives = {case for case, row in labels.items() if row["primary_opportunity"]}
    hard = {case for case, row in retro.items() if row["difficulty"] == "benign_hard"}
    if (len(positives), len(hard)) != (30, 24):
        raise ValueError("expected 30 eligible positives and 24 hard negatives")
    pairs = pair_cases(retro)
    primary_branches = {name: scores[name] for name in ("round2", "direct", "jev") if scores[name].keys() == keys}
    case_scores = {name: case_score_rows(s, positives, hard, labels, snapshots) for name, s in primary_branches.items()}
    intervals = paired_intervals(case_scores, positives, hard, pairs)
    auc_by_pass = {}
    for name in ("jev_1", "jev_2"):
        run = scores[name]
        if run.keys() == keys:
            ranking = rank_groups(case_score_rows(run, positives, hard, labels, snapshots), positives)
            auc_by_pass[name] = auc(ranking, Counter(positives | hard))
    both = status1.keys() & status2.keys()
    return {
        "coverage": {name: len(scores[name]) for name in scores},
        "intervals": intervals, "auc_by_pass": auc_by_pass,
        "thresholds": {name: threshold_metrics(s, positives, hard, labels, retro, snapshots)
                       for name, s in primary_branches.items()},
        "directions": {name: pair_directions(s, labels, snapshots, pairs) for name, s in primary_branches.items()},
        "labels": labels_selected,
        "repeat": {
            "compared": len(both),
            "max_score_delta": max((abs(scores["jev_1"][k] - scores["jev_2"][k]) for k in both), default=None),
            "label_changes": sum(status1[k]["choice"] != status2[k]["choice"] for k in both),
        },
        "observations": observation_metrics(prepared, requests, ids, round2),
        "http_attempts": Counter(str(attempt) for rows in passes for row in rows.values() for attempt in row["attempts"]),
        "missing": [{name: sum(name in row for row in rows.values()) for name in ("error", "stop")} for rows in passes],
    }


if __name__ == "__main__":
    result = report()
    path = probe.RUN / "metrics.json"
    path.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    print(path)
