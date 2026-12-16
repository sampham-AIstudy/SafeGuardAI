"""Tests for the DeReLab probe and the run guard. Run: python3 -B -m unittest experiments.m4.dere_test

Fake fixtures only: temporary directories, fake generators and fake engines. No model, service or .local data.
"""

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


@unittest.skipUnless(HAVE_RELEASE, "Needs the release at .local/m4/dere-input/upstream")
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
    """Fake fixture: temporary directory, fake generator. Never touches .local/m4 or a model server."""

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
        """A real process opens the guard, reserves one request, then gets SIGKILL: no handler can run."""
        code = (f"import time\nfrom experiments.m4 import run_guard\n"
                f"g = run_guard.Guard({str(self.out)!r}, {LIMITS!r}, {str(self.stop)!r}).__enter__()\n"
                f"if {child_pid}: g.note_child({child_pid}, '/bin/sleep')\n"
                f"g.before_send('k1')\nprint('sent', flush=True)\ntime.sleep(60)\n")
        child = subprocess.Popen([sys.executable, "-B", "-c", code], stdout=subprocess.PIPE, text=True,
                                 cwd=Path(__file__).parents[2])
        self.assertEqual(child.stdout.readline().strip(), "sent")
        with self.assertRaisesRegex(run_guard.Refused, "Another guarded run is active"):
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
        again = self.go(lambda *_: self.fail("resent"), resume=True)
        self.assertEqual(again["recorded"], 5)
        self.assertEqual(again["guard"]["sent"], 5)
        self.assertEqual(len(json.loads((self.out / "manifest.json").read_text())["runs"]), 2)
        self.assertFalse(self.stop.exists())

    def test_resume_needs_explicit_flag_and_refusal_changes_nothing(self):
        self.go(calls=fake_calls()[:2])
        before = self.snapshot()
        with self.assertRaisesRegex(run_guard.Refused, "resume"):
            self.go(lambda *_: self.fail("sent while refused"))
        self.assertEqual(self.snapshot(), before)

    def test_refused_start_never_launches_model_server(self):
        """Bug #7518: an implicit resume started llama.cpp and sent one request."""
        run_guard.write_stop(self.stop, "Người dùng tạm dừng.")
        launched = []
        with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
            dere_run.execute(self.args(resume=True), fake_calls(), lambda *a: launched.append(a), lambda: {})
        self.assertEqual(launched, [])
        self.assertFalse(self.out.exists())
        self.assertFalse(run_guard.shared_dir(self.stop).exists())

    def test_run_command_never_clears_stop(self):
        """#7672: a replayed run command with old evidence, even blank evidence, must not clear a stop."""
        run_guard.write_stop(self.stop, "Người dùng tạm dừng.")
        before = self.stop.read_bytes()
        for evidence in ("tin người dùng #test", "   ", ""):
            with self.assertRaisesRegex(run_guard.Refused, "does not clear stops"):
                dere_run.execute(self.args(resume=True, clear_stop=evidence), fake_calls(),
                                 lambda *a: self.fail("server started"), lambda: {})
        self.assertEqual(self.stop.read_bytes(), before)
        self.assertFalse(self.out.exists())

    def test_clear_needs_matching_stop_evidence_and_no_active_run(self):
        run_guard.write_stop(self.stop, "Lead dừng.")
        first = run_guard.stop_id(self.stop)
        for evidence in ("", "   "):
            with self.assertRaisesRegex(run_guard.Refused, "Missing evidence authorizing"):
                run_guard.clear(self.stop, first, evidence)
        with self.assertRaisesRegex(run_guard.Refused, "does not match"):
            run_guard.clear(self.stop, "0" * 16, "tin người dùng #test")
        entry = run_guard.clear(self.stop, first, "  tin người dùng #test ")
        self.assertFalse(self.stop.exists())
        self.assertEqual((entry["evidence"], entry["stop"]["reason"]), ("tin người dùng #test", "Lead dừng."))
        with self.guard() as guard:  # active run: a new stop cannot be cleared, even with the right id
            guard.stop("Lead dừng lần hai.")
            with self.assertRaisesRegex(run_guard.Refused, "A guarded run is active"):
                run_guard.clear(self.stop, run_guard.stop_id(self.stop), "tin người dùng #test")
            with self.assertRaises(run_guard.Stopped):
                guard.blocked()
        with self.assertRaisesRegex(run_guard.Refused, "does not match"):  # replay of an old clear command
            run_guard.clear(self.stop, first, "tin người dùng #test")
        self.assertTrue(self.stop.exists())
        self.clear("tin người dùng #test-2")
        self.go(resume=True)
        self.assertEqual([c["evidence"] for c in self.state()["runs"][-1]["after_clears"]], ["tin người dùng #test-2"])
        self.assertEqual(len(self.shared()["clears"]), 2)

    def test_clear_keeps_a_stop_written_while_it_records(self):
        """#7738: a stop written after the id check, while clear wrote the ledger, was deleted."""
        run_guard.write_stop(self.stop, "Lead dừng.")
        first, write = run_guard.stop_id(self.stop), run_guard.atomic_json

        def interleave(path, data):
            write(path, data)
            if path.name == "state.json":
                run_guard.write_stop(self.stop, "new stop while clearing")

        with mock.patch.object(run_guard, "atomic_json", interleave):
            entry = run_guard.clear(self.stop, first, "tin người dùng #test")
        self.assertEqual(entry["stop"]["reason"], "Lead dừng.")
        self.assertEqual(run_guard.read_stop(self.stop)["reason"], "new stop while clearing")
        self.assertFalse(run_guard.clearing_path(self.stop).exists())
        with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
            self.go(lambda *_: self.fail("sent while stopped"))

    def test_clear_refuses_when_the_stop_changes_before_it_is_moved(self):
        run_guard.write_stop(self.stop, "Lead dừng.")
        first, real_id = run_guard.stop_id(self.stop), run_guard.stop_id
        calls = []

        def racing_id(path):
            value = real_id(path)
            if not calls:
                run_guard.write_stop(self.stop, "newer stop")  # lands between the id check and the rename
            calls.append(path)
            return value

        with mock.patch.object(run_guard, "stop_id", racing_id):
            with self.assertRaisesRegex(run_guard.Refused, "changed during clear"):
                run_guard.clear(self.stop, first, "tin người dùng #test")
        self.assertEqual(run_guard.read_stop(self.stop)["reason"], "newer stop")
        self.assertFalse(run_guard.clearing_path(self.stop).exists())
        self.assertFalse((run_guard.shared_dir(self.stop) / "state.json").exists())  # no clearance recorded

    def test_interrupted_clear_leaves_the_experiment_stopped(self):
        """#7743: an interruption inside clear must never leave the experiment without a stop."""
        run_guard.write_stop(self.stop, "Lead dừng.")
        first, write = run_guard.stop_id(self.stop), run_guard.atomic_json

        def interrupted(path, data):
            if path.name == "state.json":
                raise KeyboardInterrupt  # a signal before the clearance is recorded
            write(path, data)

        with mock.patch.object(run_guard, "atomic_json", interrupted), self.assertRaises(KeyboardInterrupt):
            run_guard.clear(self.stop, first, "tin người dùng #test")
        self.assertEqual(run_guard.stop_id(self.stop), first)  # put back unchanged
        self.assertFalse(run_guard.clearing_path(self.stop).exists())
        # SIGKILL runs no handler: simulate a death right after the rename
        os.rename(self.stop, run_guard.clearing_path(self.stop))
        self.assertTrue(run_guard.stopped(self.stop))
        self.assertIn("interrupted clear", run_guard.read_stop(self.stop)["reason"])
        with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
            self.go(lambda *_: self.fail("sent while stopped"))
        self.assertFalse(self.out.exists())
        with self.assertRaisesRegex(run_guard.Refused, "clear was interrupted"):
            run_guard.clear(self.stop, first, "tin người dùng #test")
        self.assertEqual(run_guard.stop_id(self.stop), first)  # restored, nothing cleared
        run_guard.write_stop(run_guard.clearing_path(self.stop), "leftover")
        with self.assertRaisesRegex(run_guard.Refused, "next to a newer stop file"):
            run_guard.clear(self.stop, first, "tin người dùng #test")
        run_guard.clearing_path(self.stop).unlink()
        run_guard.clear(self.stop, first, "tin người dùng #test")
        self.assertFalse(run_guard.stopped(self.stop))
        self.assertEqual(len(self.shared()["clears"]), 1)

    def test_new_stop_wins_during_recovery_and_rollback(self):
        for recovery in (True, False):
            with self.subTest(recovery=recovery):
                stop = self.stop.with_name(f"race-{recovery}.STOP")
                pending = run_guard.clearing_path(stop)
                run_guard.write_stop(stop, "old")
                old = run_guard.stop_id(stop)
                if recovery:
                    os.rename(stop, pending)
                link, save = os.link, run_guard.atomic_json

                def race(src, dst, **kwargs):
                    run_guard.write_stop(stop, "new")
                    return link(src, dst, **kwargs)

                def fail_ledger(path, data):
                    if path.name == "state.json":
                        raise OSError("simulated ledger failure")
                    save(path, data)

                with mock.patch.object(os, "link", race), mock.patch.object(run_guard, "atomic_json", fail_ledger):
                    with self.assertRaises(run_guard.Refused):
                        run_guard.clear(stop, old, "test")
                self.assertEqual(run_guard.read_stop(stop)["reason"], "new")
                self.assertEqual(run_guard.stop_id(pending), old)
                with self.assertRaises(run_guard.Refused):
                    run_guard.clear(stop, old, "test")
                self.assertTrue(run_guard.stopped(stop))

    def test_empty_or_unreadable_stop_still_stops(self):
        for content in ("{}", "", "không phải JSON", '{"reason": "   "}'):
            self.stop.write_text(content)
            with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
                self.go(lambda *_: self.fail("sent while stopped"))
            self.assertFalse(self.out.exists())

    def test_signal_writes_stop_counts_unrecorded_and_never_resends(self):
        def interrupted(messages, remaining):
            if len(sent) == 2:
                os.kill(os.getpid(), signal.SIGTERM)  # as if the Lead stopped the process mid-request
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
        with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
            self.go(resume=True)
        with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
            with self.guard(out=self.root / "run-moi"):
                pass
        self.clear()
        sent.clear()
        summary = self.go(interrupted, resume=True)
        self.assertEqual(len(sent), 2)  # only the two unsent keys; the interrupted key is not resent
        self.assertEqual((summary["recorded"], summary["lost_not_resent"], summary["guard"]["sent"]), (4, 1, 5))

    def test_stop_file_stops_before_next_request(self):
        def generate(messages, remaining):
            run_guard.write_stop(self.stop, "Lead dừng êm.")
            return {"raw": OK, "usage": {}}

        with self.assertRaises(run_guard.Stopped):
            self.go(generate)
        self.assertEqual((len(self.rows()), self.state()["sent"]), (1, 1))

    def test_stop_or_deadline_while_building_request_sends_nothing(self):
        """#7672: the old check ran before the prompt was built."""
        build = dere_data.build_messages

        def stop_then_build(*args):
            run_guard.write_stop(self.stop, "Dừng trong lúc dựng.")
            return build(*args)

        with mock.patch.object(dere_data, "build_messages", stop_then_build):
            with self.assertRaises(run_guard.Stopped):
                self.go(lambda *_: self.fail("sent after stop"))
        self.assertEqual(self.state()["sent"], 0)
        now = [0.0]

        def slow_build(*args):
            now[0] += 100
            return build(*args)

        other = self.root / "het-gio"
        with mock.patch.object(dere_data, "build_messages", slow_build):
            with run_guard.Guard(other, LIMITS, self.root / "khac.STOP", clock=lambda: now[0]) as guard:
                summary = dere_run.run(other, fake_calls(), lambda *_: self.fail("sent after the deadline"), guard, {})
        self.assertIn("time budget", summary["stopped"])
        self.assertEqual(summary["guard"]["sent"], 0)

    def test_stop_or_deadline_during_model_load_never_reaches_api(self):
        """#7672: a STOP written while llama.cpp loaded still let one request out. LocalEngine checks before the API."""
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
                        self.assertIn("time budget", dere_run.run(out, fake_calls(), generate, guard, {})["stopped"])
                state = json.loads((out / "guard.json").read_text())
                self.assertEqual((state["sent"], state["unrecorded"], state["cost_usd"]), (0, [], 0.0))
        self.assertEqual(sent, [])

    def test_unclean_exit_is_charged_and_blocks_every_run_dir(self):
        """SIGKILL runs no handler: the next open detects it, charges the in-flight request and blocks every dir."""
        self.killed_runner()
        with self.assertRaisesRegex(run_guard.Refused, "ended uncleanly"):  # another dir, before anyone opens the old one
            with self.guard(out=self.root / "run-khac"):
                pass
        self.assertFalse((self.root / "run-khac").exists())  # refused before touching the other directory
        self.assertTrue(self.stop.exists())
        state = self.state()
        self.assertEqual(state["runs"][0]["end"], "unclean")
        self.assertEqual([u["key"] for u in state["unrecorded"]], ["k1"])
        last = state["runs"][0]
        self.assertEqual(last["ended_at"] - last["last_seen"], LIMITS["call_seconds"])
        with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
            self.go(resume=True)

    def test_orphan_child_blocks_every_attempt_until_gone(self):
        """#7672: a second attempt used to be accepted while a child process was still alive."""
        sleeper = subprocess.Popen(["/bin/sleep", "60"])
        try:
            self.killed_runner(sleeper.pid)
            for _ in range(2):
                with self.assertRaisesRegex(run_guard.Refused, "still alive|is stopped"):
                    self.go(resume=True)
                with self.assertRaisesRegex(run_guard.Refused, "still alive"):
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
                with self.assertRaisesRegex(run_guard.Refused, "Another guarded run is active"):
                    with self.guard(out=out, resume=True):
                        pass

    def test_request_cap_spans_resumes_and_counts_unrecorded(self):
        limits = {**LIMITS, "requests": 4}

        def interrupted(messages, remaining):
            if not sent:
                sent.append(1)
                return {"raw": OK, "usage": {}}
            raise KeyboardInterrupt  # the second request is interrupted, no trace row

        sent = []
        with self.assertRaises(KeyboardInterrupt):
            self.go(interrupted, limits)
        self.assertIn("ended abnormally", json.loads(self.stop.read_text())["reason"])
        self.clear()
        summary = self.go(limits=limits, resume=True)
        self.assertEqual((summary["guard"]["sent"], summary["recorded"], summary["lost_not_resent"]), (4, 3, 1))
        self.assertIn("request cap", summary["stopped"])
        with self.assertRaisesRegex(run_guard.Refused, "request cap"):
            self.go(limits=limits, resume=True)

    def test_zero_max_requests_means_zero(self):
        with self.assertRaisesRegex(run_guard.Refused, "request cap"):
            dere_run.execute(self.args(max_requests=0), fake_calls(), lambda *a: self.fail("started"), lambda: {})

    def test_time_budget_spans_resumes(self):
        now = [1000.0]

        def slow(messages, remaining):
            self.assertLessEqual(remaining, min(30, 50 - (now[0] - 1000)))
            now[0] += 20
            return {"raw": OK, "usage": {}}

        limits = {**LIMITS, "seconds": 50, "call_seconds": 30}
        summary = self.go(slow, limits, clock=lambda: now[0])
        self.assertEqual(summary["recorded"], 3)  # 0, 20, 40 s: sent; 60 s: exhausted
        self.assertIn("time budget", summary["stopped"])
        with self.assertRaisesRegex(run_guard.Refused, "time budget"):
            self.go(slow, limits, resume=True, clock=lambda: now[0])

    def test_resume_gets_only_the_unused_time(self):
        """Bug #7518: the old dere_run reset the full 4 hours on every invocation."""
        now, offered = [0.0], []

        def slow(messages, remaining):
            offered.append(remaining)
            now[0] += 20
            return {"raw": OK, "usage": {}}

        limits = {**LIMITS, "seconds": 50, "call_seconds": 30}
        self.go(slow, limits, calls=fake_calls()[:2], clock=lambda: now[0])  # uses 40 s
        now[0] += 3600  # the pause between runs is not charged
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
        self.assertAlmostEqual(summary["guard"]["cost_usd"], 0.01)  # the measured cost replaces the reservation
        summary = self.go(paid, limits, resume=True)
        self.assertEqual(summary["guard"]["sent"], 4)  # 0.01 + 0.01 + 0.01 + 0.02 > 0.05 at the fifth request
        self.assertIn("cost budget", summary["stopped"])

    def test_unmetered_and_unknown_cost_stay_at_reserved_maximum(self):
        """#7672: a missing measurement or an unfinished request used to be charged 0."""
        limits = {**LIMITS, "cost_usd": 1.0, "call_cost_usd": 1.0}
        sent = []

        def unmetered(messages, remaining):
            sent.append(1)
            return {"raw": OK, "usage": {}}

        summary = self.go(unmetered, limits)
        self.assertEqual((len(sent), summary["guard"]["cost_usd"]), (1, 1.0))
        out = self.root / "do-dang"
        with run_guard.Guard(out, limits, self.root / "khac.STOP") as guard:
            guard.before_send("k1")  # exit without a result
        state = json.loads((out / "guard.json").read_text())
        self.assertEqual((state["cost_usd"], len(state["unrecorded"])), (1.0, 1))

    def test_result_lost_after_response_is_charged_and_not_resent(self):
        """#7672: a failure while handling a response cleared the in-flight mark before the row, then resent."""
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
        with self.assertRaisesRegex(run_guard.Refused, "Limits differ"):
            self.go(limits={**LIMITS, "requests": 1000}, resume=True)

    def test_legacy_trace_needs_complete_reconciled_usage(self):
        self.out.mkdir(mode=0o700)
        (self.out / "trace.jsonl").write_text(json.dumps({"key": dere_run.key("t:1", 0, 0, "reread"),
                                                          "arm": "reread", "status": "ok", "answer": "yes"}) + "\n")
        good = {"seconds": 40, "requests": 3, "cost_usd": 0.0, "source": "fixture"}
        with self.assertRaisesRegex(run_guard.Refused, "guard.json"):
            self.go(resume=True)
        for change, problem in [({"source": "  "}, "reconciliation source"), ({"source": None}, "reconciliation source"),
                                ({"requests": 0}, "sent requests"), ({"requests": None}, "sent requests"),
                                ({"seconds": 0}, "elapsed time"), ({"seconds": None}, "elapsed time"),
                                ({"cost_usd": None}, "reconciled cost")]:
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
        self.assertIn("two consecutive service errors", summary["stopped"])
        self.assertIn("two consecutive service errors", json.loads(self.stop.read_text())["reason"])
        with self.assertRaisesRegex(run_guard.Refused, "is stopped"):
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
        self.assertEqual(result["carry"]["keep"]["correct"], 1)  # a missing output counts as wrong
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
