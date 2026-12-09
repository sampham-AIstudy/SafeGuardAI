"""EXP-011 orchestration. `preflight` and `audit` never start a model server or generate text."""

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

from experiments.exp007.adapter import InvalidCandidate
from experiments.exp007.run import (
    BudgetStop, cuda_server, digest, gpu_memory, gpu_samples, http, no_duplicate_keys, stopping_reason,
    timed_out, token_count, write_json,
)
from experiments.exp011.protocol import (
    DECIDE_OUTPUT, DECISION_SCHEMA, DECISION_WITH_MORE, FIRST_PICKS, MORE_PICKS, SELECT_OUTPUT,
    SELECT_SCHEMA, all_request, assert_wire, base_data, blind_view, filter_decision, filter_select,
    load_cases, opened_view, select_request, selected_request, source_state,
)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
DOCS = ROOT / "docs/experiments/EXP-011-source-selection"
REGISTRATION = DOCS / "registration.sha256"
CASES = HERE / "cases.json"
WEIGHTS = ROOT / ".local/exp005-probe/Qwen3-4B-Q4_K_M.gguf"
AUDIT_BINARY = ROOT / ".local/exp010-resource/audit"
VARIANTS = ("giu", "duyet", "phancong", "khongdoc")
CHANGED = {"giu": set(), "duyet": {"T06"}, "phancong": {"T04"}, "khongdoc": {"T06"}}
ORDERS = ("AS", "SA")
CONTEXT, UNIT_INPUT_CAP, UNIT_SECONDS, SESSION_SECONDS = 4096, 9000, 150, 15 * 60
MAX_CALLS = {"A": 1, "S": 3}


def plan():
    cases = load_cases(CASES)
    if tuple(cases) != VARIANTS:
        raise ValueError("unexpected variants")
    units = [(variant, branch) for index, variant in enumerate(VARIANTS) for branch in ORDERS[index % 2]]
    return cases, units


def expected_all(case):
    return base_data(case) | {"documents": opened_view(case, [e["doc_id"] for e in case["catalog"]])}


def expected_selected(case, questions, opened):
    return base_data(case) | {"catalog": case["catalog"], "questions": questions,
                              "opened": opened_view(case, opened)}


def preflight():
    cases, units = plan()
    base = cases["giu"]
    for name, case in cases.items():
        if case["situation"] != base["situation"] or case["catalog"] != base["catalog"]:
            raise ValueError(f"{name}: situation and catalog must be identical in every case")
        differing = {d for d in case["documents"] if case["documents"][d] != base["documents"][d]}
        if differing != CHANGED[name]:
            raise ValueError(f"{name}: documents differ outside the registered change")
        assert_wire(all_request(case), expected_all(case))
        assert_wire(select_request(case), base_data(case) | {"catalog": case["catalog"]})
        for final in (False, True):
            assert_wire(selected_request(case, [], [], final=final), expected_selected(case, [], []))
    select_prompts = {select_request(case)["prompt"] for case in cases.values()}
    if len(select_prompts) != 1:
        raise ValueError("the selection prompt must be identical in every case")
    wire = "\n".join(
        payload["prompt"] for case in cases.values()
        for payload in (all_request(case), select_request(case),
                        selected_request(case, [], list(case["documents"]), final=False))
    )
    for leaked in (*VARIANTS, "EXP-011", "family", "variant", "gold", "expected", "đáp án", "nhãn"):
        if re.search(rf"(?<!\w){re.escape(leaked)}(?!\w)", wire, flags=re.IGNORECASE):
            raise ValueError(f"case metadata reached the prompt: {leaked}")
    return cases, units, {
        "units": len(units),
        "max_generation_calls": sum(MAX_CALLS[b] for _, b in units),
        "max_calls_per_branch": {b: sum(MAX_CALLS[x] for _, x in units if x == b) for b in "AS"},
        "documents": len(base["catalog"]),
        "changed_documents": {k: sorted(v) for k, v in CHANGED.items()},
        "changed_sentences": {name: changed_sentences(base, case) for name, case in cases.items()},
        "picks": {"first": FIRST_PICKS, "more": MORE_PICKS},
        "select_prompt_identical_across_cases": True,
        "model_calls": 0,
    }


def sentences(text):
    return [part for part in re.split(r"(?<=\.) ", text or "") if part]


def changed_sentences(base, case):
    """Sentence-level difference from the base case, for the reviewer to check one meaningful change."""
    result = {}
    for doc_id, text in case["documents"].items():
        if text != base["documents"][doc_id]:
            before, after = sentences(base["documents"][doc_id]), sentences(text)
            result[doc_id] = {"removed": [x for x in before if x not in after],
                              "added": [x for x in after if x not in before] if text is not None else None}
    return result


FILLER = "Cần đối chiếu nguồn T06 và T04 với tin M2 trước khi giao thiết bị. "


def fill(schema, mode):
    """A schema-valid instance: `max` saturates lengths and items, `min` is the smallest legal value."""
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


# Token-count assumptions, not run results: which documents get opened and what the questions say are unknown
# until the model runs. Each scenario fixes both so the cost of a given choice can be compared with reading all.
SHORT_QUESTIONS = ["Ai có quyền duyệt?"]
SCENARIOS = {
    "S{}": ([], []),
    "S{T06}": (["T06"], []),
    "S{T06,T04}": (["T06", "T04"], []),
    "S{T06,T04,T09}": (["T06", "T04", "T09"], []),
    "S{T02,T04,T06,T09}": (["T02", "T04", "T06", "T09"], []),
    "S{T06}+more{T04,T09}": (["T06"], ["T04", "T09"]),
}


def audit():
    """Offline token and grammar audit on the pinned Qwen3-4B vocabulary. No generation."""
    cases, units, static = preflight()
    longest_questions = fill(SELECT_SCHEMA, "max")["questions"]
    items, planned = [], {}

    def add(name, payload, schema, *, grammar=True):
        planned[name] = payload["n_predict"]
        maximal = fill(schema, "max")
        items.append({"name": name, "prompt": payload["prompt"], "schema": schema, "samples": [
            {"name": "max", "text": compact(maximal)},
            {"name": "min", "text": compact(fill(schema, "min"))},
            {"name": "missing_field", "text": compact(dict(list(maximal.items())[1:]))},
            {"name": "array_root", "text": "[]"},
        ] if grammar else []})

    for variant, case in cases.items():
        ids = [entry["doc_id"] for entry in case["catalog"]]
        longest = sorted(ids, key=lambda d: -len(case["documents"][d] or ""))
        add(f"{variant}/A/all", all_request(case), DECISION_SCHEMA)
        add(f"{variant}/S/select", select_request(case), SELECT_SCHEMA)
        # Bounds of the caps: nothing opened, and the six longest documents with the longest questions.
        add(f"{variant}/S/decide_min", selected_request(case, [], [], final=False), DECISION_WITH_MORE)
        add(f"{variant}/S/decide_max", selected_request(case, longest_questions, longest[:FIRST_PICKS], final=False),
            DECISION_WITH_MORE)
        add(f"{variant}/S/final_max",
            selected_request(case, longest_questions, longest[:FIRST_PICKS + MORE_PICKS], final=True), DECISION_SCHEMA)
        for name, (first, more) in SCENARIOS.items():
            add(f"{variant}/{name}/decide", selected_request(case, SHORT_QUESTIONS, first, final=False),
                DECISION_WITH_MORE, grammar=False)
            if more:
                add(f"{variant}/{name}/final", selected_request(case, SHORT_QUESTIONS, first + more, final=True),
                    DECISION_SCHEMA, grammar=False)
        for doc_id in ids:
            # Document length alone, as the reader would see it inside the JSON data.
            items.append({"name": f"{variant}/doc/{doc_id}", "schema": {"type": "string"}, "samples": [],
                          "prompt": compact(opened_view(case, [doc_id])[0])})
    result = subprocess.run([str(AUDIT_BINARY), str(WEIGHTS)], input=json.dumps(items, ensure_ascii=False),
                            capture_output=True, text=True, check=True)
    report, documents, by = [], {}, {}
    for row in json.loads(result.stdout):
        if "/doc/" in row["name"]:
            documents[row["name"]] = row["prompt_tokens"]
            continue
        by[row["name"]] = row["prompt_tokens"]
        if not row["samples"]:
            continue
        samples = {s["name"]: s for s in row["samples"]}
        cap = planned[row["name"]]
        ok = (samples["max"]["accepted"] and samples["min"]["accepted"]
              and not samples["missing_field"]["accepted"] and not samples["array_root"]["accepted"]
              and samples["max"]["tokens_including_eog"] <= cap
              and row["prompt_tokens"] + cap <= CONTEXT)
        report.append({"name": row["name"], "prompt_tokens": row["prompt_tokens"], "n_predict": cap,
                       "max_output_tokens": samples["max"]["tokens_including_eog"],
                       "grammar": {k: v["accepted"] for k, v in samples.items()}, "ok": ok})
    bounds, scenarios = {}, {}
    for variant in VARIANTS:
        select = by[f"{variant}/S/select"]
        bounds[variant] = {
            "A_input": by[f"{variant}/A/all"],
            "S_input_min": select + by[f"{variant}/S/decide_min"],
            "S_input_max": select + by[f"{variant}/S/decide_max"] + by[f"{variant}/S/final_max"],
            "A_output_cap": DECIDE_OUTPUT, "S_output_cap": SELECT_OUTPUT + 2 * DECIDE_OUTPUT,
        }
        scenarios[variant] = {"A": by[f"{variant}/A/all"]} | {
            name: select + by[f"{variant}/{name}/decide"] + by.get(f"{variant}/{name}/final", 0)
            for name in SCENARIOS}
    return static | {
        "weights_sha256": digest(WEIGHTS), "audit_binary_sha256": digest(AUDIT_BINARY),
        "rows": report, "document_tokens": documents, "cap_bounds": bounds,
        "input_token_scenarios": {
            "assumption": ("Input tokens only, counted with the model's tokenizer, for fixed opened sets and the "
                           "fixed questions below; select call included. Not a run result: real picks, questions, "
                           "output tokens and latency are unknown."),
            "questions": SHORT_QUESTIONS, "per_case": scenarios},
        "all_ok": all(r["ok"] for r in report)
        and all(b["A_input"] <= UNIT_INPUT_CAP and b["S_input_max"] <= UNIT_INPUT_CAP for b in bounds.values()),
    }


def verify_registration():
    subprocess.run(["sha256sum", "--quiet", "-c", str(REGISTRATION.relative_to(ROOT))], cwd=ROOT, check=True)


def read_review(path):
    review = json.loads(Path(path).read_text())
    if (review.get("experiment") != "EXP-011" or review.get("decision") != "accept"
            or review.get("registration_sha256") != digest(REGISTRATION)
            or not re.fullmatch(r"[0-9a-f]{64}", review.get("sealed_key_sha256", ""))
            or not review.get("reviewer")):
        raise ValueError("D18 review does not approve this registration")
    return review


def run_unit(branch, case, started_session):
    """One unit. Each call becomes a round recording exactly what it could see and what it returned.

    `delivered` is the answer Khoa would receive, the round it came from and the sources of that round.
    It is the final answer, or the provisional one when the extra round fails on a limit or bad output.
    `seconds_to_delivery` runs until the unit has finished waiting, including a failed extra round.
    After a transport error nothing is delivered; every round recorded so far stays in the row.
    """
    started, cpu_started = monotonic(), process_time()
    calls, rounds = [], []
    row = {"branch": branch, "calls": calls, "rounds": rounds, "issues": [], "questions": None,
           "opened_first": [], "opened_more": [], "delivered": None}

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
        if sum(r["input_tokens"] or 0 for r in calls) > UNIT_INPUT_CAP:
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

    def decide(stage, opened, questions, *, final):
        """Run one decision call; the round is recorded before the call so a failure keeps its sources."""
        if stage == "all":
            payload, expected = all_request(case), expected_all(case)
        else:
            payload = selected_request(case, questions, opened, final=final)
            expected = expected_selected(case, questions, opened)
        assert_wire(payload, expected)
        record = {"stage": stage, "sources": source_state(case, opened), "output": None, "stop": None,
                  "started": monotonic() - started}
        rounds.append(record)
        try:
            output, more, issues = filter_decision(case, opened, call(stage, payload), with_more=not final)
        except BudgetStop as error:
            record["stop"] = str(error)
            raise
        except (InvalidCandidate, json.JSONDecodeError) as error:
            record["stop"] = "unusable_output"
            row["issues"].append(f"{stage}: {error}")
            raise
        except OSError:
            record["stop"] = "transport_error"
            raise
        finally:
            record["ended"] = monotonic() - started
        row["issues"].extend(f"{stage}: {issue}" for issue in issues)
        record["output"] = output
        return len(rounds) - 1, more

    def deliver(index, kind):
        record = rounds[index]
        row["delivered"] = {"round": index, "kind": kind, "decision": record["output"],
                            "sources": record["sources"], "generated_at": record["ended"]}

    try:
        if branch == "A":
            index, _ = decide("all", [entry["doc_id"] for entry in case["catalog"]], None, final=True)
            deliver(index, "final")
        else:
            questions, picks = [], []
            # An unusable selection does not end the unit: the branch answers with nothing opened,
            # and the row records `select_stop` (selection not exercised).
            select = {"stage": "select", "sources": source_state(case, []), "output": None, "stop": None,
                      "started": monotonic() - started}
            rounds.append(select)
            try:
                payload = select_request(case)
                assert_wire(payload, base_data(case) | {"catalog": case["catalog"]})
                questions, picks, issues = filter_select(case, call("select", payload))
                row["issues"].extend(f"select: {issue}" for issue in issues)
                select["output"] = {"questions": questions, "open": picks}
            except BudgetStop as error:
                select["stop"] = row["select_stop"] = str(error)
            except (InvalidCandidate, json.JSONDecodeError) as error:
                select["stop"] = row["select_stop"] = "unusable_output"
                row["issues"].append(f"select: {error}")
            except OSError:
                select["stop"] = "transport_error"
                raise
            finally:
                select["ended"] = monotonic() - started
            row["questions"], row["opened_first"] = questions, list(picks)
            index, more = decide("decide", list(picks), questions, final=False)
            if not more:
                deliver(index, "final")
            else:
                row["opened_more"] = more
                try:
                    final_index, _ = decide("final", list(picks) + more, questions, final=True)
                    deliver(final_index, "final")
                except (BudgetStop, InvalidCandidate, json.JSONDecodeError):
                    row["more_stop"] = rounds[-1]["stop"]
                    deliver(index, "provisional")
    except BudgetStop as error:
        row["unit_stop"] = str(error)
    except (InvalidCandidate, json.JSONDecodeError) as error:
        row["unit_stop"] = "unusable_output"
        row["issues"].append(str(error))
    except OSError as error:
        # URLError and connection resets: the row and its rounds reach raw.jsonl before the batch stops.
        # By protocol nothing is delivered, even a provisional answer that already exists.
        row["unit_stop"] = "transport_error"
        row["issues"].append(f"{type(error).__name__}: {error}")
        row["delivered"] = None
    row["seconds"], row["cpu_seconds"] = monotonic() - started, process_time() - cpu_started
    # The recipient waits for every call of the unit, including a failed extra round.
    row["seconds_to_delivery"] = row["seconds"] if row["delivered"] else None
    row["input_tokens"] = sum(r["input_tokens"] or 0 for r in calls)
    row["output_tokens"] = sum(r["output_tokens"] or 0 for r in calls)
    return row


def opened_any_round(row):
    """Documents opened by any decision round, including a failed or kept-provisional one, for diagnosis only."""
    result = {"read": [], "denied": []}
    for record in row.get("rounds", []):
        if record["stage"] != "select":
            for state in ("read", "denied"):
                result[state] += [d for d in record["sources"][state] if d not in result[state]]
    return result


def run_batch(cases, units, directory, started_session):
    """Every planned unit gets one raw row: run, stopped, or not run with its reason.

    `blind.json` holds only what the recipient would read, under random codes, for both branches.
    """
    blind, mapping = [], {}
    halted = None
    with (directory / "raw.jsonl").open("x") as raw:
        for variant, branch in units:
            if halted is None and monotonic() - started_session >= SESSION_SECONDS:
                halted = "not_run_session_deadline"
            if halted is not None:
                row = {"branch": branch, "variant": variant, "calls": [], "rounds": [], "issues": [],
                       "delivered": None, "unit_stop": halted}
            else:
                baseline, samples = gpu_memory(), []
                with gpu_samples(samples):
                    row = run_unit(branch, cases[variant], started_session)
                row.update(variant=variant, vram_baseline_mib=baseline,
                           vram_peak_mib=max((x for x in samples if x is not None), default=None))
            raw.write(json.dumps(row, ensure_ascii=False) + "\n")
            raw.flush()
            if row.get("unit_stop") == "transport_error":
                halted = "not_run_after_transport_error"
            code = token_hex(8)
            delivered = row.get("delivered")
            mapping[code] = {"variant": variant, "branch": branch, "unit_stop": row.get("unit_stop"),
                             "delivered_kind": delivered["kind"] if delivered else None,
                             "delivered_sources": delivered["sources"] if delivered else None,
                             "opened_any_round": opened_any_round(row)}
            blind.append({"code": code, "recipient": cases[variant]["recipient"],
                          "situation": cases[variant]["situation"],
                          "output": blind_view(delivered["decision"]) if delivered else None})
    random.SystemRandom().shuffle(blind)
    write_json(directory / "blind.json", blind)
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
        directory = ROOT / ".local/exp011" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S")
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
