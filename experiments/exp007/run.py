"""Local EXP-007 orchestration. Static preflight does not start a model."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import file_digest
import json
from pathlib import Path
import random
from secrets import token_hex
import socket
import subprocess
from threading import Event, Thread
from time import monotonic, sleep, process_time
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener

from experiments.exp006.candidates import Prefix, value_key
from experiments.exp007.adapter import (
    InvalidCandidate, filter_candidates, model_prefix, to_exp006_relations, validate_candidates,
)
from experiments.exp007.protocol import (
    blind_decision, decision_request, extraction_request, filter_decision, wire_json,
)

ROOT = Path(__file__).resolve().parents[2]
DEV = ROOT / "experiments/fixtures/exp006/development"
PINS = Path(__file__).with_name("code.sha256")
DIGESTS = {
    "cases.jsonl": "f26d1f6fd091f7c8dceffc5f8c0dc28ad1e87fdb840e223f367b859908ffdee0",
    "labels.jsonl": "d99911bec6ebc81bb7ac8bc2d67c0736606f8129fcabc4bb1197b5d36565fea2",
    "relations.jsonl": "f5451ef6664a2043672e5018665dd0e725ce5b9f7de48ead760a972ba2f6a694",
}
PAIRS = (
    ("E6-5f4ba4ae1ea0", "E6-b5e7ddba1016"),
    ("E6-53cf9a323745", "E6-9310590e537b"),
)
CONTEXT, INPUT_CAP, SECONDS = 4096, 6144, 60
ORDERS = ("SGD", "GDS", "DSG")
EMPTY_GRAPH = {"relations": [], "unresolved": []}
MODEL_ROOT = ROOT / ".local/exp005-probe"
WEIGHTS = MODEL_ROOT / "Qwen3-4B-Q4_K_M.gguf"
GPU = "/usr/lib/wsl/lib/nvidia-smi"
HTTP = build_opener(ProxyHandler({}))
ORIGIN = "http://127.0.0.1:18905"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def read_selected(path):
    wanted = {item for pair in PAIRS for item in pair}
    rows = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row["case_id"] in wanted:
            if row["case_id"] in rows:
                raise ValueError(f"duplicate case in {path.name}")
            rows[row["case_id"]] = row
    if rows.keys() != wanted:
        raise ValueError(f"incomplete study cases in {path.name}")
    return rows


def assert_wire(payload, prefix, *, graph=None):
    # Inspect the serialized ChatML payload before every call.
    data, tail = payload["prompt"].split("\nDữ liệu: ", 1)[1].split("<|im_end|>", 1)
    expected = {"observations": model_prefix(prefix)}
    if graph is not None:
        expected["relations"] = graph["relations"]
    if data != wire_json(expected) or tail != "\n<|im_start|>assistant\n<think>\n\n</think>\n\n":
        raise ValueError("wire projection contains an unexpected field or prefix")


def preflight():
    pins = dict(line.split(maxsplit=1)[::-1] for line in PINS.read_text().splitlines())
    if not all(digest(ROOT / name) == expected for name, expected in pins.items()):
        raise ValueError("registered code hash mismatch")
    hashes = {name: digest(DEV / name) for name in DIGESTS}
    if hashes != DIGESTS:
        raise ValueError("registered development data hash mismatch")
    cases = read_selected(DEV / "cases.jsonl")
    references = read_selected(DEV / "relations.jsonl")
    jobs = {}
    for case_id, case in sorted(cases.items()):
        reference = references[case_id]
        if case["milestones"] != [1, 2, 3] or [row["milestone"] for row in reference["milestones"]] != [1, 2, 3]:
            raise ValueError("milestone mismatch")
        for row in reference["milestones"]:
            tick = row["milestone"]
            prefix = Prefix.from_case(case, tick)
            graph = validate_candidates(prefix, {"relations": row["relations"], "unresolved": []})
            assert_wire(extraction_request(prefix), prefix)
            assert_wire(decision_request(prefix, EMPTY_GRAPH), prefix, graph=EMPTY_GRAPH)
            assert_wire(decision_request(prefix, graph), prefix, graph=graph)
            assert_wire(decision_request(prefix), prefix)
            jobs[(case_id, tick)] = (prefix, graph)
    distinct = {}
    for mode in ("S", "G", "D"):
        bodies = []
        for prefix, graph in jobs.values():
            payload = extraction_request(prefix) if mode == "S" else decision_request(prefix, graph if mode == "G" else None)
            bodies.append(payload["prompt"])
        distinct[mode] = len(set(bodies))
    if len(jobs) != 12 or set(distinct.values()) != {8}:
        raise ValueError("unexpected number of planned or distinct inputs")
    return jobs, {
        "code_sha256": pins, "fixture_sha256": hashes, "planned_prefixes": len(jobs),
        "distinct_inputs": distinct, "wire_fields": ["id", "source_id", "text"],
        "projection_matched_all_branches": True, "gold_relation_ids_visible": True,
        "model_calls": 0,
    }


def http(path, payload=None, *, timeout):
    data = None if payload is None else json.dumps(payload).encode()
    request = Request(ORIGIN + path, data=data, headers={"Content-Type": "application/json"})
    with HTTP.open(request, timeout=timeout) as response:
        return json.load(response)


@contextmanager
def cuda_server(log):
    if {name for _, name in socket.if_nameindex()} != {"lo"}:
        raise RuntimeError("a loopback-only namespace is required")
    if digest(WEIGHTS) != "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5":
        raise ValueError("wrong pinned Qwen3-4B weights")
    manifest = MODEL_ROOT / "SHA256SUMS.cuda"
    if digest(manifest) != "12cfa501db8f4350ee426994c856932c53e8ec358cc800ac3af9d1f76784805a":
        raise ValueError("wrong CUDA manifest")
    subprocess.run(["sha256sum", "-c", manifest.name], cwd=MODEL_ROOT, check=True)
    command = [
        str(MODEL_ROOT / "build-cuda/bin/llama-server"), "-m", str(WEIGHTS),
        "--host", "127.0.0.1", "--port", "18905", "-ngl", "999", "-t", "12", "-tb", "12",
        "-c", "4096", "-np", "1", "-kvu", "-b", "512", "-ub", "512", "-fa", "on",
        "--cache-ram", "0", "--no-context-shift",
    ]
    with log.open("x") as stream, subprocess.Popen(command, stdout=stream, stderr=stream) as server:
        started = monotonic()
        try:
            while monotonic() - started < 30:
                if server.poll() is not None:
                    raise RuntimeError(f"server exited: {server.returncode}")
                try:
                    if http("/health", timeout=1).get("status") == "ok":
                        break
                except (TimeoutError, URLError):
                    sleep(0.1)
            else:
                raise TimeoutError("server health deadline")
            if "offloaded 37/37 layers to GPU" not in log.read_text():
                raise RuntimeError("the server did not offload all layers to CUDA")
            yield monotonic() - started
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


def token_count(text, *, timeout):
    return len(http("/tokenize", {"content": text, "add_special": True, "parse_special": True},
                    timeout=timeout)["tokens"])


def count_registered_inputs(jobs):
    rows = []
    for (case_id, tick), (prefix, graph) in jobs.items():
        stages = {
            "S_extract": extraction_request(prefix), "S_final_empty": decision_request(prefix, EMPTY_GRAPH),
            "G": decision_request(prefix, graph), "D": decision_request(prefix),
        }
        counts = {name: token_count(payload["prompt"], timeout=10) for name, payload in stages.items()}
        if any(counts[name] + payload["n_predict"] > CONTEXT for name, payload in stages.items()):
            raise ValueError("registered prompt does not fit context before inference")
        if counts["S_extract"] + counts["S_final_empty"] > INPUT_CAP:
            raise ValueError("registered S input exceeds shared cap before inference")
        counts["gold_json_including_unresolved"] = token_count(
            json.dumps(graph, ensure_ascii=False, separators=(",", ":")), timeout=10,
        )
        rows.append({"case_id": case_id, "tick": tick, "input_tokens": counts})
    return rows


def graph_agreement(graph, decision):
    """Numeric overlap only. Agreement does not establish causal graph use."""
    edges = graph["relations"]
    sources = {source for edge in edges for source in edge["source_ids"]}
    cited = {item["observation_id"] for item in decision.get("support", [])}
    target, value = decision.get("target_id"), decision.get("requested_value")
    outgoing = [edge for edge in edges if edge["type"] == "request"
                and edge["from"] == {"type": "observation", "value": target}]
    return {
        "support_ids_matched": len(cited & sources), "support_ids_total": len(cited),
        "target_matched": bool(outgoing) if target is not None else None,
        "target_value_matched": any(edge["predicate"] == "requests_value"
                                    and value_key(value) == value_key(edge["to"]["value"])
                                    for edge in outgoing) if target is not None and value is not None else None,
    }


class BudgetStop(Exception):
    """A registered resource limit was reached before another call could finish."""


def stopping_reason(response, limit):
    if response.get("truncated"):
        return "context_limit"
    if (response.get("stop_type") == "limit" or response.get("stopped_limit")
            or (not response.get("stop_type") and (response.get("tokens_predicted") or 0) >= limit)):
        return "output_limit"
    return response.get("stop_type") or "unknown"


def no_duplicate_keys(items):
    result = dict(items)
    if len(result) != len(items):
        raise InvalidCandidate("duplicate JSON keys")
    return result


def timed_out(error):
    return isinstance(error, TimeoutError) or isinstance(getattr(error, "reason", None), TimeoutError)


def run_unit(branch, prefix, gold, calls):
    started = monotonic()
    cpu_started = process_time()

    def remaining():
        left = SECONDS - (monotonic() - started)
        if left <= 0:
            raise BudgetStop("deadline")
        return left

    tokenizations = []

    def call(stage, payload, graph=None):
        assert_wire(payload, prefix, graph=graph)
        tokenize_started = monotonic()
        measurement = {"stage": stage, "input_tokens": None}
        tokenizations.append(measurement)
        try:
            input_tokens = token_count(payload["prompt"], timeout=remaining())
            measurement["input_tokens"] = input_tokens
        except (TimeoutError, URLError) as error:
            if timed_out(error):
                raise BudgetStop("deadline") from error
            raise
        finally:
            measurement["seconds"] = monotonic() - tokenize_started
        if input_tokens + payload["n_predict"] > CONTEXT:
            raise BudgetStop("context_limit")
        if sum(record["input_tokens"] for record in calls) + input_tokens > INPUT_CAP:
            raise BudgetStop("input_limit")
        record = {
            "stage": stage, "input_tokens": input_tokens, "response": None,
            "output_tokens": None, "stop_reason": "transport_error",
        }
        timeout = remaining()
        calls.append(record)
        call_started = monotonic()
        try:
            response = http("/completion", payload, timeout=timeout)
            record.update(
                response=response, output_tokens=response.get("tokens_predicted"),
                stop_reason=stopping_reason(response, payload["n_predict"]),
            )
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

    row = {"branch": branch, "calls": calls, "tokenizations": tokenizations, "decision": None, "issues": []}
    graph = None
    try:
        if branch == "S":
            graph, issues = filter_candidates(prefix, call("extract", extraction_request(prefix)))
            row["issues"].extend(issues)
        elif branch == "G":
            graph = gold
        if graph is not None:
            row["graph"] = graph
            row["legacy_projection_trace"] = to_exp006_relations(prefix, graph)[1]
        decision, issues = filter_decision(
            prefix, call("decision", decision_request(prefix, graph), graph), has_graph=graph is not None,
        )
        row["decision"] = decision
        row["issues"].extend(issues)
        if graph is not None:
            row["graph_agreement"] = graph_agreement(graph, decision)
        remaining()
    except BudgetStop as error:
        row["unit_stop"] = str(error)
    except (InvalidCandidate, json.JSONDecodeError) as error:
        row["unit_stop"] = "unusable_output"
        row["issues"].append(str(error))
    except (OSError, URLError) as error:
        row["unit_stop"] = "transport_error"
        row["issues"].append(str(error))
    row["seconds"] = monotonic() - started
    row["cpu_seconds"] = process_time() - cpu_started
    return row


def gpu_memory():
    try:
        return int(subprocess.check_output(
            [GPU, "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            text=True, timeout=3,
        ).splitlines()[0])
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None


@contextmanager
def gpu_samples(samples):
    stop = Event()

    def poll():
        while not stop.is_set():
            samples.append(gpu_memory())
            stop.wait(0.15)

    observer = Thread(target=poll)
    observer.start()
    try:
        yield
    finally:
        stop.set()
        observer.join()


def run_batch(jobs, directory):
    blind_rows, mapping = [], {}
    with (directory / "raw.jsonl").open("x") as raw:
        for index, ((case_id, tick), (prefix, graph)) in enumerate(jobs.items()):
            for branch in ORDERS[index % len(ORDERS)]:
                baseline, samples = gpu_memory(), []
                with gpu_samples(samples):
                    row = run_unit(branch, prefix, graph, calls=[])
                row.update(case_id=case_id, tick=tick, vram_baseline_mib=baseline,
                           vram_peak_mib=max((x for x in samples if x is not None), default=None),
                           vram_samples=samples)
                raw.write(json.dumps(row, ensure_ascii=False) + "\n")
                raw.flush()
                if row.get("unit_stop") == "transport_error":
                    raise RuntimeError("transport error, partial logs retained for Reviewer")
                code = token_hex(12)
                mapping[code] = {"case_id": case_id, "tick": tick, "branch": branch}
                blind_rows.append({
                    "code": code, "observations": model_prefix(prefix),
                    "output": blind_decision(row["decision"]) if row["decision"] is not None and not row.get("unit_stop") else None,
                })
    random.SystemRandom().shuffle(blind_rows)
    write_json(directory / "blind.json", blind_rows)
    write_json(directory / "private-mapping.json", mapping)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", type=Path, help="write static checks, without starting a model")
    modes.add_argument("--run", action="store_true", help="requires an approved revision")
    parser.add_argument("--review-ref", help="reference to Reviewer approval for this registered code")
    options = parser.parse_args()
    if options.run and not options.review_ref:
        parser.error("--run requires --review-ref after approval")
    jobs, log = preflight()
    if options.preflight:
        write_json(options.preflight, log)
        return
    directory = ROOT / ".local/exp007" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S")
    directory.mkdir(parents=True, mode=0o700)
    write_json(directory / "preflight-static.json", log | {"review_ref": options.review_ref})
    with cuda_server(directory / "server.log") as load_seconds:
        tokens = count_registered_inputs(jobs)
        write_json(directory / "preflight-tokens.json", {"load_seconds": load_seconds, "rows": tokens})
        run_batch(jobs, directory)


if __name__ == "__main__":
    main()
