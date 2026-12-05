"""Execute public probes or the locked, preregistered EXP-004 evaluation."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path
import json
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

from experiments.exp004 import fixture_access, lineage, public, scoring, state, worker


WORKERS = 4


def isolated_network():
    if any(name != "lo" for _, name in socket.if_nameindex()):
        raise ValueError("run EXP-004 in an isolated network namespace")


def by_case(rows):
    result = {state.identifier(row["case_id"]): row for row in rows}
    if not result or len(result) != len(rows):
        raise ValueError("empty split or duplicate case IDs")
    return result


def execute(case, prior, mode, variant, scratch):
    with TemporaryDirectory(prefix="replay-", dir=scratch) as directory:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "experiments.exp004.worker", directory],
            cwd=fixture_access.REPO, input=state.canonical(
                {"case": case, "prior": prior, "mode": mode, "variant": variant}
            ), capture_output=True, check=True,
        )
    return json.loads(result.stdout)


def run_pair(job):
    case, mode, variant, scratch = job
    record = {"case_id": case["case_id"], "family_id": case["family_id"], "mode": mode, "variant": variant}
    passed_input = {key: case[key] for key in ("query", "events", "warm_tick", "eval_tick", "observation_hint_key")}
    first, second = worker.priors(case)
    try:
        forward = [execute(passed_input, prior, mode, variant, scratch) for prior in (first, second)]
        reverse = [execute(passed_input, prior, mode, variant, scratch) for prior in (second, first)]
        same_prior = execute(passed_input, first, mode, variant, scratch)
    except subprocess.CalledProcessError as error:
        return {**record, "error": error.stderr.decode("utf-8", errors="replace").strip()}
    return {**record, "forward": forward, "reverse": reverse, "same_prior": same_prior}


def replay(cases, directory):
    jobs = ((case, mode, variant, directory) for case in cases
            for variant in lineage.VARIANTS for mode in lineage.MODES)
    with ThreadPoolExecutor(max_workers=WORKERS) as pool, (directory / "traces.jsonl").open("xb") as stream:
        for record in pool.map(run_pair, jobs):
            stream.write(state.canonical(record) + b"\n")


def final_check(handoff_path, output, plan, registration, lock):
    auth = fixture_access.authorize(plan, registration, lock)
    controls = public.check()
    if not all(controls.values()):
        raise ValueError(f"public checks failed: {[key for key, good in controls.items() if not good]}")
    output.mkdir(parents=True, exist_ok=False, mode=0o700)
    handoff = fixture_access.Handoff.open(handoff_path, auth)
    cases = list(by_case(handoff.read("cases.jsonl")).values())
    for case in cases:
        state.identifier(case["family_id"])
        worker.priors(case)
    replay(cases, output)

    records = [json.loads(line) for line in (output / "traces.jsonl").read_bytes().splitlines()]
    labels = by_case(handoff.read("labels.jsonl"))
    answers = by_case(handoff.read("expected.jsonl"))
    return score_recorded(auth, cases, records, labels, answers, controls, output)


def score_recorded(auth, cases, records, labels, answers, controls, output):
    from experiments.exp004 import manual

    mismatches = manual.compare(records, answers, labels, by_case(cases))
    report = scoring.score_pairs(records, cases, labels, public_controls=all(controls.values()))
    report["criteria"]["manual_expected"] = not mismatches
    if report["conclusion"] == "supported" and mismatches:
        report["conclusion"] = "inconclusive"
    report.update({"registration": asdict(auth), "public_checks": controls,
                   "manual_mismatches": mismatches, "expected_families": len(answers)})
    (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                                         encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("public", "final"), default="public")
    parser.add_argument("--plan")
    parser.add_argument("--registration")
    parser.add_argument("--lock")
    parser.add_argument("--handoff", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--print-lock-digest", action="store_true")
    args = parser.parse_args()
    try:
        if args.print_lock_digest:
            print(fixture_access.lock_digest())
            return 0
        isolated_network()
        if args.stage == "public":
            if any((args.handoff, args.output, args.plan, args.registration, args.lock)):
                raise ValueError("held-out arguments require the final stage")
            controls = public.check()
            print(json.dumps(controls, ensure_ascii=False, sort_keys=True))
            return 0 if all(controls.values()) else 1
        if args.handoff is None or args.output is None:
            raise ValueError("provide the handoff and a new local output directory")
        report = final_check(args.handoff, args.output, args.plan, args.registration, args.lock)
        print(json.dumps({key: report[key] for key in ("conclusion", "criteria", "near_top3", "activation")},
                         ensure_ascii=False, sort_keys=True))
        return 0
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"EXP-004: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
