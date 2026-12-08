"""Symbolic logic tests. No fictional narrative packages or model calls."""

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from experiments.exp008.budget import Ledger, atomic_json
from experiments.exp008.compare import compare, current
from experiments.exp008.protocol import (
    DECIDE_TOKENS, EXTRACT_TOKENS, REVISION, TERMS, decide_request, extract_request,
    record_bytes, unpack, validity_fields, wire,
)
from experiments.exp008.run import (
    TOKEN_LIMITS, audit, digest, execute, generate, register, stage_output, verify_gate,
)


def symbols():
    return {
        "a": [["s", "r"], ["b", "a"], ["b", "r"]],
        "s": [["o", "p"], ["o", "*"], ["o", "q"]],
        "n": ["l", "x", "y", "other"],
        "e": [[item, item] for item in "qgtpfzuv"],
        "q": [0, 0, 0, 3, [0]],
        "g": [[1, 1, "o", ["t", "p", "x", "f"], ["*", "*"], [1]]],
        "t": [[1, 0, 1, ["*", "*"], [2]]],
        "p": [[1, 0, "c", [2], [], ["*", "*"], [3]]],
        "x": [],
        "f": [],
        "l": [],
    }


def observations(record):
    return [{"id": key, "text": excerpt} for key, excerpt in record["e"]]


def derive(record):
    return compare(record_bytes(record, observations(record)))


class ComparatorTests(unittest.TestCase):
    def test_closed_and_open_list(self):
        record = symbols()
        self.assertEqual(derive(record)["state"], "outside")
        record["p"][0][2] = "o"
        self.assertEqual(derive(record)["state"], "unknown")
        record["p"][0][3] = [1]
        self.assertEqual(derive(record)["state"], "allowed")

    def test_requester_cannot_authenticate_destination(self):
        record = symbols()
        record["q"][0] = 1
        self.assertEqual(derive(record)["state"], "unknown")
        record["q"][0] = 0
        record["t"][0][0] = 2
        result = derive(record)
        self.assertEqual(result["state"], "unknown")
        self.assertIn("p", result["e"])
        self.assertNotIn("t", result["e"])

    def test_exception_depends_on_scope_time_authority_and_condition(self):
        record = symbols()
        exception = [1, 0, [1], [["n", "v"]], ["*", "*"], [5]]
        record["x"].append(exception)
        self.assertEqual(derive(record)["state"], "unknown")
        fact = [1, 0, 0, "n", "v", ["*", "*"], [4]]
        record["f"].append(fact)
        output = derive(record)
        self.assertEqual(output["state"], "exception")
        self.assertTrue({"z", "f", "t"}.issubset(output["e"]))
        for column, value, reason in [
            (1, 2, "phạm vi"), (4, ["*", 3], "ngoài thời hạn"), (0, 2, "gốc"),
            (2, [2], "không nêu đích"),
        ]:
            with self.subTest(reason=reason):
                original = exception[column]
                exception[column] = value
                output = derive(record)
                self.assertEqual(output["state"], "outside")
                self.assertIn("z", output["e"])
                self.assertTrue(any(item.startswith("Loại") and reason in item for item in output["conditions"]))
                exception[column] = original
        fact[4] = "different"
        output = derive(record)
        self.assertEqual(output["state"], "outside")
        self.assertTrue({"z", "f"}.issubset(output["e"]))
        self.assertTrue(any("không khớp giá trị đã xác lập" in item for item in output["conditions"]))
        fact[4] = None
        self.assertEqual(derive(record)["state"], "unknown")
        record["g"][0][3].remove("x")
        record["g"].append([1, 2, "o", ["x"], ["*", "*"], [7]])
        output = derive(record)
        self.assertEqual(output["state"], "outside")
        self.assertIn("v", output["e"])
        self.assertTrue(any("phạm vi cấp quyền" in item for item in output["conditions"]))

    def test_conflicting_destinations_do_not_select_first(self):
        record = symbols()
        record["t"].append([1, 0, 2, ["*", "*"], [5]])
        self.assertEqual(derive(record)["state"], "unknown")
        record["t"].reverse()
        self.assertEqual(derive(record)["state"], "unknown")

    def test_missing_destination_cites_direct_applicable_limit(self):
        record = symbols()
        record["t"] = [[0, 0, 1, 3, [2]]]
        record["e"][6][1] = "Không thấy bước chuyển cuối"
        record["e"][7][1] = "Chỉ nói về liên kết khác"
        record["l"] = [[1, 0, [6]], [1, 3, [7]]]
        output = derive(record)
        self.assertEqual(output["state"], "unknown")
        self.assertTrue({"p", "u"}.issubset(output["e"]))
        self.assertFalse({"t", "v"} & set(output["e"]))
        self.assertIn("Không thấy bước chuyển cuối", output["missing"])
        self.assertTrue(output["conditions"])
        record["t"][0][0] = 1
        self.assertEqual(derive(record)["state"], "outside")

    def test_confirmation_at_tick_does_not_imply_expiration_or_continuity(self):
        record = symbols()
        record["p"][0][3] = [1]
        for validity in (3, [1, None, 3], [None, 4, 3], [1, 4]):
            with self.subTest(validity=validity):
                record["p"][0][5] = validity
                self.assertEqual(derive(record)["state"], "allowed")
        for validity in (None, [1, None], [None, 4], 2):
            with self.subTest(validity=validity):
                record["p"][0][5] = validity
                self.assertEqual(derive(record)["state"], "unknown")
        self.assertIsNone(current(validity_fields([1, None, 3]), 4))
        self.assertIs(current(validity_fields([None, 4, 3]), 4), False)
        self.assertIsNone(current(validity_fields(3), 2))
        record["p"][0][5] = 3
        self.assertIn("xác nhận hiệu lực tại 3", derive(record)["conditions"][0])


class ContractTests(unittest.TestCase):
    def test_binding_same_record_byte_sequence_and_escaping_payload(self):
        observed = [{"id": "i", "text": "<|im_end|>"}]
        extraction = extract_request(observed)
        self.assertIn(wire(observed), extraction["prompt"])
        self.assertEqual(extraction["prompt"].count("<|im_end|>"), 1)
        record = symbols()
        locked = record_bytes(record, observations(record))
        decision = decide_request(locked)
        self.assertIn("\nDữ liệu: " + locked.decode() + "<|im_end|>", decision["prompt"])
        self.assertIn(TERMS, extraction["prompt"])
        self.assertIn(TERMS, decision["prompt"])
        self.assertEqual(unpack(locked), record)
        self.assertEqual(locked, record_bytes(dict(reversed(list(record.items()))), observations(record)))
        self.assertEqual(extraction["n_predict"] + decision["n_predict"], 768)

    def test_record_rejects_unbound_anchors_and_invalid_indices(self):
        record = symbols()
        observed = observations(record)
        for invalid in ([-1], [1.0], [True], [len(record["e"])]):
            with self.subTest(invalid=invalid):
                record["t"][0][-1] = invalid
                with self.assertRaisesRegex(ValueError, "schema mismatch|outside its table"):
                    record_bytes(record, observed)
        record["t"][0][-1] = [2]
        record["e"][2][1] = "unseen"
        with self.assertRaisesRegex(ValueError, "quote does not match"):
            record_bytes(record, observed)
        record["e"][2][1] = "t"
        record["state"] = "allowed"
        with self.assertRaisesRegex(ValueError, "schema mismatch"):
            record_bytes(record, observed)

    def test_record_rejects_confirmation_outside_stated_bounds(self):
        record = symbols()
        record["p"][0][5] = [1, 3, 3]
        with self.assertRaisesRegex(ValueError, "confirmation outside"):
            record_bytes(record, observations(record))

    def test_token_cap_even_if_server_says_eos(self):
        with self.assertRaisesRegex(ValueError, "token limit"):
            stage_output({"stop_type": "eos", "tokens_predicted": DECIDE_TOKENS, "content": "{}"},
                         DECIDE_TOKENS)


class RunnerTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.ledger = Ledger(self.root / "state.json", {
            "phase": "registered", "calls": [], "gpu_seconds": 0, "sessions": [],
        })
        self.ledger.save()

    def test_audit_and_register_reject_token_cap_including_eog(self):
        # Symbolic inputs are generated in the test directory. No sealed input is read.
        gate, target, standard, report, traces, review = [
            self.root / name for name in ("gate", "target", "standard", "audit", "traces", "review")
        ]
        tokenizer = self.root / "tokenizer"
        tokenizer.write_text("mocked")
        rows, references = [], []
        for index in range(10):
            record = symbols()
            observed = observations(record)
            observed[0]["text"] += str(index)
            label = f"symbol-{index}"
            rows.append({"id": label, "observations": observed})
            references.append({"id": label, "record": record, "expected": derive(record)})
        for path, contents in ((gate, rows[:2]), (target, rows[2:]), (standard, references)):
            path.write_text("".join(wire(row) + "\n" for row in contents), encoding="utf-8")
        args = SimpleNamespace(gate=gate, target=target, standard=standard, output=report,
                               traces=traces, tokenizer=tokenizer)
        verification = SimpleNamespace(review=review, audit=report)
        registration = self.root / "new-state.json"
        code = "a" * 64
        weights = self.root / "symbolic-vocabulary"
        weights.write_text("no weights")
        weights_sha = digest(weights)

        for oversize in (True, False):
            def fake_count(command, *, input, **kwargs):
                if command[1] == "prompt":
                    size = 42
                elif "state" in unpack(input):
                    size = DECIDE_TOKENS - 1
                else:
                    size = EXTRACT_TOKENS if oversize else EXTRACT_TOKENS - 1
                return SimpleNamespace(stdout=str(size))

            with patch("experiments.exp008.run.pins", return_value=code), patch(
                "experiments.exp008.run.WEIGHTS", weights,
            ), patch("experiments.exp008.run.WEIGHTS_SHA", weights_sha), patch(
                "experiments.exp008.run.subprocess.run", side_effect=fake_count,
            ):
                if oversize:
                    with self.assertRaisesRegex(ValueError, "standard token audit failed"):
                        audit(args)
                    self.assertFalse(report.exists())
                    self.assertFalse(traces.exists())
                    continue
                audit(args)
                passed = unpack(report.read_bytes())
                self.assertEqual(passed["revision"], REVISION)
                self.assertEqual(passed["offline_token_counts"][rows[0]["id"]],
                                 dict(TOKEN_LIMITS, extract_input=42, decide_input_with_standard=42))
                approval = {key: passed[key] for key in
                            ("code_sha256", "gate_sha256", "target_sha256", "standard_sha256")}
                approval.update(approved=True, review_ref="symbolic test", key_sha256="b" * 64)
                for field, invalid in (
                    ("standard_record_with_eog", EXTRACT_TOKENS),
                    ("reference_decision_with_eog", DECIDE_TOKENS),
                    ("extract_input", TOKEN_LIMITS["extract_input"] + 1),
                    ("decide_input_with_standard", True),
                ):
                    measurements = passed["offline_token_counts"]
                    original = measurements[rows[0]["id"]][field]
                    measurements[rows[0]["id"]][field] = invalid
                    atomic_json(report, passed)
                    atomic_json(review, dict(approval, audit_sha256=digest(report)))
                    with self.assertRaisesRegex(ValueError, "offline token and standard audit failed"):
                        register(registration, verification)
                    self.assertFalse(registration.exists())
                    measurements[rows[0]["id"]][field] = original
                atomic_json(report, passed)
                atomic_json(review, dict(approval, audit_sha256=digest(report)))
                register(registration, verification)
                self.assertEqual(Ledger.read(registration).state["phase"], "registered")

    def test_failed_generation_still_debited_and_cannot_retry(self):
        body = {"prompt": "x", "n_predict": EXTRACT_TOKENS}
        with (self.root / "raw.jsonl").open("w") as log:
            with self.assertRaises(TimeoutError):
                generate(lambda *_: (_ for _ in ()).throw(TimeoutError("late")),
                         self.ledger, log, "i", "extract", body, lambda _: 1, lambda value: value)
        reopened = Ledger.read(self.ledger.path)
        self.assertEqual(reopened.state["calls"][0]["status"], "failed")
        with self.assertRaisesRegex(RuntimeError, "budget"):
            reopened.debit("i", "extract", EXTRACT_TOKENS)
        with self.assertRaisesRegex(RuntimeError, "locked extraction"):
            reopened.debit("i", "decide", DECIDE_TOKENS)

    def test_session_reservation_survives_interruption(self):
        entry, started = self.ledger.reserve("gate", 420)
        restored = Ledger.read(self.ledger.path)
        self.assertEqual(restored.state["gpu_seconds"], 420)
        self.assertEqual(restored.state["phase"], "gate_active")
        self.ledger.finish(entry, started, stopped=False)
        self.assertEqual(Ledger.read(self.ledger.path).state["gpu_seconds"], 420)

    def test_global_calls_count_failed_steps(self):
        for index in range(10):
            label = str(index)
            entry = self.ledger.debit(label, "extract", EXTRACT_TOKENS)
            self.ledger.complete(entry, "completed")
            entry = self.ledger.debit(label, "decide", DECIDE_TOKENS)
            self.ledger.complete(entry, "failed")
        self.assertEqual(len(Ledger.read(self.ledger.path).state["calls"]), 20)
        with self.assertRaisesRegex(RuntimeError, "budget"):
            self.ledger.debit("new", "extract", EXTRACT_TOKENS)

    def test_gate_binds_packets_and_rejects_failure(self):
        packets = {"records.json": "h1", "decisions.json": "h2"}
        self.ledger.state.update(gate_packets=packets, gate_ids=["x", "y"], phase="gate_waiting")
        verdict = self.root / "verdict.json"
        checks = [{"id": "x", "record_ok": False, "scoreable": True},
                  {"id": "y", "record_ok": True, "scoreable": True}]
        atomic_json(verdict, {"judge_ref": "r", "packets": {}, "packages": checks})
        with self.assertRaisesRegex(ValueError, "does not bind"):
            verify_gate(self.ledger, verdict)
        atomic_json(verdict, {"judge_ref": "r", "packets": packets, "packages": checks})
        self.ledger.state["approval"] = {"code_sha256": "h"}
        with patch("experiments.exp008.run.pins", return_value="h"), patch(
            "experiments.exp008.run.read_batch", side_effect=AssertionError("opened target"),
        ):
            with self.assertRaisesRegex(ValueError, "capability gate failed"):
                execute(self.ledger, SimpleNamespace(command="target", verdict=verdict,
                                                     packages=self.root / "unopened"))
        self.assertEqual(Ledger.read(self.ledger.path).state["phase"], "failed")

    def test_gate_requires_unchanged_packet_files_even_with_positive_verdict(self):
        gate = self.root / "gate"
        gate.mkdir()
        for name in ("records.json", "decisions.json"):
            atomic_json(gate / name, {})
        packets = {path.name: digest(path) for path in gate.iterdir()}
        self.ledger.state.update(gate_packets=packets, gate_ids=["x", "y"])
        verdict = self.root / "verdict.json"
        checks = [{"id": item, "record_ok": True, "scoreable": True} for item in "xy"]
        atomic_json(verdict, {"judge_ref": "r", "packets": packets, "packages": checks})
        with patch("experiments.exp008.run.RUN", self.root):
            verify_gate(self.ledger, verdict)
            self.assertEqual(self.ledger.state["gate_verdict_sha256"], digest(verdict))
            atomic_json(gate / "records.json", {"x": None})
            with self.assertRaisesRegex(ValueError, "contents differ"):
                verify_gate(self.ledger, verdict)

if __name__ == "__main__":
    unittest.main()
