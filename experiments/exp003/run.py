"""Run the public rehearsal or the authorized EXP-003 final check."""

import argparse
import json
import subprocess
import sys

from experiments.exp003 import evaluation, fixture_access, loop, public


MODULE = "experiments.exp003.run"


def worker(stage: str, payload: dict) -> dict:
    if stage == "simulate":
        return evaluation.simulate(payload["cases"], tuple(payload["order"]))
    if stage == "evaluate":
        return evaluation.evaluate(payload["runs"], payload["labels"])
    raise ValueError(f"unknown worker stage {stage}")


def fresh_worker(stage: str, payload: dict) -> dict:
    command = subprocess.run(
        [sys.executable, "-B", "-m", MODULE, "--worker", stage],
        input=json.dumps(payload, ensure_ascii=False), text=True, encoding="utf-8",
        stdout=subprocess.PIPE, check=True, cwd=fixture_access.REPO,
    )
    return json.loads(command.stdout)


def exercise(name: str, cases: list[dict], labels, expected) -> dict:
    # Inputs reach both simulation processes first. Nobody reads references or answers until they finish.
    orders = [loop.BRANCHES, loop.BRANCHES[::-1]]
    runs = [fresh_worker("simulate", {"cases": cases, "order": order}) for order in orders]
    reference = labels()
    scored = [fresh_worker("evaluate", {"runs": run, "labels": reference}) for run in runs]
    manual = expected()
    results = scored[0]
    mismatches = evaluation.exact_differences({key: results[key] for key in manual}, manual)
    repeats = evaluation.exact_differences(runs[0], runs[1], "trace")
    repeats += evaluation.exact_differences(results, scored[1], "measurement")
    isolation = results["isolation_issues"]
    return {
        "split": name, "pairs": len(cases), "runs": len(cases) * 2, "orders": orders,
        "criteria": {"paired_isolation": not isolation, "exact": not mismatches, "reversed_equal": not repeats},
        "isolation_issues": isolation, "exact_differences": mismatches, "reverse_differences": repeats,
        "cases": results["cases"], "aggregate": results["aggregate"], "details": results["details"],
        "observations": runs[0], "labels": reference,
    }


def public_check():
    return exercise("public", public.inputs(), public.references,
                    lambda: {"cases": public.expected_cases(), "aggregate": public.expected_aggregate()})


def final_check(plan, fixtures, lock):
    split = fixture_access.authorize(plan, fixtures, lock)
    published = public_check()
    if not all(published["criteria"].values()):
        return {"public": published, "held_out_skipped": "public criteria failed"}
    cases = split.read("cases.json")["cases"]
    if not 3 <= len(cases) <= 4:
        raise ValueError("the planned held-out split contains three or four pairs")

    def expected():
        answer = split.read("expected.json")
        return {"cases": answer["cases"], "aggregate": answer["aggregate"]}

    held_out = exercise("held_out", cases, lambda: split.read("labels.json")["cases"], expected)
    return {"public": published, "held_out": held_out,
            "plan": split.plan, "fixtures": split.fixtures, "lock": split.lock, "digest": split.digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("public", "final"), default="public")
    parser.add_argument("--plan", help="commit of the planned document")
    parser.add_argument("--fixtures", help="commit of the independently registered held-out set")
    parser.add_argument("--lock", help="commit with the run lock and log")
    parser.add_argument("--worker", choices=("simulate", "evaluate"), help=argparse.SUPPRESS)
    parser.add_argument("--print-lock-digest", action="store_true")
    args = parser.parse_args()
    try:
        if args.print_lock_digest:
            print(fixture_access.lock_digest())
            return 0
        if args.worker:
            print(json.dumps(worker(args.worker, json.load(sys.stdin)), ensure_ascii=False, sort_keys=True))
            return 0
        if args.stage == "public":
            if any((args.plan, args.fixtures, args.lock)):
                raise ValueError("final commit arguments are only valid for --stage final")
            report = {"public": public_check()}
        else:
            report = final_check(args.plan, args.fixtures, args.lock)
        print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
        passed = all(all(item["criteria"].values()) for item in report.values() if isinstance(item, dict))
        return 0 if passed else 1
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(2, f"EXP-003: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
