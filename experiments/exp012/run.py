"""EXP-012 harness: run the incremental engine and the full-recompute control through one interface.

Modes
  dev         dev cases and one dev-seed synthetic stream; for development only
  preflight   validate the registered inputs and print their hashes; runs no engine on them
  evaluate    the registered batch (evaluation cases + registered synthetic streams); needs the pinned registration
  template    empty hand-label sheet for the evaluation cases (Reviewer fills it before seeing any engine output)
  labels      compare a sealed hand-label sheet with the checkpoints written by `evaluate`

No model, no network. CPU and standard library only.
"""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import random
from statistics import median
import sys
from time import perf_counter_ns
import tracemalloc

from experiments.exp012.baseline import FullRecompute
from experiments.exp012.contract import ContractError, check_stream, fingerprint
from experiments.exp012.engine import Incremental
from experiments.exp012.mutants import MUTANTS

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
DEV_CASES = HERE / "dev_cases.json"
EVAL_CASES = HERE / "cases.json"
REGISTRATION = ROOT / "docs/experiments/EXP-012-late-linking/registration.sha256"
# Registered synthetic streams for the batch. The dev seed is different and is the only one used before review.
EVAL_SIZES = (250, 500, 1000, 2000)
EVAL_SEEDS = (12011, 12012, 12013)
DEV_SEED, DEV_SIZE = 7, 300
MUTANT_SIZE = 500
FORBIDDEN = {"edge", "edges", "link", "links", "pair", "pairs", "candidate", "candidates", "label", "labels",
             "risk", "expected"}


def load_cases(path, split):
    raw = json.loads(Path(path).read_text())
    if raw.get("experiment") != "EXP-012" or raw.get("synthetic") is not True or raw.get("split") != split:
        raise ContractError(f"{path}: not a synthetic EXP-012 {split} file")
    cases = {}
    for name, case in raw["cases"].items():
        if set(case) != {"purpose", "events"}:
            raise ContractError(f"{name}: a case has only purpose and events")
        cases[name] = {"purpose": case["purpose"], "events": check_stream(case["events"])}
    return cases


def no_given_answers(path):
    """The input files carry events only: no edge, candidate pair or risk label anywhere in them."""
    found = []

    def walk(value, where):
        if isinstance(value, dict):
            for key, item in value.items():
                if key.lower() in FORBIDDEN:
                    found.append(f"{where}.{key}")
                walk(item, f"{where}.{key}")
        elif isinstance(value, list):
            for index, item in enumerate(value):
                walk(item, f"{where}[{index}]")

    walk(json.loads(Path(path).read_text()), "$")
    return found


# ---- synthetic streams for volume, time and memory -------------------------------------------------------------
def synthetic_stream(seed, size):
    """A valid event stream with late arrivals, corrections, copies, deletes, grants, replays and old versions."""
    rng = random.Random(seed)
    grants = [f"g{i}" for i in range(4)]
    scopes, namespaces = ["s0", "s1"], ["ma-hd", "ma-kh"]
    n_artifacts, n_values = max(4, size // 3), max(4, size // 25)
    events, versions, live, revoked, pending = [], {}, {}, set(), []
    counter = 0

    def next_id(prefix):
        nonlocal counter
        counter += 1
        return f"{prefix}{counter}"

    def value():
        return "0000" if rng.random() < 0.04 else f"V-{rng.randrange(n_values)}"

    def interval(now):
        start = max(0, now - rng.randrange(0, 60))
        return [start, None if rng.random() < 0.3 else start + rng.randrange(5, 120)]

    def mention(now, mid, version, base=None, **change):
        record = dict(base) if base else {
            "mention_id": mid, "artifact": f"art{rng.randrange(n_artifacts)}", "scope": rng.choice(scopes),
            "namespace": rng.choice(namespaces), "value": value(), "valid": interval(now),
            "origin": f"obs{mid}", "derived_from": None, "access": rng.choice(grants)}
        record.update(change, mention_id=mid, version=version)
        return {"event_id": next_id("e"), "known_at": now, "op": "mention", "mention": record}

    for now in range(size):
        due = [e for e in pending if e[0] <= now]
        if due:
            pending.remove(due[0])
            event = dict(due[0][1], known_at=now)
        else:
            roll = rng.random()
            mids = sorted(live)
            if roll < 0.06 and events:
                event = dict(rng.choice(events), known_at=now)          # replay with the same event id
                if event["op"] in ("mention", "delete") and rng.random() < 0.3:
                    event["event_id"] = next_id("e")                    # same version delivered under a new id
            elif roll < 0.21 and mids:                                   # correction: new key or new interval
                mid = rng.choice(mids)
                top = max(versions[mid])
                change = {"value": value()} if rng.random() < 0.7 else {"valid": interval(now)}
                if rng.random() < 0.2:                                   # v+2 now, v+1 arrives a few steps later
                    late = mention(now, mid, top + 1, live[mid], **change)
                    pending.append((now + rng.randrange(1, 6), late))
                    versions[mid].add(top + 1)
                    top += 1
                event = mention(now, mid, top + 1, live[mid], **change)
            elif roll < 0.29 and mids:                                   # copy, sometimes of a mention not yet seen
                source = rng.choice(mids) if rng.random() < 0.85 else f"m{counter + rng.randrange(1, 4)}"
                base = live.get(source) or mention(now, "tmp", 1)["mention"]
                mid = next_id("m")
                event = mention(now, mid, 1, base, origin=f"ocr{mid}", derived_from=source,
                                artifact=base["artifact"] if rng.random() < 0.5 else f"art{rng.randrange(n_artifacts)}",
                                access=rng.choice(grants))
            elif roll < 0.36 and mids:                                   # delete with a tombstone version
                mid = rng.choice(mids)
                event = {"event_id": next_id("e"), "known_at": now, "op": "delete", "mention_id": mid,
                         "version": max(versions[mid]) + 1}
            elif roll < 0.41:
                grant = rng.choice(grants)
                event = {"event_id": next_id("e"), "known_at": now, "op": "grant" if grant in revoked else "revoke",
                         "grant": grant}
            else:
                event = mention(now, next_id("m"), 1)
        events.append(event)
        if event["op"] == "mention":
            record = event["mention"]
            versions.setdefault(record["mention_id"], set()).add(record["version"])
            if record["version"] == max(versions[record["mention_id"]]):
                live[record["mention_id"]] = record
        elif event["op"] == "delete":
            versions[event["mention_id"]].add(event["version"])
            live.pop(event["mention_id"], None)
        elif event["op"] == "revoke":
            revoked.add(event["grant"])
        elif event["op"] == "grant":
            revoked.discard(event["grant"])
    return check_stream(events)


# ---- comparison ------------------------------------------------------------------------------------------------
def edge_id(edge):
    return (edge["scope"], edge["namespace"], edge["value"], *edge["artifacts"])


def compare(got, want):
    """Missing links (in the control, not in the engine), stale links still shown, and links with other support."""
    g, w = {edge_id(e): e for e in got}, {edge_id(e): e for e in want}
    return {"missing": sorted(map(list, w.keys() - g.keys())), "extra": sorted(map(list, g.keys() - w.keys())),
            "support_differs": sorted(list(k) for k in g.keys() & w.keys() if g[k] != w[k])}


def difference(got, want):
    """The differing parts themselves, kept only for disagreements: the engine's view and the control's view."""
    g, w = {edge_id(e): e for e in got}, {edge_id(e): e for e in want}
    return [{"edge": list(k), "incremental": g.get(k), "full_recompute": w.get(k)}
            for k in sorted(g.keys() | w.keys()) if g.get(k) != w.get(k)]


def project(state):
    """What a hand label states about a link: the key, the two artifacts, valid time and root pairs."""
    return sorted(({"artifacts": e["artifacts"], "scope": e["scope"], "namespace": e["namespace"], "value": e["value"],
                    "valid": e["valid"], "roots": sorted({tuple(p["roots"]) for p in e["proofs"]})}
                   for e in state), key=lambda e: (e["scope"], e["namespace"], e["value"], e["artifacts"]))


def run_stream(events, *, keep_states=False, incremental=Incremental):
    """Apply every event to both engines in the same order; compare after each event and per known-time prefix.

    A step or prefix that disagrees also carries `parts`: the differing links as each side shows them.
    """
    engines = {"incremental": incremental(), "full_recompute": FullRecompute()}
    steps = []
    for index, event in enumerate(events, 1):
        step = {"step": index, "event_id": event["event_id"], "op": event["op"], "known_at": event["known_at"]}
        for name, engine in engines.items():
            start = perf_counter_ns()
            stats = engine.apply(event)
            step[name] = stats | {"ns": perf_counter_ns() - start}
        diff = compare(engines["incremental"].state(), engines["full_recompute"].state())
        step["agree"] = not any(diff.values())
        step["diff"] = diff
        if not step["agree"]:
            step["parts"] = difference(engines["incremental"].state(), engines["full_recompute"].state())
        step["edges"] = len(engines["full_recompute"].state())
        if keep_states:
            step["state"] = project(engines["full_recompute"].state())
            step["state_incremental"] = project(engines["incremental"].state())
        steps.append(step)
    prefixes = []
    for known_at in sorted({event["known_at"] for event in events}):
        got, want = engines["incremental"].as_of(known_at), engines["full_recompute"].as_of(known_at)
        diff = compare(got, want)
        row = {"known_at": known_at, "agree": not any(diff.values()), "diff": diff}
        if not row["agree"]:
            row["parts"] = difference(got, want)
        prefixes.append(row)
    return steps, prefixes


def mismatches(steps, prefixes, **where):
    """Sparse list of every disagreement, enough to reproduce it: where (case or seed and size), the step and
    event id or the known-time prefix, the kinds of difference and the differing links themselves."""
    rows = [where | {"check": "step", "step": s["step"], "event_id": s["event_id"], "known_at": s["known_at"],
                     "diff": s["diff"], "parts": s["parts"]} for s in steps if not s["agree"]]
    rows += [where | {"check": "as_of", "known_at": p["known_at"], "diff": p["diff"], "parts": p["parts"]}
             for p in prefixes if not p["agree"]]
    return rows


def peak_memory(events, cls):
    tracemalloc.start()
    engine = cls()
    for event in events:
        engine.apply(event)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def mutant_disagreement(events):
    """Steps at which each deliberately broken engine differs from the full recompute."""
    control, states = FullRecompute(), []
    for event in events:
        control.apply(event)
        states.append(control.state())
    out = {}
    for cls in MUTANTS:
        engine, bad = cls(), 0
        for event, want in zip(events, states):
            engine.apply(event)
            bad += any(compare(engine.state(), want).values())
        out[cls.name] = bad
    return out


def summarize(steps, prefixes):
    """Totals per stream and per event type.

    Units differ by design and are never one number:
      inc_candidate_visits  index entries the incremental engine met, directed (a pair whose two ends both changed
                            is met twice; unusable partners are met too)
      inc_pair_checks       undirected pairs of usable same-key mentions the incremental engine checked, once each
      full_pair_checks      undirected pairs of usable same-key mentions the full recompute checked, once each
      inc_rechecked         touched mentions whose root resolved (usable) and were looked up again
      full_resolved         current mentions whose root the full recompute resolved
      inc_retracted         proofs removed through the proof index; split into direct and via_copy
    Time covers `apply` only.
    """
    by_op = {}
    for step in steps:
        inc, full = step["incremental"], step["full_recompute"]
        row = by_op.setdefault(step["op"], {"events": 0, "inc_candidate_visits": 0, "inc_pair_checks": 0,
                                            "full_pair_checks": 0, "inc_rechecked": 0, "full_resolved": 0,
                                            "inc_retracted": 0, "inc_ns": [], "full_ns": []})
        row["events"] += 1
        row["inc_candidate_visits"] += inc["candidate_visits"]
        row["inc_pair_checks"] += inc["pair_checks"]
        row["full_pair_checks"] += full["pair_checks"]
        row["inc_rechecked"] += inc["rechecked"]
        row["full_resolved"] += full["resolved"]
        row["inc_retracted"] += inc["proofs_retracted"]
        row["inc_ns"].append(inc["ns"])
        row["full_ns"].append(full["ns"])
    for row in by_op.values():
        for side in ("inc", "full"):
            values = sorted(row.pop(f"{side}_ns"))
            row[f"{side}_ms"] = round(sum(values) / 1e6, 3)
            row[f"{side}_median_us"] = round(median(values) / 1000, 1)
            row[f"{side}_p95_us"] = round(values[min(len(values) - 1, int(0.95 * len(values)))] / 1000, 1)
    total = lambda side, key: sum(s[side][key] for s in steps)
    return {"events": len(steps), "steps_agree": sum(s["agree"] for s in steps),
            "prefixes": len(prefixes), "prefixes_agree": sum(p["agree"] for p in prefixes),
            "stale_shown_steps": sum(bool(s["diff"]["extra"]) for s in steps),
            "missing_steps": sum(bool(s["diff"]["missing"]) for s in steps),
            "support_differs_steps": sum(bool(s["diff"]["support_differs"]) for s in steps),
            "final_edges": steps[-1]["edges"] if steps else 0,
            "max_edges": max((s["edges"] for s in steps), default=0),
            "stream_mix": {
                "corrections": sum(s["incremental"]["cause"] == "sua" for s in steps),
                "deletes_applied": sum(s["incremental"]["cause"] == "rut" for s in steps),
                "revokes_applied": sum(s["incremental"]["cause"] == "mat_quyen" for s in steps),
                "duplicate_events": sum(s["incremental"]["duplicate"] == "event" for s in steps),
                "duplicate_versions": sum(s["incremental"]["duplicate"] == "version" for s in steps),
                "late_old_versions": sum(s["incremental"]["stale_version"] for s in steps)},
            # Touched mentions: `direct` are touched by the event itself (several originals under one grant,
            # or a copy carrying that grant); `via_copies` are reached only by walking down copy chains.
            "touched": {"direct": total("incremental", "direct"), "via_copies": total("incremental", "via_copies"),
                        "steps_with_via_copies": sum(s["incremental"]["via_copies"] > 0 for s in steps)},
            "inc_retracted": total("incremental", "proofs_retracted"),
            "inc_retracted_direct": total("incremental", "proofs_retracted_direct"),
            "inc_retracted_via_copy": total("incremental", "proofs_retracted_via_copy"),
            "inc_candidate_visits": total("incremental", "candidate_visits"),
            "inc_pair_checks": total("incremental", "pair_checks"),
            "full_pair_checks": total("full_recompute", "pair_checks"),
            "inc_rechecked": total("incremental", "rechecked"),
            "full_resolved": total("full_recompute", "resolved"),
            "inc_ms": round(sum(s["incremental"]["ns"] for s in steps) / 1e6, 2),
            "full_ms": round(sum(s["full_recompute"]["ns"] for s in steps) / 1e6, 2),
            "by_op": by_op}


def scaling(seed, size, memory=True, incremental=Incremental):
    events = synthetic_stream(seed, size)
    steps, prefixes = run_stream(events, incremental=incremental)
    result = {"seed": seed, "size": size, "stream": fingerprint(events)} | summarize(steps, prefixes)
    result["mismatches"] = mismatches(steps, prefixes, seed=seed, size=size)
    if memory:
        result["inc_peak_bytes"] = peak_memory(events, Incremental)
        result["full_peak_bytes"] = peak_memory(events, FullRecompute)
    return result


# ---- registration ----------------------------------------------------------------------------------------------
def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def verify_registration(path=REGISTRATION):
    problems = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            target = ROOT / name.strip()
            if not target.exists() or file_hash(target) != digest:
                problems.append(name.strip())
    return problems


def environment():
    return {"python": sys.version.split()[0], "platform": platform.platform(), "cpus": os.cpu_count()}


# ---- modes -----------------------------------------------------------------------------------------------------
def dev():
    cases = load_cases(DEV_CASES, "dev")
    report = {"cases": {}}
    for name, case in cases.items():
        steps, prefixes = run_stream(case["events"])
        report["cases"][name] = summarize(steps, prefixes) | {"mutants": mutant_disagreement(case["events"])}
    report["synthetic_dev"] = scaling(DEV_SEED, DEV_SIZE)
    report["synthetic_dev"]["mutants"] = mutant_disagreement(synthetic_stream(DEV_SEED, DEV_SIZE))
    return report


def preflight():
    report = {"environment": environment(), "files": {}}
    for path, split in ((DEV_CASES, "dev"), (EVAL_CASES, "eval")):
        cases = load_cases(path, split)
        report["files"][path.name] = {"sha256": file_hash(path), "cases": len(cases),
                                      "events": sum(len(c["events"]) for c in cases.values()),
                                      "given_answers": no_given_answers(path)}
    report["streams"] = {f"{seed}-{size}": fingerprint(synthetic_stream(seed, size))
                         for seed in EVAL_SEEDS for size in EVAL_SIZES}
    return report


def evaluate(out_dir):
    problems = verify_registration()
    if problems:
        raise SystemExit(f"registration does not match: {problems}")
    out_dir.mkdir(parents=True, exist_ok=False)
    cases = load_cases(EVAL_CASES, "eval")
    checkpoints, results = {}, {"environment": environment(), "cases": {}, "scaling": []}
    for name, case in cases.items():
        steps, prefixes = run_stream(case["events"], keep_states=True)
        checkpoints[name] = [{"step": s["step"], "event_id": s["event_id"], "full_recompute": s.pop("state"),
                              "incremental": s.pop("state_incremental")} for s in steps]
        results["cases"][name] = {"summary": summarize(steps, prefixes), "steps": steps, "prefixes": prefixes,
                                  "mismatches": mismatches(steps, prefixes, case=name),
                                  "mutants": mutant_disagreement(case["events"])}
    for size in EVAL_SIZES:
        for seed in EVAL_SEEDS:
            results["scaling"].append(scaling(seed, size))
    results["scaling_mutants"] = {f"{seed}-{MUTANT_SIZE}": mutant_disagreement(synthetic_stream(seed, MUTANT_SIZE))
                                  for seed in EVAL_SEEDS}
    (out_dir / "checkpoints.json").write_text(json.dumps(checkpoints, ensure_ascii=False, indent=1))
    (out_dir / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
    results["mismatches"] = ([m for r in results["cases"].values() for m in r["mismatches"]]
                             + [m for r in results["scaling"] for m in r["mismatches"]])
    (out_dir / "mismatches.json").write_text(json.dumps(results["mismatches"], ensure_ascii=False, indent=1))
    return {"out": str(out_dir), "mismatches": len(results["mismatches"]),
            "cases": {n: r["summary"] | {"mutants": r["mutants"]} for n, r in results["cases"].items()},
            "scaling_mutants": results["scaling_mutants"],
            "scaling": [{k: v for k, v in r.items() if k not in ("by_op", "mismatches")} | {
                "mismatches": len(r["mismatches"])} for r in results["scaling"]]}


def template():
    cases = load_cases(EVAL_CASES, "eval")
    return {"experiment": "EXP-012", "labeller": None, "sealed_before_outputs": None,
            "cases": {name: [{"step": i, "event_id": e["event_id"], "links": None}
                             for i, e in enumerate(case["events"], 1)] for name, case in cases.items()}}


LINK_FIELDS = {"artifacts", "scope", "namespace", "value", "valid", "roots"}
SIDES = ("incremental", "full_recompute")


def registered_steps():
    """(step, event_id) of every step of every registered evaluation case, in order."""
    return {name: [(row["step"], row["event_id"]) for row in rows] for name, rows in template()["cases"].items()}


def check_labels(sheet):
    """§8: every registered case and every step, once, in order; the final step labelled; others may be null."""
    if not isinstance(sheet, dict) or sheet.get("experiment") != "EXP-012" or not isinstance(sheet.get("cases"), dict):
        raise ValueError("not an EXP-012 label sheet")
    expected = registered_steps()
    if set(sheet["cases"]) != set(expected):
        raise ValueError("the sheet must list exactly the registered evaluation cases")
    for name, rows in sheet["cases"].items():
        if not isinstance(rows, list) or any(not isinstance(r, dict) or set(r) != {"step", "event_id", "links"}
                                             for r in rows):
            raise ValueError(f"{name}: a label row has step, event_id and links only")
        if [(r["step"], r["event_id"]) for r in rows] != expected[name]:
            raise ValueError(f"{name}: steps must match the registered case exactly, once each, in order")
        if rows[-1]["links"] is None:
            raise ValueError(f"{name}: the final step must be labelled")
        for row in rows:
            if row["links"] is not None and not isinstance(row["links"], list):
                raise ValueError(f"{name} step {row['step']}: links is a list or null")
            for link in row["links"] or []:
                if not isinstance(link, dict) or set(link) != LINK_FIELDS:
                    raise ValueError(f"{name} step {row['step']}: malformed link")


def check_checkpoints(checkpoints):
    """The run output must hold exactly the registered cases and steps, once each, with both sides."""
    expected = registered_steps()
    if not isinstance(checkpoints, dict) or set(checkpoints) != set(expected):
        raise ValueError("checkpoints must list exactly the registered evaluation cases")
    for name, points in checkpoints.items():
        if not isinstance(points, list) or any(
                not isinstance(p, dict) or set(p) != {"step", "event_id", *SIDES} for p in points):
            raise ValueError(f"{name}: a checkpoint has step, event_id, incremental and full_recompute only")
        if [(p["step"], p["event_id"]) for p in points] != expected[name]:
            raise ValueError(f"{name}: checkpoints must match the registered case exactly, once each, in order")
        for point in points:
            for side in SIDES:
                if not isinstance(point[side], list) or any(set(link) != LINK_FIELDS for link in point[side]):
                    raise ValueError(f"{name} step {point['step']}: malformed {side} links")


def normalize_link(link):
    """Artifacts in sorted order; each root pair follows the artifact order, so swap it if the label did not."""
    flip = list(link["artifacts"]) != sorted(link["artifacts"])
    roots = sorted([r[1], r[0]] if flip else list(r) for r in link["roots"])
    return json.dumps({"artifacts": sorted(link["artifacts"]), "scope": link["scope"],
                       "namespace": link["namespace"], "value": link["value"],
                       "valid": [list(i) for i in link["valid"]], "roots": roots},
                      ensure_ascii=False, sort_keys=True)


def compare_labels(sheet, checkpoints):
    """Compare only after both files pass their full structural checks. A null label is a step the labeller
    skipped (§8): it is counted as skipped, never as agreement."""
    check_labels(sheet)
    check_checkpoints(checkpoints)
    report, totals = {}, {"steps": 0, "labelled_steps": 0, "skipped_steps": 0} | {f"{side}_agree": 0 for side in SIDES}
    for name, rows in sheet["cases"].items():
        out = []
        for row, point in zip(rows, checkpoints[name], strict=True):
            if row["links"] is None:
                continue
            labelled = {normalize_link(link) for link in row["links"]}
            entry = {"step": row["step"], "event_id": row["event_id"]}
            for side in SIDES:
                got = {normalize_link(link) for link in point[side]}
                entry[side] = {"agree": got == labelled, "missing": sorted(labelled - got),
                               "extra": sorted(got - labelled)}
            out.append(entry)
        report[name] = {"steps": len(rows), "labelled_steps": len(out), "skipped_steps": len(rows) - len(out),
                        "incremental_agree": sum(e["incremental"]["agree"] for e in out),
                        "full_recompute_agree": sum(e["full_recompute"]["agree"] for e in out), "rows": out}
        for key in ("steps", "labelled_steps", "skipped_steps"):
            totals[key] += report[name][key]
        for side in SIDES:
            totals[f"{side}_agree"] += report[name][f"{side}_agree"]
    return {"totals": totals, "cases": report}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("dev")
    sub.add_parser("preflight")
    run = sub.add_parser("evaluate")
    run.add_argument("--out", type=Path,
                     default=ROOT / ".local/exp012" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S"))
    sub.add_parser("template")
    labels = sub.add_parser("labels")
    labels.add_argument("--sheet", type=Path, required=True)
    labels.add_argument("--checkpoints", type=Path, required=True)
    options = parser.parse_args()
    if options.mode == "dev":
        result = dev()
    elif options.mode == "preflight":
        result = preflight()
    elif options.mode == "evaluate":
        result = evaluate(options.out)
    elif options.mode == "template":
        result = template()
    else:
        result = compare_labels(json.loads(options.sheet.read_text()), json.loads(options.checkpoints.read_text()))
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
