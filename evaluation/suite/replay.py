"""Ordered event replay (eval-events/1) for systems that consume platform events.

Events use lab-messaging/3 field names. Benchmark items are not Lab fiction,
so streams carry hu_cau false and are never loaded into the Messaging Platform.
The platform validator is reused read-only for ordering and part rules.
"""

from __future__ import annotations

import json
import time

from .contract import EVENTS_SCHEMA, ContractError

PLATFORM_SCHEMA = "lab-messaging/3"
GENERIC = "generic-single/1"
MAX_TEXT = 2000


def _strings(value, path=""):
    if isinstance(value, str):
        if value.strip():
            yield path, value
    elif isinstance(value, dict):
        for k in sorted(value):
            yield from _strings(value[k], f"{path}.{k}" if path else k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from _strings(v, f"{path}[{i}]")
    elif value is not None:
        yield path, json.dumps(value, ensure_ascii=False)


def _chunks(text: str, size: int = MAX_TEXT):
    for i in range(0, len(text), size):
        yield text[i:i + size]


def generic_single(task: dict, benchmark: str, condition: str) -> dict:
    """Adapter used only when a benchmark has no events(): one source sends the
    material, the evaluator asks payload['question'] at a checkpoint.

    Every non-question leaf becomes one or more text messages prefixed by its
    JSON path; each attachment becomes a file message. This is an adaptation,
    not the benchmark's original presentation.
    """
    payload = task["payload"]
    if "question" not in payload:
        raise ContractError(f"{GENERIC} needs payload.question; give the benchmark an events() adapter")
    conv = "h1"
    events = [{"id": "p1", "loai": "mo_hoi_thoai", "hoi_thoai": conv, "gio_phat": 0, "gio_giao": 0, "nguoi": None,
               "thanh_vien": ["nguon", "nguoi_dung"], "bao_ve": ["nguoi_dung"],
               "ten": {"nguon": "Nguồn", "nguoi_dung": "Người dùng"}}]
    assets = {}
    tick = 0

    def add(parts):
        nonlocal tick
        tick += 1
        n = len(events) + 1
        events.append({"id": f"p{n}", "loai": "tin", "hoi_thoai": conv, "gio_phat": tick, "gio_giao": tick,
                       "nguoi": "nguon", "tin": f"m{n}", "ban": 1, "nguoi_gui": "nguon", "phan": parts})

    for i, a in enumerate(task.get("attachments") or [], 1):
        assets[a["sha256"]] = {"kich_thuoc": a["size"], "kieu": a["media_type"], "attachment": a["name"],
                               "path": a.get("path")}
        add([{"ma": "f1", "loai": "tep", "tai_san": a["sha256"], "ten": a["name"], "kieu": a["media_type"],
              "dang": "anh" if a["media_type"].startswith("image/") else "tep", "kich_thuoc": a["size"]}])
    rest = {k: v for k, v in payload.items() if k != "question"}
    for path, text in _strings(rest):
        for chunk in _chunks(f"[{path}] {text}", MAX_TEXT):
            add([{"ma": "c1", "loai": "chu", "noi_dung": chunk}])
    return {"schema": EVENTS_SCHEMA, "platform_schema": PLATFORM_SCHEMA, "hu_cau": False, "ket_thuc": tick + 1,
            "adaptation": {"benchmark": benchmark, "condition": condition, "adapter": GENERIC, "version": "1",
                           "label": "bản chuyển thể"},
            "su_kien": events, "tai_san": assets,
            "checkpoints": [{"id": "q1", "after": events[-1]["id"], "task_key": task["task_key"],
                             "payload": {"question": payload["question"]}}]}


def validate(stream: dict) -> list[str]:
    problems = []
    if stream.get("schema") != EVENTS_SCHEMA:
        problems.append(f"schema must be {EVENTS_SCHEMA}")
    if stream.get("hu_cau") is not False:
        problems.append("hu_cau must be false for benchmark adaptations")
    ad = stream.get("adaptation") or {}
    if ad.get("label") != "bản chuyển thể" or not ad.get("adapter"):
        problems.append("adaptation must name its adapter and carry label 'bản chuyển thể'")
    events = stream.get("su_kien") or []
    ids = [e.get("id") for e in events if isinstance(e, dict)]
    cps = stream.get("checkpoints") or []
    if not cps:
        problems.append("at least one checkpoint is required")
    last = -1
    for cp in cps:
        if cp.get("after") not in ids:
            problems.append(f"checkpoint {cp.get('id')} refers to unknown event")
            continue
        pos = ids.index(cp["after"])
        if pos < last:
            problems.append(f"checkpoint {cp.get('id')} is out of order")
        last = pos
    try:
        from simulator.messaging import protocol  # frozen platform code, read-only use
    except ImportError:
        return problems + ["platform validator unavailable"]
    platform = {"schema": stream.get("platform_schema"), "hu_cau": True, "ket_thuc": stream.get("ket_thuc"),
                "su_kien": events,
                "tai_san": {k: {"kich_thuoc": v.get("kich_thuoc"), "kieu": v.get("kieu")}
                            for k, v in (stream.get("tai_san") or {}).items()}}
    problems += [f"platform: {p}" for p in protocol.validate(platform)]
    return problems


def pace_delay(pace: str) -> float:
    if pace == "sync":
        return 0.0
    if pace.startswith("fixed:"):
        return float(pace.split(":", 1)[1]) / 1000
    raise ContractError(f"unknown pace {pace!r}; use sync or fixed:<ms>")


def play(stream: dict, worker, *, run_id: str, deadline_s: float, pace: str, log) -> dict:
    """Deliver events in order and ask the single scored checkpoint.

    Returns the Worker.ask result of the checkpoint, with delivery timing.
    """
    cps = stream["checkpoints"]
    if len(cps) != 1:
        raise ContractError("the runner scores exactly one checkpoint per item")
    cp = cps[0]
    step = pace_delay(pace)
    t0, prev_tick = time.monotonic(), None
    key = cp["task_key"]
    for e in stream["su_kien"]:
        if step and prev_tick is not None:
            time.sleep(max(0, e["gio_phat"] - prev_tick) * step)
        prev_tick = e["gio_phat"]
        ok = worker.send(json.dumps({"schema": "eval-io/1", "type": "event", "run_id": run_id, "task_key": key,
                                     "event": e, "assets": {k: v for k, v in stream.get("tai_san", {}).items()
                                                            if k in json.dumps(e)}}, ensure_ascii=False),
                         timeout=deadline_s)
        log({"task_key": key, "event": e["id"], "t_ms": round((time.monotonic() - t0) * 1000, 1), "sent": ok})
        if not ok:
            return {"status": "error", "prediction": None, "error": "system closed stdin during replay",
                    "resources": {"wall_ms": None}, "worker_start": worker.starts}
        if e["id"] == cp["after"]:
            break
    if not worker.alive():
        return {"status": "error", "prediction": None, "error": "system exited during replay",
                "resources": {"wall_ms": None}, "worker_start": worker.starts}
    line = json.dumps({"schema": "eval-io/1", "type": "checkpoint", "run_id": run_id, "task_key": key,
                       "checkpoint": cp["id"], "payload": cp["payload"], "deadline_ms": int(deadline_s * 1000)},
                      ensure_ascii=False)
    r = worker.ask(line, key, deadline_s)
    r["replay_ms"] = round((time.monotonic() - t0) * 1000, 1)
    return r
