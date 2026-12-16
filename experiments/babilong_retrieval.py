"""Compare retrieval with recent-context memory on the original BABILong data."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from hashlib import file_digest, sha256
import json
from math import log
from pathlib import Path
import re
import subprocess
import time
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener, urlopen


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "evaluation/audits/capability-audit-2026-11-07"
TASKS = ("qa1", "qa2")
LENGTHS = ("0k", "4k", "16k")
METHODS = ("recent", "bm25")
BUDGET = 192  # Words are split on whitespace before adding the shared prompt.
LABELS = ("bathroom", "bedroom", "garden", "hallway", "kitchen", "office")
CHOICES = (*LABELS, "unknown")
STOP = {"where", "is", "was", "the", "a", "an", "at", "in"}
TERMS = re.compile(r"[a-z]+")
SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+")
MODEL_ROOT = ROOT / ".local/exp005-probe"
MODEL = MODEL_ROOT / "Qwen3-4B-Q4_K_M.gguf"
SERVER = MODEL_ROOT / "build-cuda/bin/llama-server"
MODEL_HASH = "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5"
SERVER_HASH = "e81fd29c2404c41f944c5d213bb4a013a08215b65bc3d4b41893062e4273b9d8"
LOCAL = build_opener(ProxyHandler({}))
GRAMMAR = 'root ::= " "? (' + " | ".join(json.dumps(label) for label in CHOICES) + ")"


def file_sha(path):
    with path.open("rb") as handle:
        return file_digest(handle, "sha256").hexdigest()


def checked_data(directory, fetch=False):
    manifest = json.loads((AUDIT / "release-lock.json").read_text())["files"]

    def checked_file(item):
        task, length = item
        part = f"{task}/{length}.json"
        expected = manifest[f"babilong/{part}"]
        path = directory / part
        if fetch and not path.exists():
            with urlopen(expected["url"], timeout=40) as response:
                content = response.read(expected["bytes"] + 1)
            if len(content) != expected["bytes"] or sha256(content).hexdigest() != expected["sha256"]:
                raise ValueError(f"Sai kích thước hoặc SHA-256: {part}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        if file_sha(path) != expected["sha256"]:
            raise ValueError(f"Sai SHA-256: {part}")
        rows = json.loads(path.read_bytes())
        if len(rows) != 100 or any(row["target"] not in LABELS for row in rows):
            raise ValueError(f"Sai số dòng hoặc tập nhãn: {part}")
        return item, rows

    with ThreadPoolExecutor(max_workers=6) as pool:
        return dict(pool.map(checked_file, ((task, length) for task in TASKS for length in LENGTHS)))


def normalized(text):
    return " ".join(text.split())


def bm25_context(text, question):
    parts = SENTENCE_BREAK.split(normalized(text))
    words = [part.split() for part in parts]
    counts = [Counter(TERMS.findall(part.lower())) for part in parts]
    queries = set(TERMS.findall(question.lower())) - STOP
    idf = {}
    for term in queries:
        df = sum(term in bag for bag in counts)
        idf[term] = log(1 + (len(parts) - df + 0.5) / (df + 0.5))
    avg = sum(map(len, words)) / len(parts)
    ranking = []
    for index, bag in enumerate(counts):
        norm = 1.2 * (0.25 + 0.75 * len(words[index]) / avg)
        score = sum(idf[term] * freq * 2.2 / (freq + norm) for term, freq in bag.items() if term in idf)
        ranking.append((score, index))
    remaining = BUDGET
    selected = {}
    for _, index in sorted(ranking, reverse=True):
        if len(words[index]) <= remaining:
            selected[index] = parts[index]
            remaining -= len(words[index])
        if remaining == 0:
            break
    return "\n".join(selected[index] for index in sorted(selected))


def http(port, path, payload=None, timeout=12):
    body = None if payload is None else json.dumps(payload).encode()
    request = Request(f"http://127.0.0.1:{port}/{path}", data=body, headers={"Content-Type": "application/json"})
    with LOCAL.open(request, timeout=timeout) as response:
        return json.load(response)


@contextmanager
def qwen(port, path):
    if file_sha(MODEL) != MODEL_HASH or file_sha(SERVER) != SERVER_HASH:
        raise ValueError("Sai model hoặc tệp thực thi llama-server.")
    command = [str(SERVER), "-m", str(MODEL), "--host", "127.0.0.1", "--port", str(port),
               "-ngl", "999", "-t", "8", "-tb", "8", "-c", "1536", "-np", "1",
               "-b", "512", "-ub", "512", "-fa", "on", "--cache-ram", "0", "--no-context-shift"]
    with path.open("x") as handle, subprocess.Popen(command, stdout=handle, stderr=handle) as process:
        try:
            start = time.monotonic()
            while time.monotonic() - start < 45:
                if process.poll() is not None:
                    raise RuntimeError(f"llama-server đã dừng ({process.returncode}).")
                try:
                    if http(port, "health", timeout=1).get("status") == "ok":
                        break
                except (URLError, TimeoutError):
                    time.sleep(0.2)
            else:
                raise TimeoutError("llama-server chưa sẵn sàng sau 45 giây.")
            if "offloaded 37/37 layers to GPU" not in path.read_text():
                raise RuntimeError("Chưa xác nhận nạp đủ 37 lớp lên GPU.")
            yield
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def prediction(port, context, question):
    choices = ", ".join(CHOICES)
    prompt = (
        "<|im_start|>system\n"
        f"Read the selected story excerpts in their given time order. Answer with one label: {choices}. "
        "Use unknown if the excerpts do not determine the answer. Use the latest applicable facts.<|im_end|>\n"
        f"<|im_start|>user\nExcerpts:\n{context}\n\nQuestion: {question.strip()}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )
    response = http(port, "completion", {
        "prompt": prompt, "n_predict": 8, "temperature": 0, "seed": 513, "top_k": 1,
        "grammar": GRAMMAR, "cache_prompt": False,
    })
    output = response["content"].strip()
    return output, response["tokens_evaluated"]


def jobs(data):
    for task in TASKS:
        for index, clean in enumerate(data[(task, "0k")]):
            # The 0k version uses the same clean bAbI story. Keep labels out of the prompt.
            yield task, index, "0k", "clean", clean, normalized(clean["input"])
            for length in LENGTHS[1:]:
                row = data[(task, length)][index]
                yield task, index, length, "recent", row, " ".join(row["input"].split()[-BUDGET:])
                yield task, index, length, "bm25", row, bm25_context(row["input"], row["question"])


def check_pairs(data):
    for task in TASKS:
        for length in LENGTHS[1:]:
            for clean, noisy in zip(data[(task, "0k")], data[(task, length)], strict=True):
                if any(clean[key] != noisy[key] for key in ("question", "target")):
                    raise ValueError(f"Câu hỏi hoặc nhãn lệch theo thứ tự: {task}/{length}.")
                haystack = normalized(noisy["input"])
                offset = 0
                for sentence in SENTENCE_BREAK.split(normalized(clean["input"])):
                    match = haystack.find(sentence, offset)
                    if match == -1:
                        raise ValueError(f"Mất thứ tự truyện gốc: {task}/{length}.")
                    offset = match + len(sentence)


def summarize(rows):
    cells = {}
    paired = {}
    for task in TASKS:
        by_method = {}
        for row in rows:
            if row["task"] == task:
                key = f'{row["length"]}/{row["method"]}'
                by_method.setdefault(key, {})[row["row"]] = row
        for arm, items in by_method.items():
            predictions = list(items.values())
            cells[f"{task}/{arm}"] = {
                "n": len(predictions),
                "correct": sum(row["correct"] for row in predictions),
                "unknown": sum(row["prediction"] == "unknown" for row in predictions),
                "invalid_or_error": sum(row["prediction"] not in CHOICES for row in predictions),
                "mean_words": round(sum(row["words"] for row in predictions) / len(predictions), 2),
                "mean_prompt_tokens": round(sum(row["tokens"] or 0 for row in predictions) /
                                            max(sum(row["tokens"] is not None for row in predictions), 1), 2),
            }
        for length in LENGTHS[1:]:
            recent, retrieved = (by_method[f"{length}/{method}"] for method in METHODS)
            clean = by_method["0k/clean"]
            paired[f"{task}/{length}"] = {
                "bm25_only_correct": sum(retrieved[i]["correct"] and not recent[i]["correct"] for i in recent),
                "recent_only_correct": sum(recent[i]["correct"] and not retrieved[i]["correct"] for i in recent),
                "both_correct": sum(recent[i]["correct"] and retrieved[i]["correct"] for i in recent),
                "clean_correct_bm25_wrong": sum(clean[i]["correct"] and not retrieved[i]["correct"] for i in recent),
                "clean_wrong_bm25_correct": sum(not clean[i]["correct"] and retrieved[i]["correct"] for i in recent),
            }
    return {"cells": cells, "paired": paired}


def run(data_dir, output, port):
    data = checked_data(data_dir)
    check_pairs(data)
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    with qwen(port, output / "server.log"), (output / "predictions.jsonl").open("x", encoding="utf-8") as handle:
        for task, index, length, method, item, context in jobs(data):
            record = {
                "task": task, "row": index, "length": length, "method": method,
                "words": len(context.split()), "context_sha256": sha256(context.encode()).hexdigest(),
            }
            if record["words"] > BUDGET:
                raise ValueError(f"Vượt ngân sách từ: {record}.")
            try:
                output_label, tokens = prediction(port, context, item["question"])
            except (URLError, TimeoutError) as error:
                record["error"] = type(error).__name__
                output_label, tokens = None, None
            target = item["target"]
            record.update(target=target, prediction=output_label, tokens=tokens, correct=output_label == target)
            handle.write(json.dumps(record) + "\n")
            if (len(rows) + 1) % 100 == 0:
                handle.flush()
                print(f"Đã chạy {len(rows) + 1}/1000 yêu cầu cục bộ.", flush=True)
            rows.append(record)
    summary = summarize(rows)
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--fetch", action="store_true", help="Download and verify only the six pinned public data files.")
    parser.add_argument("--out", type=Path, help="New output directory.")
    parser.add_argument("--port", type=int, default=18910, help="Local port for llama-server.")
    args = parser.parse_args()
    if args.fetch:
        checked_data(args.data, fetch=True)
    elif args.out is not None:
        run(args.data, args.out, args.port)
    else:
        parser.error("Specify --fetch or --out.")
