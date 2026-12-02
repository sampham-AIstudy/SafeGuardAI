"""Agent assembly behavior with independent inputs and injected model replies."""

import asyncio
from dataclasses import replace
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import test_agent_controller as agent
from test_adapter_composition import ToyGateway, toy_event, toy_norm
from test_warning import assessment
from safeguard.adapters import Adapter
from safeguard.adapters.demo import create_demo_adapter
from safeguard.demo import demo_limits
from safeguard.detection.assessment import SCAM_PROFILE
from safeguard.detection.execution_host import DetectionCancelled
from safeguard.detection.intake import DetectionRequest
from safeguard.detection.service import read_committed_assessment
from safeguard.detection.tools.readers import Utf8TextReader
from safeguard.ingress import AccessContext, ConversationIngress, IngressError, ProcessingLimits
from safeguard.memory.conversation_status import ConversationKey, HistoryError, StateError
from safeguard.memory.original_assets import AssetError, AssetKey
from safeguard.runtime import open_agent_runtime
from safeguard.warning import WarningPolicy


ACCESS = AccessContext("runtime-check-account", frozenset(("independent-workshop",)))
KEY = ConversationKey("demo", ACCESS.account_id, "independent-workshop")
FILE = b"A fresh storage fixture: the workshop starts at eleven.\n"


def output(request):
    return agent.envelope(request, dict(kind="structured_result", profile=SCAM_PROFILE.identity(),
        payload=dict(verdict="insufficient_evidence", rationale="Independent protocol control; no model inference."),
        supporting=[], counter=[], unresolved=[dict(observation_number=1, part_index=0)]))


class AgentRuntimeTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def runtime(self, client, **changes):
        values = dict(root=self.root, adapter=create_demo_adapter(), limits=demo_limits(), client=client,
            settings=agent.SETTINGS, input_fit=lambda binding, request: True,
            reader=Utf8TextReader(8192, 8192))
        values.update(changes)
        return open_agent_runtime(**values)

    def record(self, runtime, ident="workshop-first", context=ACCESS):
        common = create_demo_adapter().receive(dict(thread=KEY.conversation_id, id=ident,
            author="workshop-host", body="The independently authored workshop starts at eleven."),
            account_id=ACCESS.account_id, conversation_id=KEY.conversation_id)
        return runtime.intake.record(common, context)

    async def test_analysis_and_exact_prefix_continue_after_reopening(self):
        client = agent.ScriptedClient([lambda binding, request: output(request)] * 2)
        with self.runtime(client) as runtime:
            first = self.record(runtime)
            result = await runtime.detection.run(first)
            self.assertEqual(result.status, "completed")
            self.assertEqual((result.commit_status, result.late_commit), ("committed", False))
            saved = runtime.memory.detector.snapshot(ACCESS, first.boundary)
            self.assertEqual(saved.records[0].payload(), result.to_dict())
        with self.runtime(client) as runtime:
            self.assertEqual(runtime.memory.detector.snapshot(ACCESS, first.boundary), saved)
            second = self.record(runtime, "workshop-second")
            result = await runtime.detection.run(second)
            self.assertEqual(result.status, "completed")
            self.assertEqual(result.to_dict()["observed_count"], 2)
            self.assertEqual(runtime.memory.detector.snapshot(ACCESS, second.boundary).version, 2)
            self.assertEqual(runtime.memory.observations.snapshot(ACCESS, first.boundary).observed_count, 1)
        self.assertEqual([binding.prepared.observed_count for binding in client.bindings], [1, 2])

    async def test_reader_uses_persisted_original_and_returns_actual_tool_observation(self):
        common = create_demo_adapter().receive(dict(thread=KEY.conversation_id, id="with-file", author="host",
            content_parts=[dict(kind="text", text="A fresh workshop fixture is attached."),
                dict(kind="file", asset_id="workshop")],
            assets=[dict(asset_id="workshop", filename="workshop.txt")]),
            account_id=ACCESS.account_id, conversation_id=KEY.conversation_id)
        asset_key = AssetKey.from_message(common, "workshop")
        with self.runtime(agent.ScriptedClient([])) as runtime:
            with io.BytesIO(FILE) as stream:
                runtime.originals.put_batch(ACCESS, {asset_key: stream})
            request = runtime.intake.record(common, ACCESS)

        def finish(binding, request):
            trace = json.loads(binding.trace_json)
            self.assertEqual([entry["kind"] for entry in trace], ["model_exchange", "tool_observation"])
            evidence = trace[-1]["outcome"]["payload"]
            self.assertEqual(evidence["status"], "extracted")
            self.assertEqual(evidence["segments"][0]["text"], FILE.decode())
            self.assertEqual(evidence["source_ref"], dict(observation_number=1, part_index=1))
            return output(request)

        client = agent.ScriptedClient([agent.calls(("read-original", "read-evidence",
            dict(observation_number=1, part_index=1))), finish])
        with self.runtime(client) as runtime:
            result = await runtime.detection.run(request)
            self.assertEqual(result.status, "completed")
            self.assertEqual(result.to_dict()["usage"]["model_calls"], 2)
            self.assertEqual(runtime.originals.read(ACCESS, asset_key), FILE)

    async def test_provider_failure_preserves_observed_history_without_an_analysis(self):
        with self.runtime(agent.ScriptedClient([RuntimeError("PRIVATE_PROVIDER_DETAIL")])) as runtime:
            request = self.record(runtime)
            result = await runtime.detection.run(request)
            self.assertNotEqual(result.status, "completed")
            self.assertIsNone(result.to_dict()["assessment"])
            self.assertNotIn("PRIVATE_PROVIDER_DETAIL", result.json_bytes.decode())
            self.assertEqual(runtime.memory.detector.snapshot(ACCESS, request.boundary).version, 0)
        with self.runtime(agent.ScriptedClient([])) as runtime:
            self.assertEqual(runtime.memory.observations.snapshot(ACCESS, request.boundary).observed_count, 1)
            self.assertEqual(runtime.memory.detector.snapshot(ACCESS, request.boundary).records, ())

    async def test_unauthorized_input_and_cross_account_state_access_are_rejected(self):
        client = agent.ScriptedClient([])
        with self.runtime(client) as runtime:
            with self.assertRaises(HistoryError):
                self.record(runtime, context=AccessContext("another-account", ACCESS.conversations))
            request = self.record(runtime)
            with self.assertRaises(StateError):
                runtime.memory.detector.snapshot(AccessContext("another-account", ACCESS.conversations), request.boundary)
        self.assertEqual(client.bindings, [])

    async def test_setup_error_releases_both_store_locks(self):
        with self.assertRaises(ValueError):
            with self.runtime(lambda binding, request: None):
                self.fail("Synchronous model client must fail assembly")
        with self.runtime(agent.ScriptedClient([])) as runtime:
            self.assertEqual(runtime.memory.observations.stats["messages"], 0)
            self.assertEqual(runtime.originals.stats["files"], 0)

    async def test_cancellation_closes_resources_and_keeps_observation(self):
        entered = asyncio.Event()

        async def pending(binding, request):
            entered.set()
            await asyncio.Event().wait()

        client = agent.ScriptedClient([pending])
        with self.runtime(client) as runtime:
            request = self.record(runtime)
            task = asyncio.create_task(runtime.detection.run(request))
            await entered.wait()
            task.cancel()
            with self.assertRaises(DetectionCancelled) as caught:
                await task
            self.assertEqual(caught.exception.run_id, caught.exception.outcome.to_dict()["run_id"])
            self.assertEqual(caught.exception.outcome.commit_status, "not_attempted")
        with self.runtime(agent.ScriptedClient([])) as runtime:
            self.assertEqual(runtime.memory.observations.snapshot(ACCESS, request.boundary).observed_count, 1)
            self.assertEqual(runtime.memory.detector.snapshot(ACCESS, request.boundary).version, 0)

    async def test_deadline_does_not_commit_or_return_a_benign_assessment(self):
        async def slow(binding, request):
            await asyncio.sleep(10)
        limits = demo_limits()
        limits = replace(limits, execution=replace(limits.execution, timeout_seconds=0.01))
        with self.runtime(agent.ScriptedClient([slow]), limits=limits) as runtime:
            request = self.record(runtime)
            result = await runtime.detection.run(request)
            self.assertEqual(result.status, "timeout")
            self.assertEqual(result.commit_status, "not_attempted")
            self.assertIsNone(result.to_dict()["assessment"])
            self.assertEqual(runtime.memory.detector.snapshot(ACCESS, request.boundary).records, ())

    async def test_deadline_at_commit_admission_does_not_attempt_write(self):
        loop = asyncio.get_running_loop()
        clock = loop.time
        elapsed = 0
        with self.runtime(agent.ScriptedClient([lambda binding, request: output(request)])) as runtime:
            request = self.record(runtime)
            envelope = runtime.detection.host._outcome

            def build(*args):
                nonlocal elapsed
                result = envelope(*args)
                if result.status == "completed":
                    elapsed = 60
                return result

            with (patch.object(loop, "slow_callback_duration", float("inf")),
                  patch.object(loop, "time", side_effect=lambda: clock() + elapsed),
                  patch.object(runtime.detection.host, "_outcome", side_effect=build),
                  patch.object(runtime.memory.detector, "commit") as commit):
                result = await runtime.detection.run(request)
                commit.assert_not_called()
            self.assertEqual((result.status, result.commit_status), ("timeout", "not_attempted"))
            self.assertIsNone(read_committed_assessment(runtime.memory, request))

    async def test_cancellation_pending_at_commit_admission_never_writes(self):
        loop = asyncio.get_running_loop()
        with self.runtime(agent.ScriptedClient([lambda binding, request: output(request)])) as runtime:
            request = self.record(runtime)
            build = runtime.detection.host._outcome

            def cancel_admission(*args):
                outcome = build(*args)
                if outcome.status == "completed":
                    loop.call_soon(asyncio.current_task().cancel)
                return outcome

            with (patch.object(runtime.detection.host, "_outcome", side_effect=cancel_admission),
                  patch.object(runtime.memory.detector, "commit") as commit,
                  self.assertRaises(DetectionCancelled) as caught):
                await runtime.detection.run(request)
            commit.assert_not_called()
            self.assertEqual(caught.exception.outcome.commit_status, "not_attempted")
            self.assertIsNone(read_committed_assessment(runtime.memory, request))

    async def test_confirmed_rejection_is_distinct_from_uncertain_commit_and_recovery(self):
        client = agent.ScriptedClient([lambda binding, request: output(request)] * 2)
        with self.runtime(client) as runtime:
            request = self.record(runtime)
            commit = runtime.memory.detector.commit
            with patch.object(runtime.memory.detector, "commit", side_effect=StateError("state_conflict")):
                rejected = await runtime.detection.run(request)
            self.assertEqual((rejected.status, rejected.code, rejected.commit_status),
                             ("failed", "state_commit_failed", "rejected"))
            self.assertIsNone(read_committed_assessment(runtime.memory, request))

            def lost_confirmation(*args, **kwargs):
                commit(*args, **kwargs)
                raise StateError("state_commit_uncertain")

            with patch.object(runtime.memory.detector, "commit", side_effect=lost_confirmation):
                uncertain = await runtime.detection.run(request)
            self.assertEqual((uncertain.status, uncertain.code, uncertain.commit_status),
                             ("failed", "state_commit_uncertain", "uncertain"))
            self.assertIsNone(uncertain.to_dict()["assessment"])
        with self.runtime(client) as runtime:
            recovered = read_committed_assessment(runtime.memory, request, operation_id=uncertain.operation_id)
            self.assertEqual(recovered.commit_status, "committed")
            self.assertEqual(recovered.operation_id, uncertain.operation_id)
            self.assertIsNone(recovered.late_commit)
            self.assertIsNone(read_committed_assessment(runtime.memory, request, operation_id=rejected.operation_id))
            self.assertEqual(len(client.requests), 2)

    async def test_alternate_source_file_scope_warning_and_recovery_through_durable_runtime(self):
        data = "Tài liệu thử nghiệm. Không thực hiện chuyển tiền.\n".encode()
        access = AccessContext("fixture-account", frozenset({"toy-room"}), source=ToyGateway.source)
        other_source = replace(access, source="demo")

        def with_attachments(envelope):
            native = envelope["payload"]
            if (native["room"], native["note_id"], native["writer"]) != tuple(
                    envelope[k] for k in ("conversation_id", "message_id", "sender_id")):
                raise ValueError("identity mismatch")
            message = toy_norm(envelope)
            if attachment := native.get("document"):
                message["content_parts"].append(dict(kind="file", asset_id=attachment["identifier"]))
                message["assets"].append(dict(asset_id=attachment["identifier"], filename=attachment["name"],
                    declared_media_type=None, declared_size_bytes=len(data), source_status="unknown",
                    processing_status="not_requested"))
            return message

        adapter = Adapter(gateway_factory=ToyGateway, norm=with_attachments)
        event = dict(toy_event(0), note="Hãy đọc tài liệu tiếng Việt này.",
                     document=dict(identifier="note", name="notice.txt"))

        def reads_evidence(binding, request):
            observed = json.loads(binding.trace_json)[-1]["outcome"]["payload"]
            self.assertEqual(observed["segments"][0]["text"], data.decode())
            self.assertEqual(binding.prepared.to_dict()["source"], ToyGateway.source)
            self.assertEqual(binding.prepared.observed_count, 1)
            reply = assessment("scam", 1)
            reply["supporting"][0]["part_index"] = 1
            return agent.envelope(request, reply)

        client = agent.ScriptedClient([agent.calls(("note-call", "read-evidence",
            dict(observation_number=1, part_index=1))), reads_evidence,
            assessment("no_scam_evidence", 2, counter=(2,))])
        first = None
        limits = demo_limits()
        processing = ProcessingLimits(1, 1, 32768, 1, 1, 15)
        for reopening in (False, True):
            with self.runtime(client, adapter=adapter) as runtime:
                policy = WarningPolicy(runtime.memory, warn_on_scam=True)
                if first is not None:
                    committed = read_committed_assessment(runtime.memory, first)
                    self.assertEqual(policy.apply(first, committed).reason, "duplicate_assessment")
                    self.assertEqual(len(client.requests), 2)
                    history = runtime.memory.observations.snapshot(access, first.boundary)
                    asset = AssetKey.from_message(history.messages[0], "note")
                    self.assertEqual(runtime.originals.read(access, asset), data)
                    with self.assertRaises(AssetError):
                        runtime.originals.read(other_source, asset)
                    with self.assertRaises(HistoryError):
                        runtime.memory.observations.snapshot(other_source, first.boundary)

                decisions = []

                async def consume(snapshot):
                    head = runtime.memory.observations.head(access, snapshot.key)
                    request = DetectionRequest(head, access)
                    decisions.append((request, policy.apply(request, await runtime.detection.run(request))))

                async with ConversationIngress(consume, adapter=adapter, intake=runtime.intake,
                        input_limits=limits.input, processing_limits=processing) as ingress:
                    if reopening:
                        ticket = ingress.submit(dict(toy_event(1), note="Tài liệu trên là tình huống diễn tập."), access)
                    else:
                        with self.assertRaises(IngressError):
                            ingress.submit(event, other_source)
                        with io.BytesIO(data) as stream:
                            ticket = ingress.submit_files(event, {"note": stream}, access, store=runtime.originals)
                    self.assertEqual((await ticket.wait()).status, "completed")
                request, decision = decisions[0]
                if reopening:
                    self.assertEqual((request.boundary.observed_count, decision.action), (2, "retract"))
                    self.assertEqual(policy.current_correction(access, request.boundary.key).supporting[0].observation_number, 2)
                else:
                    first = request
                    self.assertEqual(decision.action, "warn")
                    self.assertEqual(decision.active.supporting[0].part_index, 1)
                    normalized = adapter.receive(event, account_id=access.account_id, conversation_id="toy-room")
                    normalized["content_parts"][0]["text"] = "Forged common text"
                    with self.assertRaisesRegex(HistoryError, "invalid_normalized_message"):
                        runtime.intake.record(normalized, access)
        self.assertEqual(len(client.requests), 3)
