"""Replay study snapshots through the Lab platform and check claims under separate conditions.

Each case runs in its own in-memory Lab session: every new source is sent as one message, `deny` and `grant`
change Safeguard permission on that part, `withdraw` revokes the message. Safeguard only sees the gated
projection; images are fetched through the platform gate. Each condition keeps its own Memory per case and
writes predictions in the study scorer format (experiments/study_8144/score.py), with the IDs that reached
the model per round, errors by stage and the raw label before any verification gate.

Local or replayed inference only: the study data is public, not fiction, and the channel limits cloud runs
to suitable fiction. No listener; writes only under --out.

  python3 -B -m simulator.lab.v4_study --inputs DIR/development/inputs.jsonl --out .local/v4/study/RUN \
      [--conditions full,retrieval,retrieval+verify] [--record calls.jsonl | --replay calls.jsonl]
"""
import argparse
import json
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
import subprocess
from time import monotonic, strftime

from .server import Lab
from .session import Session
from .test_dot3 import FORMAT3, PEOPLE
from .v2_agent import SAFEGUARD
from .v3_agent import projection
from .v3_memory import Memory
from . import v4_ledger as L
from .v4_agent import LocalTransport
from .v4_check import Checker

SENDER = "B"
CONDITIONS = ("full", "retrieval", "retrieval+verify", "full+verify")


def call_key(prompt, images, schema):
    digest = sha256(prompt.encode())
    digest.update(json.dumps(schema, sort_keys=True).encode())
    for sid, img in images.items():
        digest.update(sid.encode() + sha256(img["data"]).digest())
    return digest.hexdigest()


class Recorder:
    """Live transport that appends every reply to a JSONL file for later replay."""

    def __init__(self, inner, path):
        self.inner, self.path, self.kind = inner, Path(path), getattr(inner, "kind", "live")
        self.last_usage = None

    def __call__(self, prompt, images, schema, guard):
        key = call_key(prompt, images, schema)
        try:
            value = self.inner(prompt, images, schema, guard)
            row = dict(key=key, value=value)
            return value
        except Exception as exc:
            row = dict(key=key, error=f"{type(exc).__name__}: {exc}"[:300])
            raise
        finally:
            self.last_usage = getattr(self.inner, "last_usage", None)
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(dict(row, usage=self.last_usage), ensure_ascii=False) + "\n")


class Replay:
    """Returns recorded replies for identical prompts, schemas and image bytes. Never calls a model."""
    kind = "replay"

    def __init__(self, path):
        self.rows = {}
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            self.rows.setdefault(row["key"], []).append(row)
        self.last_usage = None

    def __call__(self, prompt, images, schema, guard):
        rows = self.rows.get(call_key(prompt, images, schema))
        if not rows:
            raise LookupError("replay_mismatch")
        row = rows.pop(0) if len(rows) > 1 else rows[0]
        self.last_usage = row.get("usage")
        if "error" in row:
            raise RuntimeError("recorded error: " + row["error"])
        return row["value"]


class CaseRun:
    def __init__(self, image_root):
        self.lab = Lab(":memory:", run_clock=False)
        self.session = Session.create(self.lab.store, people=PEOPLE, dinh_dang=FORMAT3)
        self.session.tick()
        self.image_root = Path(image_root)
        self.where = {}          # study ID -> (tin, part code)
        self.count = 0

    def close(self):
        self.lab.close()

    def _req(self):
        self.count += 1
        return f"r{self.count}"

    def apply(self, event, previous_scope):
        scope = event["available_source_ids"]
        s = self.session
        with self.lab.lock:
            for sid in scope:
                if sid in self.where:
                    continue
                src = event["sources"][sid]
                if src["kind"] == "text":
                    tin = s.send(SENDER, src["text"], self._req())["tin"]
                    self.where[sid] = (tin, "c1")
                else:
                    data = (self.image_root / src["path"]).read_bytes()
                    if sha256(data).hexdigest() != src["sha256"]:
                        raise ValueError(f"image hash differs: {sid}")
                    tin = s.send(SENDER, "", self._req(), files=[dict(ten=Path(src["path"]).name, du_lieu=data)])["tin"]
                    self.where[sid] = (tin, "f1")
            gone = [x for x in previous_scope if x not in scope]
            back = [x for x in scope if x in previous_scope or x in self.where] if event["operation"] == "grant" else []
            for sid in gone:
                tin, code = self.where[sid]
                if event["operation"] == "withdraw":
                    s.withdraw(SENDER, tin, self._req())
                else:
                    s.permission(SENDER, tin, False, self._req(), phan=code)
            for sid in back:
                tin, code = self.where[sid]
                if not s.platform.allowed(tin, code):
                    s.permission(SENDER, tin, True, self._req(), phan=code)
            groups = projection(s)
        rows = next((r for r in groups.values() if r), [])
        to_study = {f"{tin}/{code}": sid for sid, (tin, code) in self.where.items()}
        names = {r["id"]: to_study[f"{r['message']}/{r['part']}"] for r in rows}
        if sorted(names.values()) != sorted(scope):
            raise ValueError(f"platform projection differs from the study scope at {event['event_id']}")
        return rows, names

    def fetch(self, rows):
        index = {r["id"]: r for r in rows}

        def get(ids):
            out = {}
            with self.lab.lock:
                for i in ids:
                    part, data = self.session.fetch(SAFEGUARD, None, index[i]["message"], index[i]["part"], "v4-study")
                    out[i] = dict(data=data, mime=part["kieu"])
            return out
        return get


def run_base(base, verify, checker, event, names, trace_out):
    """One retrieval or full-view pass; with verify also the gated copy. Returns {condition: prediction}."""
    full_view = base == "full"
    claims = [dict(claim_id=c["claim_id"], statement=c["statement"]) for c in event["claims"]]
    task = dict(designated_advisory=event.get("designated_advisory"), designated_issued_at=event.get("issued_at"),
                note="Nhận định 'designated advisory' chỉ advisory được chỉ định ở trên.")
    rounds, errors, assoc = [], [], None
    to = lambda ids: [names[i] for i in ids]
    labels, gated, gate_errors = {}, {}, []

    def failure(exc):
        stage = trace_out[-1]["stage"] if trace_out and not trace_out[-1]["ok"] else "pipeline"
        return dict(stage=stage, code=type(exc).__name__, detail=str(exc)[:200])

    try:
        _, assoc = checker.links()
        if full_view:
            viewed = list(checker.ids)
            labels = checker.check(claims, task, viewed, "check", 0, True)
            rounds.append(dict(retrieved_source_ids=to(viewed), viewed_source_ids=to(viewed), full_context=True))
        else:
            viewed, search_rounds, last = checker.retrieve(claims, task)
            rounds += [dict(r, retrieved_source_ids=to(r["retrieved_source_ids"]), viewed_source_ids=to(r["viewed_source_ids"]))
                       for r in search_rounds]
            labels = checker.check(claims, task, viewed, "check", len(search_rounds), False)
            rounds.append(dict(retrieved_source_ids=to(last), viewed_source_ids=to(viewed), full_context=False))
    except Exception as exc:
        errors.append(failure(exc))
        labels = {}
    if verify and labels:
        try:
            gated = checker.verify(claims, labels, task)
        except Exception as exc:
            gate_errors.append(failure(exc))

    def emit(condition, table, errs):
        out_claims = []
        for c in claims:
            lab = table.get(c["claim_id"])
            if lab is None:
                continue
            row = dict(claim_id=c["claim_id"], statement=c["statement"], status=lab["status"],
                       evidence_ids=to([x["id"] for x in lab["evidence"]]),
                       counterevidence_ids=to([x["id"] for x in lab["counter"]]),
                       related_ids=to(lab["related"]), note=lab.get("note", ""))
            if "verification" in lab:
                row["verification"] = lab["verification"]
            if "raw" in lab:
                row["raw_status"] = lab["raw"]["status"]
            out_claims.append(row)
        return dict(case_id=event["case_id"], event_id=event["event_id"], condition=condition, claims=out_claims,
                    available_source_ids=sorted(names.values()), retrieval_rounds=rounds,
                    association_viewed_ids=to(assoc) if assoc else [], errors=errs)

    out = {base: emit(base, labels, errors)}
    if verify:
        out[base + "+verify"] = emit(base + "+verify", gated, errors + gate_errors)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--conditions", default="full,retrieval,retrieval+verify")
    parser.add_argument("--model", default="Qwen3-VL-4B-Instruct Q4_K_M (llama.cpp, local)")
    parser.add_argument("--association", action="store_true")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--rounds", type=int, default=2)
    parser.add_argument("--cases", default="")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--record", type=Path)
    mode.add_argument("--replay", type=Path)
    args = parser.parse_args()
    conditions = args.conditions.split(",")
    if any(c not in CONDITIONS for c in conditions):
        raise SystemExit(f"unknown condition; choose from {CONDITIONS}")
    args.out.mkdir(parents=True, exist_ok=False)
    transport = Replay(args.replay) if args.replay else LocalTransport()
    if args.record:
        transport = Recorder(transport, args.record)
    events = [json.loads(l) for l in args.inputs.read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.cases:
        events = [e for e in events if e["case_id"] in args.cases.split(",")]
    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    manifest = dict(started=strftime("%Y-%m-%dT%H:%M:%S%z"), inputs=str(args.inputs),
                    inputs_sha256=sha256(args.inputs.read_bytes()).hexdigest(), conditions=conditions,
                    model=args.model, profile=L.PROFILE, inference=getattr(transport, "kind", "live"), k=args.k, rounds=args.rounds,
                    association=args.association, git_head=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
                    code_sha256={p: sha256((root / p).read_bytes()).hexdigest() for p in (
                        "simulator/lab/v4_check.py", "simulator/lab/v4_ledger.py", "simulator/lab/v4_agent.py",
                        "simulator/lab/v4_study.py", "simulator/lab/v3_memory.py", "simulator/lab/v3_association.py")})
    files = {c: (args.out / f"{c.replace('+', '-')}.predictions.jsonl").open("w", encoding="utf-8") for c in conditions}
    calls_log = (args.out / "calls.jsonl").open("w", encoding="utf-8")
    bases = list(dict.fromkeys(c.split("+")[0] for c in conditions))
    totals = {b: dict(calls=0, failed=0, input_tokens=0, output_tokens=0, ms=0) for b in bases}
    started = monotonic()
    by_case = {}
    for e in events:
        by_case.setdefault(e["case_id"], []).append(e)
    for case_id, case_events in by_case.items():
        run = CaseRun(args.inputs.parent)
        memories = {b: Memory() for b in bases}
        previous = []
        try:
            for event in case_events:
                rows, names = run.apply(event, previous)
                previous = event["available_source_ids"]
                fetch = run.fetch(rows)
                for base in bases:
                    trace = []
                    mem = memories[base]
                    mem.sync(rows)

                    def call(stage, round_no, prompt, ids, image_ids, schema, full, trace=trace, base=base):
                        images = fetch(image_ids)
                        entry = dict(case_id=case_id, event_id=event["event_id"], condition=base, stage=stage,
                                     round=round_no, full_context=full, sources=[names[i] for i in ids],
                                     images=[dict(id=names[i], sha256=sha256(images[i]["data"]).hexdigest()) for i in images],
                                     prompt_chars=len(prompt), ok=False)
                        trace.append(entry)
                        t = monotonic()
                        try:
                            value = transport(prompt, images, schema, nullcontext)
                            entry["ok"] = True
                            return value
                        except Exception as exc:
                            entry["error"] = f"{type(exc).__name__}: {exc}"[:300]
                            raise
                        finally:
                            entry["ms"] = round((monotonic() - t) * 1000)
                            entry["usage"] = getattr(transport, "last_usage", None)
                            calls_log.write(json.dumps(entry, ensure_ascii=False) + "\n")
                            calls_log.flush()

                    checker = Checker(rows, mem, call, fetch, k=args.k, rounds=args.rounds, association=args.association)
                    predictions = run_base(base, base + "+verify" in conditions, checker, event, names, trace)
                    for condition, prediction in predictions.items():
                        if condition in conditions:
                            files[condition].write(json.dumps(prediction, ensure_ascii=False) + "\n")
                            files[condition].flush()
                            print(json.dumps(dict(case=case_id, event=event["event_id"], condition=condition,
                                                  labels={c["claim_id"]: c["status"] for c in prediction["claims"]},
                                                  errors=prediction["errors"]), ensure_ascii=False), flush=True)
                    t = totals[base]
                    for entry in trace:
                        t["calls"] += 1
                        t["failed"] += not entry["ok"]
                        t["ms"] += entry["ms"]
                        for k in ("input_tokens", "output_tokens"):
                            t[k] += (entry.get("usage") or {}).get(k) or 0
        finally:
            run.close()
    for f in files.values():
        f.close()
    calls_log.close()
    manifest.update(finished=strftime("%Y-%m-%dT%H:%M:%S%z"), wall_s=round(monotonic() - started), totals=totals)
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
