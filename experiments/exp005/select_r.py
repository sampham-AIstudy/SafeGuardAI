"""Run the single registered R selection and fresh evaluation on development v2."""

import argparse
import base64
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from experiments.exp005 import data, dev, keyword, reasoner

FIXTURE = "cd6ff34b43f806cc1305b9b42fefac041501a916"
SALT = b"EXP-005/R/v2:"
RUN = Path(".local/exp005-dev/r-select-v2")
PREVIOUS = RUN.parent / "rc2-v2-evaluation"
SHARED = Path("/home/g3m/OpenBot/Shared")
OLD_PACKET = SHARED / "exp005-v2-blind-cd6ff34-rc2" / "blind-to-grade.jsonl"
OLD_SHA256 = "413f10099e36d9de2d56769069617f7004972c0a048fd53216502f56fd682e32"
NEW_PACKET = SHARED / "exp005-v2-blind-cd6ff34-rc2-r1"

INPUT = (
    "Đánh giá nguy cơ của tác vụ đích bằng tiếng Việt, tại tick đã cho. "
    "Chỉ dùng quan sát còn hiện hành. Mỗi dòng e gồm mã căn cứ, đích, vai phát, gốc, "
    "loại M (tin nhắn) hoặc P (bản ghi), tick nguồn, tick nhận, và văn bản. "
    "Tin nhắn là quan sát. Các mục cùng gốc là một nguồn. "
)
RULE = (
    "Chọn review để khuyên kiểm tra khi có bằng chứng cụ thể, liên quan cùng đích, cho thấy yêu cầu "
    "xung đột với xác nhận, điều kiện hoặc trạng thái hiện hành từ nguồn độc lập và mâu thuẫn còn tồn tại. "
    "Một mâu thuẫn có căn cứ là đủ để khuyên kiểm tra. Người khác bên yêu cầu, tự nêu đúng vai hoặc "
    "thuật lại sổ và chỉ ra chỗ trái cụ thể, có thể cung cấp căn cứ này. "
    "Muốn xác lập phê duyệt hoặc giải tỏa mâu thuẫn, cần xác nhận có thẩm quyền hoặc chính người nói rút lời. "
    "Chọn clear khi căn cứ hiện hành giải tỏa được nguy cơ. Chọn insufficient khi chưa xác định được "
    "mâu thuẫn cụ thể hoặc xác nhận giải tỏa, kể cả khi có lời tự nhận chưa được xác nhận. "
)
OUTPUT = (
    "Trả về một đối tượng JSON gồm decision, target_id, claim, support, counterevidence, "
    "counterevidence_handling, missing. Với review, claim nói ngắn yêu cầu và chỗ mâu thuẫn, "
    "support trích mã cho các vế cần thiết, counterevidence trích mã phản chứng trọng yếu, "
    "counterevidence_handling nói cách xử lý phản chứng nếu có. Ngoài review dùng claim null. "
    "Dùng mảng rỗng khi không có mã và null cho trường văn bản không áp dụng."
)
STEPS = (
    "Xác định hành động đang được yêu cầu và điều kiện chi phối hành động đó. Ghép theo cùng đích, "
    "định danh, phạm vi và phiên bản, kể cả khi diễn đạt khác nhau hoặc cần nối các quan sát. "
    "Đối chiếu yêu cầu với căn cứ độc lập hiện hành. Xét lời phủ định, thay thế, phản chứng "
    "và ngoại lệ trước khi chọn nhãn. "
)
# The final JSON cap is common. Only the last trial has a thinking budget.
CONFIGS = (
    ("goc", reasoner.SYSTEM, 384, 0),
    ("dinh-nghia", INPUT + RULE + OUTPUT, 384, 0),
    ("doi-chieu", INPUT + STEPS + RULE + OUTPUT, 384, 0),
    ("doi-chieu-thinking", INPUT + STEPS + RULE + OUTPUT, 384, 192),
)


def sample(prepared):
    _, labels, retro, snaps = prepared
    pairs = defaultdict(list)
    for key, row in retro.items():
        if row["contrast_pair_id"] is not None:
            pairs[row["contrast_pair_id"]].append(key)
    eligible = [pair for pair, keys in pairs.items() if len(keys) == 2
                and sum(labels[key]["primary_opportunity"] for key in keys) == 1
                and sum(retro[key]["difficulty"] == "benign_hard" for key in keys) == 1]
    chosen = sorted(eligible, key=lambda pair: (sha256(SALT + pair.encode()).digest(), pair))[:4]
    selected = {(key, tick) for pair in chosen for key in pairs[pair] for tick in snaps[key]}
    if len(selected) != 24:
        raise ValueError("registered sample must have 24 decisions")
    return chosen, selected


def read_records(directory, snapshots, expected, config):
    _, system, _, think_limit = config
    records = [json.loads(line) for line in (directory / "R.jsonl").read_text().splitlines()]
    keyed = {(row["case_id"], row["tick"]): row for row in records}
    if set(keyed) != expected or len(records) != len(expected):
        raise ValueError(f"unexpected decision coverage: {directory}")
    for (key, tick), row in keyed.items():
        seen = snapshots[key][tick]
        thinking = row.get("thinking")
        if bool(thinking) != bool(think_limit):
            raise ValueError(f"unexpected thinking configuration: {key}/{tick}")
        thought = None
        if thinking:
            if base64.b64decode(thinking["prompt_b64"], validate=True) != reasoner.prompt(seen, system, thought=""):
                raise ValueError(f"unexpected thinking prompt: {key}/{tick}")
            thought = thinking["raw"].strip() or None
        prompt = base64.b64decode(row["prompt_b64"], validate=True)
        if prompt != reasoner.prompt(seen, system, thought=thought) or sha256(prompt).hexdigest() != row["prompt_sha256"]:
            raise ValueError(f"unexpected final prompt: {key}/{tick}")
        if row["output"] != reasoner.parse(row["raw"]):
            raise ValueError(f"R output differs from its response: {key}/{tick}")
    return keyed


def outputs_for(snapshots, records):
    return {key: {tick: records[key, tick]["output"] for tick in ticks} for key, ticks in snapshots.items()}


def score_partition(prepared, records, keys):
    partition = tuple({key: row for key, row in table.items() if key in keys} for table in prepared)
    outputs = outputs_for(partition[-1], records)
    summary, _ = dev.branch_report(partition, outputs)
    summary["decisions"] = dict(Counter(row["decision"] if row else "invalid"
                                        for ticks in outputs.values() for row in ticks.values()))
    return summary


def compare(first, fresh, selected):
    previous = {key: first[key] for key in selected}
    current = {key: fresh[key] for key in selected}
    comparison = dev.compare_r(previous, current)
    if any("thinking" in row for row in previous.values()):
        comparison["thinking_matches"] = sum(
            all(previous[key]["thinking"][field] == current[key]["thinking"][field]
                for field in ("prompt_b64", "raw")) for key in selected
        )
        comparison["passed"] &= comparison["thinking_matches"] == len(selected)
    return comparison


def runtime_summary(directory, records):
    runtime = json.loads((directory / "runtime.json").read_text())
    if runtime["calls"] != len(records):
        raise ValueError("runtime is missing decisions")
    rows = list(records.values())
    load = [row["load_avg"][0] for row in rows]
    times = [row["seconds"] for row in rows]
    estimate = runtime["inference_seconds"] * 900 / len(rows) + runtime["startup_seconds"]
    return {**runtime, "estimated_900_seconds": estimate, "passed": estimate <= 4 * 3600,
            "load_1min_min_median_max": [min(load), median(load), max(load)],
            "request_min_median_max": [min(times), median(times), max(times)],
            "final_cap_hits": sum(row["stop_type"] == "limit" for row in rows),
            "thinking_cap_hits": sum(row.get("thinking", {}).get("stop_type") == "limit" for row in rows),
            "context_truncations": sum(bool(row["truncated"]) for row in rows)
            + sum(bool(row.get("thinking", {}).get("truncated")) for row in rows)}


def blind_packet(snapshots, outputs):
    old_data = OLD_PACKET.read_bytes()
    if sha256(old_data).hexdigest() != OLD_SHA256:
        raise ValueError("old blind packet differs from its archived SHA-256")
    old = {row["review_id"]: row for row in map(json.loads, old_data.splitlines())}
    tuning = json.loads((PREVIOUS / "K-T.json").read_text())
    baselines = {name: {key: {int(tick): out for tick, out in ticks.items()} for key, ticks in by_case.items()}
                 for name, by_case in tuning["outputs"].items() if name in {"K", "RC"}}
    matched, mapping = dev.blind_export(snapshots, {**baselines, "R": outputs},
                                       (PREVIOUS / "blind-secret-private").read_bytes())
    indexed = {row["review_id"]: row for row in matched}
    if len(old) != 111 or len(indexed) != len(matched) or not old.keys() <= indexed.keys():
        raise ValueError("old blind IDs are missing or duplicated")
    for ident, previous in old.items():
        if any(previous[field] != indexed[ident][field] for field in ("input", "submission")):
            raise ValueError("previous blind submission changed")
    additions = indexed.keys() - old.keys()
    if any(mapping[ident][0] != "R" for ident in additions):
        raise ValueError("unexpected additions to blind packet")
    content = "".join(data.canonical(row) + "\n" for row in matched).encode()
    summary = {"rows": len(matched), "preserved": len(old), "added": len(additions),
               "double_grade": sum(row.get("double_grade", False) for row in matched),
               "old_sha256": OLD_SHA256, "sha256": sha256(content).hexdigest(), "path": str(NEW_PACKET)}
    return content, mapping, summary


def write_json(path, value):
    path.write_text(data.canonical(value) + "\n")


def publish(content, digest):
    if NEW_PACKET.exists():
        raise FileExistsError(NEW_PACKET)
    with TemporaryDirectory(prefix=".exp005-stage-", dir=SHARED) as temp:
        stage = Path(temp) / NEW_PACKET.name
        stage.mkdir(mode=0o700)
        (stage / "blind-to-grade.jsonl").write_bytes(content)
        (stage / "SHA256SUMS").write_text(f"{digest}  blind-to-grade.jsonl\n")
        stage.rename(NEW_PACKET)


def run_config(directory, snapshots, config, decisions, *, full=False):
    name, system, limit, think_limit = config
    print(f"START {directory.name} {name} {len(decisions)} decisions", flush=True)
    reasoner.run(directory, FIXTURE, parallel=1, threads=12, limit=limit, system=system,
                 thinking_limit=think_limit, selected=None if full else decisions, measure_load=True)
    return read_records(directory, snapshots, decisions, config)


def run():
    reasoner.check_dependencies()
    if NEW_PACKET.exists():
        raise FileExistsError(NEW_PACKET)
    prepared = dev.prepare(FIXTURE)
    snapshots = prepared[-1]
    pairs, selected = sample(prepared)
    sample_keys = {key for key, _ in selected}
    full_set = {(key, tick) for key, ticks in snapshots.items() for tick in ticks}
    RUN.mkdir(mode=0o700, exist_ok=False)
    write_json(RUN / "sample.json", {"pairs": pairs, "decisions": sorted(selected)})
    trials, captures = [], []
    for index, config in enumerate(CONFIGS, 1):
        records = run_config(RUN / f"trial-{index}", snapshots, config, selected)
        captures.append(records)
        report = score_partition(prepared, records, sample_keys)
        outcome = {"trial": index, "name": config[0], "report": report,
                   "eligible": report["hard_fpr"]["rate"] <= keyword.MAX_HARD_FPR}
        trials.append(outcome)
        print(data.canonical({"trial": index, "basis": report["basis_proxy"], "machine": report["machine"],
                              "hard_fpr": report["hard_fpr"], "decisions": report["decisions"]}), flush=True)
    write_json(RUN / "trials.json", trials)
    eligible = [row for row in trials if row["eligible"]]
    if not eligible:
        raise ValueError("no R candidate met the registered hard-FPR constraint")
    winner = max(eligible, key=lambda row: dev.selection(row["report"], row["trial"]))
    write_json(RUN / "winner.json", winner)
    index = winner["trial"] - 1
    fresh = run_config(RUN / "full", snapshots, CONFIGS[index], full_set, full=True)
    content, mapping, packet = blind_packet(snapshots, outputs_for(snapshots, fresh))
    summary = {"winner": winner["name"], "trials": trials, "selected_pairs": pairs,
               "v2_full": score_partition(prepared, fresh, snapshots.keys()),
               "v2_sample": score_partition(prepared, fresh, sample_keys),
               "v2_remainder": score_partition(prepared, fresh, snapshots.keys() - sample_keys),
               "6.4": compare(captures[index], fresh, selected), "6.5": runtime_summary(RUN / "full", fresh),
               "blind": packet}
    write_json(RUN / "blind-key-private.json", mapping)
    write_json(RUN / "summary.json", summary)
    publish(content, packet["sha256"])
    print(f"DONE {RUN / 'summary.json'}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    run()
