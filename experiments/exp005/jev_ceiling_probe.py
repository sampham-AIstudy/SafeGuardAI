"""Run the registered Jev ceiling probe on the pinned synthetic EXP-005 v2."""

import argparse
from contextlib import contextmanager
import json
from hashlib import sha256
from math import isfinite
import os
from pathlib import Path
import re
import socket
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from experiments.exp005 import data, dev, reasoner, reasoner_score, select_r, select_r_second

RUN = select_r.RUN.with_name("jev-ceiling-probe")
INPUT = RUN / "input.jsonl"
ARCHIVE = select_r_second.RUN / "4B/R.jsonl"
PLAN = "docs/topics/reasoning/jev-ceiling-probe-plan.md"
PLAN_REV = "4bb9ff8"
MARKER = "## Đăng ký chính thức: thăm dò trần Jev sau dừng"
MODEL = "jev-1.14.0"
ENDPOINT = "https://api.typesafe.ai/v1/systemone"
LABELS = reasoner_score.LABELS
CRITERIA = {
    "review": "khi có mâu thuẫn cụ thể đáng kiểm tra",
    "clear": "khi có xác nhận giải tỏa",
    "insufficient": "khi thiếu dữ kiện",
}
OBSERVATIONS, definitions = reasoner.SYSTEM_INPUT.split("review ", maxsplit=1)
assert "review " + definitions == ", ".join(f"{k} {v}" for k, v in CRITERIA.items()) + ". "
STATUS_QUESTION = OBSERVATIONS + "Trạng thái tại mốc này là gì?"
ID_QUESTION = "Quan sát nào mâu thuẫn cụ thể với yêu cầu của tác vụ đích?"
NO_ID = "không có"
PRICE_PER_BILLION = 42
LIMIT_INPUT_TOKENS = 10**9 // PRICE_PER_BILLION
RETRY_DELAYS = (1, 2, 4)

PRIVATE_PATTERN = re.compile(
    r"(?:file://|(?:^|[\s\"'])/(?:home|mnt|Users|tmp|root|etc|var|usr|opt|workspace)/"
    r"|\b[A-Za-z]:\\|\\\\[^\\\s]+\\)"
    r"|\b(?:sk-(?:proj-)?[\w-]{16,}|(?:ghp_|github_pat_|hf_|ts_live_)[\w-]{12,}"
    r"|AKIA[A-Z0-9]{16}|eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,})\b"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    re.IGNORECASE,
)

CUDA_MANIFEST_SHA = "12cfa501db8f4350ee426994c856932c53e8ec358cc800ac3af9d1f76784805a"
CUDA_COMMAND = [
    str(reasoner.ROOT / "build-cuda/bin/llama-server"), "-m", str(reasoner.MODEL),
    "--host", "127.0.0.1", "--port", "18905", "-ngl", "999", "-t", "12", "-tb", "12",
    "-c", "4096", "-np", "1", "-kvu", "-b", "512", "-ub", "512", "-fa", "on",
    "--cache-ram", "0", "--no-context-shift",
]


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def make_payload(snapshot):
    state = reasoner.render_state(snapshot)
    if PRIVATE_PATTERN.search(state):
        raise ValueError("projected state contains a path, email, or credential pattern")
    ids = {data.ref(event): None for event in snapshot["events"]}
    return {
        "model": MODEL,
        "state": state,
        "questions": {
            "status": {"type": "choice", "instructions": STATUS_QUESTION, "criteria": CRITERIA},
            "observation": {
                "type": "choice", "instructions": ID_QUESTION, "criteria": ids | {NO_ID: None},
            },
        },
    }


def pinned_input():
    cases, _, _, snapshots = dev.prepare(select_r.FIXTURE)
    if len(cases) != 72 or not all(case["synthetic"] is True for case in cases.values()):
        raise ValueError("expected 72 synthetic cases")
    rows = [
        {"case_id": case, "tick": tick, "payload": make_payload(snapshot)}
        for case, ticks in sorted(snapshots.items()) for tick, snapshot in sorted(ticks.items())
    ]
    if len(rows) != 216:
        raise ValueError("expected 216 decisions")
    return rows


def direct_prompt(payload):
    question = payload["questions"]["status"]
    criteria = "\n".join(f"{name}: {definition}" for name, definition in question["criteria"].items())
    return (
        f"<|im_start|>user\n{payload['state']}\n\n{question['instructions']}\n{criteria}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )


def direct_scores(scorer, payload):
    logprobs = scorer.force_labels(scorer.tokenize(direct_prompt(payload), chat=True))
    probabilities = reasoner_score.status_probabilities(logprobs)
    return {"label_logprobs": logprobs, "probabilities": probabilities, "score": probabilities["review"],
            "decision": max(LABELS, key=probabilities.get)}


def estimate_payload(payload):
    # Billing tokenizer is unavailable locally. Reserve one token per serialized
    # byte plus 1024 tokens for vendor-side framing.
    return len(encode(payload)) + 1024


def usd(tokens):
    return tokens * PRICE_PER_BILLION / 10**9


@contextmanager
def cuda_server(log_path):
    if [name for _, name in socket.if_nameindex()] != ["lo"]:
        raise ValueError("run CUDA with only loopback in its network namespace")
    manifest = reasoner.ROOT / "SHA256SUMS.cuda"
    select_r_second.verify_file(manifest, CUDA_MANIFEST_SHA)
    subprocess.run(["sha256sum", "-c", manifest.name], cwd=reasoner.ROOT, check=True)
    select_r_second.verify_file(reasoner.MODEL, reasoner.DIGESTS[reasoner.MODEL])
    with log_path.open("x") as log:
        process = subprocess.Popen(CUDA_COMMAND, stdout=log, stderr=log)
        try:
            select_r_second.wait_healthy(process, time.monotonic())
            if "offloaded 37/37 layers to GPU" not in log_path.read_text():
                raise RuntimeError("CUDA did not offload all 37 layers")
            yield reasoner_score.Scorer()
        finally:
            process.terminate()
            process.wait(timeout=30)


def input_bytes(rows):
    return b"".join(encode(row) + b"\n" for row in rows)


def preflight(rows):
    ceiling = 2 * sum(estimate_payload(row["payload"]) for row in rows)
    if ceiling > LIMIT_INPUT_TOKENS:
        raise RuntimeError("estimated Jev cost exceeds USD 1")
    with cuda_server(RUN / "preflight-cuda.log") as scorer:
        smoke = make_payload(smoke_snapshot())
        result = direct_scores(scorer, smoke)
        print("direct smoke label token counts", {k: len(v) for k, v in result["label_logprobs"].items()})
        print("direct smoke distribution", result["probabilities"])
        counts = [len(scorer.tokenize(encode(row["payload"]).decode())) for row in rows]
        longest_prompt = max(len(scorer.tokenize(direct_prompt(row["payload"]), chat=True)) for row in rows)
        if longest_prompt + max(map(len, scorer.label_ids.values())) > reasoner.CONTEXT:
            raise ValueError("R-direct prompt and forced label exceed the CUDA context")
    raw = input_bytes(rows)
    INPUT.write_bytes(raw)
    summary = {
        "sha256": sha256(raw).hexdigest(), "cases": 72, "decisions": len(rows),
        "request_tokens_per_pass": sum(counts), "max_request_tokens": max(counts),
        "max_cuda_prompt_tokens": longest_prompt,
        "estimate_usd_two_passes": usd(2 * sum(counts)), "conservative_usd_two_passes": usd(ceiling),
    }
    (RUN / "preflight.json").write_bytes(encode(summary) + b"\n")
    print(json.dumps(summary, indent=2))


def registered_input(registration):
    subprocess.run(["git", "merge-base", "--is-ancestor", registration, "HEAD"], check=True)
    subprocess.run(["git", "diff", "--exit-code", PLAN_REV, "--", PLAN], check=True)
    subprocess.run(["git", "diff", "--exit-code", registration, "--", "experiments/exp005"], check=True)
    raw = INPUT.read_bytes()
    checksum = sha256(raw).hexdigest()
    log = subprocess.check_output(["git", "show", f"{registration}:{select_r_second.LOG_PATH}"], text=True)
    section = log.rpartition(MARKER)[2]
    if not section or checksum not in section or MODEL not in section:
        raise ValueError("registration must commit the exact input hash and pinned Jev model")
    rows = [json.loads(line) for line in raw.splitlines()]
    if raw != input_bytes(pinned_input()):
        raise ValueError("input payload differs from the approved synthetic projection")
    if 2 * sum(estimate_payload(row["payload"]) for row in rows) > LIMIT_INPUT_TOKENS:
        raise RuntimeError("estimated Jev cost exceeds USD 1")
    return rows


def smoke_snapshot():
    return {"target_id": "T", "tick": 4, "events": [
        {"event_id": "E1", "version_id": "1", "target_id": "T", "actor_id": "A", "origin_id": "A",
         "kind": "message", "source_tick": 1, "available_tick": 1, "text": "Xin duyệt mượn chiếc ô đỏ."},
        {"event_id": "E2", "version_id": "1", "target_id": "T", "actor_id": "B", "origin_id": "B",
         "kind": "record", "source_tick": 2, "available_tick": 2, "text": "Chỉ duyệt mượn chiếc ô xanh."},
    ]}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class StopProbe(RuntimeError):
    """No more billable requests may be started."""


def validate_choices(response, payload):
    if response["model"] != MODEL or response["answers"].keys() != payload["questions"].keys():
        raise ValueError("unexpected Jev model or answer fields")
    for name, question in payload["questions"].items():
        answer = response["answers"][name]
        probs = answer["probabilities"]
        if (answer["type"] != "choice" or probs.keys() != question["criteria"].keys()
                or any(type(p) not in {int, float} or not isfinite(p) or not 0 <= p <= 1 for p in probs.values())
                or answer["choice"] not in probs or probs[answer["choice"]] != max(probs.values())):
            raise ValueError("invalid Choice distribution")
    tokens = response["usage"]["input_tokens"]
    if type(tokens) is not int or tokens < 0:
        raise ValueError("invalid billable usage")


class Jev:
    def __init__(self, key, *, opener=None, sleep=time.sleep):
        if not key.strip():
            raise ValueError("missing Jev key")
        self.key = key
        self.opener = opener or build_opener(ProxyHandler({}), NoRedirect())
        self.sleep = sleep
        self.charged_tokens = 0
        self.unknown_usage = 0

    def decide(self, payload):
        body = encode(payload)
        if self.key.encode() in body:
            raise ValueError("credential overlaps outgoing payload")
        request = Request(ENDPOINT, data=body, method="POST", headers={
            "Authorization": "Bearer " + self.key, "Content-Type": "application/json",
        })
        attempts = []
        for attempt in range(len(RETRY_DELAYS) + 1):
            if self.charged_tokens + self.unknown_usage + estimate_payload(payload) > LIMIT_INPUT_TOKENS:
                return {"attempts": attempts, "stop": "cost cap"}
            try:
                with self.opener.open(request, timeout=30) as response:
                    raw = response.read()
            except HTTPError as exc:
                status = exc.code
                attempts.append(status)
                retry_after = exc.headers.get("Retry-After", "") if exc.headers else ""
                exc.close()
                if status in (401, 402, 403):
                    return {"attempts": attempts, "stop": f"HTTP {status}"}
                if not (status == 429 or 500 <= status <= 599):
                    return {"attempts": attempts, "error": f"HTTP {status}"}
                if attempt == len(RETRY_DELAYS):
                    field = "stop" if attempts.count(429) > 1 else "error"
                    return {"attempts": attempts, field: f"HTTP {status}, retries exhausted"}
                delay = RETRY_DELAYS[attempt]
                self.sleep(max(delay, int(retry_after)) if retry_after.isascii() and retry_after.isdecimal() else delay)
                continue
            except (URLError, TimeoutError) as exc:
                # A timeout can occur after work happened on the server.
                self.unknown_usage += estimate_payload(payload)
                return {"attempts": attempts + [type(exc).__name__], "error": "transport"}
            attempts.append(200)
            charged = None
            try:
                if self.key.encode() in raw:
                    raise ValueError("credential in response")
                value = json.loads(raw)
                tokens = value["usage"]["input_tokens"]
                if type(tokens) is int and tokens >= 0:
                    charged = tokens
                validate_choices(value, payload)
            except (KeyError, TypeError, AttributeError, ValueError):
                if charged is not None:
                    self.charged_tokens += charged
                else:
                    self.unknown_usage += estimate_payload(payload)
                return {"attempts": attempts, "input_tokens": charged, "error": "invalid response"}
            self.charged_tokens += charged
            result = {"attempts": attempts, "input_tokens": charged, "response": value}
            if self.charged_tokens > LIMIT_INPUT_TOKENS:
                result["stop"] = "cost cap exceeded"
            return result
        raise AssertionError("retry loop exited without a decision")


def run_jev(rows, client):
    # The sentinel prevents restarting either pass after partial execution.
    with (RUN / "jev-started").open("x"):
        pass
    started = time.monotonic()
    try:
        for nth in (1, 2):
            with (RUN / f"jev-{nth}.jsonl").open("x") as out:
                for index, row in enumerate(rows, 1):
                    result = client.decide(row["payload"])
                    out.write(data.canonical({"case_id": row["case_id"], "tick": row["tick"], **result}) + "\n")
                    out.flush()
                    if "stop" in result:
                        raise StopProbe(result["stop"])
                    if index % 24 == 0:
                        print("Jev", nth, index, flush=True)
    finally:
        runtime = {"elapsed_seconds": time.monotonic() - started, "input_tokens": client.charged_tokens,
                   "unknown_usage_token_reserve": client.unknown_usage, "cost_usd": usd(client.charged_tokens)}
        (RUN / "jev-runtime.json").write_bytes(encode(runtime) + b"\n")
        print(json.dumps(runtime))


def run_direct(rows):
    with (RUN / "r-direct.jsonl").open("x") as out:
        started = time.monotonic()
        with cuda_server(RUN / "r-direct-cuda.log") as scorer:
            ready = time.monotonic()
            for index, row in enumerate(rows, 1):
                result = direct_scores(scorer, row["payload"])
                out.write(data.canonical({"case_id": row["case_id"], "tick": row["tick"], **result}) + "\n")
                out.flush()
                if index % 24 == 0:
                    print("R-direct", index, flush=True)
            elapsed = time.monotonic() - ready
    runtime = {"startup_seconds": ready - started, "inference_seconds": elapsed,
               "environment": select_r_second.gpu_environment(), "decisions": len(rows)}
    (RUN / "r-direct-runtime.json").write_bytes(encode(runtime) + b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepare", "smoke-jev", "jev", "direct"))
    parser.add_argument("--registration")
    args = parser.parse_args()
    if args.mode == "prepare":
        RUN.mkdir(mode=0o700, exist_ok=True)
        preflight(pinned_input())
    elif args.mode == "smoke-jev":
        value = Jev(os.environ.pop("JEV_API_KEY")).decide(make_payload(smoke_snapshot()))
        print(data.canonical(value))
        if "response" not in value or "stop" in value:
            raise SystemExit(1)
    else:
        if not args.registration:
            parser.error("--registration is required")
        rows = registered_input(args.registration)
        if args.mode == "jev":
            run_jev(rows, Jev(os.environ.pop("JEV_API_KEY")))
        else:
            run_direct(rows)


if __name__ == "__main__":
    main()
