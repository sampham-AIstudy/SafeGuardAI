"""Offline review and gated, loopback-only EXP-008 execution."""

import argparse
from contextlib import contextmanager
from hashlib import file_digest, sha256
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
import sys
from time import monotonic, sleep
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from experiments.exp008.budget import START_BUFFER, Ledger, atomic_json, exclusive
from experiments.exp008.compare import compare
from experiments.exp008.protocol import (
    CONTEXT, DECIDE_TOKENS, DECISION_VALIDATOR, EXTRACT_TOKENS, REVISION, decide_request, extract_request,
    read_packages, record_bytes, require_schema, unpack, wire,
)


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RUN = ROOT / ".local/exp008"
PINS = HERE / "code.sha256"
MODEL = ROOT / ".local/exp005-probe"
WEIGHTS = MODEL / "Qwen3-8B-Q4_K_M.gguf"
WEIGHTS_SHA = "d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785"
CUDA_SHA = "12cfa501db8f4350ee426994c856932c53e8ec358cc800ac3af9d1f76784805a"
COUNTS = {"gate": 2, "target": 8}
GATE_SECONDS = 420
CODE_FILES = {
    "docs/experiments/EXP-008-t2/plan.md",
    *("experiments/exp008/" + name for name in
      ("protocol.py", "compare.py", "budget.py", "run.py", "tokenize.cpp", "test_exp008.py")),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def pins():
    manifest = PINS.read_bytes()
    rows = [line.split(maxsplit=1) for line in manifest.decode("ascii").splitlines()]
    if {name for _, name in rows} != CODE_FILES or len(rows) != len(CODE_FILES):
        raise ValueError("the code manifest must pin every registered file exactly once")
    for expected, name in rows:
        if digest(ROOT / name) != expected:
            raise ValueError(f"code digest mismatch: {name}")
    return sha256(manifest).hexdigest()


def read_batch(path, stage, *, expected=None):
    raw = path.read_bytes()
    checksum = sha256(raw).hexdigest()
    if expected is not None and checksum != expected:
        raise ValueError(f"{stage} package digest mismatch")
    return read_packages(raw, COUNTS[stage]), checksum


def fits_context(request, count):
    length = count(request["prompt"])
    if length + request["n_predict"] > CONTEXT:
        raise RuntimeError("prompt and reserved output do not fit context")
    return length


TOKEN_LIMITS = {
    "extract_input": CONTEXT - EXTRACT_TOKENS,
    "decide_input_with_standard": CONTEXT - DECIDE_TOKENS,
    # The runtime rejects a cap hit even when the last sampled token is EOG.
    "standard_record_with_eog": EXTRACT_TOKENS - 1,
    "reference_decision_with_eog": DECIDE_TOKENS - 1,
}


def token_fit(row):
    return (isinstance(row, dict) and row.keys() == TOKEN_LIMITS.keys()
            and all(type(row[key]) is int and 0 < row[key] <= limit
                    for key, limit in TOKEN_LIMITS.items()))


def measure_standard(observations, locked, expected, count):
    return {
        "extract_input": fits_context(extract_request(observations), lambda text: count(text, "prompt")),
        "decide_input_with_standard": fits_context(decide_request(locked), lambda text: count(text, "prompt")),
        "standard_record_with_eog": count(locked.decode("utf-8"), "completion"),
        "reference_decision_with_eog": count(wire(expected), "completion"),
    }


def audit(args):
    """Reviewer only. No network, subprocess generation or ledger mutation."""
    code = pins()
    gate, gate_sha = read_batch(args.gate, "gate")
    target, target_sha = read_batch(args.target, "target")
    if gate.keys() & target.keys():
        raise ValueError("gate and target IDs overlap")
    packages = gate | target
    observations = [wire(value) for value in packages.values()]
    if len(set(observations)) != len(packages):
        raise ValueError("repeated observation input across packages")
    raw_standard = args.standard.read_bytes()
    standard = {}
    for line in raw_standard.decode("utf-8").removesuffix("\n").split("\n"):
        row = unpack(line)
        if not isinstance(row, dict) or row.keys() != {"id", "record", "expected"}:
            raise ValueError("standard row fields must be id, record, expected")
        label = row["id"]
        if label not in packages or label in standard:
            raise ValueError("unexpected or repeated standard ID")
        require_schema(DECISION_VALIDATOR, row["expected"])
        locked = record_bytes(row["record"], packages[label])
        output = compare(locked)
        if (output["state"] != row["expected"]["state"]
                or not set(output["e"]).issuperset(row["expected"]["e"])):
            raise ValueError(f"standard check failed for {label}: state or required citations")
        standard[label] = (locked, row["expected"], output)
    if standard.keys() != packages.keys():
        raise ValueError("standard is incomplete")

    if digest(WEIGHTS) != WEIGHTS_SHA:
        raise ValueError("unexpected model vocabulary source")
    tokenizer = args.tokenizer.resolve()
    tokenizer_sha = digest(tokenizer)

    def count(text, mode):
        response = subprocess.run([str(tokenizer), mode, str(WEIGHTS)], input=text,
                                  text=True, encoding="utf-8", capture_output=True, timeout=30, check=True)
        return int(response.stdout)

    measurements = {}
    for label, (locked, expected, _) in standard.items():
        sizes = measure_standard(packages[label], locked, expected, count)
        if not token_fit(sizes):
            raise ValueError(f"standard token audit failed for {label}: {sizes}")
        measurements[label] = sizes
    if digest(tokenizer) != tokenizer_sha:
        raise ValueError("offline tokenizer changed during audit")
    traces = {label: output for label, (_, _, output) in standard.items()}
    with args.traces.open("x", encoding="utf-8") as stream:
        stream.write(wire(traces) + "\n")
    report = {"revision": REVISION, "weights_sha256": WEIGHTS_SHA,
              "code_sha256": code, "gate_sha256": gate_sha, "target_sha256": target_sha,
              "standard_sha256": sha256(raw_standard).hexdigest(), "standard_pass": True,
              "tokenizer_sha256": tokenizer_sha,
              "model_calls": 0, "offline_token_counts": measurements,
              "standard_count": len(standard), "traces_sha256": digest(args.traces)}
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(wire(report) + "\n")
    print(f"Offline standard check passed for {len(standard)} packages. Model calls: 0.")


def read_json(path):
    return unpack(path.read_text())


def is_hash(value):
    return (isinstance(value, str) and len(value) == 64
            and all(char in "0123456789abcdef" for char in value))


def register(path, args):
    if path.exists():
        raise ValueError("this experiment already has a ledger")
    approval = read_json(args.review)
    pin_fields = {"code_sha256", "gate_sha256", "target_sha256", "standard_sha256"}
    hash_fields = pin_fields | {"key_sha256", "audit_sha256"}
    if (not isinstance(approval, dict) or set(approval) != hash_fields | {"review_ref", "approved"}
            or approval["approved"] is not True or not isinstance(approval["review_ref"], str)
            or not approval["review_ref"].strip()
            or not all(is_hash(approval[field]) for field in hash_fields)
            or approval["code_sha256"] != pins()):
        raise ValueError("review approval is absent, malformed or not for the frozen artifacts")
    raw_report = args.audit.read_bytes()
    if sha256(raw_report).hexdigest() != approval["audit_sha256"]:
        raise ValueError("offline audit digest differs from approval")
    report = unpack(raw_report)
    measurements = report.get("offline_token_counts") if isinstance(report, dict) else None
    if (not isinstance(measurements, dict) or len(measurements) != sum(COUNTS.values())
            or not all(token_fit(row) for row in measurements.values())
            or report.get("revision") != REVISION or report.get("weights_sha256") != WEIGHTS_SHA
            or report.get("standard_pass") is not True or type(report.get("model_calls")) is not int
            or report["model_calls"] != 0 or report.get("standard_count") != sum(COUNTS.values())
            or not is_hash(report.get("tokenizer_sha256")) or not is_hash(report.get("traces_sha256"))
            or any(report.get(key) != approval[key] for key in pin_fields)):
        raise ValueError("offline token and standard audit failed, is incomplete or differs from approval")
    Ledger(path, {"phase": "registered", "approval": approval, "calls": [],
                  "gpu_seconds": 0, "sessions": [], "gate_ids": []}).save()


def verify_gate(ledger, verdict):
    approval = read_json(verdict)
    sealed = ledger.state["gate_packets"]
    checks = approval.get("packages", [])
    if (approval.get("packets") != sealed or not isinstance(approval.get("judge_ref"), str)
            or not approval["judge_ref"].strip() or not isinstance(checks, list)
            or not all(isinstance(row, dict) and row.keys() == {"id", "record_ok", "scoreable"}
                       and type(row["record_ok"]) is bool and type(row["scoreable"]) is bool
                       for row in checks)
            or len(checks) != COUNTS["gate"]
            or {row["id"] for row in checks} != set(ledger.state["gate_ids"])):
        raise ValueError("human gate verdict does not bind both sealed packets and both cases")
    if not all(row["record_ok"] and row["scoreable"] for row in checks):
        ledger.phase("failed")
        raise ValueError("human capability gate failed. Target inputs were not opened.")
    if any(digest(RUN / "gate" / name) != fingerprint for name, fingerprint in sealed.items()):
        raise ValueError("gate packet contents differ from the ledger")
    ledger.state["gate_verdict_sha256"] = digest(verdict)
    ledger.save()


def verify_cuda():
    if {name for _, name in socket.if_nameindex()} != {"lo"}:
        raise ValueError("run in a network namespace with only loopback")
    if digest(WEIGHTS) != WEIGHTS_SHA or digest(MODEL / "SHA256SUMS.cuda") != CUDA_SHA:
        raise ValueError("unexpected weights or CUDA manifest")
    subprocess.run(["sha256sum", "-c", "SHA256SUMS.cuda"], cwd=MODEL, check=True)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def stop_worker(worker):
    def send(sig):
        try:
            os.killpg(worker.pid, sig)
        except ProcessLookupError:
            pass

    send(signal.SIGTERM)
    try:
        worker.wait(timeout=1)
    except subprocess.TimeoutExpired:
        send(signal.SIGKILL)
        worker.wait(timeout=1)
    # Reap a remaining child even if the supervisor returned first.
    send(signal.SIGKILL)
    try:
        os.killpg(worker.pid, 0)
    except ProcessLookupError:
        return True
    # A killed, reparented zombie can remain visible without owning GPU memory.
    for path in Path("/proc").glob("[0-9]*/stat"):
        try:
            status, _, group, *_ = path.read_text().rsplit(")", 1)[1].split()
        except (OSError, ValueError, IndexError):
            continue
        if int(group) == worker.pid and status not in {"Z", "X"}:
            return False
    return True


@contextmanager
def server(ledger, stage, log):
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    origin = f"http://127.0.0.1:{port}"
    opener = build_opener(ProxyHandler({}), NoRedirect())
    entry, started = ledger.reserve(stage, GATE_SECONDS if stage == "gate" else None)
    server_process = None
    stopped = False
    try:
        command = [
            str(MODEL / "build-cuda/bin/llama-server"), "-m", str(WEIGHTS),
            "--host", "127.0.0.1", "--port", str(port), "-ngl", "999", "-t", "12",
            "-tb", "12", "-c", str(CONTEXT), "-np", "1", "-kvu", "-b", "512", "-ub", "512",
            "-fa", "on", "--cache-ram", "0", "--no-context-shift",
        ]
        with log.open("x") as stream:
            duration = entry["reserved_seconds"] - START_BUFFER - (monotonic() - started)
            if duration <= 0:
                raise TimeoutError("launch reservation expired")
            deadline = monotonic() + duration
            # The watchdog outlives an interrupted Python parent and kills its
            # whole group, including the worker, at the reserved deadline.
            server_process = subprocess.Popen(["timeout", "-s", "KILL", f"{duration:.3f}", *command],
                                              stdout=stream, stderr=stream, start_new_session=True)

            def http(path, data=None, *, limit=60):
                if server_process.poll() is not None:
                    raise RuntimeError("owned model server stopped")
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise TimeoutError("GPU reservation expired")
                payload = None if data is None else wire(data).encode()
                req = Request(origin + path, payload, {"Content-Type": "application/json"})
                with opener.open(req, timeout=min(limit, remaining)) as response:
                    value = unpack(response.read())
                if monotonic() >= deadline:
                    raise TimeoutError("response arrived after the GPU deadline")
                return value

            load_deadline = min(deadline, started + 60)
            while monotonic() < load_deadline:
                try:
                    if http("/health", limit=1).get("status") == "ok":
                        break
                except (URLError, TimeoutError):
                    sleep(0.1)
            else:
                raise TimeoutError("model did not load within its startup allowance")
            if "offloaded 37/37 layers to GPU" not in log.read_text():
                raise RuntimeError("model did not fully offload to CUDA")
            entry["load_seconds"] = monotonic() - started
            ledger.save()
            yield http
    finally:
        if server_process is not None:
            stopped = stop_worker(server_process)
        else:
            stopped = True
        ledger.finish(entry, started, stopped=stopped)
        if not stopped:
            raise RuntimeError("GPU worker shutdown unconfirmed. Session reservation retained.")


def stage_output(response, cap):
    if not isinstance(response, dict):
        raise ValueError("invalid server response")
    tokens = response.get("tokens_predicted")
    if (response.get("stop_type") == "limit" or response.get("stopped_limit")
            or type(tokens) is int and tokens >= cap):
        raise ValueError("generation token limit reached")
    if response.get("truncated") or type(tokens) is not int or not 0 < tokens < cap:
        raise ValueError("truncated response or invalid generation accounting")
    if response.get("stop_type") != "eos":
        raise ValueError(f"unexpected generation stop: {response.get('stop_type')}")
    return unpack(response["content"])


def output_line(stream, row):
    stream.write(wire(row) + "\n")
    stream.flush()
    os.fsync(stream.fileno())


def generate(http, ledger, raw, package, stage, body, count, check):
    cap = body["n_predict"]
    length = fits_context(body, count)
    entry = ledger.debit(package, stage, cap)
    response = None
    started = monotonic()
    try:
        response = http("/completion", body)
        value = check(stage_output(response, cap))
    except BaseException as error:
        output_line(raw, {"id": package, "stage": stage, "prompt": body["prompt"],
                          "prompt_tokens": length, "response": response, "error": str(error)})
        generated = response.get("tokens_predicted") if isinstance(response, dict) else None
        ledger.complete(entry, "failed", generated=generated,
                        elapsed=monotonic() - started)
        raise
    output_line(raw, {"id": package, "stage": stage, "prompt": body["prompt"],
                      "prompt_tokens": length, "response": response})
    ledger.complete(entry, "completed", generated=response["tokens_predicted"],
                    elapsed=monotonic() - started)
    return value


def publish(directory, private, records, outputs):
    rng = secrets.SystemRandom()
    rows, mapping = [], {}
    for package, answers in outputs.items():
        for method, decision in answers.items():
            label = secrets.token_hex(16)
            rows.append({"blind_id": label, "id": package, "output": decision})
            mapping[label] = {"id": package, "method": method}
    rng.shuffle(rows)
    atomic_json(directory / "records.json", records)
    atomic_json(directory / "decisions.json", rows)
    atomic_json(private / "mapping.json", mapping)
    return {name: digest(directory / name) for name in ("records.json", "decisions.json")}


def seal(ledger, stage, directory, private, records, outputs):
    ledger.state[stage + "_packets"] = publish(directory, private, records, outputs)
    ledger.state[stage + "_private_sha256"] = {
        path.name: digest(path) for path in private.iterdir() if path.is_file()
    }


def execute(ledger, args):
    stage = args.command
    phase = {"gate": "registered", "target": "gate_waiting"}[stage]
    if ledger.state["phase"] != phase:
        raise ValueError("stage unavailable or already attempted. Do not reset the ledger.")
    if pins() != ledger.state["approval"]["code_sha256"]:
        raise ValueError("code no longer matches review approval")
    if stage == "target":
        verify_gate(ledger, args.verdict)
    cases, _ = read_batch(args.packages, stage, expected=ledger.state["approval"][stage + "_sha256"])
    if stage == "gate":
        ledger.state["gate_ids"] = sorted(cases)
    elif set(cases) & set(ledger.state["gate_ids"]):
        raise ValueError("target contains an ID used at the gate")

    verify_cuda()
    directory = RUN / stage
    directory.mkdir(mode=0o700)
    private = directory / "private"
    private.mkdir(mode=0o700)
    records = {label: None for label in cases}
    outputs = {label: {"model": None, "rules": None} for label in cases}
    try:
        with server(ledger, stage, private / "server.log") as http, (private / "raw.jsonl").open("x") as raw:
            def count(text):
                tokens = http("/tokenize", {"content": text, "add_special": True,
                                             "parse_special": True}, limit=10)["tokens"]
                return len(tokens)

            for observations in cases.values():
                fits_context(extract_request(observations), count)
            order = sorted(cases, key=lambda label: sha256(wire(cases[label]).encode()).digest())
            for label in order:
                observations = cases[label]
                try:
                    locked = generate(http, ledger, raw, label, "extract", extract_request(observations),
                                      count, lambda value: record_bytes(value, observations))
                except ValueError:
                    if stage == "gate":
                        raise
                    continue
                records[label] = {"sha256": sha256(locked).hexdigest(), "record": unpack(locked)}
                decision = compare(locked)
                require_schema(DECISION_VALIDATOR, decision)
                outputs[label]["rules"] = decision

                def check_decision(value):
                    require_schema(DECISION_VALIDATOR, value)
                    return value

                try:
                    outputs[label]["model"] = generate(http, ledger, raw, label, "decide",
                                                       decide_request(locked), count, check_decision)
                except ValueError:
                    if stage == "gate":
                        raise
    except BaseException as error:
        ledger.state["error"] = str(error)
        ledger.phase("failed")
        seal(ledger, stage, directory, private, records, outputs)
        ledger.save()
        raise
    seal(ledger, stage, directory, private, records, outputs)
    ledger.phase("gate_waiting" if stage == "gate" else "completed")
    print(f"{stage}: packets sealed. Ledger has {len(ledger.state['calls'])} started calls.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("audit")
    for field in ("gate", "target", "standard", "output", "traces"):
        check.add_argument("--" + field, type=Path, required=True)
    check.add_argument("--tokenizer", type=Path, required=True)
    init = commands.add_parser("register")
    init.add_argument("--review", type=Path, required=True)
    init.add_argument("--audit", type=Path, required=True)
    for name in COUNTS:
        stage = commands.add_parser(name)
        stage.add_argument("--packages", type=Path, required=True)
        if name == "target":
            stage.add_argument("--verdict", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "audit":
        audit(args)
    else:
        with exclusive(RUN) as path:
            if args.command == "register":
                register(path, args)
                print("Approval registered. Model calls: 0.")
            else:
                execute(Ledger.read(path), args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, OSError, TimeoutError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
