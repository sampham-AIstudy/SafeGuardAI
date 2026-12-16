"""Score the DeReLab probe: join the trace with labels on the scoring machine and split change and keep steps
within each hypothesis segment.

Three predictions at step t after the first step of a segment:
- reread: independent reread of all sources up to t;
- carry: same sources plus exactly one sentence with the reread prediction at t-1;
- keep: no model call, keep the reread prediction at t-1.
A missing valid output counts as wrong. Uncertainty resamples by graph.
The note in the score output is part of the result and stays unchanged.
"""

import argparse
import json
from pathlib import Path
import random

from experiments.m4 import dere_data
from experiments.m4.dere_run import LOCK, key

PREDICTORS = ("reread", "carry", "keep")
BOOTSTRAP = 2000


def load_trace(path):
    rows = {}
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        if row["key"] in rows:
            raise ValueError(f"Duplicate key in the trace: {row['key']}")
        rows[row["key"]] = row
    return rows


def records(payload, release, trace):
    """One record per planned step, even when the trace lacks it."""
    out = []
    for tier, gid, number, conversation in dere_data.selected_conversations(payload, release):
        for item in dere_data.steps(conversation):
            label = item["label"]
            reread = trace.get(key(gid, number, item["step"], "reread"))
            record = {"tier": tier, "gid": gid, "conversation": number, "step": item["step"], **label,
                      "status": {"reread": reread["status"] if reread else "missing"},
                      "pred": {"reread": (reread or {}).get("answer")}}
            if label["kind"] != "initial":
                carry = trace.get(key(gid, number, item["step"], "carry"))
                prior = trace.get(key(gid, number, item["step"] - 1, "reread"))
                record["status"]["carry"] = carry["status"] if carry else "missing"
                record["pred"]["carry"] = (carry or {}).get("answer")
                record["pred"]["keep"] = (prior or {}).get("answer")
                record["prior"] = (prior or {}).get("answer")
                if carry and carry.get("prior") not in (record["prior"], dere_data.NO_PRIOR):
                    raise ValueError(f"Carried prior differs from the trace at {carry['key']}")
            out.append(record)
    return out


def rate(hit, total):
    return {"correct": hit, "n": total, "rate": round(hit / total, 4) if total else None}


def block(items):
    updates = [r for r in items if r["kind"] != "initial"]
    result = {"initial": rate(sum(r["pred"]["reread"] == r["gold"] for r in items if r["kind"] == "initial"),
                              sum(r["kind"] == "initial" for r in items))}
    for name in PREDICTORS:
        entry = {}
        for kind in ("change", "keep"):
            subset = [r for r in updates if r["kind"] == kind]
            entry[kind] = rate(sum(r["pred"][name] == r["gold"] for r in subset), len(subset))
            entry[f"{kind}_both_steps"] = rate(sum(r["prior"] == r["previous_gold"] and r["pred"][name] == r["gold"]
                                                   for r in subset), len(subset))
        rates = [entry[kind]["rate"] for kind in ("change", "keep") if entry[kind]["rate"] is not None]
        entry["balanced"] = round(sum(rates) / len(rates), 4) if len(rates) == 2 else None
        if name != "keep":
            entry["valid"] = rate(sum(r["status"].get(name) == "ok" for r in updates), len(updates))
        result[name] = entry
    return result


def paired(updates):
    out = {}
    for kind in ("change", "keep", "all"):
        subset = [r for r in updates if kind == "all" or r["kind"] == kind]
        better = sum(r["pred"]["carry"] == r["gold"] != r["pred"]["reread"] for r in subset)
        worse = sum(r["pred"]["reread"] == r["gold"] != r["pred"]["carry"] for r in subset)
        out[kind] = {"carry_better": better, "same": len(subset) - better - worse, "carry_worse": worse}
    return out


def anchoring(updates):
    """Rate of matching the prior prediction, split by whether the prior was right or wrong for the previous label."""
    out = {}
    for condition in ("prior_correct", "prior_wrong"):
        subset = [r for r in updates if r["prior"] is not None
                  and (r["prior"] == r["previous_gold"]) == (condition == "prior_correct")]
        out[condition] = {"n": len(subset)}
        for name in ("reread", "carry"):
            out[condition][f"{name}_equals_prior"] = sum(r["pred"][name] == r["prior"] for r in subset)
            out[condition][f"{name}_correct"] = sum(r["pred"][name] == r["gold"] for r in subset)
    out["prior_missing"] = sum(r["prior"] is None for r in updates)
    return out


def by_field(updates, field):
    out = {}
    for value in sorted({str(r[field]) for r in updates}):
        subset = [r for r in updates if str(r[field]) == value]
        out[value] = {kind: {name: rate(sum(r["pred"][name] == r["gold"] for r in subset if r["kind"] == kind),
                                        sum(r["kind"] == kind for r in subset)) for name in PREDICTORS}
                      for kind in ("change", "keep")}
    return out


def balanced_of(items, name):
    rates = []
    for kind in ("change", "keep"):
        subset = [r for r in items if r["kind"] == kind]
        if not subset:
            return None
        rates.append(sum(r["pred"][name] == r["gold"] for r in subset) / len(subset))
    return sum(rates) / 2


def bootstrap(updates, seed=0):
    graphs = sorted({r["gid"] for r in updates})
    by_graph = {gid: [r for r in updates if r["gid"] == gid] for gid in graphs}
    generator = random.Random(seed)
    diffs = {"carry_minus_reread": [], "reread_minus_keep": []}
    skipped = 0
    for _ in range(BOOTSTRAP):
        sample = [r for gid in generator.choices(graphs, k=len(graphs)) for r in by_graph[gid]]
        values = {name: balanced_of(sample, name) for name in PREDICTORS}
        if None in values.values():
            skipped += 1
            continue
        diffs["carry_minus_reread"].append(values["carry"] - values["reread"])
        diffs["reread_minus_keep"].append(values["reread"] - values["keep"])
    out = {"graphs": len(graphs), "replicates": BOOTSTRAP, "skipped_without_both_kinds": skipped}
    for name, values in diffs.items():
        values.sort()
        if values:
            point = balanced_of(updates, name.split("_minus_")[0]) - balanced_of(updates, name.split("_minus_")[1])
            out[name] = {"point": round(point, 4), "ci95": [round(values[int(0.025 * len(values))], 4),
                                                            round(values[int(0.975 * len(values)) - 1], 4)]}
    return out


def score(run_dir, lock_path=LOCK):
    payload, release = dere_data.load_lock(lock_path)
    trace = load_trace(Path(run_dir) / "trace.jsonl")
    items = records(payload, release, trace)
    updates = [r for r in items if r["kind"] != "initial"]
    leaks = [row["key"] for row in trace.values() if row.get("leak_check")]
    result = {
        "note": "Điểm thăm dò trên mẫu phát triển nhỏ. Không dùng để chọn cấu hình hay suy rộng.",
        "planned_steps": len(items), "trace_rows": len(trace), "rows_with_leak_words": leaks,
        "pooled": block(items), "paired_carry_vs_reread": paired(updates), "anchoring": anchoring(updates),
        "by_tier": {tier: block([r for r in items if r["tier"] == tier]) for tier in dere_data.FILES},
        "keep_by_effect": by_field([r for r in updates if r["effect"]], "effect"),
        "by_update_type_default": by_field([r for r in updates if r["tier"].startswith("default")], "update_type"),
        "bootstrap_by_graph": bootstrap(updates),
    }
    (Path(run_dir) / "scores.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--lock", type=Path, default=LOCK)
    args = parser.parse_args()
    print(json.dumps(score(args.run_dir, args.lock), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
