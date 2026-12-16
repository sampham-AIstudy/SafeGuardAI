"""Tests for the M3 diagnostic runner without network, weights or service keys.

DiagnosticChecks reads a temporary copy of the local input package when it exists. GuardedCallPaths uses
synthetic fixtures only. Prompt fragments and score labels in assertions are research data, kept as is.
"""

import ast
from collections import Counter
from contextlib import ExitStack, nullcontext
from io import BytesIO
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from experiments.m3.adapters import ServiceError
from experiments.m3_diagnostic import local_controls, runner, score
from experiments.m3_diagnostic.runner import (
    LABEL_FILE, LIMITS, METHODS, PACKAGE, ClefCoverage, Runner, build_messages, check_answer, clef_payload,
    clef_scores, load_package, plan, read_jsonl, select_image, simulated_backends,
)
from experiments.m4 import run_guard


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / PACKAGE


def counting(backends):
    calls = Counter()

    def wrap(name, function):
        def call(*args):
            calls[name] += 1
            return function(*args)
        return call
    return {name: wrap(name, function) for name, function in backends.items()}, calls


GUARD_LIMITS = {"seconds": 600, "requests": 100, "cost_usd": 0.0, "call_seconds": 60, "call_cost_usd": 0.0}


def fake_guard(tmp, limits=GUARD_LIMITS, name="run", **options):
    """A run guard on a temporary directory and its own temporary stop file. Never the shared .local one."""
    return run_guard.Guard(Path(tmp) / name, limits, Path(tmp) / "fixture.STOP", **options)


@unittest.skipUnless((SOURCE / "manifest.local.json").is_file(), "Local input-v2 package missing.")
class DiagnosticChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        # Copy without the answer key: the runner must work without reading labels.
        cls.package_dir = Path(cls.temp.name) / "package"
        shutil.copytree(SOURCE, cls.package_dir, ignore=shutil.ignore_patterns(LABEL_FILE))
        cls.package = load_package(cls.package_dir)
        cls.labels = read_jsonl(SOURCE / LABEL_FILE)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def out(self, name):
        return Path(self.temp.name) / name

    def run_sim(self, name, backends=None, **options):
        return Runner(self.out(name), self.package, backends or simulated_backends(), simulated=True, **options).run()

    def test_package_hashes_are_checked(self):
        broken = self.out("broken")
        shutil.copytree(self.package_dir, broken)
        image = broken / "images/V01-i2.png"
        image.write_bytes(image.read_bytes()[:-1] + b"\0")
        with self.assertRaisesRegex(ValueError, "Wrong image hash"):
            load_package(broken)

    def test_plan_matches_protocol_table(self):
        calls = plan(self.package)
        self.assertEqual(Counter(call["backend"] for call in calls), Counter(LIMITS))
        self.assertEqual(sum(LIMITS.values()), 80)
        text_first = {call["cases"][0] + "+" + call["cases"][1] for call in calls
                      if call["family"] == "text" and call["step"] == 1}
        self.assertEqual(text_first, {"T01+T02", "T03+T04"})
        families = Counter((call["backend"], call["family"]) for call in calls)
        self.assertEqual(families[("omni", "text")], 12)
        self.assertEqual(families[("omni", "image")], 16)
        self.assertEqual(families[("omni", "rank")], 12)
        all_three = [call for call in calls if call["step"] == "all"]
        self.assertTrue(all(len(call["sources"]) == 3 for call in all_three))

    def test_requests_carry_no_labels_paths_or_case_ids(self):
        forbidden = ["T01", "T02", "T03", "T04", "V01", "V02", "V03", "V04", "images/", ".png", "task_",
                     "exp2D", "E6-", "phan-chung", "ngoai-le", "benchmark", "evidence_sets", "coordinates",
                     "view_axes", "step"]
        for row in self.labels:
            if row.get("source_case"):
                forbidden.append(row["source_case"])
        prior = runner.prior_of(None)
        for call in plan(self.package):
            if call["backend"] == "clef":
                text = json.dumps(runner.sanitize_clef(clef_payload(call["question"], b"\x89PNG")), ensure_ascii=False)
            else:
                sources = call["sources"] or call["candidates"][:1]
                messages = build_messages(call["family"], call["method"], call["axes"], call["question"], sources,
                                          self.package["images"], prior if call.get("prior_from") else None)
                images = [item for item in messages[1]["content"] if item["type"] == "image"]
                self.assertEqual(len(images), sum(source["kind"] == "image" for source in sources))
                self.assertLessEqual(len(images), 3)
                text = json.dumps(runner.sanitize(messages), ensure_ascii=False)
            for token in forbidden:
                self.assertNotIn(token, text, f"{call['key']} leaks {token}")

    def test_methods_differ_by_one_sentence_and_rank_asks_only_its_axes(self):
        direct = runner.system_prompt("image", "direct", ["X", "Y", "Z"])
        hypothesis = runner.system_prompt("image", "hypothesis", ["X", "Y", "Z"])
        self.assertEqual(direct.replace(METHODS["direct"], METHODS["hypothesis"]), hypothesis)
        rank = runner.system_prompt("rank", "hypothesis", ["X", "Z"])
        self.assertIn('{"X":"+|-|0|?","Z":"+|-|0|?"}', rank)
        self.assertNotIn('"Y":', rank)

    def test_three_images_keep_release_order(self):
        call = next(call for call in plan(self.package) if call["step"] == "all")
        messages = build_messages("rank", "hypothesis", call["axes"], call["question"], call["sources"],
                                  self.package["images"])
        record = runner.sanitize(messages)[1]["content"]
        order = [json.loads(item["text"].rsplit("Nguồn: ", 1)[1])["id"] for item in record if item["type"] == "text"]
        hashes = [item["sha256"] for item in record if item["type"] == "image"]
        self.assertEqual(order, ["I1", "I2", "I3"])
        expected = [runner.digest(self.package["images"][source["path"]]) for source in call["sources"]]
        self.assertEqual(hashes, expected)

    def test_full_simulated_run_traces_every_request_once(self):
        backends, sent = counting(simulated_backends())
        summary = self.run_sim("full", backends)
        rows = read_jsonl(self.out("full") / "trace.jsonl")
        self.assertEqual(len(rows), 80)
        self.assertEqual(len({row["key"] for row in rows}), 80)
        reused = [row for row in rows if row["status"] == "reused"]
        self.assertEqual(sum(sent.values()) + len(reused), 80)
        for row in reused:
            self.assertEqual(row["selection"]["chosen"], "I3")
            self.assertEqual(row["answer"], next(r for r in rows if r["key"] == row["reused_from"])["answer"])
        steps = {row["key"]: row for row in rows}
        two = steps["omni|text|direct|T02|2"]
        self.assertEqual(two["prior"], runner.prior_of(steps["omni|text|direct|T01+T02|1"]["answer"]))
        self.assertEqual(steps["qwen3_vl_4b|image|hypothesis|V03|2"]["prior"]["state"],
                         steps["qwen3_vl_4b|image|hypothesis|V03|1"]["answer"]["state"])
        self.assertEqual(summary["backends"]["clef"]["sent"], 12)
        manifest = json.loads((self.out("full") / "manifest.json").read_text())
        self.assertIn("experiments/m3_diagnostic/runner.py", manifest["code"])
        self.assertNotIn(LABEL_FILE, json.dumps(manifest))

    def test_first_step_error_passes_empty_prior_and_is_reported(self):
        backends = simulated_backends()
        normal = backends["qwen3_4b"]

        def first_fails(messages, remaining):
            if "Nhận định trước" not in messages[1]["content"][0]["text"]:
                return {"raw": "không phải JSON", "usage": {}}
            return normal(messages, remaining)
        backends["qwen3_4b"] = first_fails
        self.run_sim("prior", backends, only=["qwen3_4b"])
        rows = {row["key"]: row for row in read_jsonl(self.out("prior") / "trace.jsonl")}
        self.assertEqual(rows["qwen3_4b|text|direct|T03+T04|1"]["status"], "format_error")
        second = rows["qwen3_4b|text|direct|T04|2"]
        self.assertEqual(second["prior_status"], "format_error")
        self.assertEqual(second["prior"], {"assessment": "", "state": None, "support": [], "counter": []})
        self.assertEqual(second["status"], "ok")

    def test_generation_cap_is_a_model_error_with_raw_kept(self):
        self.run_sim("cap", simulated_backends({"qwen3_vl_4b": "cap"}), only=["qwen3_vl_4b"])
        rows = read_jsonl(self.out("cap") / "trace.jsonl")
        self.assertTrue(all(row["status"] == "model_error" and row["raw"].startswith("<think>") for row in rows))

    def test_two_service_errors_stop_backend_without_retry(self):
        backends, sent = counting(simulated_backends({"omni": "service"}))
        summary = self.run_sim("service", backends, only=["omni"])
        self.assertEqual(sent["omni"], 2)
        self.assertEqual(summary["backends"]["omni"]["status"]["service_error"], 2)
        self.assertEqual(sent["clef"], 0)

    def test_call_limit_and_phase_ceiling(self):
        with self.assertRaises(ValueError):
            Runner(self.out("bad"), self.package, simulated_backends(), simulated=True,
                   phase_seconds={"omni": runner.PHASE_SECONDS["omni"] + 1})
        backends, sent = counting(simulated_backends())
        limited = Runner(self.out("limit"), self.package, backends, simulated=True, only=["qwen3_4b"])
        with patch.dict(runner.LIMITS, {"qwen3_4b": 5}):
            limited.run()
        self.assertEqual(sent["qwen3_4b"], 5)
        backends, sent = counting(simulated_backends())
        with patch.object(runner, "monotonic", side_effect=[0, 0] + [10_000] * 400):
            self.run_sim("time", backends, only=["qwen3_vl_4b"], phase_seconds={"qwen3_vl_4b": 60})
        self.assertLessEqual(sent["qwen3_vl_4b"], 1)

    def test_resume_never_resends_and_waits_for_clef(self):
        backends, sent = counting(simulated_backends())
        self.run_sim("resume", backends, only=["omni"])
        rows = read_jsonl(self.out("resume") / "trace.jsonl")
        waiting = [row for row in rows if row["step"] == "clef"]
        self.assertTrue(all(row["status"] == "skipped" for row in waiting))
        first = sent["omni"]
        Runner(self.out("resume"), self.package, backends, simulated=True, resume=True).run()
        self.assertEqual(sent["clef"], 12)
        self.assertEqual(sent["omni"] - first, sum(1 for row in waiting) - Counter(
            row["status"] for row in read_jsonl(self.out("resume") / "trace.jsonl") if row["step"] == "clef"
        )["reused"])
        final = {}
        for row in read_jsonl(self.out("resume") / "trace.jsonl"):
            final[row["key"]] = row
        self.assertFalse([key for key, row in final.items() if row["status"] == "skipped"])
        manifest = json.loads((self.out("resume") / "manifest.json").read_text())
        self.assertEqual(len(manifest["runs"]), 2)

    def test_selection_rule(self):
        order = ["I1", "I2", "I3"]
        scores = {"I1": {"full": .5, "partial": .4, "unrelated": .1},
                  "I2": {"full": .5, "partial": .2, "unrelated": .3},
                  "I3": {"full": .3, "partial": .6, "unrelated": .1}}
        self.assertEqual(select_image(order, scores), ("I2", "tie_newer"))
        scores["I1"]["full"] = .55
        self.assertEqual(select_image(order, scores), ("I1", "clef"))
        self.assertEqual(select_image(order, {"I3": scores["I3"]}), ("I3", "fallback_latest"))

    def test_answer_contract(self):
        text = {"assessment": "a", "state": "review", "support": ["O06"], "counter": [], "missing": "",
                "action": "warn"}
        self.assertEqual(check_answer(text, "text", [])["support"], [{"id": "O06", "detail": ""}])
        with self.assertRaises(ValueError):
            check_answer({**text, "action": "notify"}, "text", [])
        image = {**text, "state": {"X": "+", "Z": "0"}, "action": None}
        self.assertEqual(check_answer(image, "rank", ["X", "Z"])["state"], {"X": "+", "Z": "0"})
        for bad in ({**image, "state": {"X": "+", "Y": "?", "Z": "0"}}, {**image, "action": "warn"},
                    {**image, "state": {"X": "left", "Z": "0"}}):
            with self.assertRaises(ValueError):
                check_answer(bad, "rank", ["X", "Z"])

    def test_clef_contract_and_time_guard(self):
        good = {"success": True, "result": {"usage": {"input_tokens": 900}, "answers": {"coverage": {
            "type": "choice", "choice": "full", "probabilities": {"full": .7, "partial": .2, "unrelated": .1}}}}}
        self.assertEqual(clef_scores(good)["input_tokens"], 900)
        bad = json.loads(json.dumps(good))
        bad["result"]["answers"]["coverage"]["probabilities"]["full"] = .9
        with self.assertRaises(ServiceError):
            clef_scores(bad)
        client = ClefCoverage("a" * 32, "token")
        client.opener = Mock()
        with self.assertRaises(run_guard.Refused):  # no open guard: refuse before building a request
            client({}, 60)
        with TemporaryDirectory() as tmp, fake_guard(tmp) as guard:
            guard.before_send("clef-key")
            with self.assertRaises(ServiceError):
                client({}, 0)
            guard.after_result(None, service_error=True)
        client.opener.open.assert_not_called()

    def test_estimate_stays_within_time_caps(self):
        for engine in ("vllm", "hf"):
            result = runner.estimate(plan(self.package), engine=engine)
            for backend in ("omni", "qwen3_4b", "qwen3_vl_4b"):
                self.assertLessEqual(result[backend]["expected_usd"], result[backend]["cap_usd"])
            self.assertEqual(result["clef"]["calls"], 12)
            self.assertLessEqual(result["clef"]["cap_neurons"], 10_000)

    def test_missing_is_not_a_transition(self):
        for first, second in (("+", None), (None, "-"), (None, None)):
            self.assertEqual(score.transition(first, second, "+", "-"), "thiếu đầu ra")
        self.assertEqual(score.transition("+", "+", "+", "-"), "đảo kết luận đúng")
        self.assertEqual(score.transition("?", "-", "?", "-"), "giữ đúng")

    def test_scoring_is_blind_and_uses_local_labels(self):
        self.run_sim("score")
        out = self.out("score")
        count = score.blind_export(read_jsonl(out / "trace.jsonl"), out, 3)
        self.assertEqual(count, 68)
        blind = (out / "blind.jsonl").read_text()
        for token in ("omni", "qwen", "direct", "hypothesis", "Qwen", "clef|"):
            self.assertNotIn(token, blind)
        key = json.loads((out / "blind-key.local.json").read_text())
        self.assertEqual(len(key), 68)
        result = score.score(out, SOURCE)
        self.assertEqual(len(result["text"]), 32)
        for name, counts in result["contrasts"].items():
            if name.startswith("text|"):
                self.assertEqual(sum(counts.values()), 6)
        self.assertEqual(len(result["text_pairs"]), 8)
        self.assertEqual(len(result["image"]), 32)
        self.assertEqual(len(result["image_trajectories"]), 16)
        self.assertIn("rank|clef so với ảnh mới nhất", result["contrasts"])
        one = result["text"]["omni|direct|T01|1"]
        self.assertTrue(one["state_ok"])


# ---------------------------------------------------------------- guarded call paths, fake fixtures only

SOURCES = [{"id": "S1", "kind": "text", "source_id": "fixture", "text": "Fixture source text."}]
FAKE_PACKAGE = {  # minimal synthetic package for plan(): one text conversation, no images, no ranking
    "path": "fixture", "manifest_sha256": "0" * 64, "files": {}, "images": {},
    "rows": {"text": [{"case": "F01", "step": 1, "question": "Fixture question?", "sources": SOURCES},
                      {"case": "F01", "step": 2, "question": "Fixture question?", "sources": SOURCES}],
             "image": [], "rank": []},
}
FAKE_ANSWER = ('<think>fixture</think>{"assessment": "fixture", "state": "insufficient", "support": [], '
               '"counter": [], "missing": [], "action": "ask"}')


class FakeServer:
    """Stands in for the llama.cpp process and its loopback HTTP API. Nothing is launched or sent."""

    def __init__(self, on_health=None):
        self.launched, self.chat, self.on_health = [], [], on_health or (lambda: None)

    def popen(self, real):
        def start(args, *rest, **options):
            if str(args[0]) != str(local_controls.RUNTIME):
                return real(args, *rest, **options)  # e.g. git rev-parse in the manifest
            self.launched.append(args)
            return Mock(pid=2 ** 22 + 7, args=args, poll=Mock(return_value=None), wait=Mock(return_value=0))
        return start

    def open(self, request, timeout):
        if request.full_url.endswith("/health"):
            self.on_health()
            body = {"status": "ok"}
        else:
            self.chat.append(request.full_url)
            body = {"choices": [{"finish_reason": "stop", "message": {"content": FAKE_ANSWER}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5}}
        return nullcontext(BytesIO(json.dumps(body).encode()))


class GuardedCallPaths(unittest.TestCase):
    """#7701: every M3 path to a model or service passes the run guard. Fake fixtures only."""

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.stop = self.root / "fixture.STOP"

    def serve(self, server):
        stack = ExitStack()
        stack.enter_context(patch.object(local_controls.subprocess, "Popen",
                                         server.popen(local_controls.subprocess.Popen)))
        stack.enter_context(patch.object(local_controls, "OPENER", Mock(open=server.open)))
        return stack

    def engine_backends(self, engine):
        return {"qwen3_4b": lambda messages, remaining: engine.generate("text", messages, remaining)}

    def run_local(self, server, limits=GUARD_LIMITS, name="run", resume=False, **options):
        out = self.root / name
        with self.serve(server), fake_guard(self.tmp.name, limits, name, resume=resume, **options) as guard:
            engine = local_controls.LocalEngine(out)
            try:
                return Runner(out, FAKE_PACKAGE, self.engine_backends(engine), simulated=True,
                              only=["qwen3_4b"], resume=resume, guard=guard).run(), guard.summary()
            finally:
                engine.close()

    def ledger(self, name="run"):
        return json.loads((self.root / name / "guard.json").read_text())

    def test_direct_engine_calls_refuse_without_guard(self):
        server = FakeServer()
        messages = build_messages("text", "direct", [], "Fixture question?", SOURCES, {})
        with self.serve(server):
            engine = local_controls.LocalEngine(self.root)
            for call in (lambda: engine.generate("text", messages, 60), lambda: engine.start("text"),
                         lambda: engine.api("/v1/chat/completions", {}), lambda: engine.api("/props")):
                with self.assertRaisesRegex(run_guard.Refused, "No run guard is active"):
                    call()
        self.assertEqual((server.launched, server.chat), ([], []))

    def test_guard_without_reservation_refuses_load_and_send(self):
        server = FakeServer()
        messages = build_messages("text", "direct", [], "Fixture question?", SOURCES, {})
        with self.serve(server), fake_guard(self.tmp.name):
            engine = local_controls.LocalEngine(self.root / "run")
            with self.assertRaisesRegex(run_guard.Refused, "without a reservation"):
                engine.generate("text", messages, 60)
        self.assertEqual((server.launched, server.chat), ([], []))

    def test_runner_reserves_and_settles_each_request(self):
        server = FakeServer()
        summary, guard = self.run_local(server)
        rows = read_jsonl(self.root / "run" / "trace.jsonl")
        self.assertEqual([row["status"] for row in rows], ["ok"] * 4)
        self.assertEqual((len(server.launched), len(server.chat)), (1, 4))
        self.assertEqual((guard["sent"], guard["unrecorded"]), (4, 0))
        state = self.ledger()
        self.assertIsNone(state["in_flight"])
        self.assertEqual(state["runs"][-1]["children"][0]["cmd"], str(local_controls.RUNTIME))
        self.assertFalse(self.stop.exists())

    def test_stop_written_during_model_load_sends_nothing(self):
        server = FakeServer(on_health=lambda: run_guard.write_stop(self.stop, "fixture stop during load"))
        with self.assertRaises(run_guard.Stopped):
            self.run_local(server)
        self.assertEqual((len(server.launched), server.chat), (1, []))
        state = self.ledger()
        self.assertEqual((state["sent"], state["unrecorded"], state["in_flight"]), (0, [], None))
        self.assertFalse((self.root / "run" / "trace.jsonl").read_text().strip())

    def test_deadline_during_model_load_skips_without_sending(self):
        now = [0.0]
        server = FakeServer(on_health=lambda: now.__setitem__(0, now[0] + 1000))
        summary, guard = self.run_local(server, clock=lambda: now[0])
        rows = read_jsonl(self.root / "run" / "trace.jsonl")
        self.assertEqual(server.chat, [])
        self.assertEqual(guard["sent"], 0)
        self.assertEqual(rows[0]["status"], "skipped")
        self.assertIn("nothing was sent", rows[0]["error"])
        self.assertNotIn("sent_at", rows[0])
        self.assertEqual(summary["backends"]["qwen3_4b"]["sent"], 0)

    def test_request_cap_spans_resumes_and_limits_stay_fixed(self):
        limits = {**GUARD_LIMITS, "requests": 2}
        server = FakeServer()
        summary, guard = self.run_local(server, limits)
        self.assertEqual((len(server.chat), guard["sent"]), (2, 2))
        rows = read_jsonl(self.root / "run" / "trace.jsonl")
        self.assertEqual([row["status"] for row in rows], ["ok", "ok", "skipped", "skipped"])
        self.assertIn("request cap", rows[2]["error"])  # rows[3] waits for rows[2], its first step
        with self.assertRaisesRegex(run_guard.Refused, "request cap"):
            self.run_local(server, limits, resume=True)
        with self.assertRaisesRegex(run_guard.Refused, "Limits differ"):
            self.run_local(server, GUARD_LIMITS, resume=True)
        with self.assertRaisesRegex(run_guard.Refused, "already has progress"):
            self.run_local(server, limits)
        self.assertEqual(len(server.chat), 2)

    def test_unrecorded_request_is_charged_stops_and_is_never_resent(self):
        server = FakeServer()
        with patch.object(runner, "check_answer", side_effect=KeyError("fixture crash after the response")):
            with self.assertRaises(KeyError):
                self.run_local(server)
        self.assertEqual(len(server.chat), 1)
        state = self.ledger()
        self.assertEqual((state["sent"], len(state["unrecorded"])), (1, 1))
        self.assertTrue(self.stop.exists())
        lost = state["unrecorded"][0]["key"]
        run_guard.clear(self.stop, run_guard.stop_id(self.stop), "fixture clearance")
        server.chat.clear()
        summary, guard = self.run_local(server, resume=True)
        rows = read_jsonl(self.root / "run" / "trace.jsonl")
        self.assertEqual(len(server.chat), 2)  # the lost key and its dependent second step are not sent
        self.assertEqual([row["status"] for row in rows if row["key"] == lost], ["skipped"])
        self.assertIn("Not resending", next(row["error"] for row in rows if row["key"] == lost))
        self.assertEqual(guard["sent"], 3)

    def test_existing_stop_refuses_before_any_output(self):
        run_guard.write_stop(self.stop, "fixture stop")
        server = FakeServer()
        with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
            self.run_local(server)
        self.assertFalse((self.root / "run").exists())
        self.assertEqual((server.launched, server.chat), ([], []))

    def test_deadline_before_model_load_never_starts_the_server(self):
        """The check in generate itself, with start and api replaced: an expired budget loads nothing."""
        now, started, sent = [0.0], [], []

        class Recording(local_controls.LocalEngine):
            def start(self, kind):
                started.append(kind)
                return 1

            def api(self, *args, **options):
                sent.append(args)
                return {}

        messages = build_messages("text", "direct", [], "Fixture question?", SOURCES, {})
        with fake_guard(self.tmp.name, clock=lambda: now[0]) as guard:
            guard.before_send("fixture-key")
            now[0] += GUARD_LIMITS["seconds"]
            with self.assertRaisesRegex(run_guard.Exhausted, "nothing was sent"):
                Recording(self.root / "run").generate("text", messages, 60)
            self.assertEqual(guard.summary()["sent"], 0)
        self.assertEqual((started, sent), ([], []))

    def test_local_controls_main_runs_inside_the_guard(self):
        server = FakeServer()
        out = self.root / "main-run"
        runtime = {"controls": {name: {"revision": "fixture"} for name in local_controls.CONTROLS}}
        argv = ["local_controls", str(out), "--stop-file", str(self.stop)]
        with self.serve(server), patch.object(runner, "load_package", return_value=FAKE_PACKAGE), \
                patch.object(local_controls, "setup_manifest", return_value=runtime), patch("sys.argv", argv), \
                patch("sys.stdout"):
            local_controls.main()
        state = json.loads((out / "guard.json").read_text())
        self.assertEqual((state["limits"], state["sent"], state["in_flight"]), (local_controls.limits(), 4, None))
        self.assertEqual(json.loads((out / "summary.json").read_text())["guard"]["sent"], 4)
        self.assertEqual(len(server.chat), 4)
        run_guard.write_stop(self.stop, "fixture stop")
        with self.serve(server), patch.object(runner, "load_package", return_value=FAKE_PACKAGE), \
                patch.object(local_controls, "setup_manifest", return_value=runtime), \
                patch("sys.argv", argv[:1] + [str(self.root / "main-other"), *argv[2:]]), patch("sys.stderr"):
            with self.assertRaises(SystemExit) as stopped:
                local_controls.main()
        self.assertEqual(stopped.exception.code, run_guard.Refused.exit_code)
        self.assertFalse((self.root / "main-other").exists())
        self.assertEqual((len(server.launched), len(server.chat)), (1, 4))

    def test_local_controls_limits_come_from_the_protocol(self):
        self.assertEqual(local_controls.limits(), {"seconds": 3600, "requests": 28, "cost_usd": 0.0,
                                                   "call_seconds": 150, "call_cost_usd": 0.0})
        self.assertEqual(local_controls.STOP_FILE, Path(".local/m4/dere.STOP"))

    def test_service_clients_refuse_without_guard_before_sending(self):
        client = ClefCoverage("a" * 32, "token")
        client.opener = Mock()
        with self.assertRaisesRegex(run_guard.Refused, "No run guard is active"):
            client(clef_payload("Fixture question?", b"\x89PNG fixture"), 60)
        client.opener.open.assert_not_called()

    def test_one_reservation_allows_exactly_one_request(self):
        """#7738: one before_send let two generate calls through. The send check uses the reservation up."""
        server = FakeServer()
        messages = build_messages("text", "direct", [], "Fixture question?", SOURCES, {})
        with self.serve(server), fake_guard(self.tmp.name) as guard:
            engine = local_controls.LocalEngine(self.root / "run")
            guard.before_send("first")
            engine.generate("text", messages, 60)
            for again in (lambda: engine.generate("text", messages, 60),
                          lambda: engine.api("/v1/chat/completions", {})):
                with self.assertRaisesRegex(run_guard.Refused, "already used"):
                    again()
            guard.after_result(None)
            engine.close()
        self.assertEqual((len(server.launched), len(server.chat)), (1, 1))
        self.assertEqual(self.ledger()["sent"], 1)

    def test_second_reservation_is_refused_while_one_is_pending(self):
        """#7738: a second before_send overwrote the pending key, which could then be resent."""
        with fake_guard(self.tmp.name, {**GUARD_LIMITS, "requests": 5}) as guard:
            guard.before_send("first")
            run_guard.checkpoint(send=True)
            with self.assertRaisesRegex(run_guard.Refused, "first is still reserved"):
                guard.before_send("next")
            self.assertEqual((guard.state["in_flight"]["key"], guard.state["sent"]), ("first", 1))
            guard.after_result(None)
            guard.before_send("next")
            guard.after_result(None)
        self.assertEqual(self.ledger()["sent"], 2)

    def test_stop_while_the_request_is_built_sends_nothing(self):
        """#7738: the last check runs after the request object is built, right before it is opened."""
        server = FakeServer()
        messages = build_messages("text", "direct", [], "Fixture question?", SOURCES, {})
        real_request = local_controls.Request

        def build(*args, **kwargs):
            request = real_request(*args, **kwargs)
            if request.data is not None:
                run_guard.write_stop(self.stop, "fixture stop while the request is built")
            return request

        with self.serve(server), patch.object(local_controls, "Request", side_effect=build):
            with self.assertRaises(run_guard.Stopped):
                with fake_guard(self.tmp.name) as guard:
                    engine = local_controls.LocalEngine(self.root / "run")
                    guard.before_send("first")
                    try:
                        engine.generate("text", messages, 60)
                    finally:
                        engine.close()
        self.assertEqual((len(server.launched), server.chat), (1, []))
        self.assertEqual(self.ledger()["sent"], 0)

    def test_stop_while_closing_the_old_model_never_starts_the_new_one(self):
        """#7743: switching models closes the old server first; a stop written meanwhile blocks Popen."""
        server = FakeServer()
        messages = build_messages("text", "direct", [], "Fixture question?", SOURCES, {})
        old = Mock(poll=Mock(return_value=None),
                   wait=Mock(side_effect=lambda **_: run_guard.write_stop(self.stop, "fixture stop during close")))
        with self.serve(server):
            with self.assertRaises(run_guard.Stopped):
                with fake_guard(self.tmp.name) as guard:
                    engine = local_controls.LocalEngine(self.root / "run")
                    engine.kind, engine.process = "vision", old
                    guard.before_send("first")
                    engine.generate("text", messages, 60)
        old.terminate.assert_called_once()
        self.assertEqual((server.launched, server.chat), ([], []))
        self.assertEqual(self.ledger()["sent"], 0)

    def test_clef_coverage_checks_right_before_open_and_sends_once_per_reservation(self):
        payload = clef_payload("Fixture question?", b"\x89PNG fixture")
        body = {"success": True, "result": {"answers": {}}}
        client = ClefCoverage("a" * 32, "token")
        client.opener = Mock(open=Mock(side_effect=lambda *a, **k: nullcontext(BytesIO(json.dumps(body).encode()))))
        with fake_guard(self.tmp.name, name="reuse") as guard:
            guard.before_send("clef-1")
            try:
                client(payload, 60)
            except ServiceError:
                pass  # the fixture body is not a valid Clef answer; it was still sent once
            with self.assertRaisesRegex(run_guard.Refused, "already used"):
                client(payload, 60)
            guard.after_result(None, service_error=True)
        self.assertEqual(client.opener.open.call_count, 1)
        client.opener.open.reset_mock()
        real_request = runner.Request

        def build(*args, **kwargs):
            request = real_request(*args, **kwargs)
            run_guard.write_stop(self.stop, "fixture stop while the request is built")
            return request

        with patch.object(runner, "Request", side_effect=build), self.assertRaises(run_guard.Stopped):
            with fake_guard(self.tmp.name, name="encode") as guard:
                guard.before_send("clef-1")
                client(payload, 60)
        client.opener.open.assert_not_called()
        self.assertEqual(self.ledger("encode")["sent"], 0)

    def test_modal_cache_needs_an_unused_reservation_and_no_stop(self):
        """#7738: cache() reached spawn with an open guard but no reservation, or right after a stop."""
        for path, handle in ((ROOT / "experiments/m3/modal_app.py", "download"),
                             (ROOT / "experiments/m3_diagnostic/modal_app.py", "download_controls")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            tree.body = [node for node in tree.body if getattr(node, "name", None) == "cache"]
            tree.body[0].decorator_list = []
            spawned = []
            namespace = {handle: Mock(spawn=Mock(side_effect=lambda: spawned.append(1) or Mock())),
                         "CPU_TIMEOUT": 1, "print": lambda *_: None}
            exec(compile(tree, str(path), "exec"), namespace)
            for case in ("inactive", "no-slot", "stopped", "used"):
                name = f"{path.parent.name}-{case}"
                try:
                    with (nullcontext() if case == "inactive" else fake_guard(self.tmp.name, name=name)) as guard:
                        if case == "stopped":
                            guard.before_send("download")
                            run_guard.write_stop(self.stop, "fixture stop")
                        if case == "used":
                            guard.before_send("download")
                            run_guard.checkpoint(send=True)
                        namespace["cache"]()
                except (run_guard.Refused, run_guard.Stopped, run_guard.Exhausted):
                    pass
                if self.stop.exists():
                    self.stop.unlink()
                self.assertEqual(spawned, [], f"{path.name} {case}")
            with fake_guard(self.tmp.name, name=f"{path.parent.name}-positive") as guard:
                guard.before_send("download")
                namespace["cache"]()
                guard.after_result(None)
            self.assertEqual(spawned, [1], path.name)

    def test_modal_entry_points_gate_before_any_spawn(self):
        """modal is not installed here, so check the source order: gate first, then credentials and spawn."""
        for path, functions in ((ROOT / "experiments/m3_diagnostic/modal_app.py", ("main", "cache", "call")),
                                (ROOT / "experiments/m3/modal_app.py", ("main", "cache", "omni"))):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            found = {node.name: node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
            for name in functions:
                source = ast.unparse(found[name])
                gate = min(source.find(text) for text in ("run_guard.require_active()", "run_guard.checkpoint(")
                           if text in source)
                for later in (".spawn(", "os.environ", "Runner(", "run_cross("):
                    if later in source:
                        self.assertLess(gate, source.find(later), f"{path.name}:{name} {later}")
                if name != "main":  # direct spawns must use up a reservation, not only find a guard
                    self.assertIn("run_guard.checkpoint(send=True)", source, f"{path.name}:{name}")
                    self.assertLess(source.find("run_guard.checkpoint(send=True)"), source.find(".spawn("))


if __name__ == "__main__":
    unittest.main()
