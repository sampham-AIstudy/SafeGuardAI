"""Run lifecycle: prepare -> (execute | ingest) -> seal -> score.

prepare  verifies locked data, checks the sample, writes every system-facing
         input into the run directory and hashes it before any result exists.
execute  feeds inputs to a live eval-io/1 subprocess with per-item deadlines.
ingest   reads a predictions file produced elsewhere from the exported inputs.
score    seals predictions and outcomes, then loads references and calls the
         benchmark scorer. Missing results stay in the denominator.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import secrets
import shlex
import time
from pathlib import Path

from . import data, identity, replay, sampling
from .contract import (CONTRACT_VERSION, IO_SCHEMA, STATUSES, ContractError, digest, leaked_keys,
                       prediction_error, strict_json)
from .registry import DATA_ROOT, Registry, context
from .runs import RUNS_ROOT, Run, append_index, code_state, host, new_run_id, utcnow
from .system import Gpu, Worker

PACE_DEFAULT = "sync"


def fingerprint(b, cond, lock_sha: str, sample: dict, deadline_ms: int, pace: str, interface: str,
                inputs_digest: str) -> str:
    """Conditions two runs must share to be compared. inputs_digest covers every delivered
    payload, attachment and event stream, keyed by item id, independent of the run's key salt."""
    return digest({"contract": CONTRACT_VERSION, "benchmark": b.id, "benchmark_version": b.version,
                   "condition": cond.as_dict(), "lock_sha256": lock_sha, "sample_sha256": sample["sha256"],
                   "sample_seed": sample["seed"], "deadline_ms": deadline_ms, "pace": pace,
                   "interface": interface, "inputs_digest": inputs_digest})


def _log(run: Run, state: str, **extra):
    entry = {"at": utcnow(), "state": state, **extra}
    with (run.path / "state.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
    append_index(run.path.parent, {"run_id": run.path.name, "state": state, "updated_at": entry["at"], **{
        k: v for k, v in extra.items() if k in ("benchmark", "condition", "n", "fingerprint", "mode", "system",
                                               "primary", "error", "scorer_identity")}})


def state_of(run: Run) -> str:
    states = run.jsonl("state.jsonl")
    return states[-1]["state"] if states else "unknown"


def task_key(salt: str, item_id: str) -> str:
    return "t-" + hashlib.sha256(f"{salt}\0{item_id}".encode()).hexdigest()[:16]


# ---- prepare ----------------------------------------------------------------

def prepare(reg: Registry, bench_id: str, condition: str, *, sample_file: Path | None = None,
            n: int | None = None, seed: str | None = None, deadline_ms: int = 60000, pace: str = PACE_DEFAULT,
            interface: str = "task",
            data_root: Path = DATA_ROOT, runs_root: Path = RUNS_ROOT, full_verify: bool = False,
            note: str = "") -> Run:
    b = reg.get(bench_id)
    if condition not in b.conditions:
        raise ContractError(f"{bench_id} has no condition {condition}; known: {', '.join(b.conditions)}")
    cond = b.conditions[condition]
    if interface not in ("task", "events"):
        raise ContractError("interface must be task or events")
    if cond.per_message and (interface != "events" or not callable(getattr(b, "events", None))):
        raise ContractError("per_message requires --interface events and a benchmark events() adapter")
    replay.pace_delay(pace)
    if interface == "task" and pace != PACE_DEFAULT:
        raise ContractError("pace applies only to the events interface")
    ctx = context(b, data_root)
    scorer_id = identity.scorer_identity(b)  # locked now, before any input or reference exists
    run = Run.create(runs_root, new_run_id(b.id, condition))
    base = {"benchmark": b.id, "condition": condition}
    _log(run, "preparing", **base)
    try:
        check = data.verify(b.files, data_root, full=full_verify, only=set(cond.files),
                            cache=data.VerifyCache(data_root / "cache" / "verify.json"))
        if not check["ok"]:
            bad = [f"{f['path']}: {f['status']}" for f in check["files"] if f["status"] != "ok"]
            raise ContractError("locked data check failed: " + "; ".join(bad))
        population = b.population(ctx, condition)
        if sample_file:
            s = sampling.load(sample_file)
            sampling.check_against(s, population, b.id, b.version, condition)
        else:
            if seed is None:
                raise ContractError("give --sample or --seed (and optionally -n)")
            s = sampling.sample(population, n, seed, benchmark=b.id, benchmark_version=b.version,
                                condition=condition)
        adapter = None
        if interface == "events":
            adapter = f"{b.id}.events/{b.version}" if callable(getattr(b, "events", None)) else replay.GENERIC
        salt = secrets.token_hex(16)
        keys = {task_key(salt, i): i for i in s["item_ids"]}
        if len(keys) != len(s["item_ids"]):
            raise ContractError("task_key collision; prepare again")
        inputs = run.path / "inputs"
        (inputs / "files").mkdir(parents=True)
        warnings, content = _write_inputs(run, b, ctx, cond, s, keys, deadline_ms, interface)
        inputs_digest = digest(content)
        fp = fingerprint(b, cond, check["lock_sha256"], s, deadline_ms, pace,
                         interface if adapter is None else f"events:{adapter}", inputs_digest)
        run.write_json("keys.json", {"salt": salt, "keys": keys})
        manifest = {
            "contract": CONTRACT_VERSION, "io_schema": IO_SCHEMA, "run_id": run.path.name, "created_at": utcnow(),
            "benchmark": {"id": b.id, "version": b.version, "module": type(b).__module__},
            "condition": cond.as_dict(), "data": {"root": str(data_root), "lock_sha256": check["lock_sha256"],
                                                  "verify": check},
            "sample": {k: v for k, v in s.items() if k != "item_ids"}, "deadline_ms": deadline_ms, "pace": pace,
            "interface": {"kind": interface, "adapter": adapter}, "fingerprint": fp, "code": code_state(), "host": host(), "note": note,
            "scorer_identity": scorer_id,
            "inputs": {"tasks_sha256": run_file_sha(run, "inputs/tasks.jsonl"),
                       "index_sha256": run_file_sha(run, "tasks.jsonl"), "content_digest": inputs_digest,
                       "keys_sha256": run_file_sha(run, "keys.json"),
                       "warnings": warnings},
        }
        run.write_json("run.json", manifest)
        run.seal_prepared()
        _log(run, "prepared", **base, n=s["n"], fingerprint=fp, scorer_identity=scorer_id["digest"])
        return run
    except Exception as e:
        _log(run, "failed", **base, error=f"{type(e).__name__}: {e}")
        raise


def run_file_sha(run: Run, rel: str) -> str:
    from .runs import file_sha256
    return file_sha256(run.path / rel)


def _write_inputs(run, b, ctx, cond, s, keys, deadline_ms, interface="task") -> tuple[list[str], list]:
    by_item = {v: k for k, v in keys.items()}
    warnings, seen, content = [], [], []
    files_dir = run.path / "inputs" / "files"
    with run.open_jsonl("inputs/tasks.jsonl") as full, run.open_jsonl("tasks.jsonl") as index:
        for task in b.tasks(ctx, cond.id, list(s["item_ids"])):
            if len(seen) >= len(s["item_ids"]) or task.item_id != s["item_ids"][len(seen)]:
                raise ContractError("tasks() did not return item_ids in sample order")
            seen.append(task.item_id)
            leaks = leaked_keys(task.payload, b.reference_fields)
            if leaks:
                raise ContractError(f"reference fields in task payload: {', '.join(leaks[:5])}")
            key = by_item[task.item_id]
            payload_bytes = json.dumps(task.payload, ensure_ascii=False, sort_keys=True).encode()
            if len(task.item_id) >= 4 and task.item_id.encode() in payload_bytes:
                warnings.append(f"{key}: original item id appears in payload")
            atts = []
            for a in task.attachments:
                raw = b.attachment(ctx, cond.id, task.item_id, a.name)
                if hashlib.sha256(raw).hexdigest() != a.sha256 or len(raw) != a.size:
                    raise ContractError(f"{key}: attachment {a.name} does not match its declared hash or size")
                dest = files_dir / key / a.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(raw)
                os.chmod(dest, 0o444)
                atts.append({"name": a.name, "media_type": a.media_type, "sha256": a.sha256, "size": a.size,
                             "path": str(dest)})
            line = {"schema": IO_SCHEMA, "type": "task", "run_id": run.path.name, "task_key": key,
                    "benchmark": b.id, "condition": cond.id, "payload": task.payload,
                    "output_schema": cond.output_schema, "attachments": atts, "deadline_ms": deadline_ms}
            full.write(line)
            entry = {"task_key": key, "payload_sha256": hashlib.sha256(payload_bytes).hexdigest(),
                     "payload_bytes": len(payload_bytes),
                     "attachments": [{k: a[k] for k in ("name", "sha256", "size")} for a in atts]}
            if interface == "events":
                entry["events_sha256"], entry["events_content_sha256"] = _write_events(run, b, ctx, cond, task, line)
            index.write(entry)
            content.append([task.item_id, entry["payload_sha256"], entry["attachments"],
                            entry.get("events_content_sha256")])
    if seen != list(s["item_ids"]):
        raise ContractError(f"tasks() returned {len(seen)} of {len(s['item_ids'])} sampled items")
    return warnings, content


def _write_events(run, b, ctx, cond, task, line) -> str:
    if callable(getattr(b, "events", None)):
        stream = b.events(ctx, cond.id, task)
        for cp in stream.get("checkpoints") or []:
            cp["task_key"] = line["task_key"]  # the system sees only the opaque key
    else:
        stream = replay.generic_single(line, b.id, cond.id)
    problems = replay.validate(stream, per_message=cond.per_message)
    if problems:
        raise ContractError(f"{line['task_key']}: event stream invalid: " + "; ".join(problems[:5]))
    leaks = leaked_keys(stream, b.reference_fields, "events")
    if leaks:
        raise ContractError(f"reference fields in event stream: {', '.join(leaks[:5])}")
    d = run.path / "inputs" / "events"
    d.mkdir(exist_ok=True)
    raw = json.dumps(stream, ensure_ascii=False, sort_keys=True).encode()
    p = d / f"{line['task_key']}.json"
    p.write_bytes(raw)
    os.chmod(p, 0o444)
    neutral = json.loads(raw)
    for cp in neutral["checkpoints"]:
        cp["task_key"] = ""
    for a in neutral.get("tai_san", {}).values():
        a.pop("path", None)
    return hashlib.sha256(raw).hexdigest(), digest(neutral)


# ---- outcomes ---------------------------------------------------------------

def _outcome(key: str, status: str, pred: dict | None, schema: dict, **extra) -> dict:
    """Normalize one result. Self-reported usage and cost are kept apart from measurements."""
    out = {"task_key": key, "status": status, "output": None, "error": extra.pop("error", None)}
    if pred is not None and status == "received":
        if problem := prediction_error(pred, schema):
            out.update(status=problem[0], error=problem[1])
        else:
            out.update(status="ok", output=pred["output"])
    elif status == "received":
        out["status"] = "invalid_output"
    if pred is not None:
        out["reported"] = {k: pred[k] for k in ("usage", "cost", "system", "timing") if k in pred}
    out.update(extra)
    assert out["status"] in STATUSES, out["status"]
    return out


def _lines(path: Path):
    with path.open(encoding="utf-8") as f:
        yield from f


class _Null:
    def write(self, _):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass


def _require(run: Run, *states):
    st = state_of(run)
    if st not in states:
        raise ContractError(f"run is {st}; expected {' or '.join(states)}")
    if "prepared" in states:  # before collection: inputs must be exactly as prepared
        bad = run.prepared_integrity()
        if bad:
            raise ContractError("integrity: " + "; ".join(i["message"] for i in bad))


# ---- execute (live) ---------------------------------------------------------

def execute(run: Run, cmd: list[str], *, cwd: Path | None = None, gpu: bool = False,
            trace_upstream: str | None = None, allow_remote: bool = False, store_bodies: bool = False,
            pace: str | None = None) -> Run:
    _require(run, "prepared", "ingest_rejected")
    m = run.read_json("run.json")
    if pace is not None and pace != m["pace"]:
        raise ContractError("pace is fixed at prepare time")
    deadline_s = m["deadline_ms"] / 1000
    env = dict(os.environ)
    proxy = None
    system = {"cmd": [str(c) for c in cmd], "cwd": str(cwd) if cwd else None, "mode": "live"}
    if trace_upstream:
        from .trace import TraceProxy
        proxy = TraceProxy(trace_upstream, run.path / "trace.jsonl", allow_remote=allow_remote,
                           bodies_dir=run.path / "trace-bodies" if store_bodies else None)
        env["EVAL_MODEL_BASE_URL"] = proxy.start()
        system["trace"] = {"upstream": trace_upstream, "proxy": env["EVAL_MODEL_BASE_URL"]}
    env["EVAL_RUN_ID"] = run.path.name
    _log(run, "running", mode="live", system=" ".join(shlex.quote(c) for c in system["cmd"])[:300])
    worker = Worker(list(cmd), cwd=cwd, env=env, stderr_path=run.path / "stderr.log",
                    stdout_log=run.path / "stdout-extra.log", gpu=Gpu() if gpu else None)
    t0, counts = time.monotonic(), {}
    events_mode = m["interface"]["kind"] == "events"
    per_message = m["condition"].get("per_message", False)
    index = {e["task_key"]: e for e in run.jsonl("tasks.jsonl")}
    try:
        with run.open_jsonl("predictions.jsonl") as preds, run.open_jsonl("outcomes.jsonl") as outs, \
                (run.open_jsonl("replay.jsonl") if events_mode else _Null()) as rlog:
            for line in _lines(run.path / "inputs" / "tasks.jsonl"):
                task = json.loads(line)
                key = task["task_key"]
                if proxy:
                    proxy.current_task = key
                started = utcnow()
                if events_mode:
                    raw = (run.path / "inputs" / "events" / f"{key}.json").read_bytes()
                    if hashlib.sha256(raw).hexdigest() != index[key]["events_sha256"]:
                        raise ContractError(f"{key}: event stream changed after prepare")
                    worker.stop()  # each item replays into a fresh process: no state crosses items
                    r = replay.play(json.loads(raw), worker, run_id=run.path.name, deadline_s=deadline_s,
                                    pace=m["pace"], log=rlog.write,
                                    checkpoint_schema=task["output_schema"] if per_message else None)
                else:
                    r = worker.ask(line.rstrip("\n"), key, deadline_s)
                if r["prediction"] is not None:
                    preds.write({"received_at": utcnow(), "task_key": key, "line": r["prediction"]})
                o = _outcome(key, r["status"], r["prediction"], task["output_schema"], error=r["error"],
                             started_at=started, measured=r["resources"], worker_start=r["worker_start"])
                if per_message:
                    o["checkpoints"] = r["checkpoints"] if o["status"] == "ok" else []
                counts[o["status"]] = counts.get(o["status"], 0) + 1
                outs.write(o)
    except BaseException as e:
        worker.kill()
        if proxy:
            proxy.stop()
        _log(run, "failed", error=f"{type(e).__name__}: {e}")
        raise
    worker.stop()
    if proxy:
        proxy.stop()
    run.write_json("system.json", {**system, "worker_starts": worker.starts,
                                   "total_wall_s": round(time.monotonic() - t0, 3), "status_counts": counts})
    run.seal()
    _log(run, "collected", mode="live")
    return run


# ---- ingest (file) ----------------------------------------------------------

def ingest(run: Run, predictions: Path, *, system_name: str = "") -> Run:
    _require(run, "prepared", "ingest_rejected")
    if run.read_json("run.json")["condition"].get("per_message"):
        raise ContractError("per_message requires live events, file predictions are not allowed")
    tasks = {}
    for line in _lines(run.path / "inputs" / "tasks.jsonl"):
        t = json.loads(line)
        tasks[t["task_key"]] = t["output_schema"]
    seen: dict[str, dict] = {}
    problems = []
    raw = Path(predictions).read_bytes()
    for no, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = strict_json(line)
        except ValueError as e:
            problems.append(f"line {no}: {e}")
            continue
        if not isinstance(obj, dict) or obj.get("type") != "prediction":
            problems.append(f"line {no}: not a prediction line")
            continue
        if obj.get("schema", IO_SCHEMA) != IO_SCHEMA:
            problems.append(f"line {no}: schema is not {IO_SCHEMA}")
            continue
        key = obj.get("task_key")
        if key not in tasks:
            problems.append(f"line {no}: unknown task_key")
        elif key in seen:
            problems.append(f"line {no}: duplicate task_key {key}")
        else:
            seen[key] = obj
    if problems:
        _log(run, "ingest_rejected", error="; ".join(problems[:20]))
        raise ContractError("predictions rejected, nothing was selected: " + "; ".join(problems[:20]))
    _log(run, "running", mode="file", system=system_name)
    with run.open_jsonl("predictions.jsonl") as preds, run.open_jsonl("outcomes.jsonl") as outs:
        counts = {}
        for key, schema in tasks.items():
            pred = seen.get(key)
            if pred is not None:
                preds.write({"received_at": utcnow(), "task_key": key, "line": pred})
            o = _outcome(key, "received" if pred is not None else "missing", pred, schema,
                         measured=None, measured_note="file mode: runner did not observe execution")
            counts[o["status"]] = counts.get(o["status"], 0) + 1
            outs.write(o)
    run.write_json("system.json", {"mode": "file", "name": system_name, "predictions_file": str(predictions),
                                   "predictions_sha256": hashlib.sha256(raw).hexdigest(), "status_counts": counts})
    run.seal()
    _log(run, "collected", mode="file")
    return run


# ---- score ------------------------------------------------------------------

def score(reg: Registry, run: Run, *, data_root: Path = DATA_ROOT) -> dict:
    _require(run, "collected", "score_failed")
    m = run.read_json("run.json")
    b = reg.get(m["benchmark"]["id"])
    if b.version != m["benchmark"]["version"]:
        raise ContractError("benchmark module version differs from the prepared run")
    cond = b.conditions[m["condition"]["id"]]
    if cond.as_dict() != m["condition"]:
        raise ContractError("condition definition changed since prepare")
    issues = [i for i in run.integrity() if i["level"] == "error"]
    if issues:
        raise ContractError("integrity: " + "; ".join(i["message"] for i in issues))
    locked_id = m.get("scorer_identity")
    _require_scorer(run, b, locked_id, "before references")
    check = data.verify(b.files, data_root, only=set(cond.files),
                        cache=data.VerifyCache(data_root / "cache" / "verify.json"))
    if not check["ok"] or check["lock_sha256"] != m["data"]["lock_sha256"]:
        _log(run, "score_failed", error="locked data changed since prepare")
        raise ContractError("locked data changed or is missing since prepare; references not loaded")
    keys = run.read_json("keys.json")["keys"]
    order = [t["task_key"] for t in run.jsonl("tasks.jsonl")]
    outcomes = run.jsonl("outcomes.jsonl")
    if [o["task_key"] for o in outcomes] != order or set(order) != set(keys):
        raise ContractError("outcomes do not cover the sample in order")
    item_ids = [keys[o["task_key"]] for o in outcomes]
    ctx = context(b, data_root)
    loaded_at = utcnow()
    try:
        refs = b.references(ctx, cond.id, item_ids)
        missing = [i for i in item_ids if i not in refs]
        if missing:
            raise ContractError(f"references() missing {len(missing)} items")
        records = [{"item_id": keys[o["task_key"]], "status": o["status"], "output": o["output"],
                    "reference": refs[keys[o["task_key"]]]} for o in outcomes]
        if cond.per_message:
            for record, outcome in zip(records, outcomes, strict=True):
                record["checkpoints"] = outcome["checkpoints"]
        _require_scorer(run, b, locked_id, "before score()")
        result = b.score(ctx, cond.id, records)
        _require_scorer(run, b, locked_id, "after score()")
        _check_score(result, cond, item_ids)
    except Exception as e:
        _log(run, "score_failed", error=f"{type(e).__name__}: {e}")
        raise
    coverage = {s: 0 for s in STATUSES}
    for o in outcomes:
        coverage[o["status"]] += 1
    # A failed event delivery never reached the timed question. Keep the error in coverage.
    walls = [o["measured"]["wall_ms"] for o in outcomes
             if o.get("measured") and o["measured"]["wall_ms"] is not None]
    cost = _reported_cost(outcomes)
    doc = {"scored_at": utcnow(), "references_loaded_at": loaded_at, "fingerprint": m["fingerprint"],
           "benchmark": b.id, "condition": cond.id, "n": len(outcomes), "coverage": coverage,
           "primary_metric": cond.metrics[0], "scorer_status": cond.scorer_status, **result,
           "scorer_identity": locked_id["digest"],
           "measured": {"items_timed": len(walls), "wall_ms_total": round(sum(walls), 1) if walls else None,
                        "wall_ms_mean": round(sum(walls) / len(walls), 1) if walls else None},
           "reported_cost": cost}
    run.write_json("score.json", doc)
    run.write_json("score.seal.json", {"sealed_at": utcnow(), "score_sha256": run_file_sha(run, "score.json")})
    prim = result["metrics"].get(cond.metrics[0], {}).get("value")
    _log(run, "scored", primary={cond.metrics[0]: prim}, scorer_identity=locked_id["digest"])
    return doc


def _require_scorer(run: Run, b, locked: dict | None, stage: str):
    """Refuse to score unless the executable scorer is the one locked at prepare."""
    if not locked:
        msg = "run was prepared without a scorer identity lock; prepare it again"
    elif not identity.same(locked, identity.scorer_identity(b)):
        msg = f"executable scorer changed since prepare ({stage}); its name alone is not trusted"
    else:
        return
    _log(run, "score_failed", error=msg)
    raise ContractError(msg)


def _check_score(result: dict, cond, item_ids: list[str]):
    if not isinstance(result, dict) or not isinstance(result.get("metrics"), dict):
        raise ContractError("score() must return a dict with metrics")
    if result.get("scorer") != cond.scorer:
        raise ContractError(f"scorer {result.get('scorer')!r} differs from condition scorer {cond.scorer!r}")
    per = result.get("per_item")
    if not isinstance(per, list) or [p.get("item_id") for p in per] != item_ids:
        raise ContractError("per_item must cover every sampled item once, in sample order")
    if cond.metrics[0] not in result["metrics"]:
        raise ContractError(f"primary metric {cond.metrics[0]} missing")
    for name, v in result["metrics"].items():
        if v.get("value") is None:  # not measured: say why, never a silent zero
            if not v.get("reason"):
                raise ContractError(f"metric {name} has no value and no reason")
            continue
        if v.get("denominator") != len(item_ids) and not result.get("notes"):
            raise ContractError(f"metric {name} denominator {v.get('denominator')} != sample size without notes")


_CURRENCY = re.compile(r"[A-Z]{3}")


def _reported_cost(outcomes: list[dict]) -> dict:
    # Currency is system-supplied text: only ISO-4217-shaped codes become keys, so a
    # report can never echo arbitrary strings (e.g. leaked content) through this field.
    totals, items, rejected = {}, 0, 0
    for o in outcomes:
        c = (o.get("reported") or {}).get("cost")
        if not isinstance(c, dict):
            continue
        amt, cur = c.get("amount"), c.get("currency")
        if (isinstance(amt, (int, float)) and not isinstance(amt, bool) and math.isfinite(amt)
                and isinstance(cur, str) and _CURRENCY.fullmatch(cur)):
            totals[cur] = totals.get(cur, 0) + amt
            items += 1
        else:
            rejected += 1
    out = {"source": "system-reported", "items_with_cost": items, "totals": totals}
    if rejected:  # optional key keeps the eval-suite/1 shape unchanged for valid input
        out["items_with_invalid_cost"] = rejected
    return out
