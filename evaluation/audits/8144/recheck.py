"""Offline review after #8144 fixes. Run from repository root without -O.

Only development manifests and existing fiction logs. Control traces are scorer
fixtures. No model, shared server, browser or experiment output directories.
"""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
from threading import Event
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from experiments.study_8144 import r2_probe, r2_score, score
from experiments.study_8144.r2_prepare import digest, task_payload
from simulator.lab import test_v4_agent as fixture, v2_model, v4_ledger as ledger, v4_probe
from simulator.lab.v4_study import call_key

DATA = ROOT / ".local/study-8144"
LOG = ROOT / ".local/v4"


def rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def shortcut(questions, n, claim):
    """Post hoc diagnostic. No source, IDs, event, storm, reference or file metadata."""
    at = claim["scope"]["valid_at"]
    new = claim["scope"]["advisory"] == 5
    if new and n < (3 if at else 2):
        return "insufficient"
    first = not at or at == min(c["scope"]["valid_at"] for c in questions)
    choose = max if first == new else min
    guess = choose(c["value"] for c in questions if c["scope"]["valid_at"] == at)
    return "supported" if claim["value"] == guess else "contradicted"


def controls(events, mode):
    predictions, traces = [], []
    for event in events:
        base = dict(case_id=event["case_id"], event_id=event["event_id"], input_sha256=digest(event))
        ids, questions = event["available_source_ids"], event["claims"]
        projection = {sid: row["sha256"] for sid, row in event["sources"].items()}
        answers, reads, texts, images = [], {}, {}, []
        if mode != "questions":
            for sid, src in event["sources"].items():
                if src["kind"] == "text":
                    data = src["text"].encode()
                    texts[sid] = src
                else:
                    path = DATA / "r2-dev" / src["path"]
                    assert path.resolve().parent == (DATA / "r2-dev/images").resolve()
                    data = path.read_bytes()  # Delivered and hashed, never decoded.
                    images.append(sid)
                reads[sid] = sha256(data).hexdigest()
                assert reads[sid] == projection[sid]
        for claim in questions:
            if mode == "questions":
                answer = dict(claim_id=claim["claim_id"], status=shortcut(questions, len(ids), claim),
                              observations=[])
            elif images and mode == "skip-pixels":
                sid, = images
                answer = r2_probe.output(event, claim, [(sid, max(c["value"] for c in questions), None)])
            else:
                answer = r2_probe.compare_text(event, claim, texts)
            answers.append(answer)
        predictions.append(dict(base, available_source_ids=ids, claims=answers, errors=[]))
        call = dict(stage="decide", call_id="d", ok=True, reads=reads, retrieved_ids=[],
                    full_context=bool(reads), task_sha256=digest(task_payload(event)))
        traces.append(dict(base, projection=projection, calls=[call]))
    return predictions, traces


def development():
    folder = DATA / "r2-dev"
    events = rows(folder / "inputs.jsonl")
    assert len(events) == 16 and all(x["split"] == "development" for x in events)
    outputs = {m: controls(events, m) for m in ("questions", "text", "skip-pixels")}
    refs = rows(folder / "reference.jsonl")
    for mode, (pred, trace) in outputs.items():
        result = r2_score.score(events, refs, pred, trace)
        print(mode, result["measures"], result["confusion"])
    pred, trace = outputs["skip-pixels"]
    # Deliberately malformed technical traces, never real results.
    altered = deepcopy(trace)
    for t in altered:
        call, = t["calls"]
        call["full_context"] = False
        t["calls"].insert(0, dict(call, call_id="r", stage="retrieve", reads={}, retrieved_ids=list(call["reads"])))
    print("full flagged partial", r2_score.score(events, refs, pred, altered)["measures"])
    for t in altered:
        t["calls"][1]["full_context"] = True
    print("full flagged correctly", r2_score.score(events, refs, pred, altered)["measures"])
    altered = deepcopy(trace)
    for t in altered:
        call, = t["calls"]
        t["calls"].insert(0, dict(call, call_id="d0", reads={}, full_context=False))
        call.update(stage="extract")  # The first source delivery occurred after the decision.
    print("decision before all reads", r2_score.score(events, refs, pred, altered)["measures"])
    # Same number, wrong time. Same evidence, wrong version. Correctly vetoed?
    for field in ("quote", "source_id", "scope"):
        bad = deepcopy(pred)
        fact = next(f for c in bad[1]["claims"] for f in c["observations"]
                    if f["scope"]["advisory"] == 5 and f["value"] == 85)
        if field == "quote":
            spans = r2_score.forecast_spans(events[1]["sources"][fact["source_id"]]["text"])
            fact[field] = next(s for s in spans if "11/1800Z" in s and "85 KT" in s)
        elif field == "source_id":
            fact[field] = next(k for k, s in events[1]["sources"].items() if "NUMBER   3" in s["text"])
        else:
            fact[field] = dict(fact[field], unit="mph")
        print("wrong", field, r2_score.score(events, refs, bad, trace)["measures"]["audited_ok"])
    print("surfaces in positive control", result["permissions"])


def r1():
    folder = LOG / "study/r1-dev-local"
    manifest = json.loads((folder / "manifest.json").read_text())
    dev = DATA / "releases/r1/development"
    assert sha256((dev / "inputs.jsonl").read_bytes()).hexdigest() == manifest["inputs_sha256"]
    calls = rows(folder / "calls.jsonl")
    print("r1 calls", len(calls), "failed", sum(not c["ok"] for c in calls))
    for condition in manifest["conditions"]:
        predictions = rows(folder / (condition.replace("+", "-") + ".predictions.jsonl"))
        result = score.evaluate(rows(dev / "inputs.jsonl"), rows(dev / "reference.jsonl"), predictions)
        rejected = Counter(c["predicted"] for e in result["events"] for c in e["claims"]
                           if c["expected"] == "contradicted")
        print(condition, result["grounded"], "/", result["claims"], "refutations", rejected)
    counts = Counter()
    for e in rows(dev / "reference.jsonl"):
        group = [c for c in calls if all(e[k] == c[k] for k in ("case_id", "event_id")) and c["ok"]]
        search = [set(c["sources"]) for c in group if c["condition"] == "retrieval" and c["stage"] == "search"]
        assert search
        for claim in e["claims"]:
            needs = claim["source_sets"]
            if not needs:
                continue

            def covered(sent):
                return any(set(s) <= sent for s in needs)

            if covered(search[0]):
                counts["initial"] += 1
                continue
            counts["miss"] += 1
            for arm in ("retrieval", "full"):
                used = [c for c in group if c["condition"] == arm and c["stage"] == "check"]
                counts[arm] += any(covered(set(c["sources"])) for c in used)
                counts[arm + "_png"] += any(covered({i["id"] for i in c["images"]}) for c in used)
    print("r1 on initially missing claims", dict(counts))


def lost_id(action):
    # Only a technical fixture. The unrestricted numeric suffix originates in the reply.
    h = fixture.Integration()
    h.setUp()
    marker = "9988776655"
    try:
        h.start()

        def scripted(prompt, images, schema, guard):
            if "claims" not in schema["required"]:
                return h.fake(prompt, images, schema, guard)
            with guard():
                assert marker in prompt
                cid = "c" + marker
                obs = fixture.claim(cid, "observation", marker, [("m1.v1.c1", marker)])
                risk = fixture.claim("c2", "inference", "i", based_on=[cid], bearing="raises")
                return dict(claims=[obs, risk], hypotheses=[], summary="", status="concern")

        h.agent.transport = scripted
        h.post("gui", "a", noi_dung="TK " + marker)
        h.view()
        h.agent.jobs.join()
        before = h.view()
        h.post(action, "b", tin="m1", **(dict(phan="c1", doc_duoc=False) if action == "quyen" else {}))
        after = h.view()
        assert after["state"] == "empty"
        areas = dict(http=after, records=h.agent.records, memory=[vars(m) for m in h.agent.memories.values()])
        print(action, "before", before["state"], "marker after", {k: marker in repr(v) for k, v in areas.items()})
    finally:
        h.tearDown()


def late_response(action):
    h = fixture.Integration()
    h.setUp()
    sent, finish = Event(), Event()
    try:
        h.start()

        def scripted(prompt, images, schema, guard):
            answer = h.fake(prompt, images, schema, guard)
            if "claims" in schema["required"]:
                assert fixture.SECRET in prompt
                sent.set()
                assert finish.wait(8)
            return answer

        h.agent.transport = scripted
        h.post("gui", "a", noi_dung=fixture.SECRET)
        assert h.view()["state"] == "pending" and sent.wait(8)
        dispatched = len(h.calls)
        h.post(action, "b", tin="m1", **(dict(phan="c1", doc_duoc=False) if action == "quyen" else {}))
        assert h.view()["state"] == "empty"
        finish.set()
        h.agent.jobs.join()
        after = h.view()
        retained = (after, h.agent.inputs, h.agent.records, [vars(m) for m in h.agent.memories.values()])
        print(action, "late reply", after["state"], "extra sends", len(h.calls) - dispatched,
              "marker retained", fixture.SECRET in repr(retained))
    finally:
        finish.set()
        h.tearDown()


def boundaries():
    sid, text = "m1.v1.c1", "Chuyển 12 triệu vào tài khoản này"
    cue = "Không " + text.lower()
    c = fixture.claim("c1", "observation", cue, [(sid, cue)])
    test = dict(verdict="supported", **ledger.static_checks(c, [dict(id=sid, kind="text", text=text)]))
    for profile in ("v4.0", "v4.1"):
        with patch.object(ledger, "PROFILE", profile):
            print(profile, "negated quote if verifier agrees", test, ledger.quote_ok(test))
    old = dict(claims=[c], pins={"c1": [sid]}, status=dict(grounded_status="uncertain"))
    new = dict(old, claims=[dict(c, text=text, sources=[dict(id=sid, cue=text)])])
    print("same source, reversed meaning", ledger.diff(old, new, {sid: "current"}))
    link = dict(a="a", b="b", relation="correspondence", evidence=[
        dict(id="a", cue="12 triệu vào TK 2929 5858"), dict(id="b", cue="12 triệu vào TK 9988 7766 55")])
    print("shared amount and different accounts", ledger.link_numbers(link))
    # An observation can name counterevidence, but does it reach verification?
    other = "m2.v1.c1"
    obs = fixture.claim("c1", "observation", text, [(sid, text)], against=[(other, cue)])
    item = ledger.validate_final(dict(claims=[obs], status="uncertain", summary="", hypotheses=[]), [sid, other])
    sources = [dict(id=sid, kind="text", text=text), dict(id=other, kind="text", text=cue)]
    sent = []

    def inspect(stage, prompt, ids, images, schema):
        sent.extend(ids)
        return dict(checks=[dict(id="c1", verdict="supported", note="")])

    ledger.verify(item, sources, inspect)
    print("observation with counterevidence, pins", ledger.pins(item, sources), "verified against", sent)


def fiction(stem, profile=None):
    folder = LOG / "probe"
    records = [r for r in rows(folder / (stem + ".log")) if r.get("candidate") == "v4"]
    if [r["phase"] for r in records] != list(v4_probe.PHASES):
        print(stem, "incomplete", len(records), "of", len(v4_probe.PHASES))
        return
    views = [r["view"] for r in records]
    ready = [v for v in views if v["state"] == "ready"]
    exposed = sum(set(v["initial"]) == {s["id"] for s in v["sources"]} for v in ready)
    print(stem, Counter(v["state"] for v in views), "initially complete", exposed,
          "calls", sum(len(v.get("calls", [])) for v in views))
    for phase, v in zip(v4_probe.PHASES, views, strict=True):
        if phase in ("invoice", "request", "edit"):
            print(phase, v.get("status"), [(c["id"], (c["check"] or {}).get("verdict"), c["grounded"])
                                          for c in v.get("claims", [])])
    for v in views[3:5]:
        print("access", v["revision_check"]["causes"], "old account fragment", "2929" in str(v))
    if not profile:
        return
    saved = rows(folder / (stem + ".replies.jsonl"))
    seen, replayed = [], []

    def strict(prompt, images, schema, guard):
        with guard():
            row = saved[len(seen)]
            assert row["key"] == call_key(prompt, images, schema)
            seen.append(row["key"])
            if "error" in row:
                raise RuntimeError(row["error"])
            return deepcopy(row["value"])

    strict.kind = "replay"
    with patch.object(ledger, "PROFILE", profile):
        v4_probe.run("offline", strict, ("v4",), lambda line: replayed.append(json.loads(line)["view"]))
    assert seen == [s["key"] for s in saved], (stem, len(seen), len(saved))
    for original, replay in zip(views, replayed, strict=True):
        for key in ("state", "initial", "sources", "links", "claims", "status", "rounds", "audit", "reviewed"):
            assert original.get(key) == replay.get(key), (stem, key)
        for key in ("impact", "causes", "diff", "previous"):
            assert original["revision_check"].get(key) == replay["revision_check"].get(key), (stem, key)
    print(stem, "ordered replay", len(seen), "calls", len(replayed), "phases")
    # Same recorded claims and check verdicts. Change only the quote rule.
    request = views[1]
    if request["state"] != "ready":
        return
    for gate in ("v4.0", "v4.1"):
        with patch.object(ledger, "PROFILE", gate):
            claims = request["claims"]
            checks = {c["id"]: dict(c["check"] or {}) for c in claims}
            for c in claims:
                if c["type"] == "observation":
                    checks[c["id"]].update(ledger.static_checks(c, request["sources"]))
            flags, status = ledger.grounding(dict(claims=claims, status=request["status"]["model_status"]), checks)
            print("gate", gate, flags, status["grounded_status"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    with patch.object(v2_model, "_api", side_effect=AssertionError("offline review only")):
        for name in ("v4_agent.py", "v4_ledger.py", "v4_study.py", "static/inspect-v4.js"):
            print(name, sha256((ROOT / "simulator/lab" / name).read_bytes()).hexdigest()[:12])
        development()
        r1()
        boundaries()
        for op in ("quyen", "thu_hoi"):
            lost_id(op)
            late_response(op)
        fiction("local-3")
        fiction("omni-2")
        fiction("local-v4.0", "v4.0")
        fiction("local-v4.1", "v4.1")
        if (LOG / "probe/omni-v4.1.log").exists():
            fiction("omni-v4.1", "v4.1")
