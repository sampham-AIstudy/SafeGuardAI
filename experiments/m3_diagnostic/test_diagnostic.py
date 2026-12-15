"""Kiểm bộ chạy chẩn đoán M3 không dùng mạng, trọng số hay khóa dịch vụ."""

from collections import Counter
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from experiments.m3.adapters import ServiceError
from experiments.m3_diagnostic import runner, score
from experiments.m3_diagnostic.runner import (
    LABEL_FILE, LIMITS, METHODS, PACKAGE, ClefCoverage, Runner, build_messages, check_answer, clef_payload,
    clef_scores, load_package, plan, read_jsonl, select_image, simulated_backends,
)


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


@unittest.skipUnless((SOURCE / "manifest.local.json").is_file(), "Thiếu gói cục bộ input-v2.")
class DiagnosticChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        # Bản sao không có tệp đáp án: bộ chạy phải chạy được mà không đọc nhãn.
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
        with self.assertRaisesRegex(ValueError, "Sai băm ảnh"):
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
                self.assertNotIn(token, text, f"{call['key']} lộ {token}")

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
        with self.assertRaises(ServiceError):
            client({}, 0)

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


if __name__ == "__main__":
    unittest.main()
