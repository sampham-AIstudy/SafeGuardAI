"""Study runner contracts with a fixture transport and a minimal technical case. Not a capability measurement."""
import json
import unittest
from contextlib import nullcontext
from pathlib import Path

from .v3_memory import Memory
from .v4_check import Checker, validate_check
from .v4_ledger import LedgerError
from .v4_study import CaseRun, Replay, Recorder, run_base

A, B, C = "s-a.v1", "s-b.v1", "s-c.v1"
TEXT = {A: "PHAN A GIO 10 GIA TRI 55", B: "PHAN B GIO 10 GIA TRI 60", C: "PHAN C KHONG LIEN QUAN"}


def event(event_id, operation, scope):
    return dict(case_id="tech", event_id=event_id, operation=operation, designated_advisory=1, issued_at="t",
                claims=[dict(claim_id="x", statement="GIA TRI 55 GIO 10")], available_source_ids=scope,
                sources={s: dict(kind="text", text=TEXT[s]) for s in scope})


EVENTS = [event("e1", "publish", [A, C]), event("e2", "publish", [A, B, C]), event("e3", "deny", [B, C]),
          event("e4", "withdraw", [B]), event("e5", "grant", [A, B])]


class Fake:
    kind = "fixture"
    last_usage = None

    def __init__(self):
        self.prompts = []

    def __call__(self, prompt, images, schema, guard):
        self.prompts.append(prompt)
        req = schema["required"]
        if "targets" in req:
            return dict(query="", targets=[])
        if "checks" in req:
            ids = schema["properties"]["checks"]["items"]["properties"]["id"]["enum"]
            return dict(checks=[dict(id=i, verdict="not_found", note="") for i in ids])
        ids = schema["properties"]["claims"]["items"]["properties"]["evidence"]["items"]["properties"]["id"]["enum"]
        return dict(claims=[dict(claim_id="x", status="supported", evidence=[dict(id=ids[0], cue="55")], counter=[],
                                 related=[], note="")])


class Study(unittest.TestCase):
    def test_events_follow_platform_gate_and_scorer_format(self):
        run = CaseRun(".")
        fake = Fake()
        mem = Memory()
        previous, seen = [], []
        try:
            for e in EVENTS:
                rows, names = run.apply(e, previous)
                previous = e["available_source_ids"]
                self.assertEqual(sorted(names.values()), sorted(previous))
                mem.sync(rows)
                trace = []

                def call(stage, rnd, prompt, ids, image_ids, schema, full):
                    trace.append(dict(stage=stage, ok=True))
                    return fake(prompt, {}, schema, nullcontext)

                out = run_base("retrieval", True, Checker(rows, mem, call, run.fetch(rows), k=1, rounds=1), e, names, trace)
                seen.append(out)
        finally:
            run.close()
        self.assertTrue(all(o["retrieval"]["errors"] == [] for o in seen))
        first = seen[0]["retrieval"]
        self.assertEqual(first["retrieval_rounds"][0]["viewed_source_ids"], [A])
        self.assertFalse(any(r["full_context"] for r in first["retrieval_rounds"]))
        self.assertEqual(seen[0]["retrieval+verify"]["claims"][0]["status"], "insufficient")
        self.assertEqual(seen[0]["retrieval+verify"]["claims"][0]["raw_status"], "supported")
        self.assertEqual(seen[0]["retrieval+verify"]["claims"][0]["evidence_ids"], [])
        self.assertNotIn(TEXT[C], "".join(fake.prompts[:2]))       # not retrieved, never sent in the first event
        self.assertEqual(seen[3]["retrieval"]["available_source_ids"], [B])
        for p in fake.prompts[-3:]:
            self.assertNotIn(TEXT[C], p)                            # revoked in e4, never comes back

    def test_check_contract(self):
        ids = [A, B]
        ok = dict(claim_id="x", status="insufficient", evidence=[], counter=[], related=[A], note="")
        self.assertEqual(validate_check(dict(claims=[ok]), ids, ["x"])["x"]["related"], [A])
        for bad in (dict(ok, evidence=[dict(id=A, cue="c")]), dict(ok, status="supported"), dict(ok, related=[C])):
            with self.assertRaises(LedgerError):
                validate_check(dict(claims=[bad]), ids, ["x"])

    def test_contract_error_gets_one_named_retry(self):
        from .v4_check import Checker
        rows = [dict(id=A, kind="text", text="t", message="m1", sender="B", created=1, updated=1)]
        bad = dict(claim_id="x", note="n", status="contradicted", evidence=[], counter=[], related=[])
        good = dict(bad, status="insufficient")
        replies, stages = [dict(claims=[bad]), dict(claims=[good])], []

        def call(stage, round_no, prompt, *rest):
            stages.append((stage, "sai hợp đồng" in prompt))
            return replies.pop(0)
        out = Checker(rows, None, call, None).check([dict(claim_id="x", statement="s")], {}, [A], "check", 0, True)
        self.assertEqual(out["x"]["status"], "insufficient")
        self.assertEqual(stages, [("check", False), ("check_retry", True)])
        replies[:] = [dict(claims=[bad]), dict(claims=[bad])]
        with self.assertRaises(LedgerError):
            Checker(rows, None, call, None).check([dict(claim_id="x", statement="s")], {}, [A], "check", 0, True)

    def test_replay_matches_bytes_and_prompt(self):
        import tempfile, os
        path = os.path.join(tempfile.mkdtemp(), "calls.jsonl")
        rec = Recorder(Fake(), path)
        schema = dict(required=["targets"])
        img = {"m1.v1.f1": dict(data=b"x", mime="image/png")}
        self.assertEqual(rec("p", img, schema, nullcontext)["targets"], [])
        replay = Replay(path)
        self.assertEqual(replay.kind, "replay")
        self.assertEqual(replay("p", img, schema, nullcontext)["targets"], [])
        with self.assertRaises(LookupError):
            replay("p", {"m1.v1.f1": dict(data=b"y", mime="image/png")}, schema, nullcontext)
        first = Path(path).read_text().splitlines()[0]
        self.assertEqual(json.loads(first)["value"], dict(query="", targets=[]))


class Components(unittest.TestCase):
    """Image reading and pair probes: neutral prompts, scorer row format, abstain and error kept apart."""

    def test_prompts_hide_paths_and_rows_match_scorer(self):
        import tempfile
        from experiments.study_8144.score_components import evaluate
        from .v4_components import run
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "images").mkdir()
            for sid in ("s-i1.v1", "s-i2.v1"):
                (root / "images" / f"{sid}.png").write_bytes(b"png-" + sid.encode())
            (root / "image-inputs.jsonl").write_text("".join(json.dumps(dict(case_id="c", source_id=s, asset="images/x.png"))
                                                             + "\n" for s in ("s-i1.v1", "s-i2.v1")))
            (root / "link-inputs.jsonl").write_text(json.dumps(dict(case_id="c", image_id="s-i1.v1", text_id="s-t.v1")) + "\n")
            (root / "inputs.jsonl").write_text(json.dumps(dict(case_id="c", sources={
                "s-t.v1": dict(kind="text", text="ADVISORY 3", original_url="https://example.invalid/a.shtml")})) + "\n")
            seen = []

            def fake(prompt, images, schema, guard):
                seen.append((prompt, sorted(images)))
                if "legible" in schema["required"]:
                    if "s-i2.v1" in images:
                        raise ValueError("incomplete output")
                    return dict(advisory=3, wind=50, unit=" MPH", legible=True)
                return dict(same_issuance=True, order="same", decidable=False)

            image_rows, trace = run("image", root, fake)
            link_rows, _ = run("link", root, fake)
            self.assertEqual([r.get("state") for r in image_rows + link_rows], [None, "error", "abstained"])
            self.assertFalse(trace[0]["error"])
            self.assertTrue(trace[1]["error"].startswith("ValueError"))
            for prompt, _ in seen:
                for leak in ("images/", ".png", "example.invalid", "expected"):
                    self.assertNotIn(leak, prompt)
            self.assertEqual(seen[-1][1], ["s-i1.v1"])
            gold = [dict(case_id="c", source_id="s-i1.v1", expected=dict(advisory=3, wind=50, unit="mph")),
                    dict(case_id="c", source_id="s-i2.v1", expected=dict(advisory=5, wind=65, unit="mph"))]
            report = evaluate("image", gold, image_rows)
            self.assertEqual(dict(report["outcomes"]), {"correct": 1, "error": 1})
