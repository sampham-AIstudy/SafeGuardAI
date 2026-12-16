"""Chạy thăm dò DeReLab cục bộ: đọc lại độc lập so với đọc lại kèm dự đoán tự sinh của mốc trước.

Dùng lại tiến trình llama.cpp chỉ nghe loopback và trọng số GGUF đã khóa của M3. Không gọi dịch vụ ngoài.
Vết chỉ giữ lời nhắc, đầu ra và số đo, không giữ nhãn. Nhãn được ghép ở bước chấm.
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
STOP_FILE = Path(".local/m4/dere.STOP")  # cấp thí nghiệm: chặn mọi thư mục chạy DeReLab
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


def run(output, calls, generate, guard, run_manifest):
    """generate(messages, remaining) trả {raw, usage, error?}; ném runner.ServiceError khi lỗi dịch vụ.

    guard là run_guard.Guard đã mở trên cùng thư mục: giữ thời gian, số yêu cầu và chi phí cộng dồn.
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
        summarize(output, calls, done, f"Dừng: {error}", guard)
        raise
    return summarize(output, calls, done, stopped, guard)


def _loop(trace_path, calls, done, generate, guard, started):
    service_errors, stopped = 0, None
    with trace_path.open("a", encoding="utf-8") as trace:
        for call in calls:
            if call["key"] in done:
                continue  # mỗi yêu cầu gửi một lần, kể cả khi chạy nối
            stopped = stopped or guard.blocked()  # ném run_guard.Stopped nếu có tệp dừng
            if stopped:
                break
            remaining = guard.remaining()
            prior = None
            if call["arm"] == "carry":
                source_row = done.get(call["prior_from"])
                prior = (source_row or {}).get("answer") or dere_data.NO_PRIOR
            messages = dere_data.build_messages(call["source"], prior)
            text = messages[1]["content"][0]["text"]
            row = {key: call[key] for key in ("key", "tier", "gid", "conversation", "step", "segment", "arm")}
            row.update(prior=prior, request_sha256=dere_data.digest(text.encode()), request=text,
                       leak_check=dere_data.leak_findings(text), sent_at_s=round(monotonic() - started, 3))
            row["send"] = guard.before_send(call["key"])  # đếm trước khi gửi
            try:
                result = generate(messages, remaining)
            except runner.ServiceError as error:
                guard.after_result()
                service_errors += 1
                row.update(status="service_error", error=str(error), answer=None)
                if service_errors >= STOP_AFTER_SERVICE_ERRORS:
                    stopped = "Dừng sau hai lỗi dịch vụ liên tiếp."
                    guard.stop(stopped)
            else:
                guard.after_result((result.get("usage") or {}).get("cost_usd", 0.0))
                service_errors = 0
                answer, problem = (None, result["error"]) if result.get("error") else parse(result["raw"])
                status = "ok" if answer else ("model_error" if result.get("error") else "format_error")
                row.update(status=status, error=problem, answer=answer, raw=result["raw"], usage=result["usage"])
            done[call["key"]] = row
            trace.write(json.dumps(row, ensure_ascii=False) + "\n")
            trace.flush()
    return stopped


def summarize(output, calls, done, stopped, guard):
    summary = {"planned": len(calls), "recorded": sum(c["key"] in done for c in calls), "stopped": stopped,
               "status": {}}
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
    """Ghi pid máy chủ mô hình vào guard để lần khởi động sau phát hiện tiến trình mồ côi."""

    def __init__(self, output, guard):
        super().__init__(output)
        self.guard = guard

    def start(self, kind):
        try:
            return super().start(kind)
        finally:
            if self.process is not None:
                self.guard.note_child(self.process.pid, str(self.process.args[0]))


def execute(args, calls, make_engine, make_manifest):
    """Mở guard trước mọi thứ khác: bị từ chối thì không khởi động máy chủ mô hình."""
    limits = {"seconds": args.budget_seconds, "requests": args.max_requests or len(calls),
              "cost_usd": args.max_cost_usd, "call_seconds": MAX_CALL_SECONDS, "call_cost_usd": args.call_cost_usd}
    legacy = None
    if args.legacy_requests is not None:
        legacy = {"seconds": args.legacy_elapsed_seconds, "requests": args.legacy_requests,
                  "cost_usd": args.legacy_cost_usd, "source": args.legacy_source}
    with run_guard.Guard(args.output, limits, args.stop_file, resume=args.resume, clear_stop=args.clear_stop,
                         legacy=legacy) as guard:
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
                        help="Thời gian cộng dồn qua mọi lần chạy, tính cả nạp mô hình")
    parser.add_argument("--max-requests", type=int, default=None,
                        help="Số yêu cầu cộng dồn, tính cả lượt gửi mà không ghi được. Mặc định bằng số lời gọi")
    parser.add_argument("--max-cost-usd", type=float, default=0.0)
    parser.add_argument("--call-cost-usd", type=float, default=0.0, help="Chi phí tối đa một lượt, kiểm trước khi gửi")
    parser.add_argument("--limit", type=int, default=None, help="Chỉ chạy N lời gọi đầu theo kế hoạch")
    parser.add_argument("--stop-file", type=Path, default=STOP_FILE)
    parser.add_argument("--resume", action="store_true", help="Cho phép nối vào thư mục đã có tiến độ")
    parser.add_argument("--clear-stop", default=None, metavar="CĂN_CỨ", help="Gỡ tệp dừng, ghi căn cứ cho phép")
    parser.add_argument("--legacy-elapsed-seconds", type=float, default=0.0)
    parser.add_argument("--legacy-requests", type=int, default=None)
    parser.add_argument("--legacy-cost-usd", type=float, default=0.0)
    parser.add_argument("--legacy-source", default=None, help="Nguồn đối chiếu số đã dùng của vết cũ")
    args = parser.parse_args()
    payload, release = dere_data.load_lock(args.lock)
    calls = plan(payload, release)
    if args.limit is not None:
        calls = calls[:args.limit]
    try:
        summary = execute(args, calls, GuardedEngine, lambda: manifest(args.lock, payload, "llama.cpp"))
    except (run_guard.Refused, run_guard.Stopped) as error:
        label = "TỪ CHỐI KHỞI ĐỘNG" if isinstance(error, run_guard.Refused) else "ĐÃ DỪNG"
        print(f"{label}: {error} Không tự chạy lại.", file=sys.stderr)
        sys.exit(error.exit_code)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if summary["stopped"]:
        sys.exit(run_guard.Stopped.exit_code)


if __name__ == "__main__":
    main()
