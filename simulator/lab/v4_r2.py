"""Run the r2 A/B claim-check comparison (experiments/study_8144/R2.md) and export its prediction and trace contract.

Arm A, direct: one model call reads every allowed source and the task, then returns each claim's status with the
observations that decide it (note before label).
Arm B, extract then compare: one model call reads the same sources and task and returns typed observations only
(source, scope as read, integer value, quote); no status. Code then keeps observations whose scope equals the
claim scope and whose text quote passes the checks below, and decides: all equal -> supported, all different ->
contradicted, none or mixed -> insufficient (mixed values are reported as `conflict`).

Code checks on a text quote: every quoted line equals a whole line of the cited source (after whitespace
normalization; the model returns lines as a list so the joint is not its choice), the quote contains the value
followed by the scope unit, and for a forecast the `DD/HHMMZ` in the quote matches `valid_at`. An image quote cannot
be checked by code; both arms send image observations with quote null and the image reading is the model's alone.

Both arms: same weights, runtime, decoding (temperature 0, seed 0), sources in event order, the same task payload
(`designated_advisory`, `issued_at`, `claims`), and at most one model call per event per arm (no retry). Each event
is stateless. A and B alternate first by case on a fixed schedule. Case, event, operation, URLs, image paths and
labels never enter a prompt. This runner reads the prepared projection directly; it does not pass through the Lab
platform, so the trace has no `surfaces` and permission is only checked against that projection.

Local or replayed inference only (public NHC data; the channel limits cloud runs to suitable fiction).

  python3 -B -m simulator.lab.v4_r2 --inputs .local/study-8144/r2-dev/inputs.jsonl --out .local/v4/r2/RUN \
      [--arms A,B] [--record calls.jsonl | --replay calls.jsonl]
"""
import argparse
from contextlib import nullcontext
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from time import monotonic, strftime

from experiments.study_8144.r2_prepare import digest, normalized, task_payload
from .v4_agent import LocalTransport
from .v4_study import Recorder, Replay

ARMS = ("A", "B")
LABELS = ("supported", "contradicted", "insufficient")
FIELDS = ("forecast_max_wind", "issuance_max_wind")
UNITS = ("kt", "mph")
SCOPE = ("subject", "field", "advisory", "issued_at", "valid_at", "unit")

COMMON = """You check claims about tropical cyclone advisories using only the allowed sources below. Do not use any
knowledge outside these sources.

A claim's scope is: subject, field (forecast_max_wind = forecast maximum sustained wind at a valid time;
issuance_max_wind = maximum sustained wind at the advisory issue time, valid_at null), advisory number, issue time
(issued_at), valid time (valid_at) and unit. Read the advisory number, issue time and unit from each source itself.
A value from another advisory, another valid time or another unit is a different scope.

Observation fields: source_id; subject, field, advisory, issued_at, valid_at, unit as the source states them (times
in the form YYYY-MM-DDTHH:MMZ); value as the integer written in the source; quote_lines, whole lines copied verbatim
from a text source, one line per item: for a forecast the two lines "FORECAST VALID ..." and "MAX WIND ...", for wind
at issuance the line "MAXIMUM SUSTAINED WINDS..."; quote_lines is empty for an image.

Task (JSON): {task}

{sources}"""

ARM_A = """
For each claim, first write a short note, then decide its status:
- supported: an allowed source states the claim's value for exactly the claim's scope;
- contradicted: an allowed source states a different value for exactly the claim's scope;
- insufficient: no allowed source states a value for that scope.
List the observations that decide the status, with role support or refute. For insufficient list no observation."""

ARM_B = """
Do not decide whether a claim is true. For each claim, report what the allowed sources state for the claim's field
at the claim's valid time (or at issuance): one observation per source that states such a value. Report only values
written in a source, never the claim's own value. If no allowed source states it, return an empty list."""


def _obs_schema(ids, role):
    props = dict(source_id={"type": "string", "enum": ids}, subject={"type": "string"},
                 field={"type": "string", "enum": list(FIELDS)}, advisory={"type": "integer"},
                 issued_at={"type": "string"}, valid_at={"type": ["string", "null"]},
                 unit={"type": "string", "enum": list(UNITS)}, value={"type": "integer"},
                 quote_lines={"type": "array", "items": {"type": "string"}})
    if role:
        props["role"] = {"type": "string", "enum": ["support", "refute"]}
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def schema(arm, ids, claim_ids):
    claim = dict(claim_id={"type": "string", "enum": claim_ids})
    if arm == "A":
        claim.update(note={"type": "string"}, status={"type": "string", "enum": list(LABELS)})
    claim["observations"] = {"type": "array", "items": _obs_schema(ids, arm == "A")}
    item = {"type": "object", "properties": claim, "required": list(claim), "additionalProperties": False}
    return {"type": "object", "properties": {"claims": {"type": "array", "items": item}},
            "required": ["claims"], "additionalProperties": False}


def prompt(arm, event):
    blocks = []
    for sid, row in event["sources"].items():
        if row["kind"] == "text":
            blocks.append(f"Text source id={sid}:\n<<<\n{row['text']}\n>>>")
        else:
            blocks.append(f"Image source id={sid}: attached below.")
    task = json.dumps(task_payload(event), ensure_ascii=False, sort_keys=True)
    return COMMON.format(task=task, sources="\n\n".join(blocks)) + (ARM_A if arm == "A" else ARM_B)


def sent(event, root):
    """What actually reaches the model: text as UTF-8, image as the original PNG bytes. Returns reads and images."""
    reads, images = {}, {}
    for sid, row in event["sources"].items():
        if row["kind"] == "text":
            reads[sid] = sha256(row["text"].encode("utf-8")).hexdigest()
        else:
            data = (root / row["path"]).read_bytes()
            images[sid] = dict(data=data, mime="image/png")
            reads[sid] = sha256(data).hexdigest()
    return reads, images


def observation(raw, event):
    """Contract form of one model observation: quote lines joined by newline, null when empty or for an image
    (an image quote is dropped and counted)."""
    scope = {key: raw.get(key) for key in SCOPE}
    lines = raw.get("quote_lines") or []
    quote = "\n".join(lines) if lines else None
    nulled = event["sources"][raw["source_id"]]["kind"] == "image" and quote is not None
    return dict(source_id=raw["source_id"], scope=scope, value=raw.get("value"),
                quote=None if nulled else quote, **({"role": raw["role"]} if "role" in raw else {})), nulled


def _clock(valid_at):
    match = re.fullmatch(r"\d{4}-\d{2}-(\d{2})T(\d{2}):(\d{2})Z", valid_at or "")
    return match and f"{match[1]}/{match[2]}{match[3]}Z"


def quote_checks(fact, event):
    """Code checks on a text observation. Empty list means it passes; image observations are not checkable."""
    row = event["sources"][fact["source_id"]]
    if row["kind"] != "text":
        return []
    quote = fact["quote"]
    if not isinstance(quote, str) or not quote.strip():
        return ["no_quote"]
    failed = []
    text = normalized(quote)
    whole = {normalized(line) for line in row["text"].splitlines()}
    if any(normalized(line) not in whole for line in quote.splitlines()):
        failed.append("not_verbatim_line")
    unit = {"kt": "KT", "mph": "MPH"}.get(fact["scope"]["unit"])
    if not unit or not re.search(rf"(?<!\d){fact['value']}\s*{unit}\b", text, re.I):
        failed.append("value_unit")
    clock = re.search(r"\b\d{2}/\d{4}Z\b", text)
    if fact["scope"]["valid_at"] is not None and (not clock or clock[0] != _clock(fact["scope"]["valid_at"])):
        failed.append("valid_time")
    return failed


def compare(question, facts, event):
    """Arm B decision in code. Returns status, the deciding observations, a reason and per-observation checks."""
    kept, audit = [], []
    for fact in facts:
        problems = ([] if fact["scope"] == question["scope"] else ["scope"]) + quote_checks(fact, event)
        audit.append(dict(source_id=fact["source_id"], value=fact["value"], failed=problems))
        if not problems:
            kept.append(fact)
    values = {fact["value"] for fact in kept}
    if not kept:
        return "insufficient", [], "no_scoped_value", audit
    if values == {question["value"]}:
        status, role = "supported", "support"
    elif question["value"] not in values:
        status, role = "contradicted", "refute"
    else:
        return "insufficient", [], "conflict", audit
    return status, [dict(fact, role=role) for fact in kept], None, audit


def run_arm(arm, event, root, transport):
    reads, images = sent(event, root)
    ids = list(event["sources"])
    questions = {c["claim_id"]: c for c in event["claims"]}
    text = prompt(arm, event)
    call = dict(call_id=f"{arm}-{event['event_id']}-1", stage="decide" if arm == "A" else "extract", reads=reads,
                retrieved_ids=[], full_context=True, task_sha256=digest(task_payload(event)), ok=False)
    errors, raw, started = [], None, monotonic()
    try:
        raw = transport(text, images, schema(arm, ids, list(questions)), nullcontext)
        call["ok"] = True
    except Exception as exc:
        call["error"] = type(exc).__name__
        errors.append(dict(stage=call["stage"], code="call_failed", detail=str(exc)[:200]))
    call["ms"] = round((monotonic() - started) * 1000)
    call["usage"] = getattr(transport, "last_usage", None)
    calls = [call]
    seen, claims, nulled, audits = set(), [], 0, {}
    for item in (raw or {}).get("claims", []):
        cid = item.get("claim_id")
        if cid in seen:
            errors.append(dict(stage=call["stage"], code="duplicate_claim", claim_id=cid))
            continue
        seen.add(cid)
        facts = []
        for fact in item.get("observations", []):
            fact, changed = observation(fact, event)
            nulled += changed
            facts.append(fact)
        if arm == "A":
            claims.append(dict(claim_id=cid, status=item.get("status"), observations=facts, note=item.get("note")))
            continue
        status, kept, reason, audits[cid] = compare(questions[cid], facts, event)
        claims.append(dict(claim_id=cid, status=status, observations=kept, extracted=facts))
        if reason == "conflict":
            errors.append(dict(stage="decide", code="conflict", claim_id=cid))
    if raw is not None:
        for cid in questions.keys() - seen:
            errors.append(dict(stage=call["stage"], code="missing_claim", claim_id=cid))
    if arm == "B":
        started = monotonic()
        calls.append(dict(call_id=f"B-{event['event_id']}-decide", stage="decide", reads={}, retrieved_ids=[],
                          full_context=False, task_sha256=digest(task_payload(event)), ok=raw is not None,
                          model=False, observations_sha256=digest([c["extracted"] for c in claims]),
                          ms=round((monotonic() - started) * 1000), **({} if raw is not None else {"error": "no_input"})))
    key = dict(case_id=event["case_id"], event_id=event["event_id"], input_sha256=digest(event))
    prediction = dict(key, available_source_ids=list(event["available_source_ids"]), claims=claims, errors=errors,
                      image_quotes_nulled=nulled, **({"checks": audits} if arm == "B" else {}))
    trace = dict(key, arm=arm, projection={sid: row["sha256"] for sid, row in event["sources"].items()}, calls=calls)
    return prediction, trace, dict(arm=arm, event_id=event["event_id"], prompt_sha256=sha256(text.encode()).hexdigest(),
                                   raw=raw, ms=call["ms"], usage=call["usage"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--arms", default="A,B")
    parser.add_argument("--model", default="Qwen3-VL-4B-Instruct Q4_K_M (llama.cpp, local)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--record", type=Path)
    mode.add_argument("--replay", type=Path)
    args = parser.parse_args()
    arms = args.arms.split(",")
    if any(a not in ARMS for a in arms):
        raise SystemExit(f"unknown arm; choose from {ARMS}")
    args.out.mkdir(parents=True, exist_ok=False)
    transport = Replay(args.replay) if args.replay else LocalTransport()
    if args.record:
        transport = Recorder(transport, args.record)
    events = [json.loads(line) for line in args.inputs.read_text(encoding="utf-8").splitlines() if line.strip()]
    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    cases = list(dict.fromkeys(e["case_id"] for e in events))
    schedule = {case: arms if n % 2 == 0 else arms[::-1] for n, case in enumerate(cases)}
    manifest = dict(started=strftime("%Y-%m-%dT%H:%M:%S%z"), inputs=str(args.inputs),
                    inputs_sha256=sha256(args.inputs.read_bytes()).hexdigest(), arms=arms, model=args.model,
                    inference=getattr(transport, "kind", "live"), decoding=dict(temperature=0, seed=0),
                    schedule={c: "".join(order) for c, order in schedule.items()},
                    git_head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                    code_sha256={p: sha256((root / p).read_bytes()).hexdigest() for p in (
                        "simulator/lab/v4_r2.py", "simulator/lab/v4_agent.py", "simulator/lab/v4_study.py",
                        "experiments/study_8144/r2_prepare.py")})
    out = {(arm, kind): (args.out / f"{arm}.{kind}.jsonl").open("w", encoding="utf-8")
           for arm in arms for kind in ("predictions", "trace", "raw")}
    totals = {arm: dict(model_calls=0, failed=0, input_tokens=0, output_tokens=0, model_ms=0) for arm in arms}
    started = monotonic()
    for event in events:
        for arm in schedule[event["case_id"]]:
            prediction, trace, raw = run_arm(arm, event, args.inputs.parent, transport)
            for kind, row in (("predictions", prediction), ("trace", trace), ("raw", raw)):
                out[arm, kind].write(json.dumps(row, ensure_ascii=False) + "\n")
                out[arm, kind].flush()
            t, call = totals[arm], trace["calls"][0]
            t["model_calls"] += 1
            t["failed"] += not call["ok"]
            t["model_ms"] += call["ms"]
            for k in ("input_tokens", "output_tokens"):
                t[k] += (call.get("usage") or {}).get(k) or 0
            print(json.dumps(dict(arm=arm, event=event["event_id"], ms=call["ms"],
                                  labels=[c["status"] for c in prediction["claims"]],
                                  errors=[e["code"] for e in prediction["errors"]])), flush=True)
    for stream in out.values():
        stream.close()
    manifest.update(finished=strftime("%Y-%m-%dT%H:%M:%S%z"), wall_s=round(monotonic() - started), totals=totals)
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
