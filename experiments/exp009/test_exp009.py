"""Offline regressions for the registered pair and the fail-closed run path."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments.exp009 import run


class RunTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.canon = run.materials()
        self.state = {"calls": [], "items": []}
        self.sent = []

    def prepare(self, _):
        return 600, "a" * 64

    def simulate(self, body):
        # The append must already be durable before the transport is entered.
        self.assertEqual(len(self.state["calls"]), len(self.sent) + 1)
        self.assertEqual(self.state["calls"][-1]["status"], "reserved")
        stage = self.state["calls"][-1]["stage"]
        case = self.state["calls"][-1]["case"]
        final = self.canon[case].decode() if stage == "extract" else run.wire(run.compare(self.canon[case]))
        self.sent.append(body)
        return {"usage": {"prompt_tokens": 600, "completion_tokens": 650, "total_tokens": 1250},
                "choices": [{"finish_reason": "stop",
                             "message": {"role": "assistant", "content": final,
                                         "reasoning_content": "ignored"}}]}

    def test_exact_six_and_shared_record_bytes(self):
        run.run_pair(self.cases, self.canon, self.prepare, self.simulate, self.state, lambda: None)
        self.assertEqual(len(self.sent), 6)
        self.assertEqual([c["stage"] for c in self.state["calls"]],
                         ["extract", "extract", "standard", "standard", "extracted", "extracted"])
        self.assertEqual(len(self.state["items"]), 10)
        advice = [i for i in self.state["items"] if i["method"] == "rules"]
        for offset, item in enumerate(advice, start=2):
            self.assertEqual(self.sent[offset]["messages"][1]["content"].split("\n", 1)[1], item["record"])

    def test_transport_failure_is_spent_and_stops(self):
        def fail(body):
            self.simulate(body)
            raise TimeoutError("mock transport loss")

        with self.assertRaises(TimeoutError):
            run.run_pair(self.cases, self.canon, self.prepare, fail, self.state, lambda: None)
        self.assertEqual(len(self.sent), 1)
        self.assertEqual([c["status"] for c in self.state["calls"]], ["failed"])

    def test_length_stop_hides_all_downstream_calls(self):
        def incomplete(body):
            response = self.simulate(body)
            response["choices"][0]["finish_reason"] = "length"
            return response

        with self.assertRaisesRegex(ValueError, "unfinished"):
            run.run_pair(self.cases, self.canon, self.prepare, incomplete, self.state, lambda: None)
        self.assertEqual((len(self.sent), len(self.state["items"])), (1, 0))

    def test_context_rejected_before_inference(self):
        with self.assertRaisesRegex(ValueError, "token bounds"):
            run.run_pair(self.cases, self.canon, lambda _: (3073, "a" * 64),
                         self.simulate, self.state, lambda: None)
        self.assertEqual(self.state["calls"], [])

    def test_hard_limit_refuses_seventh(self):
        self.state["calls"] = [{} for _ in range(6)]
        with self.assertRaisesRegex(RuntimeError, "six-call limit"):
            run.run_pair(self.cases, self.canon, self.prepare, self.simulate, self.state, lambda: None)
        self.assertEqual(len(self.sent), 0)

    def test_missing_approval_stops_before_resources_or_backend(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(run, "manifest", return_value="a" * 64), \
                patch.object(run, "verified_resources") as resources, patch.object(run, "backend") as backend:
            with self.assertRaises(FileNotFoundError):
                run.execute(Path(temp) / "no-review.json")
            resources.assert_not_called()
            backend.assert_not_called()

    def test_invalid_source_preserved_for_advice_scoring(self):
        advice = run.compare(next(iter(self.canon.values())))
        advice["e"] = ["fabricated"]
        self.assertEqual(run.valid_advice(advice)["e"], ["fabricated"])

    def test_one_shot_lock_survives_a_failed_session(self):
        with tempfile.TemporaryDirectory() as temp, patch.multiple(
            run, RUN=Path(temp) / "one-session", manifest=lambda *_: "a" * 64,
            approved=lambda *_: "b" * 64, ensure_isolated=lambda: None, verified_resources=lambda: None,
        ), patch.object(run, "backend", side_effect=RuntimeError("mock startup error")) as backend:
            with self.assertRaisesRegex(RuntimeError, "mock startup"):
                run.execute(Path(temp))
            with self.assertRaises(FileExistsError):
                run.execute(Path(temp))
            self.assertEqual(backend.call_count, 1)
            self.assertEqual(run.read_json(run.RUN / "private-state.json")["calls"], [])

    def test_blind_displays_neither_arm_nor_method(self):
        run.run_pair(self.cases, self.canon, self.prepare, self.simulate, self.state, lambda: None)
        rows, key = run.blind(self.state["items"], self.cases)
        self.assertEqual(len(rows), 10)
        self.assertTrue(all(not ({"case", "arm", "method"} & set(row)) for row in rows))
        self.assertEqual({row["blind_id"] for row in rows}, key.keys())


if __name__ == "__main__":
    unittest.main()
