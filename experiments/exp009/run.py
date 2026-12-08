"""One D18-gated, local-only contrast. The audit never starts an inference server."""

import argparse
from contextlib import contextmanager
from hashlib import file_digest, sha256
import os
from pathlib import Path
import secrets
import signal
import socket
import subprocess
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from experiments.exp008.budget import atomic_json
from experiments.exp008.compare import compare
from experiments.exp008.protocol import (
    DECIDE, DECISION_SCHEMA, DECISION_VALIDATOR, EXTRACT, RECORD_SCHEMA, TERMS,
    read_packages, record_bytes, require_schema, unpack, wire,
)


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DOC = ROOT / "docs/experiments/EXP-009-reference-model"
RESOURCE = ROOT / ".local/exp009-resource"
RUN = ROOT / ".local/exp009-run"
WEIGHTS = ROOT / ".local/models/gpt-oss-20b-MXFP4.gguf"
WEIGHT_SHA = "27cd6c432c7672cb812a92f611cf3ba7bbc35928262bb1e1253ff4ee6ae35901"
WEIGHT_BYTES = 12109566624
PROBE = ROOT / ".local/exp005-probe"
SERVER = PROBE / "build-cuda/bin/llama-server"
MANIFEST = DOC / "registration.sha256"
CONTEXT = 8192
MAX_INPUT = 3072
MAX_OUTPUT = 4096
MAX_CALLS = 6
SESSION_SECONDS = 1800
REQUEST_SECONDS = SESSION_SECONDS
START_SECONDS = 180
MODEL = "exp009-reference"
FILES = {
    *(f"experiments/exp009/{name}" for name in
      ("run.py", "test_exp009.py", "pair.json", "standard.json", "audit.cpp", "build-audit.sh")),
    *(f"experiments/exp008/{name}" for name in ("budget.py", "compare.py", "protocol.py")),
    *(f"docs/experiments/EXP-009-reference-model/{name}" for name in
      ("plan.md", "rubric.md", "audit.json", "runtime.sha256")),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def manifest(path, expected_names=None):
    rows = [line.split(maxsplit=1) for line in path.read_text(encoding="ascii").splitlines()]
    names = [name for _, name in rows]
    if (not names or len(names) != len(set(names))
            or expected_names is not None and set(names) != expected_names):
        raise ValueError("manifest membership mismatch")
    for expected, name in rows:
        if digest(ROOT / name) != expected:
            raise ValueError(f"digest mismatch: {name}")
    return digest(path)


def read_json(path):
    return unpack(path.read_bytes())


def materials():
    cases = read_json(HERE / "pair.json")
    packages = read_packages("\n".join(wire(case) for case in cases).encode(), 2)
    standards = read_json(HERE / "standard.json")
    if [row["id"] for row in standards] != list(packages):
        raise ValueError("the two standard records must follow the registered cases")
    return packages, {row["id"]: record_bytes(row["record"], packages[row["id"]])
                      for row in standards}


def request(stage, data):
    extract = stage == "extract"
    instructions = f"{EXTRACT}\n\n{TERMS}" if extract else f"{DECIDE}\n\n{TERMS}"
    if extract:
        instructions += (
            "\nHồ sơ có thể chỉ được xác nhận bằng chi tiết đến sau. Nếu nối được yêu cầu với hồ sơ, "
            "cho q dẫn cả câu yêu cầu và câu xác nhận. Tránh lặp chỉ số dẫn nguồn."
        )
    return {
        "model": MODEL,
        "messages": [{"role": "developer", "content": instructions},
                     {"role": "user", "content": f"Dữ liệu quan sát tại mốc xét:\n{data}"}],
        "response_format": {"type": "json_schema", "json_schema": {
            "schema": RECORD_SCHEMA if extract else DECISION_SCHEMA}},
        "chat_template_kwargs": {"reasoning_effort": "low"},
        "max_tokens": MAX_OUTPUT, "seed": 513, "temperature": 0, "stream": False,
        "cache_prompt": False,
    }


def valid_input(count):
    if type(count) is not int or not 0 < count <= MAX_INPUT or count + MAX_OUTPUT > CONTEXT:
        raise ValueError("input exceeds registered token bounds")


def valid_advice(value):
    require_schema(DECISION_VALIDATOR, value)
    return value


def final_answer(response, input_tokens):
    usage = response["usage"]
    choice, = response["choices"]
    message = choice["message"]
    count = usage["completion_tokens"]
    if (usage["prompt_tokens"] != input_tokens or type(count) is not int
            or not 0 < count < MAX_OUTPUT or usage["total_tokens"] != input_tokens + count):
        raise ValueError("inconsistent or exhausted token budget")
    if choice["finish_reason"] != "stop" or message["role"] != "assistant" or message.get("tool_calls"):
        raise ValueError("completion is unfinished or is not plain assistant advice/record")
    content = message["content"]
    if not isinstance(content, str) or "<|" in content:
        raise ValueError("no valid JSON final channel")
    return unpack(content)


def response_snapshot(response):
    choice, = response["choices"]
    return {"usage": response["usage"], "finish_reason": choice["finish_reason"],
            "final": choice["message"].get("content")}


def is_hash(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def approved(path, registration):
    evidence = read_json(path)
    if (evidence.get("experiment") != "EXP-009" or evidence.get("decision") != "accept"
            or evidence.get("registration_sha256") != registration
            or not is_hash(evidence.get("sealed_gold_sha256"))
            or not isinstance(evidence.get("reviewer"), str) or not evidence["reviewer"].strip()):
        raise ValueError("D18 approval and presealed independent gold are required for this digest")
    return digest(path)


def verified_resources():
    manifest(DOC / "runtime.sha256")
    if WEIGHTS.stat().st_size != WEIGHT_BYTES or digest(WEIGHTS) != WEIGHT_SHA:
        raise ValueError("public GGUF size or SHA-256 mismatch")


def ensure_isolated():
    if {name for _, name in socket.if_nameindex()} != {"lo"}:
        raise ValueError("run requires an isolated network namespace with only loopback")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


@contextmanager
def backend(deadline, run_dir):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    command = [
        str(SERVER), "-m", str(WEIGHTS), "--alias", MODEL, "--host", "127.0.0.1",
        "--port", str(port), "-c", str(CONTEXT), "-np", "1", "-ngl", "999", "--cpu-moe",
        "-t", "8", "-tb", "8", "-b", "256", "-ub", "128", "-fa", "on", "--no-context-shift",
        "--cache-ram", "0", "--jinja", "--reasoning-format", "deepseek",
    ]
    remaining = max(1, int(deadline - monotonic()))
    with (run_dir / "server.log").open("x") as log:
        proc = subprocess.Popen(
            ["timeout", "--signal=KILL", str(remaining), *command], start_new_session=True,
            stdout=log, stderr=log, env={"PATH": os.defpath, "LC_ALL": "C.UTF-8", "TZ": "UTC"},
        )
        try:
            opener = build_opener(ProxyHandler({}), NoRedirect())

            def call(path, body=None, limit=REQUEST_SECONDS):
                now = monotonic()
                if proc.poll() is not None or now >= deadline:
                    raise RuntimeError("server stopped or session time expired")
                data = None if body is None else wire(body).encode()
                req = Request(f"http://127.0.0.1:{port}{path}", data,
                              headers={"Content-Type": "application/json"})
                with opener.open(req, timeout=min(deadline - now, limit)) as result:
                    value = unpack(result.read())
                if monotonic() >= deadline:
                    raise TimeoutError("response arrived after the session limit")
                return value

            ready = min(deadline, monotonic() + START_SECONDS)
            while True:
                try:
                    if call("/health", limit=1).get("status") == "ok":
                        break
                except HTTPError as error:
                    if error.code != 503:
                        raise
                except URLError:
                    pass
                if monotonic() >= ready:
                    raise TimeoutError("runtime failed to become ready within 180 seconds")
                sleep(0.25)

            def prepare(body):
                prompt = call("/apply-template", body)["prompt"]
                if ("<|start|>developer<|message|>" not in prompt
                        or "Reasoning: low" not in prompt
                        or not prompt.endswith("<|start|>assistant")):
                    raise ValueError("unexpected Harmony template")
                size = len(call("/tokenize", {"content": prompt, "parse_special": True,
                                              "add_special": True})["tokens"])
                return size, sha256(prompt.encode()).hexdigest()

            yield prepare, lambda body: call("/v1/chat/completions", body)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def run_pair(packages, canon, prepare, send, state, save):
    def generate(case_id, stage, body, validate):
        input_tokens, rendered_sha = prepare(body)
        valid_input(input_tokens)
        calls = state["calls"]
        if len(calls) >= MAX_CALLS:
            raise RuntimeError("six-call limit reached")
        slot = {"case": case_id, "stage": stage, "status": "reserved",
                "prompt_tokens": input_tokens, "rendered_sha256": rendered_sha,
                "request_sha256": sha256(wire(body).encode()).hexdigest()}
        calls.append(slot)
        save()
        try:
            response = send(body)
            slot["response"] = response_snapshot(response)
            value = validate(final_answer(response, input_tokens))
            slot["status"] = "scorable"
            return value
        except Exception:
            slot["status"] = "failed"
            raise
        finally:
            save()

    extracted = {}
    for case, observations in packages.items():
        locked = generate(case, "extract", request("extract", wire(observations)),
                          lambda item: record_bytes(item, observations))
        extracted[case] = locked
        state["items"].append({"case": case, "arm": "extract", "method": "model",
                               "record": locked.decode()})
        save()

    for arm, records in (("standard", canon), ("extracted", extracted)):
        for case, locked in records.items():
            raw = locked.decode()
            state["items"].append({"case": case, "arm": arm, "method": "rules", "record": raw,
                                   "advice": valid_advice(compare(locked))})
            save()
            advice = generate(case, arm, request("decide", raw), valid_advice)
            state["items"].append({"case": case, "arm": arm, "method": "model", "record": raw,
                                   "advice": advice})
            save()


def blind(items, packages):
    rows, key = [], {}
    for item in items:
        code = secrets.token_hex(16)
        public = {"blind_id": code, "observations": packages[item["case"]],
                  "record": item["record"]}
        if "advice" in item:
            public["advice"] = item["advice"]
        rows.append(public)
        key[code] = {field: item[field] for field in ("case", "arm", "method")}
    secrets.SystemRandom().shuffle(rows)
    return rows, key


def offline_audit():
    cases, canon = materials()
    observations = list(cases.values())
    a, b = observations
    late_a, label_a = a[-1]["text"].rsplit(" ", 1)
    late_b, label_b = b[-1]["text"].rsplit(" ", 1)
    if (len(a) != 5 or a[:-1] != b[:-1] or len(b) != 5 or a[-1]["id"] != b[-1]["id"]
            or late_a != late_b or label_a == label_b):
        raise ValueError("pair must differ in a single late observation")
    report = {}
    rules = set()
    for case, locked in canon.items():
        raw = locked.decode()
        advice = valid_advice(compare(locked))
        rules.add(advice["state"])
        if set(advice["e"]) != {entry["id"] for entry in cases[case]}:
            raise ValueError("rules did not cite the full chain on a canonical record")
        report[case] = {}
        for key, body, reference in (
            ("extract", request("extract", wire(cases[case])), raw),
            ("standard", request("decide", raw), wire(advice)),
        ):
            payload = wire({"request": body, "example_final": reference})
            result = unpack(subprocess.check_output(
                [str(RESOURCE / "audit"), str(WEIGHTS)], input=payload.encode()))
            result["template_sha256"] = sha256(result.pop("template").encode()).hexdigest()
            valid_input(result["prompt_tokens"])
            if not 0 < result["example_tokens_including_eog"] < MAX_OUTPUT:
                raise ValueError("example final exceeds token limit")
            report[case][key] = result
    if rules != {"allowed", "outside"}:
        raise ValueError("canonical records did not preserve the contrast")
    print(wire({"cases": report, "canonical_rule_states": len(rules), "mode": "vocab_only"}))


def execute(review_path):
    registration = manifest(MANIFEST, FILES)
    review = approved(review_path, registration)
    ensure_isolated()
    verified_resources()
    packages, canon = materials()
    # Exclusive creation is the one-shot lock. A crash consumes the session too.
    RUN.mkdir(mode=0o700)
    state = {"registration_sha256": registration, "review_sha256": review,
             "status": "started", "calls": [], "items": []}
    save = lambda: atomic_json(RUN / "private-state.json", state)
    save()
    started = monotonic()
    try:
        with backend(started + SESSION_SECONDS, RUN) as (prepare, send):
            run_pair(packages, canon, prepare, send, state, save)
        state["status"] = "scorable"
    except (Exception, KeyboardInterrupt) as error:
        state["status"] = "stopped"
        state["stop"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        state["seconds_including_load"] = round(monotonic() - started, 3)
        save()
        rows, key = blind(state["items"], packages)
        atomic_json(RUN / "blind.json", rows)
        atomic_json(RUN / "unblind-after-scores.json", key)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action", required=True)
    actions.add_parser("audit")
    actions.add_parser("verify")
    actions.add_parser("run").add_argument("--d18-review", required=True, type=Path)
    args = cli.parse_args()
    if args.action == "audit":
        offline_audit()
    elif args.action == "verify":
        print(manifest(MANIFEST, FILES), flush=True)
        verified_resources()
    else:
        os.umask(0o077)
        execute(args.d18_review)


if __name__ == "__main__":
    main()
