"""One preregistered CUDA R selection on the pinned EXP-005 development v2 split."""

import argparse
from collections import Counter
from hashlib import file_digest, sha256
from hmac import digest
import json
import os
from pathlib import Path
import re
import socket
import subprocess
from tempfile import TemporaryDirectory
import time
from urllib.error import URLError

from experiments.exp005 import data, dev, keyword, reasoner, reasoner_score, scoring, select_r

RUN = select_r.RUN.with_name("r-select-v2-second")
PACKET = select_r.NEW_PACKET.with_name("exp005-v2-blind-cd6ff34-rc2-r1-r2")
OLD_PACKET_SHA = "971f8d40d95bfd7a0eea1d788c05eccf6ce8ba1d96e63dfbc538aa8487163fff"
GRADE_FILE = select_r.SHARED / "exp005-blind-labels/v2-grading-rc2/reviewer-grades.jsonl"
GRADE_SHA = "34e04120cafe9a8d3c6be0e52cf00172255037814bf72225c95e23de4f7be198"
MODELS = {
    "4B": ("bc640142c66e1fdd12af0bd68f40445458f3869b", reasoner.DIGESTS[reasoner.MODEL]),
    "8B": ("7c41481f57cb95916b40956ab2f0b139b296d974",
           "d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785"),
}
SMI = "/usr/lib/wsl/lib/nvidia-smi"
CUDA = "/usr/local/cuda/bin/nvcc"
GPU_MEMORY = [SMI, "--query-gpu=memory.used", "--format=csv,noheader,nounits"]
MARKER = "## Đăng ký chính thức: lượt chọn R thứ hai"
LOG_PATH = "docs/experiments/EXP-005-minimal-reasoner/log.md"


def verify_file(path, expected):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {path}")


def prerequisites(registration):
    if [name for _, name in socket.if_nameindex()] != ["lo"]:
        raise ValueError("run in an isolated network namespace containing only loopback")
    subprocess.run(["git", "merge-base", "--is-ancestor", registration, "HEAD"], check=True)
    log = subprocess.check_output(["git", "show", f"{registration}:{LOG_PATH}"], text=True)
    if MARKER not in log:
        raise ValueError("registration commit lacks the official section")
    subprocess.run(["git", "diff", "--exit-code", registration, "--", "experiments/exp005"], check=True)
    manifest = reasoner.ROOT / "SHA256SUMS.cuda"
    verify_file(manifest, "12cfa501db8f4350ee426994c856932c53e8ec358cc800ac3af9d1f76784805a")
    subprocess.run(["sha256sum", "-c", manifest.name], cwd=reasoner.ROOT, check=True)
    for size, (_, expected) in MODELS.items():
        verify_file(model_path(size), expected)
    verify_file(GRADE_FILE, GRADE_SHA)
    verify_file(select_r.NEW_PACKET / "blind-to-grade.jsonl", OLD_PACKET_SHA)
    subprocess.run(["git", "diff", "--exit-code", "822a9e6", "--",
                    "experiments/fixtures/exp005", "experiments/exp005/dev.py",
                    "experiments/exp005/scoring.py", "docs/experiments/EXP-005-minimal-reasoner/plan.md"],
                   check=True)
    if PACKET.exists():
        raise FileExistsError(PACKET)


def model_path(size):
    return reasoner.ROOT / f"Qwen3-{size}-Q4_K_M.gguf"


def gpu_environment():
    gpu = subprocess.check_output([SMI, "--query-gpu=name,uuid,driver_version,memory.total",
                                   "--format=csv,noheader,nounits"], text=True).strip()
    cuda = subprocess.check_output([CUDA, "--version"], text=True).strip()
    return {"gpu": gpu, "cuda": cuda}


def wait_healthy(proc, started):
    while proc.poll() is None and time.monotonic() - started < 90:
        try:
            if reasoner.request("/health").get("status") == "ok":
                return
        except (OSError, URLError):
            time.sleep(0.1)
    raise RuntimeError("local CUDA server did not start")


def capture(name, size, snapshots):
    directory = RUN / name
    directory.mkdir(mode=0o700)
    command = [
        str(reasoner.ROOT / "build-cuda/bin/llama-server"), "-m", str(model_path(size)),
        "--host", "127.0.0.1", "--port", "18905", "-ngl", "999", "-t", "12", "-tb", "12",
        "-c", "4096", "-np", "1", "-kvu", "-b", "512", "-ub", "512", "-fa", "on",
        "--cache-ram", "0", "--no-context-shift",
    ]
    environment = gpu_environment()
    idle = int(subprocess.check_output(GPU_MEMORY, text=True))
    records = {}
    with (directory / "server.log").open("x") as log, (directory / "R.jsonl").open("x") as out, (
        directory / "vram-mib.txt"
    ).open("x") as vram:
        monitor = subprocess.Popen(["stdbuf", "-oL", *GPU_MEMORY, "-lms", "500"], stdout=vram)
        proc = None
        try:
            started = time.monotonic()
            proc = subprocess.Popen(command, stdout=log, stderr=log)
            wait_healthy(proc, started)
            match = re.search(r"offloaded (\d+)/(\d+) layers to GPU", (directory / "server.log").read_text())
            if match is None or match[1] != match[2] or int(match[1]) != 37:
                raise RuntimeError("all 37 layers must be offloaded to CUDA")
            scorer = reasoner_score.Scorer()
            ready = time.monotonic()
            for case, ticks in snapshots.items():
                for tick, snapshot in ticks.items():
                    load = os.getloadavg()
                    row = {"case_id": case, "tick": tick, "load_avg": load, **scorer.predict(snapshot)}
                    out.write(data.canonical(row) + "\n")
                    out.flush()
                    records[case, tick] = row
                    if len(records) % 12 == 0:
                        print(name, len(records), flush=True)
            wall = time.monotonic() - ready
            rss = Path(f"/proc/{proc.pid}/status").read_text().splitlines()
            peak_kib = int(next(line for line in rss if line.startswith("VmHWM:")).split()[1])
        finally:
            for child in (proc, monitor):
                if child is not None:
                    child.terminate()
                    child.wait(timeout=30)
    samples = [int(line) for line in (directory / "vram-mib.txt").read_text().splitlines()]
    runtime = {
        "size": size, "environment": environment, "command": command, "calls": len(records),
        "peak_kib": peak_kib, "parallel": 1, "gpu_layers": [37, 37],
        "vram_idle_mib": idle, "vram_peak_mib": max(samples), "vram_samples": len(samples),
        "startup_seconds": ready - started, "inference_seconds": wall,
    }
    select_r.write_json(directory / "runtime.json", runtime)
    return records, select_r.runtime_summary(directory, records)


def partition_outputs(snapshots, records, threshold):
    return {case: {tick: reasoner_score.threshold_output(records[case, tick], threshold)
                   for tick in ticks} for case, ticks in snapshots.items()}


def possible_blocks(rows):
    return len({row["block"] for row in rows if row["opportunity"] and row["primary"] is not False})


def trial_summary(rows):
    report = scoring.summarize(rows)
    return {"report": report, "eligible": report["hard_fpr"]["rate"] <= keyword.MAX_HARD_FPR,
            "possible_blocks": possible_blocks(rows)}


def select(prepared, captures):
    snapshots = prepared[-1]
    trials, rows_by_trial = [], []
    for size, records in captures.items():
        for threshold in reasoner_score.THRESHOLDS:
            outputs = partition_outputs(snapshots, records, threshold)
            rows = dev.assess_all(prepared, outputs)
            trials.append({"trial": len(trials) + 1, "size": size, "threshold": threshold, **trial_summary(rows)})
            rows_by_trial.append(rows)
    eligible = [row for row in trials if row["eligible"]]
    winner = max(eligible, key=lambda row: dev.selection(row["report"], row["trial"]), default=None)
    folds, held = {}, []
    for block in sorted({row["block"] for row in rows_by_trial[0]}):
        pool = []
        for trial, rows in zip(trials, rows_by_trial):
            training = trial_summary([row for row in rows if row["block"] != block])
            if training["eligible"]:
                pool.append((dev.selection(training["report"], trial["trial"]), trial,
                             [row for row in rows if row["block"] == block]))
        best = max(pool, key=lambda candidate: candidate[0], default=None)
        if best is None:
            folds[block] = None
        else:
            _, trial, tested = best
            folds[block] = {key: trial[key] for key in ("trial", "size", "threshold")}
            held.extend(tested)
    return trials, winner, {"folds": folds, "scored_cases": len(held),
                            "report": scoring.summarize(held) if held else None}


def reproducibility(first, repeat, settings, repeat_settings, snapshots, threshold):
    if first.keys() != repeat.keys():
        raise ValueError("different decision coverage")
    raw_matches = sum(first[key]["raw"] == repeat[key]["raw"] for key in first)
    prompt_matches = sum(first[key]["prompt"] == repeat[key]["prompt"] for key in first)
    scores = [(first[key]["score"], repeat[key]["score"]) for key in first]
    missing = sum((a is None) != (b is None) for a, b in scores)
    deltas = [abs(a - b) for a, b in scores if a is not None and b is not None]
    max_delta = max(deltas, default=None)
    outputs_match = partition_outputs(snapshots, first, threshold) == partition_outputs(snapshots, repeat, threshold)
    same_environment = all(settings[key] == repeat_settings[key] for key in ("environment", "command"))
    return {
        "total": len(first), "raw_matches": raw_matches, "prompt_matches": prompt_matches,
        "max_score_delta": max_delta, "scored_pairs": len(deltas), "missing_score_mismatches": missing,
        "thresholded_outputs_match": outputs_match, "same_environment": same_environment,
        "passed": (same_environment and raw_matches == prompt_matches == len(first)
                   and len(deltas) > 0 and max_delta <= 1e-6 and missing == 0 and outputs_match),
    }


def old_grades(tuning, snapshots, key):
    baselines = {name: {case: {int(tick): out for tick, out in ticks.items()}
                        for case, ticks in cases.items()}
                 for name, cases in tuning["outputs"].items() if name in {"K", "RC"}}
    _, mapping = dev.blind_export(snapshots, baselines, key)
    records = [{"review_id": row["review_id"], "verdict": row["result"]}
               for row in map(json.loads, GRADE_FILE.read_text().splitlines())]
    if len(records) != len(mapping) or {row["review_id"] for row in records} != mapping.keys():
        raise ValueError("Reviewer grades do not cover the archived K/RC packet")
    path = RUN / "reviewer-grades-normalized.jsonl"
    path.write_text("".join(data.canonical(row) + "\n" for row in records))
    return path


def publish_packet(snapshots, outputs, key):
    old = list(map(json.loads, (select_r.NEW_PACKET / "blind-to-grade.jsonl").read_text().splitlines()))
    fresh, mapping = dev.blind_export(snapshots, {"R": outputs}, key)
    new_mapping = {}
    for row in fresh:
        _, case, tick = mapping[row["review_id"]]
        message = data.canonical(["R2", case, tick]).encode()
        row["review_id"] = digest(key, b"id:" + message, "sha256")[:16].hex()
        new_mapping[row["review_id"]] = ["R2", case, tick]
    packet = old + fresh
    ids = {row["review_id"] for row in packet}
    if len(old) != 112 or len(ids) != len(packet) or len(new_mapping) != len(fresh):
        raise ValueError("invalid archived packet or duplicate blind ID")
    if any(set(row["submission"]) != set(reasoner.FIELDS) or row["submission"]["decision"] != "review"
           for row in packet):
        raise ValueError("blind packet contains unexpected output fields")
    packet.sort(key=lambda row: digest(key, b"order:" + row["review_id"].encode(), "sha256"))
    content = "".join(data.canonical(row) + "\n" for row in packet).encode()
    checksum = sha256(content).hexdigest()
    select_r.write_json(RUN / "blind-new-key-private.json", new_mapping)
    with TemporaryDirectory(prefix=".exp005-r2-stage-", dir=select_r.SHARED) as tmp:
        stage = Path(tmp) / PACKET.name
        stage.mkdir(mode=0o700)
        (stage / "blind-to-grade.jsonl").write_bytes(content)
        (stage / "SHA256SUMS").write_text(f"{checksum}  blind-to-grade.jsonl\n")
        stage.rename(PACKET)
    return {"old_rows": len(old), "added": len(fresh), "rows": len(packet), "sha256": checksum,
            "double_grade": sum(row.get("double_grade", False) for row in packet), "path": str(PACKET)}


def run(registration):
    prerequisites(registration)
    prepared = dev.prepare(select_r.FIXTURE)
    snapshots = prepared[-1]
    if len(snapshots) != 72 or sum(map(len, snapshots.values())) != 216:
        raise ValueError("unexpected size of development v2")
    RUN.mkdir(mode=0o700)
    select_r.write_json(RUN / "registration.json", {"commit": registration, "fixture": select_r.FIXTURE,
                                                    "selection_number": 2, "models": MODELS})
    captures, timings = {}, {}
    for size in MODELS:
        captures[size], timings[size] = capture(size, size, snapshots)
    trials, winner, folds = select(prepared, captures)
    select_r.write_json(RUN / "trials.json", trials)
    select_r.write_json(RUN / "winner.json", winner)
    select_r.write_json(RUN / "leave-block-out.json", folds)
    blocks = len({row["block_id"] for row in prepared[2].values()})
    maximum = max((row["possible_blocks"] for row in trials if row["eligible"]), default=0)
    search_floor = {"required": (blocks + 1) // 2, "maximum_possible": maximum, "total_blocks": blocks}
    summary = {"selection_number": 2, "winner": winner, "search_floor": search_floor,
               "leave_block_out": folds, "candidates": len(trials), "model_runtimes": timings}
    if winner is None:
        summary["stop_reasons"] = ["no_threshold_meets_hard_fpr_and_floor"]
    else:
        size, threshold = winner["size"], winner["threshold"]
        print("WINNER", size, threshold, flush=True)
        repeat, measured = capture("winner-repeat", size, snapshots)
        repeat_check = reproducibility(captures[size], repeat, timings[size], measured, snapshots, threshold)
        outputs = partition_outputs(snapshots, captures[size], threshold)
        key = (select_r.PREVIOUS / "blind-secret-private").read_bytes()
        tuning = json.loads((select_r.PREVIOUS / "K-T.json").read_text())
        grades = old_grades(tuning, snapshots, key)
        first = {key: {**row, "output": outputs[key[0]][key[1]]} for key, row in captures[size].items()}
        gates = dev.evaluate(prepared, tuning, first, None, timings[size], RUN / "gate-evaluation",
                             grades, diagnostic_v1=False, blind_key=key)
        # Reuse the rubric and its bounds unchanged. Section 9.5 adds a stop
        # decision across the complete grid and the GPU repeat/runtime checks.
        stop = []
        if maximum < search_floor["required"]:
            stop.append("no_threshold_meets_hard_fpr_and_floor")
        if not repeat_check["passed"]:
            stop.append("6.4_gpu_failed")
        if not measured["passed"]:
            stop.append("6.5_runtime_failed")
        summary.update({
            "6.2_rubric": gates["6.2"], "6.2": False if stop else gates["6.2"]["passed"],
            "6.4": repeat_check, "6.5": measured, "stop_reasons": stop,
            "v2": gates["branches"]["R"],
            "v2_decisions": dict(Counter(
                item["decision"] if item else "invalid" for ticks in outputs.values() for item in ticks.values()
            )),
        })
        select_r.write_json(RUN / "summary.json", summary)
        summary["blind"] = publish_packet(snapshots, outputs, key)
    select_r.write_json(RUN / "summary.json", summary)
    print(f"DONE {RUN / 'summary.json'}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registration", required=True)
    run(parser.parse_args().registration)
