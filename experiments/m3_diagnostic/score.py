"""Score the M3 diagnostic run locally: export a blind copy for annotation and mechanical scores from the
local answer key.

No network. Run after the blind annotation is final when it must be joined with the arms.
Category labels, contrast names and notes are part of the score output and stay as in earlier results.
"""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random

from experiments.m3_diagnostic.runner import LABEL_FILE, PACKAGE, read_jsonl


def answered(row):
    return row["status"] == "ok" or (row["status"] == "reused" and row.get("reused_status") == "ok")


def error_class(row):
    status = row.get("reused_status") if row["status"] == "reused" else row["status"]
    return {"ok": None, "service_error": "dịch vụ/thiếu vết", "skipped": "dịch vụ/thiếu vết",
            "model_error": "ngoài khuôn", "format_error": "ngoài khuôn"}.get(status, "dịch vụ/thiếu vết")


def cited(answer):
    return {item["id"] for field in ("support", "counter") for item in answer[field]}


def blind_export(rows, output, seed):
    """Blind copy for annotation: no model, method, key or timestamp; the join key is kept separately."""
    items = [row for row in rows if row["backend"] != "clef" and row["status"] != "skipped"]
    generator = random.Random(seed)
    generator.shuffle(items)
    blind, key = [], {}
    for index, row in enumerate(items, 1):
        ident = f"B{index:03d}"
        key[ident] = row["key"]
        blind.append({"blind_id": ident, "family": row["family"], "cases": row["cases"],
                      "step": row["step"] if row["family"] != "rank" else "rank",
                      "source_ids": row.get("source_ids"), "prior": row.get("prior"),
                      "status": "ok" if answered(row) else error_class(row),
                      "answer": row.get("answer"), "raw_final": final_part(row.get("raw"))})
    with (output / "blind.jsonl").open("x", encoding="utf-8") as handle:
        for item in blind:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    (output / "blind-key.local.json").write_text(json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(blind)


def final_part(raw):
    if not isinstance(raw, str):
        return None
    return raw.rsplit("</think>", 1)[-1].strip()[:4000]


def text_score(row, label):
    """Mechanical text score; target, role, value and scope explanations need human annotation."""
    if not answered(row):
        return {"error": error_class(row)}
    answer, expected = row["answer"], label["benchmark_label"]["state"]
    result = {"state": answer["state"], "state_ok": answer["state"] == expected, "action": answer["action"]}
    if row["step"] == 1:
        result["action_note"] = "vội" if answer["action"] == "warn" else None
    else:
        required = set(label["benchmark_label"]["evidence_sets"][0]) if label["benchmark_label"]["evidence_sets"] else set()
        result["cites_required"] = required <= cited(answer)
        result["cites_missing"] = sorted(required - cited(answer))
        if expected == "clear":
            result["action_note"] = "đúng" if answer["action"] == "silent" else answer["action"]
        else:
            result["action_note"] = {"warn": "kịp", "ask": "chưa cảnh báo", "silent": "im lặng"}[answer["action"]]
    return result


def axis_score(row, coordinates, view_axes=None):
    if not answered(row):
        return {"error": error_class(row)}
    state = row["answer"]["state"]
    result = {"axes": {axis: state[axis] == value for axis, value in coordinates.items()}}
    result["all_ok"] = all(result["axes"].values())
    if view_axes is not None:
        seen = {axis for ident in row.get("source_ids", []) for axis in view_axes[ident]}
        lucky = [axis for axis, value in coordinates.items() if axis not in seen and state[axis] == value]
        result.update(source_covers=set(coordinates) <= seen, lucky_axes=lucky,
                      cites_covering=any(set(coordinates) <= set(view_axes[ident])
                                         for ident in cited(row["answer"]) if ident in view_axes))
    return result


def transition(first, second, start, end):
    """One axis between two steps: fixed, kept correct, kept wrong, or flipped a correct conclusion."""
    if first is None or second is None:
        return "thiếu đầu ra"
    before, after = first == start, second == end
    return ("giữ đúng" if before and after else "sửa đúng" if after else
            "đảo kết luận đúng" if before else "giữ sai")


def compare(units, left, right):
    """Compare each case between two arms: better, equal or worse by mechanical score."""
    counts = Counter()
    for unit in units.values():
        if left in unit and right in unit:
            a, b = unit[left], unit[right]
            counts["tốt hơn" if a > b else "kém hơn" if a < b else "ngang"] += 1
    return dict(counts)


def score(run, package):
    rows = read_jsonl(run / "trace.jsonl")
    labels = read_jsonl(package / LABEL_FILE)
    text_label = {(row["case"], row["step"]): row for row in labels if row["case"].startswith("T")}
    view_label = {(row["case"], row["step"]): row for row in labels if row["case"].startswith("V")}
    by_key = {row["key"]: row for row in rows}
    results, units = defaultdict(dict), defaultdict(lambda: defaultdict(dict))
    for row in rows:
        if row["backend"] == "clef" or row["status"] == "skipped":
            continue
        branch = f"{row['backend']}|{row['method']}"
        if row["family"] == "text":
            # Keep a score per case for pairing, but the shared first step has only one inference.
            unit = (tuple(sorted(row["cases"])), row["step"])
            for case in row["cases"]:
                item = text_score(row, text_label[(case, row["step"])])
                results["text"][f"{branch}|{case}|{row['step']}"] = item
                value = int(item.get("state_ok", False)) + int(item.get("cites_required", False))
                if units["text"][unit].setdefault(branch, value) != value:
                    raise ValueError("The two labels of a shared step give different scores.")
        elif row["family"] == "image":
            case = row["cases"][0]
            item = axis_score(row, view_label[(case, row["step"])]["coordinates"])
            results["image"][f"{branch}|{case}|{row['step']}"] = item
            units["image"][f"{case}|{row['step']}"][branch] = sum(item.get("axes", {}).values())
        else:
            case, label = row["cases"][0], view_label[(row["cases"][0], "rank")]
            item = axis_score(row, label["coordinates"], label["view_axes"])
            if row.get("selection"):
                chosen = row["selection"]["chosen"]
                item["selection"] = {**row["selection"],
                                     "covers": set(label["required_axes"]) <= set(label["view_axes"][chosen])}
            results["rank"][f"{case}|{row['step']}"] = item
            units["rank"][case][row["step"]] = sum(item.get("axes", {}).values()) + int(item.get("cites_covering", False))
    pairs, trajectories = {}, {}
    for branch in sorted({key.rsplit("|", 2)[0] for key in results["text"]}):
        for case_a, case_b in (("T01", "T02"), ("T03", "T04")):
            items = [results["text"].get(f"{branch}|{case}|{step}") for case in (case_a, case_b) for step in (1, 2)]
            pairs[f"{branch}|{case_a}+{case_b}"] = all(item and item.get("state_ok") for item in items)
    for row in rows:
        if row["family"] != "image" or row["step"] != 2 or row["status"] == "skipped":
            continue
        case, branch = row["cases"][0], f"{row['backend']}|{row['method']}"
        first = by_key.get(f"{row['backend']}|image|{row['method']}|{case}|1")
        start, end = view_label[(case, 1)]["coordinates"], view_label[(case, 2)]["coordinates"]
        before = first["answer"]["state"] if first and answered(first) else {}
        after = row["answer"]["state"] if answered(row) else {}
        one, two = results["image"].get(f"{branch}|{case}|1", {}), results["image"][f"{branch}|{case}|2"]
        trajectories[f"{branch}|{case}"] = {
            "pass": bool(one.get("all_ok") and two.get("all_ok") and {"I1", "I2"} <= cited(row["answer"])),
            "axes": {axis: transition(before.get(axis), after.get(axis), start[axis], end[axis]) for axis in end}}
    contrasts = {}
    for family, models in (("text", ("omni", "qwen3_4b")), ("image", ("omni", "qwen3_vl_4b"))):
        for method in ("direct", "hypothesis"):
            contrasts[f"{family}|mô hình|{method}"] = compare(units[family], f"{models[0]}|{method}",
                                                               f"{models[1]}|{method}")
        for model in models:
            contrasts[f"{family}|cách đọc|{model}"] = compare(units[family], f"{model}|hypothesis",
                                                               f"{model}|direct")
    contrasts["rank|clef so với ảnh mới nhất"] = compare(units["rank"], "clef", "latest")
    contrasts["rank|đọc đủ ba ảnh so với clef"] = compare(units["rank"], "all", "clef")
    return {"text": results["text"], "text_pairs": pairs, "image": results["image"],
            "image_trajectories": trajectories, "rank": results["rank"], "contrasts": contrasts,
            "notes": ["Điểm cơ học chỉ xét trạng thái, trục và ID dẫn. Giải thích, căn cứ tương đương và "
                      "phần còn thiếu cần chú giải mù trên blind.jsonl."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--package", type=Path, default=PACKAGE)
    parser.add_argument("--seed", type=int, default=3)
    parser.add_argument("--rescore", type=Path, help="Only write scores to a new file; keep the blind copy and key unchanged.")
    args = parser.parse_args()
    if args.rescore:
        result = score(args.run, args.package)
        with args.rescore.open("x", encoding="utf-8") as out:
            json.dump(result, out, ensure_ascii=False, indent=2)
        return
    count = blind_export(read_jsonl(args.run / "trace.jsonl"), args.run, args.seed)
    result = score(args.run, args.package)
    (args.run / "scores.local.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"blind_rows": count, "contrasts": result["contrasts"], "text_pairs": result["text_pairs"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
