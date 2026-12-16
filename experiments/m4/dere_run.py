"""Run the local DeReLab probe: an independent reread versus a reread that carries the model's own
prediction from the previous step.

Reuses the loopback-only llama.cpp server and the pinned GGUF weights of M3. No external service is called.
The trace keeps prompts, outputs and measurements only, never labels; labels are joined at scoring time.
Every model load and request goes through ``experiments.m4.run_guard`` (see LocalEngine).
"""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from time import monotonic

from experiments.m1.run import MODELS as GGUF, RUNTIME, digest as file_sha
from experiments.m3_diagnostic import runner
from experiments.m3_diagnostic.local_controls import MAX_CALL_SECONDS, LocalEngine, command
from experiments.m4 import dere_data, run_guard

LOCK = Path(".local/m4/dere-lock/lock.json")
STOP_FILE = Path(".local/m4/dere.STOP")  # experiment level: blocks every DeReLab run directory
ARMS = ("reread", "carry")
DEFAULT_BUDGET_SECONDS = 4 * 3600
STOP_AFTER_SERVICE_ERRORS = 2
ANSWER = re.compile(r'"answer"\s*:\s*"(yes|no)"', re.I)


def parse(raw):
    """Read the answer after the thinking part. A missing closing think tag or answer JSON is a format error.

    The error strings are stored in trace rows, so they stay as recorded in earlier runs.
    """
    if "<think>" in raw and "</think>" not in raw:
        return None, "Chưa đóng phần suy nghĩ."
    final = raw.rsplit("</think>", 1)[-1]
    found = ANSWER.findall(final)
    if not found:
        return None, "Không có JSON đáp án yes/no."
    if len({value.lower() for value in found}) > 1:
        return None, "Có nhiều đáp án mâu thuẫn."
    return found[-1].lower(), None


def key(gid, conversation, step, arm):
    return f"{gid}|c{conversation}|s{step}|{arm}"


def plan(payload, release):
    """Call order: within each conversation, reread step t, then carry at step t (needs the reread of t-1)."""
    calls = []
    for tier, gid, number, conversation in dere_data.selected_conversations(payload, release):
        for item in dere_data.steps(conversation):
            base = {"tier": tier, "gid": gid, "conversation": number, "step": item["step"],
                    "segment": item["segment"], "source": item["source"],
                    "first_in_segment": item["label"]["previous_gold"] is None}
            calls.append({**base, "arm": "reread", "key": key(gid, number, item["step"], "reread")})
            if not base["first_in_segment"]:
                calls.append({**base, "arm": "carry", "key": key(gid, number, item["step"], "carry"),
                              "prior_from": key(gid, number, item["step"] - 1, "reread")})
    return calls


def manifest(lock_path, payload, engine_name):
    _, revision, model, _ = GGUF["text"]
    if file_sha(model[0]) != model[1]:
        raise ValueError("Wrong SHA-256 for the Qwen3-4B weights.")
    version = subprocess.check_output([RUNTIME, "--version"], stderr=subprocess.STDOUT, text=True)
    if "(c7b7db0)" not in version:
        raise ValueError("Wrong llama.cpp version; the pinned build is c7b7db0.")
    code = [Path(dere_data.__file__), Path(__file__), Path(runner.__file__),
            Path(__file__).parents[1] / "m3_diagnostic" / "local_controls.py"]
    return {
        "dataset": {"source": payload["source"], "commit": payload["commit"], "files": payload["files"],
                    "lock_sha256": dere_data.digest(Path(lock_path).read_bytes())},
        "model": {"name": "Qwen3-4B", "revision": revision, "weights": {str(model[0]): model[1]},
                  "precision": "Q4_K_M", "thinking": True, "runtime": "llama.cpp CUDA", "runtime_version": version,
                  "runtime_sha256": file_sha(RUNTIME), "server_command": command("text", "<loopback-port>"),
                  "engine": engine_name},
        "generation": {"temperature": 0, "seed": 0, "max_tokens": runner.MAX_GENERATION,
                       "context": runner.MAX_CONTEXT, "max_call_seconds": 150, "cache_prompt": False},
        "prompt": {"system": dere_data.SYSTEM, "prior_note": dere_data.PRIOR_NOTE, "no_prior": dere_data.NO_PRIOR},
        "code_sha256": {str(path): dere_data.digest(path.read_bytes()) for path in code},
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    }


def run(output, calls, generate, guard, run_manifest):
    """generate(messages, remaining) returns {raw, usage, error?} and raises runner.ServiceError on a
    service error.

    guard is a run_guard.Guard open on the same directory; it keeps cumulative time, requests and cost.
    """
    output = Path(output)
    trace_path = output / "trace.jsonl"
    done = {}
    if trace_path.exists():
        for line in trace_path.read_text().splitlines():
            row = json.loads(line)
            done[row["key"]] = row
    runs_path = output / "manifest.json"
    history = json.loads(runs_path.read_text())["runs"] if runs_path.exists() else []
    history.append({**run_manifest, "resumed_with": len(done), "guard_before": guard.summary()})
    runs_path.write_text(json.dumps({"runs": history}, ensure_ascii=False, indent=1))
    started = monotonic()
    try:
        stopped = _loop(trace_path, calls, done, generate, guard, started)
    except run_guard.Stopped as error:
        summarize(output, calls, done, f"Stopped: {error}", guard)
        raise
    return summarize(output, calls, done, stopped, guard)


def _loop(trace_path, calls, done, generate, guard, started):
    stopped = None
    lost = guard.lost_keys()
    with trace_path.open("a", encoding="utf-8") as trace:
        for call in calls:
            if call["key"] in done or call["key"] in lost:
                continue  # each key is sent at most once, including requests sent without a recorded result
            stopped = guard.blocked()  # early check; raises run_guard.Stopped when the stop file exists
            if stopped:
                break
            prior = None
            if call["arm"] == "carry":
                source_row = done.get(call["prior_from"])
                prior = (source_row or {}).get("answer") or dere_data.NO_PRIOR
            messages = dere_data.build_messages(call["source"], prior)
            text = messages[1]["content"][0]["text"]
            row = {key: call[key] for key in ("key", "tier", "gid", "conversation", "step", "segment", "arm")}
            row.update(prior=prior, request_sha256=dere_data.digest(text.encode()), request=text,
                       leak_check=dere_data.leak_findings(text), sent_at_s=round(monotonic() - started, 3))
            try:
                row["send"] = guard.before_send(call["key"])  # final check after building; reserve before sending
                result = generate(messages, guard.remaining())
            except run_guard.Exhausted as error:  # not sent; any reservation was released
                stopped = str(error)
                break
            except runner.ServiceError as error:
                cost, failed = None, True  # unknown whether the server got it: keep the maximum cost charged
                row.update(status="service_error", error=str(error), answer=None)
            else:
                cost, failed = (result.get("usage") or {}).get("cost_usd"), False
                answer, problem = (None, result["error"]) if result.get("error") else parse(result["raw"])
                status = "ok" if answer else ("model_error" if result.get("error") else "format_error")
                row.update(status=status, error=problem, answer=answer, raw=result["raw"], usage=result["usage"])
            trace.write(json.dumps(row, ensure_ascii=False) + "\n")
            run_guard.flush(trace)
            done[call["key"]] = row
            if guard.after_result(cost, service_error=failed) >= STOP_AFTER_SERVICE_ERRORS:  # only after the row is written
                stopped = "Stopped after two consecutive service errors."
                guard.stop(stopped)
                break
    return stopped


def summarize(output, calls, done, stopped, guard):
    lost = guard.lost_keys()
    summary = {"planned": len(calls), "recorded": sum(c["key"] in done for c in calls),
               "lost_not_resent": sum(c["key"] in lost and c["key"] not in done for c in calls),
               "stopped": stopped, "status": {}}
    for row in done.values():
        bucket = summary["status"].setdefault(row["arm"], {})
        bucket[row["status"]] = bucket.get(row["status"], 0) + 1
    usage = [row.get("usage", {}) for row in done.values()]
    summary["output_tokens"] = sum(u.get("output_tokens", 0) for u in usage)
    summary["generation_seconds"] = round(sum(u.get("generation_ms", 0) for u in usage) / 1000, 1)
    summary["guard"] = guard.summary()
    (Path(output) / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    return summary


class GuardedEngine(LocalEngine):
    """LocalEngine bound to the guard that execute() opened.

    The checks themselves live in LocalEngine: ``run_guard.checkpoint()`` before a model load and right
    before a request leaves the process, and the server pid is recorded in the active guard. This class only
    refuses to be built for a guard that is not the active one.
    """

    def __init__(self, output, guard):
        if run_guard.active() is not guard:
            raise run_guard.Refused("GuardedEngine needs the guard that is open in this process.")
        super().__init__(output)
        self.guard = guard


def execute(args, calls, make_engine, make_manifest):
    """Open the guard before anything else: when it refuses, no model server starts."""
    requests = len(calls) if args.max_requests is None else args.max_requests
    limits = {"seconds": args.budget_seconds, "requests": requests, "cost_usd": args.max_cost_usd,
              "call_seconds": MAX_CALL_SECONDS, "call_cost_usd": args.call_cost_usd}
    legacy = None
    if args.legacy_requests is not None or args.legacy_source is not None:
        legacy = {"seconds": args.legacy_elapsed_seconds, "requests": args.legacy_requests,
                  "cost_usd": args.legacy_cost_usd, "source": args.legacy_source}
    with run_guard.Guard(args.output, limits, args.stop_file, resume=args.resume,
                         clear_stop=getattr(args, "clear_stop", None), legacy=legacy) as guard:
        engine = make_engine(args.output, guard)
        try:
            return run(args.output, calls, lambda messages, remaining: engine.generate("text", messages, remaining),
                       guard, make_manifest())
        finally:
            engine.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lock", type=Path, default=LOCK)
    parser.add_argument("--budget-seconds", type=int, default=DEFAULT_BUDGET_SECONDS,
                        help="Cumulative seconds across all runs, model loads included")
    parser.add_argument("--max-requests", type=int, default=None,
                        help="Cumulative requests, including requests sent without a recorded result. Default: the number of calls")
    parser.add_argument("--max-cost-usd", type=float, default=0.0)
    parser.add_argument("--call-cost-usd", type=float, default=0.0, help="Maximum cost of one request, checked before sending")
    parser.add_argument("--limit", type=int, default=None, help="Run only the first N planned calls")
    parser.add_argument("--stop-file", type=Path, default=STOP_FILE)
    parser.add_argument("--resume", action="store_true",
                        help="Continue a run directory that has progress. Never clears a stop: use run_guard clear")
    parser.add_argument("--clear-stop", default=None, help=argparse.SUPPRESS)  # legacy flag: always refused
    parser.add_argument("--legacy-elapsed-seconds", type=float, default=None)
    parser.add_argument("--legacy-requests", type=int, default=None)
    parser.add_argument("--legacy-cost-usd", type=float, default=0.0)
    parser.add_argument("--legacy-source", default=None, help="Reconciliation source for the usage of an older trace")
    args = parser.parse_args()
    payload, release = dere_data.load_lock(args.lock)
    calls = plan(payload, release)
    if args.limit is not None:
        calls = calls[:args.limit]
    try:
        summary = execute(args, calls, GuardedEngine, lambda: manifest(args.lock, payload, "llama.cpp"))
    except (run_guard.Refused, run_guard.Stopped) as error:
        label = "REFUSED TO START" if isinstance(error, run_guard.Refused) else "STOPPED"
        print(f"{label}: {error} Not restarting automatically.", file=sys.stderr)
        sys.exit(error.exit_code)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if summary["stopped"]:
        sys.exit(run_guard.Stopped.exit_code)


if __name__ == "__main__":
    main()
