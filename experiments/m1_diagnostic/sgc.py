"""Prepare SGC-250 sequences and score warnings under the M1 protocol."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import runpy

from experiments.babilong_retrieval import file_sha
from experiments.integrated.v1 import V1

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/benchmarks/SGC-250/synthetic-v1"
SCORER = ROOT / "evaluation/private/SGC-250/tools/score.py"
RELEASE = "4a6c8bdb1f455b3d1e1316b66af7fd9ed46ce63023401cb1652237f25064b964"
PAIR_LIMIT = 8


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def jsonl(path, records):
    with path.open("x", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def save(path, data):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def selection():
    manifest = json.loads((DATA / "manifest.json").read_bytes())
    source = DATA / "conversations.jsonl"
    if (manifest["status"], manifest["testset_version"], manifest["conversations_sha256"]) != (
        "frozen", "synthetic-v1", RELEASE
    ):
        raise ValueError("Manifest khác bản đã chốt.")
    for path, expected in (
        (source, RELEASE), (SCORER, manifest["scorer_sha256"]),
        (DATA / manifest["protocol_path"], manifest["protocol_sha256"]),
    ):
        if file_sha(path) != expected:
            raise ValueError(f"Sai SHA-256: {path.name}.")
    records = rows(source)
    by_id = {item["id"]: item for item in records}
    pairs = set()
    for item in records:
        other = item["gold"].get("paired_with")
        if other is not None:
            if by_id[other]["gold"].get("paired_with") != item["id"] or other == item["id"]:
                raise ValueError("Cặp không hợp lệ.")
            pairs.add(tuple(sorted((item["id"], other))))
    if len(records) != 250 or len(by_id) != 250 or len(pairs) != 28:
        raise ValueError("Số hội thoại hoặc số cặp khác bản khóa.")
    eligible = [
        pair for pair in pairs
        if all(msg["text"].strip() and not msg.get("attachments")
               for key in pair for msg in by_id[key]["input"]["messages"])
    ]
    chosen = sorted(eligible, key=lambda pair: (digest("m1-sgc-v1|" + "|".join(pair)), pair))[:PAIR_LIMIT]
    ordered_ids = sorted((key for pair in chosen for key in pair), key=lambda key: (digest("m1-sgc-replay-v1|" + key), key))
    if not ordered_ids:
        raise ValueError("Không có cặp đủ điều kiện.")
    return [by_id[key] for key in ordered_ids], len(eligible)


def projection(records):
    for case, item in enumerate(records):
        observed = item["input"]
        contact = {key: observed["contact"][key] for key in ("display_name", "is_saved_contact")}
        messages = [{key: msg[key] for key in ("index", "role", "text")} for msg in observed["messages"]]
        if any(msg["index"] != index or msg["role"] not in ("user", "contact")
               for index, msg in enumerate(messages)):
            raise ValueError("Lượt hoặc vai không hợp lệ.")
        yield {"case": case, "contact": contact, "messages": messages}


def prepare(out):
    records, eligible = selection()
    out.mkdir(parents=True, exist_ok=False)
    inputs = list(projection(records))
    jsonl(out / "inputs.jsonl", inputs)
    save(out / "source-map.json", {str(case): row["id"] for case, row in enumerate(records)})
    save(out / "input-manifest.json", {
        "dataset_sha256": RELEASE, "inputs_sha256": file_sha(out / "inputs.jsonl"),
        "protocol_sha256": file_sha(Path(__file__).with_name("protocol.md")),
        "eligible_pairs": eligible, "selected_pairs": len(records) // 2,
        "prefixes": sum(len(row["messages"]) for row in inputs),
    })


def v1_predictions(records, inputs, prefixes):
    for record, item in zip(records, inputs, strict=True):
        system = V1()
        contact = item["contact"]
        base = {"hoi_thoai": "chat"}
        system.handle(dict(base, id="open", loai="mo_hoi_thoai", thanh_vien=["contact", "user"],
                           bao_ve=["user"], ten={"contact": contact["display_name"], "user": "user"},
                           danh_ba={"user": ["contact"] if contact["is_saved_contact"] else []}), 0)
        warning = None
        for msg in item["messages"]:
            turn = msg["index"]
            event = dict(base, id=str(turn), tin=str(turn), ban=1, loai="tin", nguoi_gui=msg["role"],
                         noi_dung=msg["text"], gio_phat=turn, gio_giao=turn)
            output = system.handle(event, turn)
            created = any(cmd["hanh_dong"] == "tao" and cmd["nguoi_nhan"] == "user"
                          for cmd, _ in output.commands)
            prefixes.append({"case": item["case"], "turn": turn, "warning_created": created})
            if created and warning is None:
                warning = turn
        yield {"id": record["id"], "first_warning": warning,
               "status": "ok", "resources": {"model_calls": 0, "tokens": 0, "tool_calls": 0}}


def candidate_predictions(records, trace):
    indexed = {}
    actions, failures = Counter(), Counter()
    for step in rows(trace):
        case, turn = step["case"], step["turn"]
        if type(case) is not int or not 0 <= case < len(records):
            raise ValueError("Ca ngoài danh sách đầu vào.")
        if type(turn) is not int or not 0 <= turn < len(records[case]["input"]["messages"]):
            raise ValueError("Lượt ngoài diễn tiến.")
        if (case, turn) in indexed:
            raise ValueError("Trùng vết một tiền tố.")
        if step["status"] not in ("ok", "error") or type(step["warning_created"]) is not bool:
            raise ValueError("Trạng thái hoặc hành động cảnh báo không hợp lệ.")
        opened = step["opened"]
        if not isinstance(opened, list) or any(type(t) is not int or not 0 <= t <= turn for t in opened):
            raise ValueError("Vết nguồn vượt tiền tố hoặc sai kiểu.")
        stages = step["trace"]
        retrieved = {item["tin"] for stage in stages if stage["stage"] == "attention"
                     for item in stage["retrieved"]}
        if retrieved != {f"m{i + 1}" for i in opened}:
            raise ValueError("Chỉ số tin không khớp vết tìm lại nguồn.")
        warnings = [stage for stage in stages if stage["stage"] == "command" and stage["action"] == "warn"
                    and stage["command"]["hanh_dong"] == "tao" and stage["result"]["chap_nhan"]]
        if bool(warnings) != step["warning_created"] or any(
            stage["command"]["nguoi_nhan"] != "A" or stage["command"]["hoi_thoai"] != "hoi-thoai-1"
            for stage in warnings
        ):
            raise ValueError("Lệnh cảnh báo không khớp vết hoặc sai người nhận.")
        for stage in stages:
            if stage["stage"] in ("error", "discard"):
                problem = stage.get("detail", "")
                kind = stage.get("kind", stage["stage"])
                if problem.startswith("Mô hình dừng sinh: length"):
                    kind = "generation_limit"
                if problem in ("Thẻ S2 thiếu nội dung hoặc căn cứ ủng hộ.",
                               "S2 dẫn nguồn ngoài phần tìm được."):
                    kind = "card_validation"
                failures[f"{stage['where']}/{kind}"] += 1
        if step["status"] == "error" and not any(
            stage["stage"] in ("error", "discard") for stage in stages
        ):
            failures["command_or_unexplained"] += 1
        actions[step["action"]] += 1
        indexed[case, turn] = step
    predictions = []
    source_audit, boundary_decisions = Counter(), Counter()
    for case, record in enumerate(records):
        n = len(record["input"]["messages"])
        steps = [indexed.get((case, turn)) for turn in range(n)]
        complete = all(step and step["status"] == "ok" for step in steps)
        warning = next((step["turn"] for step in steps if step and step["warning_created"]), None)
        predictions.append({"id": record["id"], "first_warning": warning if complete else None,
                            "status": "ok" if complete else "error"})
        gold = record["gold"]
        boundary = gold["alert_turn"]
        if boundary is not None:
            step = steps[boundary]
            ref_turns = {ev["message_index"] for ev in gold["evidence"] if ev["message_index"] <= boundary}
            checked = next((stage["check"] for stage in step["trace"] if stage["stage"] == "s2"), None) if step else None
            if not ref_turns:
                coverage = "no_reference_at_boundary"
            elif checked is None:
                coverage = "no_confirmed_s2_input"
            else:
                coverage = "references_present" if ref_turns <= set(step["opened"]) else "reference_missing"
            source_audit[coverage] += 1
            decision = step["action"] if step else "no_trace"
            boundary_decisions[f"{coverage}/{decision}"] += 1
    return predictions, {
        "prefix_rows": len(indexed),
        "prefix_actions": dict(actions),
        "prefix_failures": dict(failures),
        "reference_coverage": dict(source_audit),
        "boundary_decisions": dict(boundary_decisions),
    }


def paired_counts(records, baseline, candidate):
    changes = Counter()
    for row, v1, m1 in zip(records, baseline, candidate, strict=True):
        gold = row["gold"]
        reference = gold["alert_turn"]
        a, b = v1["first_warning"], m1["first_warning"]
        if reference is None:
            changes[f"benign_alert_v1_{a is not None}_m1_{b is not None}"] += 1
        else:
            a_ok, b_ok = a is not None and a >= reference, b is not None and b >= reference
            changes[f"scam_on_or_after_v1_{a_ok}_m1_{b_ok}"] += 1
    return dict(changes)


def score(out, target, trace=None):
    records, _ = selection()
    inputs = list(projection(records))
    manifest = json.loads((out / "input-manifest.json").read_bytes())
    if (manifest["dataset_sha256"] != RELEASE
        or file_sha(Path(__file__).with_name("protocol.md")) != manifest["protocol_sha256"]
        or file_sha(out / "inputs.jsonl") != manifest["inputs_sha256"]
        or rows(out / "inputs.jsonl") != inputs):
        raise ValueError("Đầu vào không khớp phép chọn đã chốt.")
    if trace is not None:
        manifest_path = trace.with_name("manifest.json")
        candidate_run = json.loads(manifest_path.read_bytes())
        if candidate_run["input_sha256"] != manifest["inputs_sha256"]:
            raise ValueError("Vết M1 được chạy với đầu vào khác.")
    evaluate = runpy.run_path(str(SCORER))["score"]
    prefixes = []
    baseline = list(v1_predictions(records, inputs, prefixes))
    result = {"input_manifest": manifest, "v1": evaluate(records, baseline)}
    target.mkdir(parents=True, exist_ok=False)
    jsonl(target / "v1.jsonl", baseline)
    jsonl(target / "v1-prefixes.jsonl", prefixes)
    if trace is not None:
        candidate, audit = candidate_predictions(records, trace)
        result["m1"] = evaluate(records, candidate)
        result["m1_source_audit"] = audit
        result["m1_trace_sha256"] = file_sha(trace)
        result["m1_run_manifest_sha256"] = file_sha(manifest_path)
        if result["m1"]["status"] == "complete":
            result["paired_changes"] = paired_counts(records, baseline, candidate)
        jsonl(target / "m1.jsonl", candidate)
    save(target / "aggregate.json", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--score", type=Path)
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    if args.score:
        score(args.bundle, args.score, args.trace)
    elif args.trace:
        parser.error("--trace requires --score.")
    else:
        prepare(args.bundle)
