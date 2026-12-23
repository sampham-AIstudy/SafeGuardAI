"""Cross-check artifacts without running a scorer or reading any task references."""

import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _finite(s):
    value = float(s)
    if not math.isfinite(value):
        raise ValueError("non-finite JSON number")
    return value


def _parse(line):
    obj = json.loads(line, object_pairs_hook=_unique, parse_float=_finite, parse_constant=_finite)
    if not isinstance(obj, dict):
        raise ValueError("expected object")
    return obj


def _digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _read(root, name):
    path = root / name
    if path.is_symlink() or not path.is_file():
        raise ValueError("missing or indirect file")
    with path.open(encoding="utf-8") as f:
        if name.endswith(".jsonl"):
            return [_parse(line) for line in f]
        return _parse(f.read())


def check(run_dir: Path) -> list[dict]:
    """Never reflect exception strings, local paths, predictions or raw keys to a report."""
    issues = []

    def flag(code, message, level="error"):
        issues.append(dict(level=level, code=code, message=message))

    root = Path(run_dir)
    try:
        _audit(root, flag)
    except (ValueError, TypeError, KeyError, OSError, IndexError, AttributeError, OverflowError, RecursionError):
        flag("audit.format", "Thiếu tệp, liên kết thay cho tệp, hoặc dữ liệu không đúng định dạng.")
    return issues


def _numbers(metric, flag):
    value, num, den = (metric.get(k) for k in ("value", "numerator", "denominator"))
    if value is None:
        if num is not None or not metric.get('reason'):
            flag("audit.null", "Chỉ số chưa đo thiếu lý do hoặc có tử số.")
        return
    if (not all(type(x) in (float, int) and math.isfinite(x) for x in (num, den, value))
            or den <= 0 or not math.isclose(num / den, value, abs_tol=1e-9)):
        flag("audit.ratio", "Điểm công bố không khớp tử số và mẫu số.")


def _costs(outcomes, score, flag):
    """Currency keys reach reports. Reject free text instead of echoing it."""
    amounts = {}
    rejected = 0
    for row in outcomes:
        cost = (row.get("reported") or {}).get("cost")
        if cost is None:
            continue
        if not isinstance(cost, dict):
            flag("audit.cost_format", "Chi phí tự khai sai cấu trúc.")
            return
        cur, value = cost.get("currency"), cost.get("amount")
        if (not isinstance(cur, str) or not re.fullmatch("[A-Z]{3}", cur)
                or type(value) not in (int, float) or not math.isfinite(value)):
            rejected += 1
            continue
        if value < 0:
            flag("audit.cost_format", "Chi phí tự khai âm.")
            return
        amounts.setdefault(cur, []).append(value)
    report = score["reported_cost"]
    if (report["source"] != "system-reported" or set(report["totals"]) != set(amounts)
            or set(report) - {"source", "totals", "items_with_cost", "items_with_invalid_cost"}
            or type(report.get("items_with_invalid_cost", 0)) is not int
            or report.get("items_with_invalid_cost", 0) != rejected
            or report["items_with_cost"] != sum(map(len, amounts.values()))
            or any(not math.isclose(report["totals"][k], math.fsum(vals)) for k, vals in amounts.items())):
        flag("audit.cost", "Tổng tiền hoặc số mục có chi phí tự khai không khớp.")
    elif rejected:
        flag("audit.cost_excluded", "Chi phí sai định dạng đã bị loại khỏi tổng.", "warning")


def _sample(sample, keys, flag):
    ids = sample["item_ids"]
    if (not ids or any(not isinstance(i, str) or not i or "\n" in i for i in ids)
            or len(set(ids)) != len(ids) or len(ids) != sample["n"]
            or sample["population"] < len(ids) or Counter(ids) != Counter(keys.values())):
        flag("audit.sample", "Mẫu, số lượng hoặc bảng ánh xạ không khớp.")
    order = sorted(ids, key=lambda i: (hashlib.sha256((sample["seed"] + "\0" + i).encode()).digest(), i))
    if order != ids or hashlib.sha256("\n".join(ids).encode()).hexdigest() != sample["sha256"]:
        flag("audit.order", "Thứ tự hoặc mã băm của mẫu không khớp.")


def _seal(root, flag):
    prep = _read(root, "prepare.seal.json")
    seal = _read(root, "seal.json")
    early = {"run.json", "tasks.jsonl", "keys.json", "inputs/tasks.jsonl"}
    if (prep["sealed_at"] > seal["sealed_at"]
            or any(prep["files"].get(k) != seal["files"][k] for k in early)):
        flag("audit.prepare", "Niêm phong đầu vào khác lúc chốt kết quả.")
    required = {"run.json", "tasks.jsonl", "keys.json", "system.json", "outcomes.jsonl",
                "predictions.jsonl", "inputs/tasks.jsonl"}
    if (root / "inputs").is_symlink():
        raise ValueError("redirected inputs")
    if (root / "replay.jsonl").exists():
        required.add("replay.jsonl")
    if (root / "trace.jsonl").exists() and "trace.jsonl" not in seal["files"]:
        flag("audit.trace", "Vết gọi chưa được ràng buộc với niêm phong.", "warning")
    if not required <= set(seal["files"]):
        flag("audit.seal", "Niêm phong không bao phủ đủ tệp bắt buộc.")
    for name in required:
        path = root / name
        if path.is_symlink() or not path.is_file() or _digest(path) != seal["files"].get(name):
            flag("audit.hash", "Một tệp trong lần chạy đã thay đổi hoặc bị thiếu.")
    return seal


def _sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def _manifest(run, flag):
    b, c, sample = run["benchmark"], run["condition"], run["sample"]
    if (sample["benchmark"], sample["benchmark_version"], sample["condition"]) != (
        b["id"], b["version"], c["id"]
    ):
        flag("audit.task", "Mẫu và bản kê mô tả hai bài đo khác nhau.")
    data = run["data"]
    files = data["verify"]["files"]
    locked = [[f["path"], f["expected_sha256"], f["expected_size"]] for f in files]
    if (not files or Counter(f["path"] for f in files) != Counter(c["files"])
            or any(f["status"] != "ok" or f["sha256"] != f["expected_sha256"] for f in files)
            or not data["verify"]["ok"] or _sha(locked) != data["lock_sha256"]):
        flag("audit.lock", "Kiểm dữ liệu không khớp danh sách đã khóa.")
    if any(f.get("method") == "stat_cache" for f in files):
        flag("audit.cache", "Có tệp được đối chiếu qua bộ đệm thay vì băm lại.", "warning")
    if run["code"].get("suite_dirty") is not False or not run["code"].get("commit"):
        flag("audit.code", "Chưa xác định đầy đủ mã thực thi từ commit.", "warning")
    interface = run["interface"]
    mode = interface["kind"]
    if mode == "events":
        mode += ":" + interface["adapter"]
    expected = _sha(dict(contract=run["contract"], benchmark=b["id"], benchmark_version=b["version"],
                         condition=c, lock_sha256=data["lock_sha256"], sample_sha256=sample["sha256"],
                         sample_seed=sample["seed"], deadline_ms=run["deadline_ms"], pace=run["pace"], interface=mode,
                         inputs_digest=run["inputs"]["content_digest"]))
    if run["fingerprint"] != expected or run["contract"] != "eval-suite/1":
        flag("audit.fingerprint", "Dấu vân tay không khớp điều kiện đã ghi hoặc hợp đồng chưa hỗ trợ.")


def _inputs(root, run, tasks, flag):
    public = root / "inputs"
    packet = public / "tasks.jsonl"
    if (public.is_symlink() or packet.is_symlink() or _digest(packet) != run["inputs"]["tasks_sha256"]
            or _digest(root / "tasks.jsonl") != run["inputs"]["index_sha256"]):
        flag("audit.inputs", "Đầu vào đã phát không khớp bản kê.")
        return
    with packet.open(encoding="utf-8") as f:
        for task, line in zip(tasks, f, strict=True):
            t = _parse(line)
            raw = json.dumps(t["payload"], ensure_ascii=False, sort_keys=True).encode()
            if (t["task_key"] != task["task_key"] or t["run_id"] != run["run_id"]
                    or t["schema"] != "eval-io/1" or t["type"] != "task"
                    or t["benchmark"] != run["benchmark"]["id"] or t["condition"] != run["condition"]["id"]
                    or t["output_schema"] != run["condition"]["output_schema"]
                    or t["deadline_ms"] != run["deadline_ms"] or task["payload_bytes"] != len(raw)
                    or task["payload_sha256"] != hashlib.sha256(raw).hexdigest()
                    or any(k in t for k in ("reference", "item_id", "answer"))):
                flag("audit.input_item", "Gói phát khác chỉ mục hoặc chứa trường giữ riêng.")
                return
            if run["interface"]["kind"] == "events":
                key = t["task_key"]
                events = public / "events"
                packet_path = events / (key + ".json")
                if (Path(key).name != key or events.is_symlink() or packet_path.is_symlink()
                        or _digest(packet_path) != task["events_sha256"]):
                    flag("audit.stream", "Luồng sự kiện thay đổi sau khi chuẩn bị.")
                    return
                neutral = _read(events, key + ".json")
                for cp in neutral["checkpoints"]:
                    if cp["task_key"] != key:
                        flag("audit.checkpoint", "Mốc hỏi không khớp mã mục.")
                    cp["task_key"] = ""
                for asset in neutral.get("tai_san", {}).values():
                    asset.pop("path", None)
                if _sha(neutral) != task["events_content_sha256"]:
                    flag("audit.event_digest", "Mã băm nội dung luồng không khớp.")
                    return
            for a, ref in zip(t["attachments"], task["attachments"], strict=True):
                key, name = t["task_key"], a["name"]
                if any(Path(x).name != x or x in ("", ".", "..") for x in (key, name)):
                    raise ValueError("bad attachment")
                path = public / "files" / key / name
                if (any(p.is_symlink() for p in (path, path.parent, public / "files"))
                        or not path.is_file() or path.stat().st_size != a["size"]
                        or str(Path(a["path"]).absolute()) != str(path.absolute())
                        or _digest(path) != a["sha256"] or any(a[k] != ref[k] for k in ("name", "size", "sha256"))):
                    flag("audit.media", "Tệp đính kèm sai vị trí, kích thước hoặc mã băm.")
                    return
    if run["inputs"]["warnings"]:
        flag("audit.identity", "Bộ chạy ghi cảnh báo về đầu vào cần kiểm riêng.", "warning")


def _answers(root, run, outcomes, mode, flag):
    """Rebuild each conversation from the delivery log. The timing metrics rest on this list."""
    if not run["condition"].get("per_message"):
        if any("checkpoints" in o for o in outcomes):
            flag("audit.answers", "Có câu trả lời từng tin ở điều kiện không hỏi từng tin.")
        return
    if mode != "live" or run["interface"]["kind"] != "events":
        flag("audit.answers", "Hỏi từng tin phải chạy trực tiếp trên luồng sự kiện.")
        return
    log = {}
    for row in _read(root, "replay.jsonl"):
        log.setdefault(row["task_key"], []).append(row)
    if not log.keys() <= {o["task_key"] for o in outcomes}:
        flag("audit.answers", "Nhật ký phát lại có mục ngoài mẫu.")
    for o in outcomes:
        stream = _read(root, "inputs/events/" + o["task_key"] + ".json")
        after = {cp["after"]: cp["id"] for cp in stream["checkpoints"]}
        plan = []
        for e in stream["su_kien"]:
            plan.append(("event", e["id"]))
            if e["id"] in after:
                plan.append(("checkpoint", after[e["id"]]))
        rows = log.get(o["task_key"], [])
        seen = [("checkpoint", r["checkpoint"]) if "checkpoint" in r else ("event", r["event"]) for r in rows]
        good = [r["status"] == "received" if "checkpoint" in r else r["sent"] is True for r in rows]
        answers = [r["prediction"]["output"] for r, ok in zip(rows, good) if ok and "checkpoint" in r]
        if seen != plan[:len(seen)] or not all(good[:-1]):
            flag("audit.answers", "Tin sau được giao trước khi có câu trả lời hợp lệ, hoặc sai thứ tự.")
            return
        if o["status"] == "ok":
            valid = (seen == plan and all(good) and len(answers) == len(after) > 0
                     and o["checkpoints"] == answers and o["output"] == answers[-1])
        else:
            valid = o["checkpoints"] == [] and not (seen == plan and all(good))
        if not valid:
            flag("audit.answers", "Câu trả lời từng tin đưa vào chấm không khớp nhật ký phát lại.")
            return


def _audit(root, flag):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected directory")
    seal = _seal(root, flag)
    run = _read(root, "run.json")
    _manifest(run, flag)
    mapping = _read(root, "keys.json")
    if _digest(root / "keys.json") != run["inputs"]["keys_sha256"]:
        flag("audit.mapping", "Bảng ánh xạ đã đổi sau chuẩn bị.")
    keys = mapping["keys"]
    tasks = _read(root, "tasks.jsonl")
    ids = [keys[t["task_key"]] for t in tasks]
    _sample(dict(run["sample"], item_ids=ids), keys, flag)
    if any(k != "t-" + hashlib.sha256((mapping["salt"] + "\0" + i).encode()).hexdigest()[:16]
           for k, i in keys.items()):
        flag("audit.keys", "Ánh xạ mã mục đã thay đổi.")
    content = [[keys[t["task_key"]], t["payload_sha256"], t["attachments"],
                t.get("events_content_sha256")] for t in tasks]
    if _sha(content) != run["inputs"]["content_digest"]:
        flag("audit.content", "Dấu nội dung đầu vào khác bản kê.")
    _inputs(root, run, tasks, flag)
    outcomes = _read(root, "outcomes.jsonl")
    system = _read(root, "system.json")
    preds = _read(root, "predictions.jsonl")
    by_key = {p["task_key"]: p["line"] for p in preds}
    if len(by_key) != len(preds) or not by_key.keys() <= keys.keys():
        flag("audit.predictions", "Dự đoán trùng hoặc ngoài mẫu.")
    if [keys.get(o["task_key"]) for o in outcomes] != ids:
        flag("audit.coverage", "Kết quả thiếu, thừa, trùng hoặc đảo thứ tự.")
    counts = Counter(o["status"] for o in outcomes)
    if (set(counts) - {"ok", "invalid_output", "error", "timeout", "missing"}
            or counts != Counter(system["status_counts"])):
        flag("audit.status", "Số lượng theo trạng thái không khớp.")
    if system["mode"] == "file":
        if any(o.get("measured") is not None for o in outcomes):
            flag("audit.mode", "Chế độ tệp có thời gian được gán là đo trực tiếp.")
        flag("audit.external", "Chế độ tệp không quan sát được thời hạn hay dữ liệu thực dùng.", "warning")
    elif system["mode"] != "live":
        flag("audit.mode", "Chế độ không được hỗ trợ.")
    if any("schema" not in p for p in by_key.values()):
        flag("audit.schema", "Có dòng dự đoán dùng phiên bản giao thức ngầm định.", "warning")
    for row in outcomes:
        if row["status"] == "ok" and system["mode"] == "live":
            ms = row["measured"]["wall_ms"]
            if type(ms) not in (float, int) or ms < 0 or ms > run["deadline_ms"]:
                flag("audit.late", "Có câu trả lời được công nhận với thời gian sai hoặc quá hạn.")
                break
        key = row["task_key"]
        pred = by_key.get(key, {})
        if (row["status"] == "ok" and (not pred or row["output"] != pred.get("output") or pred.get("error"))
                or row["status"] != "ok" and row["output"] is not None
                or row["status"] == "missing" and pred
                or pred and row["status"] != "error" and (
                    pred.get("task_key") != key or pred.get("schema", "eval-io/1") != "eval-io/1")):
            flag("audit.output", "Dự đoán và kết quả chuẩn hóa không nhất quán.")
            break
    _answers(root, run, outcomes, system["mode"], flag)
    if not (root / "score.json").exists():
        flag("audit.no_score", "Chưa có tệp điểm để đối chiếu.", "warning")
        return
    score = _read(root, "score.json")
    scored_seal = _read(root, "score.seal.json")
    if scored_seal["score_sha256"] != _digest(root / "score.json"):
        flag("audit.score_hash", "Tệp điểm khác bản đã chốt.")
    if not score["metrics"] or not set(run["condition"]["metrics"]) <= set(score["metrics"]):
        flag("audit.metrics", "Thiếu chỉ số đã định trong điều kiện.")
    if not run["created_at"] <= seal["sealed_at"] <= score["references_loaded_at"] <= score["scored_at"] <= scored_seal["sealed_at"]:
        flag("audit.time", "Thứ tự lập bản kê, niêm phong, đọc đáp án và chấm không khớp.")
    c = run["condition"]
    if (score["fingerprint"] != run["fingerprint"] or score["scorer"] != c["scorer"]
            or score["primary_metric"] != c["metrics"][0] or score["benchmark"] != run["benchmark"]["id"]
            or score["condition"] != c["id"] or score["scorer_status"] != c["scorer_status"]
            or score["n"] != len(ids) or Counter(score["coverage"]) != counts):
        flag("audit.score", "Giao thức hoặc số lượng chấm khác lần chạy.")
    _costs(outcomes, score, flag)
    per = score["per_item"]
    if [x["item_id"] for x in per] != ids:
        flag("audit.per_item", "Bảng điểm từng mục không phủ đúng mẫu.")
    for name, metric in score["metrics"].items():
        _numbers(metric, flag)
        parts = [p["scores"].get(name) for p in per]
        if (metric.get("value") is not None and metric.get("denominator") == len(ids)
                and all(type(v) in (int, float) for v in parts)
                and not math.isclose(math.fsum(parts), metric["numerator"], abs_tol=1e-8)):
            flag("audit.total", "Điểm tổng không khớp các mục có cùng trọng số.")
    state = _read(root, "state.jsonl")
    stages = " ".join(s["state"] for s in state)
    if not re.fullmatch(r"preparing prepared (ingest_rejected )*running collected (score_failed )*scored", stages):
        flag("audit.stages", "Nhật ký thiếu bước, lặp chấm hoặc thứ tự không khớp.")
        return
    if (state[1]["n"] != len(ids) or state[1]["fingerprint"] != run["fingerprint"]
            or any(s["condition"] != c["id"] or s["benchmark"] != run["benchmark"]["id"] for s in state[:2])
            or any(s["mode"] != system["mode"] for s in state if s["state"] in {"running", "collected"})
            or state[-1]["primary"][score["primary_metric"]] != score["metrics"][score["primary_metric"]]["value"]):
        flag("audit.history", "Bài đo, mẫu hoặc điểm chính khác nhật ký.")
    stamps = [s["at"] for s in state]
    if stamps != sorted(stamps) or score["scored_at"] > stamps[-1]:
        flag("audit.clock", "Thời điểm nhật ký đảo thứ tự hoặc hoàn tất trước khi chấm.")


def check_index(run_dir: Path) -> bool:
    """Check a selected run against its parent index. Never follow paths from the index."""
    root = Path(run_dir)
    if root.is_symlink():
        return False
    try:
        state = _read(root, "state.jsonl")
        index = _read(root.parent, "index.jsonl")
        selected = [i for i in index if i["run_id"] == root.name]
        fields = ("benchmark", "condition", "n", "fingerprint", "mode", "primary")
        return bool(selected) and len(selected) == len(state) and all(
            i["state"] == row["state"] and i["updated_at"] == row["at"]
            and all(i.get(k) == row.get(k) for k in fields)
            for i, row in zip(selected, state)
        )
    except (ValueError, TypeError, KeyError, OSError, OverflowError, RecursionError):
        return False
