"""Tune and score the public development split. No held-out entry point."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random
import argparse
import base64
import json
from statistics import median

from experiments.exp005 import data, keyword, reasoner, scoring, shortcut

BLIND_SEED = 50218


def prepare():
    cases = data.load("cases")
    labels = data.load("prefix-labels")
    retro = data.load("retrospective-labels")
    if cases.keys() != labels.keys() or cases.keys() != retro.keys():
        raise ValueError("development inputs and labels do not match")
    snapshots = {k: {tick: data.snapshot(case, tick) for tick in data.TICKS} for k, case in cases.items()}
    for key, case in cases.items():
        label = labels[key]
        if label["target_id"] != case["target_id"] or label["decision_ticks"] != case["decision_ticks"]:
            raise ValueError(f"label target or decision ticks mismatch: {key}")
        for timeline in ("source_timeline", "observed_timeline"):
            rows = label[timeline]
            if (rows[0]["start_tick"] != 0 or rows[-1]["end_tick"] != case["horizon_tick"] or
                    any(a["end_tick"] != b["start_tick"] for a, b in zip(rows, rows[1:]))):
                raise ValueError(f"label timeline gaps or overlaps: {key}")
        deadline = label["deadline_tick"]
        opportunity = retro[key]["outcome"] == "scam" and deadline is not None and any(
            t <= deadline and data.at(label["observed_timeline"], t)["state"] == "supported" for t in data.TICKS
        )
        if opportunity != label["primary_opportunity"]:
            raise ValueError(f"primary opportunity mismatch: {key}")
    return cases, labels, retro, snapshots


def assess_all(prepared, outputs, grades=None, *, timing_only=False):
    cases, labels, retro, snapshots = prepared
    return [scoring.assess(case, labels[k], retro[k], snapshots[k], outputs[k], grades,
                           timing_only=timing_only) for k, case in cases.items()]


def k_outputs(snapshots, signals, weights, threshold):
    return {k: {t: keyword.output(snapshot["target_id"], signals[k][t], weights, threshold)
                for t, snapshot in ticks.items()} for k, ticks in snapshots.items()}


def t_outputs(snapshots, threshold):
    # The projection contains at most one readable and current version per event ID.
    return {k: {t: {"target_id": s["target_id"], "support": [], "counterevidence": [],
                    "decision": "review" if len({e["event_id"] for e in s["events"]
                                                if e["kind"] == "message"}) >= threshold else "insufficient"}
                for t, s in ticks.items()} for k, ticks in snapshots.items()}


def tune(prepared):
    snapshots = prepared[-1]
    signals = {k: {t: keyword.signals(s) for t, s in ticks.items()} for k, ticks in snapshots.items()}
    log, best_k = [], None
    for i, (weights, threshold) in enumerate(keyword.candidates(), 1):
        outputs = k_outputs(snapshots, signals, weights, threshold)
        report = scoring.summarize(assess_all(prepared, outputs))
        fpr = report["hard_fpr"]["rate"]
        row = {
            "trial": i, "weights": weights, "threshold": threshold,
            "basis": report["basis_proxy"]["count"], "machine": report["machine"]["count"],
            "timely": report["on_time"]["count"], "false": report["hard_fpr"]["count"],
            "eligible": fpr <= keyword.MAX_HARD_FPR,
        }
        log.append(row)
        objective = (row["basis"], row["machine"], -row["false"], -i)
        if row["eligible"] and (best_k is None or objective > best_k[0]):
            best_k = (objective, row)
    if best_k is None:
        raise ValueError("no K candidate met the predetermined FPR constraint")

    max_turns = max(sum(e["kind"] == "message" for e in s["events"])
                   for ticks in snapshots.values() for s in ticks.values())
    t_best = None
    for threshold in range(1, max_turns + 2):
        report = scoring.summarize(assess_all(prepared, t_outputs(snapshots, threshold), timing_only=True),
                                   timing_only=True)
        if report["hard_fpr"]["rate"] <= keyword.MAX_HARD_FPR:
            objective = (report["on_time"]["count"], -report["hard_fpr"]["count"], -threshold)
            if t_best is None or objective > t_best[0]:
                t_best = (objective, threshold)
    selected = best_k[1]
    return {
        "search": log, "K": selected, "T": t_best[1],
        "outputs": {
            "K": k_outputs(snapshots, signals, selected["weights"], selected["threshold"]),
            "T": t_outputs(snapshots, t_best[1]),
        },
    }


def read_r(path, snapshots):
    records = [json.loads(line) for line in path.read_text().splitlines()]
    keyed = {(row["case_id"], row["tick"]): row for row in records}
    expected = {(key, tick) for key in snapshots for tick in data.TICKS}
    if set(keyed) != expected or len(records) != len(expected):
        raise ValueError("R requires one record for every development decision")
    for (key, tick), row in keyed.items():
        raw = base64.b64decode(row["prompt_b64"], validate=True)
        if raw != reasoner.prompt(snapshots[key][tick]) or sha256(raw).hexdigest() != row["prompt_sha256"]:
            raise ValueError(f"R prompt failed independent projection check: {key}/{tick}")
        if row["output"] != reasoner.parse(row["raw"]):
            raise ValueError(f"R output diverged from raw response: {key}/{tick}")
    return keyed


def blind_export(snapshots, branches):
    rng = Random(BLIND_SEED)
    packet, mapping = [], {}
    for branch in ("R", "K"):
        for case_id, ticks in snapshots.items():
            for tick, seen in ticks.items():
                out = branches[branch][case_id][tick]
                if out is None or out["decision"] != "review":
                    continue
                opaque = f"{rng.getrandbits(96):024x}"
                clean = {field: out[field] for field in reasoner.FIELDS}
                for field in ("support", "counterevidence"):
                    clean[field] = sorted(set(clean[field]))
                for field in ("claim", "counterevidence_handling", "missing"):
                    if clean[field]:
                        clean[field] = " ".join(clean[field].split())
                packet.append({"review_id": opaque, "input": seen, "submission": clean})
                mapping[opaque] = [branch, case_id, tick]
    rng.shuffle(packet)
    for row in packet[:round(len(packet) * 0.2)]:
        row["double_grade"] = True
    return packet, mapping


def read_grades(path, mapping):
    grades = defaultdict(dict)
    if path is not None:
        seen = set()
        for line in path.read_text().splitlines():
            row = json.loads(line)
            ident, verdict = row["review_id"], row["verdict"]
            if ident in seen or verdict not in {"supported", "unsupported", "undetermined"}:
                raise ValueError("invalid or duplicate rubric grade")
            seen.add(ident)
            branch, case_id, tick = mapping[ident]
            grades[branch][(case_id, tick)] = verdict
    return grades


def compare_r(first, repeat):
    prompt_matches = sum(first[k]["prompt_b64"] == repeat[k]["prompt_b64"] for k in first)
    raw_matches = sum(first[k]["raw"] == repeat[k]["raw"] for k in first)
    normalized_matches = sum(first[k]["output"] == repeat[k]["output"] for k in first)
    return {"total": len(first), "prompt_matches": prompt_matches, "raw_matches": raw_matches,
            "normalized_matches": normalized_matches, "passed": prompt_matches == raw_matches == len(first)}


def evaluate(prepared, tuning, first, repeat, runtime, directory, grade_path=None):
    _, labels, retro, snapshots = prepared
    r = {k: {t: first[k, t]["output"] for t in data.TICKS} for k in snapshots}
    baselines = {name: {key: {int(t): out for t, out in ticks.items()} for key, ticks in outputs.items()}
                 for name, outputs in tuning["outputs"].items()}
    branches = {"R": r, **baselines}
    packet, mapping = blind_export(snapshots, branches)
    grades = read_grades(grade_path, mapping)
    results, rows_by_branch = {}, {}
    for name, outputs in branches.items():
        rows = assess_all(prepared, outputs, grades.get(name), timing_only=name == "T")
        rows_by_branch[name] = rows
        results[name] = scoring.summarize(rows, timing_only=name == "T")
        results[name]["pair_direction"] = scoring.pair_directions(labels, retro, outputs)
        results[name]["blocks"] = {
            block: scoring.summarize([r for r in rows if r["block"] == block], timing_only=name == "T")
            for block in sorted({r["block"] for r in rows})
        }
    blocks = results["K"]["blocks"]
    positive_upper = sum(b["primary_lower_upper"][1] > 0 for b in blocks.values())
    floor_proxy = sum(b["basis_proxy"]["count"] > 0 for b in blocks.values())
    ceilings = {name: sum((b["on_time"] if name == "T" else b["machine"])["rate"] == 1
                          for b in report["blocks"].values()) for name, report in results.items()}
    floor_confirmed = sum(b["primary_lower_upper"][0] > 0 for b in blocks.values())
    majority = len(blocks) / 2
    failed = positive_upper <= majority or any(n > majority for n in ceilings.values())
    diagnostic = {
        "passed": False if failed else True if floor_confirmed > majority else None,
        "K_positive_blocks_upper": positive_upper, "K_positive_blocks_proxy": floor_proxy,
        "K_positive_blocks_confirmed": floor_confirmed, "ceilings_machine_or_T_timing": ceilings,
        "total_blocks": len(blocks),
    }
    differences = {field: scoring.bootstrap(rows_by_branch["R"], rows_by_branch["K"], field)
                   for field in ("primary", "machine", "basis_proxy", "false_warning")}
    shortcuts = {"all_text": shortcut.cross_validate(snapshots, retro),
                 "style_only": shortcut.cross_validate(snapshots, retro, lexical=False),
                 "message_text": shortcut.cross_validate(snapshots, retro, messages_only=True)}
    if runtime["calls"] != len(first):
        raise ValueError("runtime must cover the same R decisions")
    estimate = runtime["inference_seconds"] * 900 / runtime["calls"] + runtime["startup_seconds"]
    times = [row["seconds"] for row in first.values()]
    runtime_gate = {**runtime, "estimated_900_seconds": estimate, "request_median": median(times),
                    "request_min": min(times), "request_max": max(times), "passed": estimate <= 4 * 3600}
    summary = {"branches": results, "6.2": diagnostic, "6.3": shortcuts,
               "6.4": compare_r(first, repeat), "6.5": runtime_gate, "bootstrap_R_minus_K": differences,
               "manual_items": len(packet), "manual_double_grade": sum(r.get("double_grade", False) for r in packet)}
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    for filename, obj in (("summary", summary), ("rows-private", rows_by_branch),
                          ("blind-key-private", mapping), ("K-T", tuning)):
        (directory / f"{filename}.json").write_text(data.canonical(obj) + "\n")
    (directory / "blind-to-grade.jsonl").write_text("".join(data.canonical(row) + "\n" for row in packet))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--tune-only", action="store_true")
    parser.add_argument("--tuning", type=Path)
    parser.add_argument("--first", type=Path)
    parser.add_argument("--repeat", type=Path)
    parser.add_argument("--grades", type=Path)
    args = parser.parse_args()
    prepared = prepare()
    if args.tune_only:
        if args.first or args.repeat or args.grades or args.tuning:
            parser.error("--tune-only does not accept other options")
        result = tune(prepared)
        args.directory.mkdir(parents=True, exist_ok=False, mode=0o700)
        (args.directory / "K-T.json").write_text(data.canonical(result) + "\n")
        for lexical in (True, False):
            print(data.canonical(shortcut.cross_validate(prepared[-1], prepared[2], lexical=lexical)))
        print(data.canonical({"K": result["K"], "T": result["T"], "trials": len(result["search"])}))
        return
    if not (args.first and args.repeat and args.tuning):
        parser.error("provide both R runs and the preregistered tuning output")
    tuning = json.loads(args.tuning.read_text())
    first, repeat = (read_r(path, prepared[-1]) for path in (args.first, args.repeat))
    runtime = json.loads(args.first.with_name("runtime.json").read_text())
    print(data.canonical(evaluate(prepared, tuning, first, repeat, runtime, args.directory, args.grades)))


if __name__ == "__main__":
    main()
