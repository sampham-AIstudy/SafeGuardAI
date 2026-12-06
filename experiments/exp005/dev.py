"""Tune and score the public development split. No held-out entry point."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from hmac import digest
from secrets import token_bytes
import argparse
import base64
import json
from statistics import median

from experiments.exp005 import data, keyword, reasoner, relation, relation_v2, scoring, shortcut



def prepare(revision=None, fixture_directory="development-v2"):
    cases, labels, retro = (data.load(name, revision, fixture_directory)
                            for name in ("cases", "prefix-labels", "retrospective-labels"))
    if cases.keys() != labels.keys() or cases.keys() != retro.keys():
        raise ValueError("development inputs and labels do not match")
    snapshots = {k: {tick: data.snapshot(case, tick) for tick in data.decision_ticks(case)} for k, case in cases.items()}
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
            t <= deadline and data.at(label["observed_timeline"], t)["state"] == "supported" for t in snapshots[key]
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


def tune_rc(prepared):
    snapshots = prepared[-1]
    analyses = {mode: {key: {tick: relation.analyze(seen, mode) for tick, seen in ticks.items()}
                       for key, ticks in snapshots.items()} for mode in ("exact", "canonical")}
    trials, best = [], None
    for i, (mode, policy, threshold, provisional) in enumerate(relation.candidates(), 1):
        outputs = {
            key: {tick: relation.output(seen["target_id"], analyses[mode][key][tick],
                                        policy, threshold, provisional)
                  for tick, seen in ticks.items()}
            for key, ticks in snapshots.items()
        }
        report = scoring.summarize(assess_all(prepared, outputs))
        row = {
            "trial": i, "normalization": mode, "record_policy": policy,
            "threshold": threshold, "cite_provisional": provisional,
            "basis": report["basis_proxy"]["count"], "machine": report["machine"]["count"],
            "timely": report["on_time"]["count"], "false": report["hard_fpr"]["count"],
            "eligible": report["hard_fpr"]["rate"] <= keyword.MAX_HARD_FPR,
        }
        trials.append(row)
        objective = (row["basis"], row["machine"], -row["false"], -i)
        if row["eligible"] and (best is None or objective > best[0]):
            best = (objective, row, outputs)
    if best is None:
        raise ValueError("no RC candidate met the predetermined FPR constraint")
    return {"RC": best[1], "RC_search": trials, "outputs": {"RC": best[2]}}


def selection(report, trial):
    return (report["basis_proxy"]["count"], report["machine"]["count"], -report["hard_fpr"]["count"], -trial)


def tune_rc_v2(prepared):
    """Search the registered v2 rule space; also report leave-one-block-out selection."""
    snapshots = prepared[-1]
    cache, trials, rows_by_trial, best = {}, [], [], None
    for i, config in enumerate(relation_v2.candidates(), 1):
        base = tuple(value for name, value in config.items() if name != "policy")
        if base not in cache:
            cache[base] = {key: {tick: relation_v2.relations(seen, config) for tick, seen in ticks.items()}
                           for key, ticks in snapshots.items()}
        outputs = {key: {tick: relation_v2.output(seen["target_id"], cache[base][key][tick], config["policy"])
                         for tick, seen in ticks.items()} for key, ticks in snapshots.items()}
        rows = assess_all(prepared, outputs)
        report = scoring.summarize(rows)
        row = {"trial": i, **config, "basis": report["basis_proxy"]["count"],
               "machine": report["machine"]["count"], "timely": report["on_time"]["count"],
               "false": report["hard_fpr"]["count"],
               "eligible": report["hard_fpr"]["rate"] <= keyword.MAX_HARD_FPR}
        trials.append(row)
        rows_by_trial.append(rows)
        if row["eligible"] and (best is None or selection(report, i) > best[0]):
            best = (selection(report, i), row, outputs)
    if best is None:
        raise ValueError("no RC candidate met the predetermined FPR constraint")
    held = []
    for block in sorted({r["block"] for r in rows_by_trial[0]}):
        chosen = None
        for i, rows in enumerate(rows_by_trial, 1):
            report = scoring.summarize([r for r in rows if r["block"] != block])
            if report["hard_fpr"]["rate"] <= keyword.MAX_HARD_FPR:
                if chosen is None or selection(report, i) > chosen[0]:
                    chosen = (selection(report, i), i, [r for r in rows if r["block"] == block])
        if chosen is None:
            raise ValueError(f"no eligible RC candidate without block {block}")
        held.extend(chosen[2])
    return {"RC": best[1], "RC_search": trials, "RC_leave_block_out": scoring.summarize(held),
            "outputs": {"RC": best[2]}}


def read_r(path, snapshots):
    records = [json.loads(line) for line in path.read_text().splitlines()]
    keyed = {(row["case_id"], row["tick"]): row for row in records}
    expected = {(key, tick) for key, ticks in snapshots.items() for tick in ticks}
    if set(keyed) != expected or len(records) != len(expected):
        raise ValueError("R requires one record for every development decision")
    for (key, tick), row in keyed.items():
        raw = base64.b64decode(row["prompt_b64"], validate=True)
        if raw != reasoner.prompt(snapshots[key][tick]) or sha256(raw).hexdigest() != row["prompt_sha256"]:
            raise ValueError(f"R prompt failed independent projection check: {key}/{tick}")
        if row["output"] != reasoner.parse(row["raw"]):
            raise ValueError(f"R output diverged from raw response: {key}/{tick}")
    return keyed


def blind_export(snapshots, branches, blind_key=None):
    blind_key = token_bytes(32) if blind_key is None else blind_key
    if len(blind_key) != 32:
        raise ValueError("blind export key must be 32 bytes")
    packet, mapping = [], {}
    for branch in (name for name in ("R", "K", "RC") if name in branches):
        for case_id, ticks in snapshots.items():
            for tick, seen in ticks.items():
                out = branches[branch][case_id][tick]
                if out is None or out["decision"] != "review":
                    continue
                message = data.canonical([branch, case_id, tick]).encode()
                opaque = digest(blind_key, b"id:" + message, "sha256")[:16].hex()
                clean = {field: out[field] for field in reasoner.FIELDS}
                for field in ("support", "counterevidence"):
                    clean[field] = sorted(set(clean[field]))
                for field in ("claim", "counterevidence_handling", "missing"):
                    if clean[field]:
                        clean[field] = " ".join(clean[field].split())
                packet.append({"review_id": opaque, "input": seen, "submission": clean})
                mapping[opaque] = [branch, case_id, tick]
    packet.sort(key=lambda row: digest(blind_key, b"order:" + row["review_id"].encode(), "sha256"))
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


def merge_tuning(tuning, rc):
    return {**tuning, **rc, "outputs": {**tuning["outputs"], **rc["outputs"]}}


def branch_report(prepared, outputs, grades=None, *, timing_only=False):
    _, labels, retro, _ = prepared
    rows = assess_all(prepared, outputs, grades, timing_only=timing_only)
    result = scoring.summarize(rows, timing_only=timing_only)
    result["pair_direction"] = scoring.pair_directions(labels, retro, outputs)
    result["blocks"] = {
        block: scoring.summarize([r for r in rows if r["block"] == block], timing_only=timing_only)
        for block in sorted({r["block"] for r in rows})
    }
    mechanisms = defaultdict(list)
    for row in rows:
        mechanism = retro[row["case_id"]].get("mechanism")
        if mechanism is not None:
            mechanisms[mechanism].append(row)
    result["mechanisms"] = {}
    for mechanism, group in sorted(mechanisms.items()):
        keys = {row["case_id"] for row in group}
        result["mechanisms"][mechanism] = {
            **scoring.summarize(group, timing_only=timing_only),
            "pair_direction": scoring.pair_directions(labels, {key: retro[key] for key in sorted(keys)}, outputs),
        }
    return result, rows


def evaluate(prepared, tuning, first, repeat, runtime, directory, grade_path=None, *,
             diagnostic_v1=True, blind_key=None):
    _, _, retro, snapshots = prepared
    r = {k: {t: first[k, t]["output"] for t in ticks} for k, ticks in snapshots.items()}
    baselines = {name: {key: {int(t): out for t, out in ticks.items()} for key, ticks in outputs.items()}
                 for name, outputs in tuning["outputs"].items()}
    branches = {"R": r, **baselines}
    blind_key = token_bytes(32) if blind_key is None else blind_key
    packet, mapping = blind_export(snapshots, branches, blind_key)
    grades = read_grades(grade_path, mapping)
    results, rows_by_branch = {}, {}
    for name, outputs in branches.items():
        results[name], rows_by_branch[name] = branch_report(
            prepared, outputs, grades.get(name), timing_only=name == "T"
        )
    floors, ceilings = {}, {}
    for name, report in results.items():
        blocks = report["blocks"].values()
        if name == "T":
            upper = confirmed = sum(block["on_time"]["count"] > 0 for block in blocks)
            possible_ceiling = definite_ceiling = sum(block["on_time"]["rate"] == 1 for block in blocks)
        else:
            upper = sum(block["primary_lower_upper"][1] > 0 for block in blocks)
            confirmed = sum(block["primary_lower_upper"][0] > 0 for block in blocks)
            possible_ceiling = sum(block["primary_lower_upper"][1] == block["on_time"]["n"] and
                                   block["on_time"]["n"] > 0 for block in blocks)
            definite_ceiling = sum(block["primary_lower_upper"][0] == block["on_time"]["n"] and
                                   block["on_time"]["n"] > 0 for block in blocks)
        floors[name] = {"blocks_with_possible_success": upper, "blocks_with_confirmed_success": confirmed}
        ceilings[name] = {"possible": possible_ceiling, "confirmed": definite_ceiling}
    total_blocks = len(results["K"]["blocks"])
    majority = total_blocks / 2
    # K has the additional plan requirement of success on strictly more than half.
    floor_required = {name: (total_blocks // 2 + 1 if name == "K" else (total_blocks + 1) // 2)
                      for name in floors}
    failed = (any(item["blocks_with_possible_success"] < floor_required[name]
                  for name, item in floors.items())
              or any(item["confirmed"] > majority for item in ceilings.values()))
    passed = (all(item["blocks_with_confirmed_success"] >= floor_required[name]
                  for name, item in floors.items())
              and all(item["possible"] <= majority for item in ceilings.values()))
    diagnostic = {"passed": None if diagnostic_v1 else False if failed else True if passed else None,
                  "diagnostic_v1": diagnostic_v1, "floors": floors, "ceilings": ceilings,
                  "floor_required": floor_required,
                  "total_blocks": total_blocks}
    differences = {f"R_minus_{other}": {
        field: scoring.bootstrap(rows_by_branch["R"], rows_by_branch[other], field)
        for field in ("primary", "machine", "basis_proxy", "false_warning")
    } for other in ("K", "RC") if other in rows_by_branch}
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
               "6.4": None if repeat is None else compare_r(first, repeat), "6.5": runtime_gate, "bootstrap": differences,
               "manual_items": len(packet), "manual_double_grade": sum(r.get("double_grade", False) for r in packet)}
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    (directory / "blind-secret-private").write_bytes(blind_key)
    for filename, obj in (("summary", summary), ("rows-private", rows_by_branch),
                          ("blind-key-private", mapping), ("K-T", tuning)):
        (directory / f"{filename}.json").write_text(data.canonical(obj) + "\n")
    (directory / "blind-to-grade.jsonl").write_text("".join(data.canonical(row) + "\n" for row in packet))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--tune-only", action="store_true")
    parser.add_argument("--rc-only", action="store_true")
    parser.add_argument("--rc-rules", choices=("v1", "v2"), default="v1")
    parser.add_argument("--rc", type=Path)
    parser.add_argument("--tuning", type=Path)
    parser.add_argument("--first", type=Path)
    parser.add_argument("--repeat", type=Path)
    parser.add_argument("--grades", type=Path)
    parser.add_argument("--blind-key", type=Path, help="original private key from the blind export")
    data.add_split_options(parser)
    args = parser.parse_args()
    if args.grades and not args.blind_key:
        parser.error("--grades requires the original --blind-key")
    prepared = prepare(args.fixture_revision, args.fixture_directory)
    if args.rc_only:
        result = (tune_rc_v2 if args.rc_rules == "v2" else tune_rc)(prepared)
        args.directory.mkdir(parents=True, exist_ok=False, mode=0o700)
        (args.directory / "RC.json").write_text(data.canonical(result) + "\n")
        report = scoring.summarize(assess_all(prepared, result["outputs"]["RC"]))
        print(data.canonical({"RC": result["RC"], "report": report, "pairs": scoring.pair_directions(
            prepared[1], prepared[2], result["outputs"]["RC"]),
            "leave_block_out": result.get("RC_leave_block_out")}))
        return
    if args.tune_only:
        if args.first or args.repeat or args.grades or args.tuning:
            parser.error("--tune-only does not accept other options")
        result = tune(prepared)
        if args.fixture_revision:
            result = merge_tuning(result, tune_rc(prepared))
        args.directory.mkdir(parents=True, exist_ok=False, mode=0o700)
        (args.directory / "K-T.json").write_text(data.canonical(result) + "\n")
        for lexical in (True, False):
            print(data.canonical(shortcut.cross_validate(prepared[-1], prepared[2], lexical=lexical)))
        print(data.canonical({"K": result["K"], "T": result["T"], "trials": len(result["search"])}))
        return
    if not (args.first and args.tuning) or (not args.fixture_revision and not args.repeat):
        parser.error("provide the tuning output and R run(s): v1 requires a repeat")
    tuning = json.loads(args.tuning.read_text())
    if args.rc:
        tuning = merge_tuning(tuning, json.loads(args.rc.read_text()))
    first = read_r(args.first, prepared[-1])
    repeat = read_r(args.repeat, prepared[-1]) if args.repeat else None
    runtime = json.loads(args.first.with_name("runtime.json").read_text())
    print(data.canonical(evaluate(prepared, tuning, first, repeat, runtime, args.directory, args.grades,
                                 diagnostic_v1=args.fixture_revision is None,
                                 blind_key=args.blind_key.read_bytes() if args.blind_key else None)))


if __name__ == "__main__":
    main()
