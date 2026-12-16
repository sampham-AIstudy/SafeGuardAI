"""Kiểm thử thăm dò DeReLab. Chạy: python3 -B -m unittest experiments.m4.dere_test"""

import argparse
import copy
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from experiments.m3_diagnostic import local_controls, runner
from experiments.m4 import dere_data, dere_run, dere_score, run_guard

HAVE_RELEASE = (dere_data.UPSTREAM / "datasets").is_dir()


@unittest.skipUnless(HAVE_RELEASE, "Cần bản phát hành tại .local/m4/dere-input/upstream")
class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.release, cls.hashes = dere_data.load_release()

    def test_counts_match_d49(self):
        counts = dere_data.label_counts(self.release)
        self.assertEqual(sum(v["change"] for v in counts.values()), 2436)
        self.assertEqual(sum(v["keep"] for v in counts.values()), 9246)
        self.assertEqual(sum(v["keep_weaken"] for v in counts.values()), 1621)
        self.assertEqual(sum(v["conversations"] for v in counts.values()), 900)

    def test_tampered_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(dere_data.UPSTREAM / "datasets", root / "datasets")
            shutil.copy(dere_data.UPSTREAM / "LICENSE", root / "LICENSE")
            path = root / "datasets" / "linear_inheritance_easy.json"
            path.write_bytes(path.read_bytes().replace(b'"yes"', b'"no"', 1))
            with self.assertRaises(ValueError):
                dere_data.load_release(root)

    def test_no_label_words_in_any_prompt(self):
        scan = dere_data.scan_sources(self.release)
        self.assertEqual(scan["hits"], {})
        self.assertEqual(scan["prompts_scanned"], 1586 + 2436 + 9246)

    def test_steps_reset_and_exclude_effect_questions(self):
        conversation = next(c for s in self.release["default_reasoning_hard"]["samples"]
                            for c in s["conversations"] if len(c["turns"]) > 60)
        items = dere_data.steps(conversation)
        initials = [i for i in items if i["label"]["kind"] == "initial"]
        self.assertGreater(len(initials), 1)
        for item in initials:
            self.assertIsNone(item["label"]["previous_gold"])
        for item in items:
            text = "\n".join(item["source"]["blocks"])
            self.assertNotIn("strengthen, weaken", text)
            self.assertNotIn("Question:", text)
        self.assertEqual([i["segment"] for i in initials], list(range(len(initials))))

    def test_groups_and_selection_ignore_labels(self):
        index = dere_data.groups(self.release)
        self.assertEqual(len(index), 900)
        selection = dere_data.probe_selection(index)
        self.assertEqual({len(v) for v in selection.values()}, {dere_data.PROBE_PER_TIER})
        for gids in selection.values():
            self.assertTrue(all(index[gid]["split"] == "dev" for gid in gids))
        flipped = copy.deepcopy(self.release)
        for payload in flipped.values():
            for sample in payload["samples"]:
                for conversation in sample["conversations"]:
                    for turn in conversation["turns"]:
                        if "ground_truth" in turn:
                            turn["ground_truth"] = "no" if turn["ground_truth"] == "yes" else "yes"
        self.assertEqual(dere_data.probe_selection(dere_data.groups(flipped)), selection)


class Prompt(unittest.TestCase):
    SOURCE = {"blocks": ["Pretext: A are B.", "Information update: X is not B."],
              "question": "Question: Given all the information so far, does the information support the hypothesis?"}

    def test_carry_differs_by_one_sentence(self):
        reread = dere_data.build_messages(self.SOURCE)[1]["content"][0]["text"].split("\n\n")
        carry = dere_data.build_messages(self.SOURCE, "no")[1]["content"][0]["text"].split("\n\n")
        self.assertEqual(len(carry), len(reread) + 1)
        extra = [part for part in carry if part not in reread]
        self.assertEqual(extra, [dere_data.PRIOR_NOTE.format(prior="no")])
        self.assertEqual(carry[-1], self.SOURCE["question"])

    def test_parse(self):
        self.assertEqual(dere_run.parse('<think>a</think>\n{"answer": "No"}'), ("no", None))
        self.assertIsNone(dere_run.parse('<think>{"answer": "yes"}')[0])
        self.assertIsNone(dere_run.parse('<think>x</think>{"answer":"yes"} {"answer":"no"}')[0])
        self.assertIsNone(dere_run.parse('<think>{"answer": "yes"}</think> maybe')[0])


def fake_calls():
    source = Prompt.SOURCE
    calls = []
    for step in range(3):
        base = {"tier": "t", "gid": "t:1", "conversation": 0, "step": step, "segment": 0, "source": source,
                "first_in_segment": step == 0}
        calls.append({**base, "arm": "reread", "key": dere_run.key("t:1", 0, step, "reread")})
        if step:
            calls.append({**base, "arm": "carry", "key": dere_run.key("t:1", 0, step, "carry"),
                          "prior_from": dere_run.key("t:1", 0, step - 1, "reread")})
    return calls


LIMITS = {"seconds": 60, "requests": 100, "cost_usd": 0.0, "call_seconds": 5, "call_cost_usd": 0.0}
OK = '</think>{"answer": "yes"}'


def ok(messages, remaining):
    return {"raw": OK, "usage": {"output_tokens": 3, "generation_ms": 1}}


class Runner(unittest.TestCase):
    """Fixture giả: thư mục tạm, hàm sinh giả. Không chạm .local/m4 hay máy chủ mô hình."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.out, self.stop = self.root / "run", self.root / "dere.STOP"

    def tearDown(self):
        self.tmp.cleanup()

    def guard(self, limits=LIMITS, out=None, **options):
        return run_guard.Guard(out or self.out, limits, self.stop, **options)

    def go(self, generate=ok, limits=LIMITS, calls=None, **options):
        with self.guard(limits, **options) as guard:
            return dere_run.run(self.out, calls or fake_calls(), generate, guard, {"test": True})

    def clear(self, evidence="tin người dùng #test"):
        return run_guard.clear(self.stop, run_guard.stop_id(self.stop), evidence)

    def args(self, **changes):
        values = dict(output=self.out, budget_seconds=60, max_requests=None, max_cost_usd=0.0, call_cost_usd=0.0,
                      stop_file=self.stop, resume=False, clear_stop=None, legacy_requests=None,
                      legacy_elapsed_seconds=None, legacy_cost_usd=0.0, legacy_source=None)
        return argparse.Namespace(**{**values, **changes})

    def rows(self):
        return [json.loads(line) for line in (self.out / "trace.jsonl").read_text().splitlines()]

    def state(self):
        return json.loads((self.out / "guard.json").read_text())

    def shared(self):
        return json.loads((run_guard.shared_dir(self.stop) / "state.json").read_text())

    def snapshot(self):
        return {p.name: p.read_bytes() for p in sorted(self.out.iterdir()) if p.name != "lock"}

    def killed_runner(self, child_pid=0):
        """Tiến trình thật giữ guard, giữ chỗ một lượt rồi bị SIGKILL: không chạy được trình xử lý nào."""
        code = (f"import time\nfrom experiments.m4 import run_guard\n"
                f"g = run_guard.Guard({str(self.out)!r}, {LIMITS!r}, {str(self.stop)!r}).__enter__()\n"
                f"if {child_pid}: g.note_child({child_pid}, '/bin/sleep')\n"
                f"g.before_send('k1')\nprint('sent', flush=True)\ntime.sleep(60)\n")
        child = subprocess.Popen([sys.executable, "-B", "-c", code], stdout=subprocess.PIPE, text=True,
                                 cwd=Path(__file__).parents[2])
        self.assertEqual(child.stdout.readline().strip(), "sent")
        with self.assertRaisesRegex(run_guard.Refused, "khác đang hoạt động"):
            with self.guard(out=self.root / "song-song"):
                pass
        child.kill()
        child.wait()
        child.stdout.close()

    def test_prior_comes_from_reread_and_resume_sends_once(self):
        answers = iter(['</think>{"answer": "yes"}', "</think>no json", '</think>{"answer": "no"}',
                        '</think>{"answer": "no"}', '</think>{"answer": "yes"}'])

        def generate(messages, remaining):
            return {"raw": next(answers), "usage": {"output_tokens": 3, "generation_ms": 1}}

        summary = self.go(generate)
        self.assertEqual(summary["recorded"], 5)
        by_key = {row["key"]: row for row in self.rows()}
        self.assertEqual(by_key["t:1|c0|s1|carry"]["prior"], "yes")
        self.assertEqual(by_key["t:1|c0|s1|reread"]["status"], "format_error")
        self.assertEqual(by_key["t:1|c0|s2|carry"]["prior"], dere_data.NO_PRIOR)
        again = self.go(lambda *_: self.fail("Gửi lại"), resume=True)
        self.assertEqual(again["recorded"], 5)
        self.assertEqual(again["guard"]["sent"], 5)
        self.assertEqual(len(json.loads((self.out / "manifest.json").read_text())["runs"]), 2)
        self.assertFalse(self.stop.exists())

    def test_resume_needs_explicit_flag_and_refusal_changes_nothing(self):
        self.go(calls=fake_calls()[:2])
        before = self.snapshot()
        with self.assertRaisesRegex(run_guard.Refused, "resume"):
            self.go(lambda *_: self.fail("Gửi khi bị từ chối"))
        self.assertEqual(self.snapshot(), before)

    def test_refused_start_never_launches_model_server(self):
        """Lỗi #7518: lần nối ngầm đã khởi động llama.cpp và gửi một yêu cầu."""
        run_guard.write_stop(self.stop, "Người dùng tạm dừng.")
        launched = []
        with self.assertRaisesRegex(run_guard.Refused, "đang dừng"):
            dere_run.execute(self.args(resume=True), fake_calls(), lambda *a: launched.append(a), lambda: {})
        self.assertEqual(launched, [])
        self.assertFalse(self.out.exists())
        self.assertFalse(run_guard.shared_dir(self.stop).exists())

    def test_run_command_never_clears_stop(self):
        """#7672: lệnh chạy phát lại kèm căn cứ cũ, kể cả căn cứ toàn dấu cách, không được gỡ dừng."""
        run_guard.write_stop(self.stop, "Người dùng tạm dừng.")
        before = self.stop.read_bytes()
        for evidence in ("tin người dùng #test", "   ", ""):
            with self.assertRaisesRegex(run_guard.Refused, "không gỡ dừng"):
                dere_run.execute(self.args(resume=True, clear_stop=evidence), fake_calls(),
                                 lambda *a: self.fail("Khởi động máy chủ"), lambda: {})
        self.assertEqual(self.stop.read_bytes(), before)
        self.assertFalse(self.out.exists())

    def test_clear_needs_matching_stop_evidence_and_no_active_run(self):
        run_guard.write_stop(self.stop, "Lead dừng.")
        first = run_guard.stop_id(self.stop)
        for evidence in ("", "   "):
            with self.assertRaisesRegex(run_guard.Refused, "Thiếu căn cứ"):
                run_guard.clear(self.stop, first, evidence)
        with self.assertRaisesRegex(run_guard.Refused, "không khớp"):
            run_guard.clear(self.stop, "0" * 16, "tin người dùng #test")
        entry = run_guard.clear(self.stop, first, "  tin người dùng #test ")
        self.assertFalse(self.stop.exists())
        self.assertEqual((entry["evidence"], entry["stop"]["reason"]), ("tin người dùng #test", "Lead dừng."))
        with self.guard() as guard:  # lần chạy đang hoạt động: dừng mới không gỡ được, kể cả đúng mã
            guard.stop("Lead dừng lần hai.")
            with self.assertRaisesRegex(run_guard.Refused, "đang hoạt động"):
                run_guard.clear(self.stop, run_guard.stop_id(self.stop), "tin người dùng #test")
            with self.assertRaises(run_guard.Stopped):
                guard.blocked()
        with self.assertRaisesRegex(run_guard.Refused, "không khớp"):  # phát lại lệnh gỡ cũ
            run_guard.clear(self.stop, first, "tin người dùng #test")
        self.assertTrue(self.stop.exists())
        self.clear("tin người dùng #test-2")
        self.go(resume=True)
        self.assertEqual([c["evidence"] for c in self.state()["runs"][-1]["after_clears"]], ["tin người dùng #test-2"])
        self.assertEqual(len(self.shared()["clears"]), 2)

    def test_empty_or_unreadable_stop_still_stops(self):
        for content in ("{}", "", "không phải JSON", '{"reason": "   "}'):
            self.stop.write_text(content)
            with self.assertRaisesRegex(run_guard.Refused, "đang dừng"):
                self.go(lambda *_: self.fail("Gửi khi đang dừng"))
            self.assertFalse(self.out.exists())

    def test_signal_writes_stop_counts_unrecorded_and_never_resends(self):
        def interrupted(messages, remaining):
            if len(sent) == 2:
                os.kill(os.getpid(), signal.SIGTERM)  # như Lead dừng tiến trình giữa lượt
            sent.append(1)
            return {"raw": OK, "usage": {}}

        sent = []
        with self.assertRaises(run_guard.Stopped):
            self.go(interrupted)
        self.assertEqual(len(self.rows()), 2)
        state = self.state()
        self.assertEqual((state["sent"], len(state["unrecorded"])), (3, 1))
        self.assertEqual(state["unrecorded"][0]["key"], "t:1|c0|s1|carry")
        self.assertTrue(state["runs"][-1]["end"].startswith("stopped: SIGTERM"))
        self.assertIn("SIGTERM", json.loads(self.stop.read_text())["reason"])
        self.assertIn("SIGTERM", json.loads((self.out / "summary.json").read_text())["stopped"])
        self.assertIs(signal.getsignal(signal.SIGTERM), signal.SIG_DFL)
        with self.assertRaisesRegex(run_guard.Refused, "đang dừng"):
            self.go(resume=True)
        with self.assertRaisesRegex(run_guard.Refused, "đang dừng"):
            with self.guard(out=self.root / "run-moi"):
                pass
        self.clear()
        sent.clear()
        summary = self.go(interrupted, resume=True)
        self.assertEqual(len(sent), 2)  # chỉ hai khóa chưa gửi, không gửi lại khóa bị ngắt
        self.assertEqual((summary["recorded"], summary["lost_not_resent"], summary["guard"]["sent"]), (4, 1, 5))

    def test_stop_file_stops_before_next_request(self):
        def generate(messages, remaining):
            run_guard.write_stop(self.stop, "Lead dừng êm.")
            return {"raw": OK, "usage": {}}

        with self.assertRaises(run_guard.Stopped):
            self.go(generate)
        self.assertEqual((len(self.rows()), self.state()["sent"]), (1, 1))

    def test_stop_or_deadline_while_building_request_sends_nothing(self):
        """#7672: kiểm cũ nằm trước bước dựng lời nhắc."""
        build = dere_data.build_messages

        def stop_then_build(*args):
            run_guard.write_stop(self.stop, "Dừng trong lúc dựng.")
            return build(*args)

        with mock.patch.object(dere_data, "build_messages", stop_then_build):
            with self.assertRaises(run_guard.Stopped):
                self.go(lambda *_: self.fail("Gửi sau khi dừng"))
        self.assertEqual(self.state()["sent"], 0)
        now = [0.0]

        def slow_build(*args):
            now[0] += 100
            return build(*args)

        other = self.root / "het-gio"
        with mock.patch.object(dere_data, "build_messages", slow_build):
            with run_guard.Guard(other, LIMITS, self.root / "khac.STOP", clock=lambda: now[0]) as guard:
                summary = dere_run.run(other, fake_calls(), lambda *_: self.fail("Gửi khi hết giờ"), guard, {})
        self.assertIn("thời gian", summary["stopped"])
        self.assertEqual(summary["guard"]["sent"], 0)

    def test_stop_or_deadline_during_model_load_never_reaches_api(self):
        """#7672: STOP ghi trong lúc nạp llama.cpp vẫn lọt một yêu cầu. GuardedEngine kiểm lại trước API."""
        sent, now = [], [0.0]

        class Loading(dere_run.GuardedEngine):
            def __init__(self, output, guard, during_load):
                super().__init__(output, guard)
                self.during_load = during_load

            def start(self, kind):
                self.during_load()
                self.kind, self.process = kind, SimpleNamespace(poll=lambda: None)
                return 1

        def fake_api(engine, path, data=None, timeout=2):
            sent.append(path)
            return {}

        loads = {"stop": lambda: run_guard.write_stop(self.root / "stop.STOP", "Dừng lúc nạp."),
                 "deadline": lambda: now.__setitem__(0, now[0] + 100)}
        with mock.patch.object(local_controls.LocalEngine, "api", fake_api):
            for name, during_load in loads.items():
                out = self.root / name
                with run_guard.Guard(out, LIMITS, self.root / f"{name}.STOP", clock=lambda: now[0]) as guard:
                    engine = Loading(out, guard, during_load)
                    generate = lambda messages, remaining: engine.generate("text", messages, remaining)
                    if name == "stop":
                        with self.assertRaises(run_guard.Stopped):
                            dere_run.run(out, fake_calls(), generate, guard, {})
                    else:
                        self.assertIn("thời gian", dere_run.run(out, fake_calls(), generate, guard, {})["stopped"])
                state = json.loads((out / "guard.json").read_text())
                self.assertEqual((state["sent"], state["unrecorded"], state["cost_usd"]), (0, [], 0.0))
        self.assertEqual(sent, [])

    def test_unclean_exit_is_charged_and_blocks_every_run_dir(self):
        """SIGKILL không chạy được trình xử lý: lần sau tự phát hiện, tính lượt đang gửi và chặn mọi thư mục."""
        self.killed_runner()
        with self.assertRaisesRegex(run_guard.Refused, "không sạch"):  # thư mục khác, trước khi ai mở thư mục cũ
            with self.guard(out=self.root / "run-khac"):
                pass
        self.assertFalse((self.root / "run-khac").exists())  # từ chối trước khi chạm thư mục khác
        self.assertTrue(self.stop.exists())
        state = self.state()
        self.assertEqual(state["runs"][0]["end"], "unclean")
        self.assertEqual([u["key"] for u in state["unrecorded"]], ["k1"])
        last = state["runs"][0]
        self.assertEqual(last["ended_at"] - last["last_seen"], LIMITS["call_seconds"])
        with self.assertRaisesRegex(run_guard.Refused, "đang dừng"):
            self.go(resume=True)

    def test_orphan_child_blocks_every_attempt_until_gone(self):
        """#7672: lần thử thứ hai từng được nhận khi tiến trình con còn sống."""
        sleeper = subprocess.Popen(["/bin/sleep", "60"])
        try:
            self.killed_runner(sleeper.pid)
            for _ in range(2):
                with self.assertRaisesRegex(run_guard.Refused, "vẫn sống|đang dừng"):
                    self.go(resume=True)
                with self.assertRaisesRegex(run_guard.Refused, "vẫn sống"):
                    self.clear()
            self.assertTrue(self.stop.exists())
        finally:
            sleeper.kill()
            sleeper.wait()
        self.clear()
        self.assertFalse(self.stop.exists())

    def test_shared_lock_spans_run_dirs(self):
        with self.guard():
            for out in (self.out, self.root / "run-khac"):
                with self.assertRaisesRegex(run_guard.Refused, "khác đang hoạt động"):
                    with self.guard(out=out, resume=True):
                        pass

    def test_request_cap_spans_resumes_and_counts_unrecorded(self):
        limits = {**LIMITS, "requests": 4}

        def interrupted(messages, remaining):
            if not sent:
                sent.append(1)
                return {"raw": OK, "usage": {}}
            raise KeyboardInterrupt  # lượt thứ hai bị ngắt, không có dòng vết

        sent = []
        with self.assertRaises(KeyboardInterrupt):
            self.go(interrupted, limits)
        self.assertIn("bất thường", json.loads(self.stop.read_text())["reason"])
        self.clear()
        summary = self.go(limits=limits, resume=True)
        self.assertEqual((summary["guard"]["sent"], summary["recorded"], summary["lost_not_resent"]), (4, 3, 1))
        self.assertIn("trần số yêu cầu", summary["stopped"])
        with self.assertRaisesRegex(run_guard.Refused, "trần số yêu cầu"):
            self.go(limits=limits, resume=True)

    def test_zero_max_requests_means_zero(self):
        with self.assertRaisesRegex(run_guard.Refused, "trần số yêu cầu"):
            dere_run.execute(self.args(max_requests=0), fake_calls(), lambda *a: self.fail("Khởi động"), lambda: {})

    def test_time_budget_spans_resumes(self):
        now = [1000.0]

        def slow(messages, remaining):
            self.assertLessEqual(remaining, min(30, 50 - (now[0] - 1000)))
            now[0] += 20
            return {"raw": OK, "usage": {}}

        limits = {**LIMITS, "seconds": 50, "call_seconds": 30}
        summary = self.go(slow, limits, clock=lambda: now[0])
        self.assertEqual(summary["recorded"], 3)  # 0, 20, 40 giây: gửi; 60 giây: hết
        self.assertIn("thời gian", summary["stopped"])
        with self.assertRaisesRegex(run_guard.Refused, "thời gian"):
            self.go(slow, limits, resume=True, clock=lambda: now[0])

    def test_resume_gets_only_the_unused_time(self):
        """Lỗi #7518: dere_run cũ đặt lại đủ 4 giờ ở mỗi lần gọi."""
        now, offered = [0.0], []

        def slow(messages, remaining):
            offered.append(remaining)
            now[0] += 20
            return {"raw": OK, "usage": {}}

        limits = {**LIMITS, "seconds": 50, "call_seconds": 30}
        self.go(slow, limits, calls=fake_calls()[:2], clock=lambda: now[0])  # dùng 40 giây
        now[0] += 3600  # thời gian nghỉ giữa hai lần chạy không bị tính
        summary = self.go(slow, limits, resume=True, clock=lambda: now[0])
        self.assertEqual(offered[2], 10)
        self.assertEqual(summary["recorded"], 3)
        self.assertEqual(summary["guard"]["elapsed_seconds"], 60)

    def test_remaining_is_capped_by_cumulative_budget(self):
        now = [0.0]
        with self.guard({**LIMITS, "seconds": 50, "call_seconds": 30}, clock=lambda: now[0]) as guard:
            now[0] = 35
            self.assertEqual(guard.remaining(), 15)

    def test_cost_cap_checked_before_send_and_across_resumes(self):
        limits = {**LIMITS, "cost_usd": 0.05, "call_cost_usd": 0.02}

        def paid(messages, remaining):
            return {"raw": OK, "usage": {"cost_usd": 0.01}}

        summary = self.go(paid, limits, calls=fake_calls()[:1])
        self.assertAlmostEqual(summary["guard"]["cost_usd"], 0.01)  # số đo thật thay mức giữ chỗ
        summary = self.go(paid, limits, resume=True)
        self.assertEqual(summary["guard"]["sent"], 4)  # 0,01 + 0,01 + 0,01 + 0,02 > 0,05 ở lượt thứ năm
        self.assertIn("chi phí", summary["stopped"])

    def test_unmetered_and_unknown_cost_stay_at_reserved_maximum(self):
        """#7672: thiếu số đo hoặc lượt dở từng được tính 0."""
        limits = {**LIMITS, "cost_usd": 1.0, "call_cost_usd": 1.0}
        sent = []

        def unmetered(messages, remaining):
            sent.append(1)
            return {"raw": OK, "usage": {}}

        summary = self.go(unmetered, limits)
        self.assertEqual((len(sent), summary["guard"]["cost_usd"]), (1, 1.0))
        out = self.root / "do-dang"
        with run_guard.Guard(out, limits, self.root / "khac.STOP") as guard:
            guard.before_send("k1")  # thoát khi chưa có kết quả
        state = json.loads((out / "guard.json").read_text())
        self.assertEqual((state["cost_usd"], len(state["unrecorded"])), (1.0, 1))

    def test_result_lost_after_response_is_charged_and_not_resent(self):
        """#7672: lỗi khi xử lý phản hồi từng xóa dấu đang gửi trước khi ghi vết, rồi gửi lại khóa."""
        sent = []

        def counted(messages, remaining):
            sent.append(1)
            return {"raw": OK, "usage": {}}

        with mock.patch.object(dere_run, "parse", side_effect=ValueError("hỏng xử lý")):
            with self.assertRaises(ValueError):
                self.go(counted, calls=fake_calls()[:1])
        state = self.state()
        self.assertEqual(([u["key"] for u in state["unrecorded"]], state["sent"]), (["t:1|c0|s0|reread"], 1))
        self.assertTrue(self.stop.exists())
        self.clear()
        summary = self.go(counted, calls=fake_calls()[:1], resume=True)
        self.assertEqual((len(sent), summary["lost_not_resent"]), (1, 1))

    def test_limits_cannot_be_raised_on_resume(self):
        self.go(calls=fake_calls()[:1])
        with self.assertRaisesRegex(run_guard.Refused, "Giới hạn khác"):
            self.go(limits={**LIMITS, "requests": 1000}, resume=True)

    def test_legacy_trace_needs_complete_reconciled_usage(self):
        self.out.mkdir(mode=0o700)
        (self.out / "trace.jsonl").write_text(json.dumps({"key": dere_run.key("t:1", 0, 0, "reread"),
                                                          "arm": "reread", "status": "ok", "answer": "yes"}) + "\n")
        good = {"seconds": 40, "requests": 3, "cost_usd": 0.0, "source": "fixture"}
        with self.assertRaisesRegex(run_guard.Refused, "guard.json"):
            self.go(resume=True)
        for change, problem in [({"source": "  "}, "nguồn"), ({"source": None}, "nguồn"),
                                ({"requests": 0}, "số yêu cầu"), ({"requests": None}, "số yêu cầu"),
                                ({"seconds": 0}, "thời gian"), ({"seconds": None}, "thời gian"),
                                ({"cost_usd": None}, "chi phí")]:
            with self.assertRaisesRegex(run_guard.Refused, problem):
                self.go(resume=True, legacy={**good, **change})
        self.assertFalse((self.out / "guard.json").exists())
        with self.assertRaisesRegex(run_guard.Refused, "resume"):
            self.go(legacy=good)
        summary = self.go(resume=True, legacy=good)
        self.assertEqual((summary["guard"]["sent"], summary["guard"]["legacy_unrecorded"]), (3 + 4, 2))
        self.assertGreaterEqual(summary["guard"]["elapsed_seconds"], 40)
        self.assertEqual(self.state()["legacy"]["source"], "fixture")

    def test_stops_after_two_service_errors_even_across_resumes(self):
        def broken(messages, remaining):
            sent.append(1)
            raise runner.ServiceError("down")

        sent = []
        self.go(broken, calls=fake_calls()[:1])
        self.assertFalse(self.stop.exists())
        summary = self.go(broken, resume=True)
        self.assertEqual((len(sent), summary["recorded"]), (2, 2))
        self.assertIn("hai lỗi", summary["stopped"])
        self.assertIn("hai lỗi", json.loads(self.stop.read_text())["reason"])
        with self.assertRaisesRegex(run_guard.Refused, "đang dừng"):
            self.go(resume=True)


def record(kind, gold, previous, reread, carry, prior, gid="g:1"):
    return {"tier": "t", "gid": gid, "kind": kind, "gold": gold, "previous_gold": previous, "prior": prior,
            "effect": None, "update_type": None, "status": {"reread": "ok", "carry": "ok"},
            "pred": {"reread": reread, "carry": carry, "keep": prior}}


class Scoring(unittest.TestCase):
    def test_change_keep_and_missing(self):
        items = [record("change", "no", "yes", "no", "yes", "yes"),
                 record("keep", "yes", "yes", "yes", None, "yes"),
                 record("keep", "no", "no", "yes", "no", "yes", gid="g:2")]
        result = dere_score.block(items)
        self.assertEqual(result["reread"]["change"]["correct"], 1)
        self.assertEqual(result["carry"]["keep"]["correct"], 1)  # thiếu đầu ra tính sai
        self.assertEqual(result["keep"]["change"]["correct"], 0)
        self.assertEqual(result["keep"]["keep_both_steps"]["correct"], 1)
        self.assertEqual(result["reread"]["balanced"], 0.75)
        pair = dere_score.paired(items)["all"]
        self.assertEqual((pair["carry_better"], pair["carry_worse"]), (1, 2))
        anchor = dere_score.anchoring(items)
        self.assertEqual(anchor["prior_correct"]["n"], 2)
        self.assertEqual(anchor["prior_wrong"]["carry_equals_prior"], 0)


if __name__ == "__main__":
    unittest.main()
