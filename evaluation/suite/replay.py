"""Ordered event replay (eval-events/1) for systems that consume platform events.

Events use lab-messaging/3 field names. Benchmark items are not Lab fiction,
so streams carry hu_cau false and are never loaded into the Messaging Platform.
The platform validator is reused read-only for ordering and part rules.
"""

from __future__ import annotations

import json
import time

from .contract import EVENTS_SCHEMA, ContractError, prediction_error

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


def validate(stream: dict, *, per_message: bool | None = None) -> list[str]:
    """Infer multi-message streams for standalone checks. Prepare always supplies the condition."""
    problems = []
    if stream.get("schema") != EVENTS_SCHEMA:
        problems.append(f"schema must be {EVENTS_SCHEMA}")
    if stream.get("hu_cau") is not False:
        problems.append("hu_cau must be false for benchmark adaptations")
    ad = stream.get("adaptation") or {}
    if ad.get("label") != "bản chuyển thể" or not ad.get("adapter"):
        problems.append("adaptation must name its adapter and carry label 'bản chuyển thể'")
    events = stream.get("su_kien") or []
    cps = stream.get("checkpoints") or []
    if not cps:
        problems.append("at least one checkpoint is required")
    if per_message or (per_message is None and len(cps) > 1):
        messages = [e.get("id") for e in events if isinstance(e, dict) and e.get("loai") == "tin"]
        if [cp.get("after") for cp in cps] != messages:
            problems.append("per_message requires one checkpoint after each message, in order")
        names = [cp.get("id") for cp in cps]
        if not all(isinstance(k, str) and k for k in names) or len(set(names)) != len(names):
            problems.append("checkpoint ids must be unique nonempty strings")
        if not all(isinstance(cp.get("payload"), dict) for cp in cps):
            problems.append("each checkpoint needs a payload object")
    elif len(cps) > 1:
        problems.append("multiple checkpoints require per_message")
    elif cps and not any(isinstance(e, dict) and e.get("id") == cps[0].get("after") for e in events):
        problems.append("checkpoint refers to unknown event")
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


def play(stream: dict, worker, *, run_id: str, deadline_s: float, pace: str, log,
         checkpoint_schema: dict | None = None) -> dict:
    """Send only the next prefix, blocking on each validated answer before continuing."""
    cps = stream["checkpoints"]
    per_message = checkpoint_schema is not None
    if not per_message and len(cps) != 1:
        raise ContractError("multiple checkpoints require per_message")
    step = pace_delay(pace)
    t0, prev_tick = time.monotonic(), None
    key = cps[0]["task_key"]
    answers = []

    def remaining():
        # Legacy event adapters give the single question its own deadline.
        return max(0, deadline_s - (time.monotonic() - t0)) if per_message else deadline_s

    def elapsed_ms():
        return round((time.monotonic() - t0) * 1000, 1)

    for e in stream["su_kien"]:
        if step and prev_tick is not None:
            delay = max(0, e["gio_phat"] - prev_tick) * step
            time.sleep(min(delay, remaining()) if per_message else delay)
        prev_tick = e["gio_phat"]
        ok = worker.send(json.dumps({"schema": "eval-io/1", "type": "event", "run_id": run_id, "task_key": key,
                                     "event": e, "assets": {k: v for k, v in stream.get("tai_san", {}).items()
                                                            if k in json.dumps(e)}}, ensure_ascii=False),
                         timeout=remaining())
        log({"task_key": key, "event": e["id"], "t_ms": elapsed_ms(), "sent": ok})
        if not ok:
            expired = not remaining()
            return {"status": "timeout" if expired else "error", "prediction": None,
                    "error": "deadline during replay" if expired else "system closed stdin during replay",
                    "resources": {"wall_ms": elapsed_ms() if per_message else None}, "worker_start": worker.starts}
        cp = cps[len(answers)]
        if e["id"] != cp["after"]:
            continue
        budget = remaining()
        line = json.dumps({"schema": "eval-io/1", "type": "checkpoint", "run_id": run_id, "task_key": key,
                           "checkpoint": cp["id"], "payload": cp["payload"], "deadline_ms": int(budget * 1000)},
                          ensure_ascii=False)
        r = worker.ask(line, key, budget, restart=False)
        r["replay_ms"] = elapsed_ms()
        if not per_message:
            return r
        pred = r["prediction"]
        if r["status"] == "received":
            if pred.get("checkpoint") != cp["id"]:
                r.update(status="error", error="missing or mismatched checkpoint")
            elif problem := prediction_error(pred, checkpoint_schema):
                r.update(status=problem[0], error=problem[1])
            elif not remaining():
                r.update(status="timeout", error="conversation deadline exceeded")
        log({"task_key": key, "checkpoint": cp["id"], "after": e["id"], **r})
        # Per-question resources stay in the sealed log, only elapsed time spans the conversation.
        r["resources"] = {"wall_ms": r["replay_ms"]}
        if r["status"] != "received":
            r["error"] = f"checkpoint {cp['id']}: {r['error']}"
            return r
        answers.append(pred["output"])
        if len(answers) == len(cps):
            return {**r, "checkpoints": answers}
    raise ContractError("event stream ended before all checkpoints")
