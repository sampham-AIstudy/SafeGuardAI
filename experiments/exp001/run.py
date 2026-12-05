"""Run EXP-001 using the separately authored synthetic inputs and references."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from experiments.exp001.policies import POLICIES, SignalObservation
from experiments.exp001.scoring import Reference, intervals, score, visibility_trace
from simulator.replay import Display, deliveries


FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "exp001"
LABEL_VARIANTS = ("L-go", "L-giu")
DELIVERY_VARIANTS = ("received", "omitted")
EXACT_METRICS = (
    "source_has_support", "missed_first", "first_warning_on_time",
    "source_to_first_warning_ticks", "observe_to_first_warning_ticks",
    "post_source_stale_ticks", "false_warning_visible_ticks",
    "undetermined_warning_visible_ticks", "still_visible_at_horizon",
    "observe_to_request_ticks", "request_to_hidden_ticks", "wrong_revocation",
    "expected_updates", "missed_updates", "expected_revocations", "missed_revocations",
)


def load(name: str, *, reference_only: bool) -> dict:
    with (FIXTURES / name).open(encoding="utf-8") as stream:
        value = json.load(stream)
    if value["schema_version"] != 1 or value["synthetic"] is not True:
        raise ValueError(f"{name}: expected version 1 synthetic fixtures")
    if reference_only != (value.get("reference_only") is True):
        raise ValueError(f"{name}: incorrect fixture role")
    return value


def timeline(rows: list[dict], windows: list[dict] | None = None) -> list[Reference]:
    stops = {}
    if windows is not None:
        stops = {(item["action"], item["from"]): item["until"] for item in windows}
        actions = {(row["action"], row["tick"]) for row in rows if row["action"] in ("update", "revoke")}
        if len(stops) != len(windows) or stops.keys() != actions:
            raise ValueError("action windows must cover each update and revoke exactly once")
    return [
        Reference(row["tick"], row["state"], row["action"], tuple(row["basis"]),
                  stops.get((row["action"], row["tick"])))
        for row in rows
    ]


def scoring_input(label: dict, label_variant: str, delivery: str, horizon: int) -> dict:
    override = label.get(label_variant, {}) if label_variant == "L-giu" else {}
    source = timeline(override.get("source", label["source"]))
    windows = label["acceptance_windows"]
    observed = timeline(override.get(delivery, label[delivery]), windows[label_variant][delivery])
    if not source or not observed or source[0].tick != 0 or observed[0].tick != 0:
        raise ValueError(f"{label['id']}: both label timelines must start at tick 0")
    observed_intervals = list(intervals(observed, horizon))
    actions = [row for row, _ in observed_intervals if row.action in ("create", "update", "revoke")]
    action_ends = [row.tick for row in actions[1:]] + [horizon]
    if any(row.accept_until is not None and not row.tick < row.accept_until <= end
           for row, end in zip(actions, action_ends)):
        raise ValueError(f"{label['id']}: action windows must end within the horizon")
    source_intervals = list(intervals(source, horizon))
    deadline = label["first_warning_deadline_tick"]
    window = windows["first_warning"]
    start = next((row.tick for row, end in source_intervals if row.state == "supported" and row.tick < end), None)
    if start is None:
        if deadline is not None or window is not None:
            raise ValueError(f"{label['id']}: unexpected first-warning deadline or window")
        first_window = None
    else:
        if type(deadline) is not int or not start <= deadline < horizon:
            raise ValueError(f"{label['id']}: invalid first-warning deadline")
        if window is None or not start <= window["from"] < window["until"] <= deadline + 1:
            raise ValueError(f"{label['id']}: invalid first-warning window")
        first_window = (window["from"], window["until"])
    return {"source": source, "observed": observed, "horizon": horizon,
            "deadline": deadline, "first_window": first_window}


def case_deliveries(case: dict, omitted: bool):
    exclusion = case["delete_variant_event"]
    return deliveries(
        case["events"], case["horizon_tick"],
        omitted_ids=frozenset({exclusion}) if omitted and exclusion else frozenset(),
    )


def run_baseline(observed, policy_name: str):
    policy = POLICIES[policy_name]()
    display = Display()
    for event in observed:
        signal = SignalObservation(event.id, event.kind, event.source_tick, event.entity_id, event.marked_signal)
        display.accept(event, policy.observe(signal))
    return tuple(display.changes)


def measurement(expected: dict, actual: dict) -> dict:
    measured = {key: actual[key] for key in expected}
    return {"passed": all(type(measured[k]) is type(v) and measured[k] == v for k, v in expected.items()),
            "measured": measured, "expected": expected}


def check_manual(checks: list[dict], inputs: dict) -> list[dict]:
    results = []
    for check in checks:
        reference = inputs[check["case_id"], "L-go", check["variant"]]
        if "first_warning_deadline_tick" in check and check["first_warning_deadline_tick"] != reference["deadline"]:
            raise ValueError(f"{check['id']}: the manual and case deadlines must agree")
        visible = None if check.get("visibility_trace") == "missing" else [
            (interval["from"], interval["until"]) for interval in check["visible"]
        ]
        request = check.get("request_revoke_tick")
        actual = score(
            **reference, visible=visible, requests=() if request is None else (request,),
            updates=tuple(check.get("actual_update_ticks", ())),
        )
        results.append({"id": check["id"], **measurement(check["expected"], actual)})
    return results


def paired_deliveries(case: dict):
    received, omitted = (case_deliveries(case, skip) for skip in (False, True))
    dropped = case["delete_variant_event"]
    if dropped and not any(event.id == dropped and event.kind == "delete" for event in received):
        raise ValueError(f"{case['id']}: paired intervention must target a delivered deletion")
    if tuple(event for event in received if event.id != dropped) != omitted:
        raise ValueError(f"{case['id']}: paired delivery differs outside the selected deletion")
    return {"received": received, "omitted": omitted}


def exact_references(cases: dict) -> dict:
    expected_rows = load("baseline-checks.json", reference_only=True)["checks"]
    expected = {
        (row["baseline"], row["case_id"], row["variant"], row["label_variant"]): row
        for row in expected_rows
    }
    combinations = {
        (baseline, case, delivery, label) for baseline in POLICIES for case in cases
        for delivery in DELIVERY_VARIANTS for label in LABEL_VARIANTS
    }
    if len(expected) != len(expected_rows) or expected.keys() != combinations:
        raise ValueError("independent exact expectations must cover every baseline, case, delivery and label once")
    if any(not set(EXACT_METRICS).issubset(row["expected"]) for row in expected_rows):
        raise ValueError("each expectation must cover the prescribed exact lifecycle metrics")
    return expected


def measure_baselines(cases: dict, deliveries_by_case: dict, inputs: dict, expected: dict) -> dict:
    rows, checks = [], []
    for policy_name in POLICIES:
        for case_id, case in cases.items():
            row = {"case_id": case_id, "baseline": policy_name, "intervention": case["delete_variant_event"] is not None}
            for delivery, observed in deliveries_by_case[case_id].items():
                changes = run_baseline(observed, policy_name)
                visible = visibility_trace(changes)
                requests = tuple(change.tick for change in changes if change.action == "revoke")
                updates = tuple(change for change in changes if change.action == "update" and change.accepted)
                hides = tuple(change for change in changes if change.action == "revoke" and change.accepted)
                metrics = {}
                for label in LABEL_VARIANTS:
                    actual = score(**inputs[case_id, label, delivery], visible=visible,
                                   requests=requests, updates=updates, hides=hides)
                    metrics[label] = actual
                    reference = expected[policy_name, case_id, delivery, label]
                    checks.append({
                        "baseline": policy_name, "case_id": case_id, "variant": delivery, "label_variant": label,
                        "condition": reference.get("condition"),
                        **measurement(reference["expected"], actual),
                    })
                row[delivery] = {
                    "delivered": [asdict(observation) for observation in observed],
                    "display_changes": [asdict(change) for change in changes],
                    "metrics": metrics,
                }
            row["stale_ticks_delta"] = {
                label: (row["omitted"]["metrics"][label]["post_source_stale_ticks"]
                        - row["received"]["metrics"][label]["post_source_stale_ticks"])
                for label in LABEL_VARIANTS
            }
            rows.append(row)
    return {"baseline_checks": checks, "pairs": rows}


def run(*, manual_only: bool = False, validate_only: bool = False) -> dict:
    case_rows = load("observations.json", reference_only=False)["cases"]
    cases = {case["id"]: case for case in case_rows}
    references = load("reference-labels.json", reference_only=True)
    label_rows = references["cases"]
    labels = {label["id"]: label for label in label_rows}
    if len(cases) != len(case_rows) or len(labels) != len(label_rows) or cases.keys() != labels.keys():
        raise ValueError("observation and reference case IDs must be unique and match")
    if set(references["label_variants"]) != set(LABEL_VARIANTS):
        raise ValueError("reference labels must use both registered ASM-002 variants")
    inputs = {
        (case, label, delivery): scoring_input(labels[case], label, delivery, row["horizon_tick"])
        for case, row in cases.items() for label in LABEL_VARIANTS for delivery in DELIVERY_VARIANTS
    }
    manual = check_manual(load("manual-checks.json", reference_only=True)["checks"], inputs)
    report = {"manual_checks": manual}
    if manual_only or not manual or not all(check["passed"] for check in manual):
        return report

    expected = exact_references(cases)
    deliveries_by_case = {case_id: paired_deliveries(case) for case_id, case in cases.items()}
    report["validated_reference_rows"] = len(expected)
    if validate_only:
        return report
    return {**report, **measure_baselines(cases, deliveries_by_case, inputs, expected)}


def summarize(report: dict) -> dict:
    summary = {"checks": len(report["manual_checks"]),
               "checks_passed": sum(check["passed"] for check in report["manual_checks"])}
    if "validated_reference_rows" in report:
        summary["validated_reference_rows"] = report["validated_reference_rows"]
    if "pairs" not in report:
        summary["mismatches"] = [check for check in report["manual_checks"] if not check["passed"]]
        return summary
    summary["paired_runs"] = len(report["pairs"])
    summary["baseline_runs"] = len(report["pairs"]) * len(DELIVERY_VARIANTS)
    summary["exact_reference_checks"] = len(report["baseline_checks"])
    summary["exact_reference_passed"] = sum(check["passed"] for check in report["baseline_checks"])
    summary["exact_reference_mismatches"] = [check for check in report["baseline_checks"] if not check["passed"]]
    summary["baselines"] = {}
    for label in LABEL_VARIANTS:
        summary["baselines"][label] = {}
        for name in POLICIES:
            pairs = [row for row in report["pairs"] if row["baseline"] == name]
            by_variant = {}
            for delivery in DELIVERY_VARIANTS:
                metrics = [row[delivery]["metrics"][label] for row in pairs]
                by_variant[delivery] = {
                    key: sum(item[key] for item in metrics if item[key] is not None)
                    for key in ("source_has_support", "missed_first", "first_warning_on_time", "post_source_stale_ticks",
                                "false_warning_visible_ticks", "still_visible_at_horizon", "wrong_revocation",
                                "expected_updates", "missed_updates", "extra_updates",
                                "expected_revocations", "missed_revocations")
                }
            deltas = [row["stale_ticks_delta"][label] for row in pairs if row["intervention"]]
            summary["baselines"][label][name] = {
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
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--manual-only", action="store_true", help="verify known-answer traces without measuring the baselines")
    mode.add_argument("--validate-only", action="store_true", help="also check registered inputs without running baselines")
    args = parser.parse_args()
    try:
        report = run(manual_only=args.manual_only, validate_only=args.validate_only)
    except (FileNotFoundError, KeyError, ValueError) as error:
        parser.exit(2, f"EXP-001: {error}\n")
    print(json.dumps(report if args.full else summarize(report), indent=2, sort_keys=True))
    ready = "pairs" in report or args.manual_only or (args.validate_only and "validated_reference_rows" in report)
    checks = report["manual_checks"] + report.get("baseline_checks", [])
    return 0 if ready and checks and all(check["passed"] for check in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
