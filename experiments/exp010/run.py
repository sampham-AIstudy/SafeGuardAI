"""EXP-010 orchestration. `preflight` and `audit` never start a model server or generate text."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import re
from secrets import token_hex
import subprocess
from time import monotonic, process_time
from urllib.error import URLError

from experiments.exp007.adapter import InvalidCandidate, model_prefix
from experiments.exp007.run import (
    BudgetStop, cuda_server, digest, gpu_memory, gpu_samples, http, no_duplicate_keys, stopping_reason,
    timed_out, token_count, write_json,
)
from experiments.exp010.protocol import (
    DECISION, F_NOTE, FINAL_OUTPUT, NOTE_OUTPUT, R_NOTE, assert_wire, blind_view, filter_final, filter_note,
    final_request, final_schema, gate, load_cases, note_request,
)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
DOCS = ROOT / "docs/experiments/EXP-010-scope-link"
REGISTRATION = DOCS / "registration.sha256"
CASES = HERE / "cases.json"
WEIGHTS = ROOT / ".local/exp005-probe/Qwen3-4B-Q4_K_M.gguf"
AUDIT_BINARY = ROOT / ".local/exp010-resource/audit"
VARIANTS = ("khop", "hoan", "dao", "thieu")
ORDERS = ("FRD", "RDF", "DFR")
CONTEXT, INPUT_CAP, UNIT_SECONDS, SESSION_SECONDS = 4096, 6144, 150, 25 * 60
CALLS = {"F": 2, "R": 2, "D": 1}


def plan():
    cases = load_cases(CASES)
    if tuple(cases) != VARIANTS:
        raise ValueError("unexpected variants")
    units = []
    for index, variant in enumerate(VARIANTS):
        for method in ORDERS[index % len(ORDERS)]:
            units.append((variant, method))
    return cases, units


def preflight():
    cases, units = plan()
    texts = {name: [event.text for event in case["final"].observations] for name, case in cases.items()}
    varying = {i for i in range(6) if len({texts[name][i] for name in VARIANTS}) > 1}
    if varying != {2}:
        raise ValueError("variants must differ only in O03")
    for variant, case in cases.items():
        if [e.id for e in case["note"].observations] != ["O01", "O02", "O03", "O04"]:
            raise ValueError("note prefix must stop before the rule")
        if [e.id for e in case["final"].observations] != ["O01", "O02", "O03", "O04", "O05", "O06"]:
            raise ValueError("final prefix mismatch")
        for method in "FR":
            assert_wire(note_request(method, case["note"]), case["note"])
            assert_wire(final_request(method, case["final"], None), case["final"], memory=None, method=method)
        assert_wire(final_request("D", case["final"]), case["final"])
    prompts = [final_request("D", c["final"])["prompt"] for c in cases.values()]
    prompts += [request(m, c)["prompt"] for c in cases.values() for m in "FR"
                for request in (lambda m, c: note_request(m, c["note"]), lambda m, c: final_request(m, c["final"], None))]
    wire = "\n".join(prompts)
    for leaked in (*VARIANTS, "EXP-010", "family", "variant", "gold", "expected"):
        if re.search(rf"\b{re.escape(leaked)}\b", wire):
            raise ValueError(f"case metadata reached the prompt: {leaked}")
    return cases, units, {
        "units": len(units), "planned_generation_calls": sum(CALLS[m] for _, m in units),
        "calls_per_method": {m: sum(CALLS[x] for _, x in units if x == m) for m in "FRD"},
        "wire_fields": ["id", "source_id", "text"], "varying_observation": "O03",
        "model_calls": 0,
    }


FILLER = "Sổ kho đạo cụ ghi khung cửa sổ giả thuộc bộ cảnh màn hai theo O03, cần đối chiếu. "


def fill(schema, mode):
    """A schema-valid instance: `max` saturates lengths and items, `min` is the smallest legal value."""
    if "anyOf" in schema:
        return fill(schema["anyOf"][0], mode) if mode == "max" else None
    if "enum" in schema:
        return max(schema["enum"], key=len) if mode == "max" else schema["enum"][0]
    if schema["type"] == "object":
        return {key: fill(value, mode) for key, value in schema["properties"].items()}
    if schema["type"] == "array":
        return [fill(schema["items"], mode) for _ in range(schema["maxItems"])] if mode == "max" else []
    limit = schema.get("maxLength", 64)
    return (FILLER * (limit // len(FILLER) + 1))[:limit] if mode == "max" else ""


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def audit():
    """Offline token and grammar audit on the pinned Qwen3-4B vocabulary. No generation."""
    cases, units, static = preflight()
    memories = {"F": fill(F_NOTE, "max"), "R": fill(R_NOTE, "max")}
    items, planned = [], {}
    for variant, case in cases.items():
        for method in "FRD":
            payloads = {}
            if method != "D":
                payloads["note"] = (note_request(method, case["note"]), F_NOTE if method == "F" else R_NOTE)
                payloads["final_max_memory"] = (final_request(method, case["final"], memories[method]),
                                                final_schema(method))
            payloads["final"] = (final_request(method, case["final"]), final_schema(method))
            for stage, (payload, schema) in payloads.items():
                name = f"{variant}/{method}/{stage}"
                planned[name] = payload["n_predict"]
                maximal, minimal = fill(schema, "max"), fill(schema, "min")
                items.append({"name": name, "prompt": payload["prompt"], "schema": schema, "samples": [
                    {"name": "max", "text": compact(maximal)},
                    {"name": "min", "text": compact(minimal)},
                    {"name": "missing_field", "text": compact(dict(list(maximal.items())[1:]))},
                    {"name": "array_root", "text": "[]"},
                ]})
    result = subprocess.run([str(AUDIT_BINARY), str(WEIGHTS)], input=json.dumps(items, ensure_ascii=False),
                            capture_output=True, text=True, check=True)
    rows = json.loads(result.stdout)
    report = []
    for row in rows:
        samples = {s["name"]: s for s in row["samples"]}
        cap = planned[row["name"]]
        ok = (samples["max"]["accepted"] and samples["min"]["accepted"]
              and not samples["missing_field"]["accepted"] and not samples["array_root"]["accepted"]
              and samples["max"]["tokens_including_eog"] <= cap
              and row["prompt_tokens"] + cap <= CONTEXT)
        report.append({"name": row["name"], "prompt_tokens": row["prompt_tokens"], "n_predict": cap,
                       "max_output_tokens": samples["max"]["tokens_including_eog"],
                       "grammar": {k: v["accepted"] for k, v in samples.items()}, "ok": ok})
    by = {r["name"]: r for r in report}
    unit_inputs = {f"{v}/{m}": by[f"{v}/{m}/note"]["prompt_tokens"] + by[f"{v}/{m}/final_max_memory"]["prompt_tokens"]
                   for v in VARIANTS for m in "FR"}
    return static | {
        "weights_sha256": digest(WEIGHTS), "audit_binary_sha256": digest(AUDIT_BINARY),
        "rows": report, "unit_input_tokens_worst_case": unit_inputs,
        "all_ok": all(r["ok"] for r in report) and max(unit_inputs.values()) <= INPUT_CAP,
    }


def verify_registration():
    subprocess.run(["sha256sum", "--quiet", "-c", str(REGISTRATION.relative_to(ROOT))], cwd=ROOT, check=True)


def read_review(path):
    review = json.loads(Path(path).read_text())
    if (review.get("experiment") != "EXP-010" or review.get("decision") != "accept"
            or review.get("registration_sha256") != digest(REGISTRATION)
            or not re.fullmatch(r"[0-9a-f]{64}", review.get("sealed_key_sha256", ""))
            or not review.get("reviewer")):
        raise ValueError("D18 review does not approve this registration")
    return review


def run_unit(method, case, started_session):
    started, cpu_started = monotonic(), process_time()
    calls = []
    row = {"method": method, "calls": calls, "issues": []}

    def remaining():
        left = min(UNIT_SECONDS - (monotonic() - started), SESSION_SECONDS - (monotonic() - started_session))
        if left <= 0:
            raise BudgetStop("deadline")
        return left

    def call(stage, payload):
        record = {"stage": stage, "input_tokens": None, "output_tokens": None, "stop_reason": "transport_error"}
        calls.append(record)
        try:
            record["input_tokens"] = token_count(payload["prompt"], timeout=remaining())
        except (TimeoutError, URLError) as error:
            if timed_out(error):
                record["stop_reason"] = "deadline"
                raise BudgetStop("deadline") from error
            raise
        if record["input_tokens"] + payload["n_predict"] > CONTEXT:
            record["stop_reason"] = "context_limit"
            raise BudgetStop("context_limit")
        if sum(r["input_tokens"] or 0 for r in calls) > INPUT_CAP:
            record["stop_reason"] = "input_limit"
            raise BudgetStop("input_limit")
        call_started = monotonic()
        try:
            response = http("/completion", payload, timeout=remaining())
            record.update(response=response, output_tokens=response.get("tokens_predicted"),
                          stop_reason=stopping_reason(response, payload["n_predict"]))
        except (TimeoutError, URLError) as error:
            if timed_out(error):
                record["stop_reason"] = "deadline"
                raise BudgetStop("deadline") from error
            raise
        finally:
            record["seconds"] = monotonic() - call_started
        if record["stop_reason"] in {"output_limit", "context_limit"}:
            raise BudgetStop(record["stop_reason"])
        return json.loads(response["content"], object_pairs_hook=no_duplicate_keys)

    memory = None
    if method != "D":
        # A failed note does not stop the unit: the final call still runs with memory=null,
        # and the unit is reported as `memory_missing` (mechanism not exercised).
        try:
            payload = note_request(method, case["note"])
            assert_wire(payload, case["note"])
            memory, issues = filter_note(method, case["note"], call("note", payload))
            row["issues"].extend(issues)
        except BudgetStop as error:
            row["note_stop"] = str(error)
        except (InvalidCandidate, json.JSONDecodeError) as error:
            row["note_stop"] = "unusable_output"
            row["issues"].append(str(error))
        except OSError as error:
            # Transport failure in the note call (tokenize or completion): log the row, skip the final call;
            # run_batch then marks every remaining unit as not run.
            row.update(note_stop="transport_error", unit_stop="transport_error", memory=None, memory_missing=True)
            row["issues"].append(f"{type(error).__name__}: {error}")
            row["seconds"], row["cpu_seconds"] = monotonic() - started, process_time() - cpu_started
            return row
        row["memory"] = memory
        row["memory_missing"] = memory is None
    try:
        payload = final_request(method, case["final"], memory) if method != "D" else final_request("D", case["final"])
        assert_wire(payload, case["final"], memory=memory, method=method)
        final, issues = filter_final(method, case["final"], call("final", payload))
        row["issues"].extend(issues)
        row["final"] = final
        if method == "R":
            row["gate"], row["delivered"] = gate(memory, final)
        else:
            row["gate"], row["delivered"] = "not_applicable", final
    except BudgetStop as error:
        row["unit_stop"] = str(error)
    except (InvalidCandidate, json.JSONDecodeError) as error:
        row["unit_stop"] = "unusable_output"
        row["issues"].append(str(error))
    except OSError as error:
        # URLError and connection resets: the row must still reach raw.jsonl before the batch stops.
        row["unit_stop"] = "transport_error"
        row["issues"].append(f"{type(error).__name__}: {error}")
    row["seconds"], row["cpu_seconds"] = monotonic() - started, process_time() - cpu_started
    return row


def run_batch(cases, units, directory, started_session):
    """Every planned unit gets one raw row: run, stopped, or not run with its reason.

    Two blind packages use independent codes. `blind-delivered.json` holds what would reach the user
    (after the R gate) and is scored and sealed first. `blind-pregate.json` holds the model's own final
    output for every unit and is scored afterwards.
    """
    delivered, pregate, mapping = [], [], {}
    halted = None
    with (directory / "raw.jsonl").open("x") as raw:
        for variant, method in units:
            if halted is None and monotonic() - started_session >= SESSION_SECONDS:
                halted = "not_run_session_deadline"
            if halted is not None:
                row = {"method": method, "variant": variant, "calls": [], "issues": [], "unit_stop": halted}
            else:
                baseline, samples = gpu_memory(), []
                with gpu_samples(samples):
                    row = run_unit(method, cases[variant], started_session)
                row.update(variant=variant, vram_baseline_mib=baseline,
                           vram_peak_mib=max((x for x in samples if x is not None), default=None))
            raw.write(json.dumps(row, ensure_ascii=False) + "\n")
            raw.flush()
            if row.get("unit_stop") == "transport_error":
                halted = "not_run_after_transport_error"
            observations = model_prefix(cases[variant]["final"])
            for package, field in ((delivered, "delivered"), (pregate, "final")):
                code = token_hex(8)
                mapping[code] = {"variant": variant, "method": method, "package": field,
                                 "unit_stop": row.get("unit_stop"), "gate": row.get("gate")}
                package.append({"code": code, "observations": observations,
                                "output": blind_view(row[field]) if field in row else None})
    for package in (delivered, pregate):
        random.SystemRandom().shuffle(package)
    write_json(directory / "blind-delivered.json", delivered)
    write_json(directory / "blind-pregate.json", pregate)
    write_json(directory / "private-mapping.json", mapping)
    if halted == "not_run_after_transport_error":
        raise RuntimeError("transport error; remaining units recorded as not run")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("preflight", "audit", "verify", "run"))
    parser.add_argument("--out", type=Path, help="JSON output for preflight or audit")
    parser.add_argument("--d18-review", help="Reviewer approval JSON; required for run")
    options = parser.parse_args()
    if options.mode == "preflight":
        result = preflight()[2]
    elif options.mode == "audit":
        result = audit()
    elif options.mode == "verify":
        verify_registration()
        result = preflight()[2] | {"registration_sha256": digest(REGISTRATION)}
    else:
        if not options.d18_review:
            parser.error("run requires --d18-review")
        verify_registration()
        review = read_review(options.d18_review)
        cases, units, static = preflight()
        directory = ROOT / ".local/exp010" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S")
        directory.mkdir(parents=True, mode=0o700)
        write_json(directory / "preflight.json", static | {"review": review, "registration_sha256": digest(REGISTRATION)})
        started = monotonic()
        with cuda_server(directory / "server.log") as load_seconds:
            write_json(directory / "load.json", {"load_seconds": load_seconds})
            run_batch(cases, units, directory, started)
        return
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if options.out:
        with options.out.open("x", encoding="utf-8") as stream:
            stream.write(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
