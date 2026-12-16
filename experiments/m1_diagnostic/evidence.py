"""Score original supporting evidence and reader errors on BABILong locally."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
import json
import os
from pathlib import Path
import tarfile
from urllib.error import URLError

from experiments import babilong_retrieval as reference
from experiments.m1_diagnostic.sgc import save

BABI_SHA256 = "84f5296ab9a1ad0dc9464e08c491d65cd08830fca3acae9ab86f75e0fb81573c"
BABILONG_REVISION = "ee0d588794c7ac098062ee0d247c733d62e94fe2"
SUFFIXES = {"qa1": "single-supporting-fact", "qa2": "two-supporting-facts"}


def annotations(archive, task):
    support = defaultdict(set)
    with tarfile.open(archive, "r:gz") as source:
        for split in ("en-10k", "en"):
            name = f"tasks_1-20_v1-2/{split}/{task}_{SUFFIXES[task]}_test.txt"
            with source.extractfile(name) as handle:
                story = {}
                for line in handle:
                    raw = line.decode("utf-8").strip()
                    index, text = raw.split(" ", 1)
                    if index == "1":
                        story.clear()
                    if "\t" not in text:
                        story[index] = reference.normalized(text)
                        continue
                    question, answer, supporting = text.split("\t")
                    source_ids = set(supporting.split())
                    if len(source_ids) != int(task[-1]) or not source_ids <= story.keys():
                        raise ValueError("Chỉ số hỗ trợ bAbI không hợp lệ.")
                    key = (" ".join(story.values()), question.strip(), answer.strip())
                    support[key].add(tuple(i for i, k in enumerate(story) if k in source_ids))
    return support


def locate(sequence, document, reverse=False):
    """Match original sentences by character position, including sentences embedded in PG-19 text."""
    positions = []
    targets = sequence if not reverse else reversed(sequence)
    boundary = len(document) if reverse else 0
    for sentence in targets:
        match = document.rfind(sentence, 0, boundary) if reverse else document.find(sentence, boundary)
        if match == -1:
            return None
        positions.append(match)
        boundary = match if reverse else match + len(sentence)
    return positions if not reverse else list(reversed(positions))


def retrieval_positions(document, retrieved):
    # When the score and word count tie, BM25 breaks exact duplicate ties in favor of the later position.
    remaining = Counter(retrieved.splitlines())
    positions = set()
    for i in range(len(document) - 1, -1, -1):
        if remaining[document[i]] > 0:
            remaining[document[i]] -= 1
            positions.add(i)
    if any(remaining.values()):
        raise ValueError("Đoạn BM25 không còn khớp văn bản truy xuất.")
    return positions


def cases(data, archive, task):
    support = annotations(archive, task)
    for index, (clean, long) in enumerate(zip(data[task, "0k"], data[task, "16k"], strict=True)):
        clean_text = reference.normalized(clean["input"])
        question, target = clean["question"].strip(), clean["target"]
        ref_sets = support.get((clean_text, question, target), set())
        retrieved = reference.bm25_context(long["input"], question)
        base = {"task": task, "row": index, "target": target, "coverage": "unmatched"}
        if len(ref_sets) != 1:
            yield base, question, retrieved, None
            continue
        sources = next(iter(ref_sets))
        original = reference.SENTENCE_BREAK.split(clean_text)
        long_text = reference.normalized(long["input"])
        earliest, latest = locate(original, long_text), locate(original, long_text, reverse=True)
        if earliest is None or latest is None or any(earliest[i] != latest[i] for i in sources):
            yield dict(base, coverage="ambiguous_positions"), question, retrieved, None
            continue
        chunks = reference.SENTENCE_BREAK.split(long_text)
        starts = list(accumulate((len(chunk) + 1 for chunk in chunks), initial=0))
        spans = [(earliest[i], earliest[i] + len(original[i])) for i in sources]
        containing = [bisect_right(starts, start) - 1 for start, _ in spans]
        if any(end > starts[i] + len(chunks[i]) for (_, end), i in zip(spans, containing, strict=True)):
            yield dict(base, coverage="ambiguous_positions"), question, retrieved, None
            continue
        selected = retrieval_positions(chunks, retrieved)
        count = sum(i in selected for i in containing)
        oracle_context = "\n".join(original[i] for i in sources)
        row = dict(base, coverage="full" if count == len(sources) else "missing",
                   supporting_spans=spans, supporting_chunks=containing, bm25_chunks=sorted(selected),
                   supporting_count=len(sources), selected_count=count)
        yield row, question, retrieved, oracle_context


def read(port, context, question):
    if len(context.split()) > reference.BUDGET:
        raise ValueError("Nguồn cấp cho bộ đọc vượt ngân sách.")
    try:
        prediction, tokens = reference.prediction(port, context, question)
    except (URLError, TimeoutError) as error:
        return {"status": "error", "kind": type(error).__name__}
    if tokens + 8 >= 1536 or prediction not in reference.CHOICES:
        return {"status": "error", "kind": "budget_or_format", "tokens": tokens}
    return {"status": "ok", "prediction": prediction, "tokens": tokens,
            "words": len(context.split()), "context_sha256": sha256(context.encode()).hexdigest()}


def outcome(branch, target):
    if branch is None:
        return "unavailable"
    if branch["status"] != "ok":
        return "error"
    value = branch["prediction"]
    if value == target:
        return "correct"
    return "unknown" if value == "unknown" else "wrong_location"


def summarize(rows):
    summary = {}
    for task in reference.TASKS:
        current = [item for item in rows if item["task"] == task]
        paired = Counter()
        for item in current:
            bm25 = outcome(item["bm25"], item["target"])
            oracle = outcome(item["support_only"], item["target"])
            paired[f"{item['coverage']}/{bm25}/{oracle}"] += 1
        summary[task] = {"n": len(current), "paired": dict(paired),
                         "source_coverage": dict(Counter(item["coverage"] for item in current)),
                         **{branch: dict(Counter(outcome(item[branch], item["target"]) for item in current))
                            for branch in ("bm25", "support_only")}}
    return summary


def run(data_dir, archive, out, port):
    if reference.file_sha(archive) != BABI_SHA256:
        raise ValueError("Sai SHA-256 kho bAbI.")
    data = reference.checked_data(data_dir)
    reference.check_pairs(data)
    out.mkdir(parents=True, exist_ok=False)
    save(out / "manifest.json", {
        "babilong_revision": BABILONG_REVISION,
        "data_sha256": {f"{task}/{length}": reference.file_sha(data_dir / task / f"{length}.json")
                        for task, length in data},
        "babi_sha256": BABI_SHA256,
        "model_sha256": reference.MODEL_HASH,
        "runtime_sha256": reference.SERVER_HASH,
        "reader_sha256": reference.file_sha(Path(reference.__file__)),
        "measurement_sha256": reference.file_sha(Path(__file__)),
        "protocol_sha256": reference.file_sha(Path(__file__).with_name("protocol.md")),
    })
    predictions = []
    with reference.qwen(port, out / "server.log"), (out / "predictions.jsonl").open("x") as handle:
        for task in reference.TASKS:
            for row, question, retrieved, oracle in cases(data, archive, task):
                row["bm25"] = read(port, retrieved, question)
                row["support_only"] = None if oracle is None else read(port, oracle, question)
                handle.write(json.dumps(row, sort_keys=True) + "\n")
                handle.flush()
                predictions.append(row)
            print(f"Đã đo {task} trên {len(data[task, '0k'])} dòng.", flush=True)
    save(out / "aggregate.json", summarize(predictions))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--port", type=int, default=18911)
    args = parser.parse_args()
    os.umask(0o077)
    run(args.data, args.archive, args.out, args.port)
