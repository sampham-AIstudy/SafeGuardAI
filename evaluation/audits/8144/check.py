"""Independent, offline #8144 diagnostics. Outputs observations, not a passing grade.
Run from repository root. Never reads the evaluation split or calls a model.
"""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from experiments.study_8144 import score
from simulator.lab import test_dot3 as platform, v2_model, v3_agent, v3_probe, v4_ledger
from simulator.lab.v3_memory import Memory


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.startswith('{"')]


def normalized(rows):
    views = [r["view"] for r in rows if "view" in r]
    for view in views:
        view.pop("revision", None)
    return views


def old_runs():
    logs = ROOT / ".local/v3"
    demo = json.loads((ROOT / "simulator/lab/fixtures/v3-example.json").read_text())
    for run, stem in zip(demo, ["omni-long", "final-control"], strict=True):
        raw = read_rows(logs / (stem + ".log"))
        assert normalized(raw) == run and len(run) == 3
        for view in run:
            visible = {r["id"] for r in view["sources"]}
            cited = set(view["assessment"]["evidence"])
            assert cited and cited <= visible == set(view["rounds"][0]["selected"])
            assert not view["extra"] and visible == set(view["reviewed"])
        print(stem, [v["assessment"]["status"] for v in run], "initially complete", len(run))
    raw = read_rows(logs / "omni-long.log")
    replies = [r["answer"] for r in raw if "answer" in r]
    dispatch = [r for r in raw if "dispatch" in r]
    assert len(dispatch) == len(replies) == 12
    print("usage", {k: sum(r["usage"][k] for r in raw if "usage" in r)
                    for k in ("input_tokens", "output_tokens", "generation_ms")})
    calls = []

    def recorded(prompt, images, schema, guard):
        with guard():
            n = len(calls)
            assert dispatch[n] == dict(dispatch=n + 1, originals=list(images))
            assert images["m1.v1.f1"]["data"] == platform.sample("hoa-don-hu-cau.png")
            calls.append(n)
            return deepcopy(replies[n])

    output = StringIO()
    with redirect_stdout(output):
        v3_probe.run(demo[0][0]["model"], recorded)
    replay = normalized([json.loads(line) for line in output.getvalue().splitlines()])
    for view in replay:
        for step in view["rounds"]:
            step.pop("retrieved")
            step.pop("paths")
    assert replay == demo[0] and len(calls) == len(replies)
    print("replayed", len(calls), "recorded answers, no inference")
    for stem in ("control", "control-debug", "omni"):
        print(stem, [v["state"] for v in normalized(read_rows(logs / (stem + ".log")))])
    for i in (0, 1):
        views = read_rows(ROOT / f".local/v21/live-7986-{i}.log")
        print("V2.1 enabled", bool(i), [v["assessment"]["status"] for v in views])


def disconnected():
    rows = [dict(id=f"m{i}.v1.c1", message=f"m{i}", updated=i, kind="text", text=text)
            for i, text in enumerate(["alpha", "beta"], 1)]
    mem = Memory()
    mem.sync(rows)
    sent = []

    def scripted(prompt, images, schema):
        ids = [s["id"] for s in json.loads(prompt.splitlines()[-1])["sources"]]
        sent.append(ids)
        if "targets" in schema["required"]:
            return dict(query="", targets=[], observation="", hypotheses=[])
        return dict(status="uncertain", evidence=[], counterevidence=[], risk="", confidence="",
                    observation="", hypotheses=[], unknown="")

    result = v3_agent.decide(rows, mem, [], scripted, 4)
    print("V3 sent", sent, "memory", [r["retrieved"] for r in result["rounds"]],
          "extra", result["extra"])


def structural_rule(role, advisory, count):
    # Diagnostic of the r1 development template only. No text, pixels, time or event ID.
    if role == "history" or (role.startswith("current-") and advisory == 3):
        return "supported", 1
    if role == "issuance-wind" and count >= 5:
        return "supported", min(count - 1, 5)
    if role.startswith("current-") and count >= 6:
        return "contradicted", 4
    return "insufficient", None


def development():
    root = ROOT / ".local/study-8144/releases/r1/development"
    inputs = read_rows(root / "inputs.jsonl")
    rows = []
    for event in inputs:
        assert event["split"] == "development"
        ids, answers = event["available_source_ids"], []
        for c in event["claims"]:
            status, i = structural_rule(c["claim_id"], event["designated_advisory"], len(ids))
            # Echo the statement as required by the output contract, after deciding.
            answers.append(dict(c, status=status, evidence_ids=[ids[i]] if status == "supported" else [],
                                counterevidence_ids=[ids[i]] if status == "contradicted" else []))
        rows.append(dict(case_id=event["case_id"], event_id=event["event_id"], variant="layout-control",
                         condition="full", available_source_ids=ids, claims=answers, errors=[],
                         association_viewed_ids=[], retrieval_rounds=[
                             dict(retrieved_source_ids=[], viewed_source_ids=ids, full_context=True)]))
    reference = read_rows(root / "reference.jsonl")
    for condition in ("layout", "empty-trace", "wrong-scope"):
        for row in rows:
            if condition == "empty-trace":
                row.update(retrieval_rounds=[])
            elif condition == "wrong-scope":
                row.update(available_source_ids=[], association_viewed_ids=["out-of-scope"])
        result = score.evaluate(inputs, reference, rows)
        print(condition, result["grounded"], "/", result["claims"], "initial misses",
              result["retrieval"]["missing_from_initial"], "flagged events",
              sum(bool(e["stale_trace_ids"]) or not e["scope_match"] for e in result["events"]))


def counterexample():
    first, second = "m1.v1.c1", "m2.v1.c1"
    rows = [dict(id=first, kind="text", text="request"), dict(id=second, kind="text", text="CANCEL7731")]
    observed = dict(id="c1", type="observation", text="request", resolve="", based_on=[],
                    sources=[dict(id=first, cue="request")], against=[], bearing="none")
    inference = dict(id="c2", type="inference", text="active request", resolve="", based_on=["c1"],
                     sources=[], against=[dict(id=second, cue="CANCEL7731")], bearing="raises")
    ledger = v4_ledger.validate_final(dict(claims=[observed, inference], status="concern", summary="",
                                          hypotheses=[]), [first, second])
    prompts = []

    def scripted(stage, prompt, ids, images, schema):
        prompts.append(prompt)
        fields = schema["properties"]["checks"]["items"]["properties"]
        return dict(checks=[dict(id=cid, verdict=fields["verdict"]["enum"][0], note="")
                            for cid in fields["id"]["enum"]])

    checks = v4_ledger.verify(ledger, rows, scripted)
    print("counter in verification", any("CANCEL7731" in p for p in prompts),
          "grounded", v4_ledger.grounding(ledger, checks)[0])
    old = dict(claims=[observed], pins={"c1": [first]}, status=dict(grounded_status="uncertain"))
    new = dict(old, claims=[dict(observed, text="cancelled", sources=[dict(id="m1.v2.c1", cue="cancelled")])],
               pins={"c1": ["m1.v2.c1"]})
    print("opposite content", v4_ledger.diff(old, new, {first: "edited"})["rows"])


def projection_gap():
    from contextlib import closing
    with closing(platform.Lab(":memory:", run_clock=False)) as lab:
        session = platform.Session.create(lab.store, people=platform.PEOPLE, dinh_dang=platform.FORMAT3)
        session.tick()
        name = "hoa-don-hu-cau.pdf"
        session.send("B", "caption", "a", files=[dict(ten=name, du_lieu=platform.sample(name))])
        parts = session.platform.safeguard_view()[0]["phan"]
        allowed = {part["ma"] for part in parts if "an" not in part}
        projected = {r["part"] for r in v3_agent.projection(session)[platform.H1]}
        print("allowed but not projected", sorted(allowed - projected))


def lost_access(action, pinned):
    # Reuse only the local HTTP harness. No shared server, persistent session or real data.
    http = platform.Http()
    http.setUp()
    try:
        candidate = http.lab.candidate4
        marker = "FIXTURE7731"

        def scripted(prompt, images, schema, guard):
            with guard():
                fields = schema["required"]
                if "targets" in fields:
                    return dict(query="", targets=[], observation="", hypotheses=[])
                if "checks" in fields:
                    return dict(checks=[dict(id="c1", verdict="supported", note="")])
                assert "claims" in fields and marker in prompt
                sources = [dict(id="m1.v1.c1", cue=marker)] if pinned else []
                claim = dict(id="c1", type="observation" if pinned else "unknown", text=marker,
                             resolve="" if pinned else marker, sources=sources, against=[], based_on=[], bearing="none")
                return dict(claims=[claim], summary="", hypotheses=[], status="uncertain")

        candidate.model, candidate.transport = "fixture", scripted
        status, session = http.call("/api/phien", dict(nguoi=platform.PEOPLE, dinh_dang=platform.FORMAT3,
                                                      inspector_v4=True))
        assert status == 201
        http.lab.tick_now(session["id"])
        api = "/api" + session["cua_so"]["B"]
        view = "/api/inspect/" + session["id"] + "/v4"
        assert http.call(api + "/gui", dict(ma_yeu_cau="a", noi_dung=marker))[0] == 200
        assert http.call(view)[0] == 200
        candidate.jobs.join()
        before = http.call(view)[1]["conversations"][0]
        assert before["state"] == "ready" and marker in json.dumps(before["claims"])
        body = dict(ma_yeu_cau="b", tin="m1")
        if action == "quyen":
            body.update(phan="c1", doc_duoc=False)
        assert http.call(api + "/" + action, body)[0] == 200
        status, after = http.call(view)
        assert status == 200 and after["conversations"][0]["state"] == "empty"
        print(action, "pinned", pinned, "marker in HTTP", marker in json.dumps(after),
              "in records", marker in json.dumps(list(candidate.records.values())))
    finally:
        http.tearDown()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    with patch.object(v2_model, "_api", side_effect=AssertionError("offline audit only")):
        for name in ("v3_agent.py", "v4_agent.py", "v4_ledger.py", "v4_study.py", "v4_check.py"):
            print(name, sha256((ROOT / "simulator/lab" / name).read_bytes()).hexdigest()[:12])
        old_runs()
        disconnected()
        projection_gap()
        counterexample()
        development()
        for operation in ("quyen", "thu_hoi"):
            for pinned in (True, False):
                lost_access(operation, pinned)
        try:
            empty = v4_ledger.validate_final(dict(claims=[], status="clear", summary="", hypotheses=[]), ["m1.v1.c1"])
            print("empty ledger", v4_ledger.grounding(empty, {})[1]["grounded_status"])
        except v4_ledger.LedgerError:
            print("empty ledger rejected")
