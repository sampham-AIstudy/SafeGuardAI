"""Chạy thăm dò DeReLab cục bộ: đọc lại độc lập so với đọc lại kèm dự đoán tự sinh của mốc trước.

Dùng lại tiến trình llama.cpp chỉ nghe loopback và trọng số GGUF đã khóa của M3. Không gọi dịch vụ ngoài.
Vết chỉ giữ lời nhắc, đầu ra và số đo, không giữ nhãn. Nhãn được ghép ở bước chấm.
"""

import argparse
import json
from pathlib import Path
import re
import subprocess
from time import monotonic

from experiments.m1.run import MODELS as GGUF, RUNTIME, digest as file_sha
from experiments.m3_diagnostic import runner
from experiments.m3_diagnostic.local_controls import LocalEngine, command
from experiments.m4 import dere_data

LOCK = Path(".local/m4/dere-lock/lock.json")
ARMS = ("reread", "carry")
DEFAULT_BUDGET_SECONDS = 4 * 3600
STOP_AFTER_SERVICE_ERRORS = 2
ANSWER = re.compile(r'"answer"\s*:\s*"(yes|no)"', re.I)


def parse(raw):
    """Đọc đáp án ở phần sau suy nghĩ. Thiếu thẻ đóng suy nghĩ hoặc JSON hợp lệ là lỗi khuôn."""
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
    """Thứ tự gọi: trong từng hội thoại, đọc lại mốc t rồi mang dự đoán ở mốc t (cần đọc lại mốc t-1)."""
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
        raise ValueError("Sai SHA-256 của trọng số Qwen3-4B.")
    version = subprocess.check_output([RUNTIME, "--version"], stderr=subprocess.STDOUT, text=True)
    if "(c7b7db0)" not in version:
        raise ValueError("Sai phiên bản llama.cpp đã khóa.")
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


def run(output, calls, generate, budget_seconds, run_manifest):
    """generate(messages, remaining) trả {raw, usage, error?}; ném runner.ServiceError khi lỗi dịch vụ."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    trace_path = output / "trace.jsonl"
    done = {}
    if trace_path.exists():
        for line in trace_path.read_text().splitlines():
            row = json.loads(line)
            done[row["key"]] = row
    runs_path = output / "manifest.json"
    history = json.loads(runs_path.read_text())["runs"] if runs_path.exists() else []
    history.append({**run_manifest, "resumed_with": len(done)})
    runs_path.write_text(json.dumps({"runs": history}, ensure_ascii=False, indent=1))
    started, service_errors, stopped = monotonic(), 0, None
    with trace_path.open("a", encoding="utf-8") as trace:
        for call in calls:
            if call["key"] in done:
                continue  # mỗi yêu cầu gửi một lần, kể cả khi chạy nối
            remaining = budget_seconds - (monotonic() - started)
            if stopped or remaining <= 0:
                stopped = stopped or "Hết ngân sách thời gian."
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
                result = generate(messages, remaining)
            except runner.ServiceError as error:
                service_errors += 1
                row.update(status="service_error", error=str(error), answer=None)
                if service_errors >= STOP_AFTER_SERVICE_ERRORS:
                    stopped = "Dừng sau hai lỗi dịch vụ liên tiếp."
            else:
                service_errors = 0
                answer, problem = (None, result["error"]) if result.get("error") else parse(result["raw"])
                status = "ok" if answer else ("model_error" if result.get("error") else "format_error")
                row.update(status=status, error=problem, answer=answer, raw=result["raw"], usage=result["usage"])
            done[call["key"]] = row
            trace.write(json.dumps(row, ensure_ascii=False) + "\n")
            trace.flush()
    summary = {"planned": len(calls), "recorded": sum(c["key"] in done for c in calls), "stopped": stopped,
               "status": {}}
    for row in done.values():
        bucket = summary["status"].setdefault(row["arm"], {})
        bucket[row["status"]] = bucket.get(row["status"], 0) + 1
    usage = [row.get("usage", {}) for row in done.values()]
    summary["output_tokens"] = sum(u.get("output_tokens", 0) for u in usage)
    summary["generation_seconds"] = round(sum(u.get("generation_ms", 0) for u in usage) / 1000, 1)
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lock", type=Path, default=LOCK)
    parser.add_argument("--budget-seconds", type=int, default=DEFAULT_BUDGET_SECONDS)
    parser.add_argument("--limit", type=int, default=None, help="Chỉ chạy N lời gọi đầu theo kế hoạch")
    args = parser.parse_args()
    payload, release = dere_data.load_lock(args.lock)
    calls = plan(payload, release)
    if args.limit is not None:
        calls = calls[:args.limit]
    engine = LocalEngine(args.output if args.output.exists() else args.output.mkdir(parents=True) or args.output)
    try:
        summary = run(args.output, calls, lambda messages, remaining: engine.generate("text", messages, remaining),
                      args.budget_seconds, manifest(args.lock, payload, "llama.cpp"))
    finally:
        engine.close()
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
