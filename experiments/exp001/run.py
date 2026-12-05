"""Run EXP-001 using the separately authored synthetic inputs and references."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from experiments.exp001.policies import POLICIES
from experiments.exp001.scoring import Reference, score, visibility_trace
from simulator.replay import Display, deliveries


FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "exp001"


def load(name: str, *, reference_only: bool) -> dict:
    with (FIXTURES / name).open(encoding="utf-8") as stream:
        value = json.load(stream)
    if value["schema_version"] != 1 or value["synthetic"] is not True:
        raise ValueError(f"{name}: expected version 1 synthetic fixtures")
    if reference_only != (value.get("reference_only") is True):
        raise ValueError(f"{name}: incorrect fixture role")
    return value


def timeline(rows: list[dict]) -> list[Reference]:
    return [Reference(row["tick"], row["state"], row["action"], tuple(row["basis"])) for row in rows]


def run_case(case: dict, policy_name: str, omitted: bool):
    exclusion = case["delete_variant_event"]
    observed = deliveries(
        case["events"], case["horizon_tick"],
        omitted_ids=frozenset({exclusion}) if omitted and exclusion else frozenset(),
    )
    policy = POLICIES[policy_name]()
    display = Display()
    for event in observed:
        display.accept(event, policy.observe(event))
    return observed, tuple(display.changes)


def check_manual(checks: list[dict], cases: dict, labels: dict) -> list[dict]:
    results = []
    for check in checks:
        case = cases[check["case_id"]]
        label = labels[check["case_id"]]
        visible = None if check.get("visibility_trace") == "missing" else [
            (interval["from"], interval["until"]) for interval in check["visible"]
        ]
        request = check.get("request_revoke_tick")
        actual = score(
            timeline(label["source"]), timeline(label[check["variant"]]), case["horizon_tick"],
            visible, requests=() if request is None else (request,),
            updates=tuple(check.get("actual_update_ticks", ())),
            deadline=check.get("first_warning_deadline_tick"),
        )
        expected = check["expected"]
        measured = {key: actual[key] for key in expected}
        results.append({"id": check["id"], "passed": measured == expected,
                        "measured": measured, "expected": expected})
    return results


def run() -> dict:
    case_rows = load("observations.json", reference_only=False)["cases"]
    cases = {case["id"]: case for case in case_rows}
    label_rows = load("reference-labels.json", reference_only=True)["cases"]
    labels = {label["id"]: label for label in label_rows}
    if len(cases) != len(case_rows) or len(labels) != len(label_rows) or cases.keys() != labels.keys():
        raise ValueError("observation and reference case IDs must be unique and match")
    manual = check_manual(load("manual-checks.json", reference_only=True)["checks"], cases, labels)
    if not all(check["passed"] for check in manual):
        return {"manual_checks": manual}

    rows = []
    for policy_name in POLICIES:
        for case_id, case in cases.items():
            label = labels[case_id]
            full, outcomes = run_case(case, policy_name, omitted=False)
            omitted, omitted_outcomes = run_case(case, policy_name, omitted=True)
            dropped = case["delete_variant_event"]
            if dropped and not any(event.id == dropped and event.kind == "delete" for event in full):
                raise ValueError(f"{case_id}: paired intervention must target a delivered deletion")
            if tuple(event for event in full if event.id != dropped) != omitted:
                raise ValueError(f"{case_id}: paired delivery differs outside the selected deletion")
            row = {"case_id": case_id, "baseline": policy_name, "intervention": dropped is not None}
            for variant, observations, changes in (
                ("received", full, outcomes), ("omitted", omitted, omitted_outcomes),
            ):
                row[variant] = {
                    "delivered": [asdict(observation) for observation in observations],
                    "display_changes": [asdict(change) for change in changes],
                    "metrics": score(
                        timeline(label["source"]), timeline(label[variant]), case["horizon_tick"],
                        visibility_trace(changes),
                        requests=tuple(change.tick for change in changes if change.action == "revoke"),
                        updates=tuple(change for change in changes if change.action == "update" and change.accepted),
                        hides=tuple(change for change in changes if change.action == "revoke" and change.accepted),
                    ),
                }
            row["stale_ticks_delta"] = (
                row["omitted"]["metrics"]["post_source_stale_ticks"]
                - row["received"]["metrics"]["post_source_stale_ticks"]
            )
            rows.append(row)
    return {"manual_checks": manual, "pairs": rows}


def summarize(report: dict) -> dict:
    summary = {"checks": len(report["manual_checks"]),
               "checks_passed": sum(check["passed"] for check in report["manual_checks"])}
    if "pairs" not in report:
        summary["mismatches"] = [check for check in report["manual_checks"] if not check["passed"]]
        return summary
    summary["paired_runs"] = len(report["pairs"])
    summary["baselines"] = {}
    for name in POLICIES:
        pairs = [row for row in report["pairs"] if row["baseline"] == name]
        by_variant = {}
        for variant in ("received", "omitted"):
            metrics = [row[variant]["metrics"] for row in pairs]
            by_variant[variant] = {
                key: sum(item[key] for item in metrics if item[key] is not None)
                for key in ("source_has_support", "missed_first", "post_source_stale_ticks",
                            "false_warning_visible_ticks", "still_visible_at_horizon", "wrong_revocation",
                            "expected_updates", "missed_updates", "expected_revocations", "missed_revocations")
            }
        deltas = [row["stale_ticks_delta"] for row in pairs if row["intervention"]]
        summary["baselines"][name] = {
            **by_variant,
            "delete_pairs": len(deltas),
            "delta_positive": sum(delta > 0 for delta in deltas),
            "delta_equal": sum(delta == 0 for delta in deltas),
            "delta_negative": sum(delta < 0 for delta in deltas),
            "delta_ticks": sum(deltas),
        }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="emit individual synthetic traces")
    args = parser.parse_args()
    report = run()
    print(json.dumps(report if args.full else summarize(report), indent=2, sort_keys=True))
    return 0 if "pairs" in report else 1


if __name__ == "__main__":
    raise SystemExit(main())
