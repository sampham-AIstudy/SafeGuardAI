"""Shared Detection assembly; selecting a controller does not change other blocks."""

import inspect

from safeguard.memory.conversation_status import (
    ConversationStatus, SourceReference, StateError, StateReceipt, StateWrite,
)
from safeguard.detection.execution_host import ControllerSpec, DetectionOutcome, ExecutionError, ExecutionHost, _async_callable
from safeguard.detection.intake import DetectionRequest
from safeguard.detection.model_contract import encoded


def read_committed_assessment(memory: ConversationStatus, request: DetectionRequest,
                              *, expected: DetectionOutcome | None = None,
                              operation_id: str | None = None) -> DetectionOutcome | None:
    """Read the current committed assessment for exactly this scoped prefix.

    If supplied, expected must match the stored assessment in full. After an
    uncertain write, reopen Memory and pass the operation ID for reconciliation.
    None may also mean the attempted assessment has since been superseded.
    This lookup does not reconstruct the original execution timing.
    """
    if type(request) is not DetectionRequest:
        raise ExecutionError("invalid_request")
    snapshot = memory.detector.snapshot(request.context, request.boundary)
    saved = next((record for record in snapshot.records
                  if (record.namespace, record.record_id, record.boundary) == ("analysis", "latest", request.boundary)), None)
    if saved is None or (expected is not None and saved.payload_json != encoded(expected.to_dict())):
        return None
    document = saved.payload()
    key = request.boundary.key
    if (document.get("status"), document.get("code"), document.get("observed_count")) != (
            "completed", "ok", request.boundary.observed_count):
        return None
    if any(document.get(field) != getattr(key, field) for field in ("source", "account_id", "conversation_id")):
        return None
    if operation_id is not None and document["run_id"] != operation_id:
        return None
    return DetectionOutcome(document["status"], document["code"], saved.payload_json, commit_status="committed")


class DetectionService:
    """Bind exact observed/derived boundaries and commit only validated assessments.

    A failed/uncertain commit returns no assessment. Its run_id is the Memory
    operation identity for diagnosis; automatic retries or stale-result overwrite
    are deliberately absent. The same service accepts any ControllerSpec.
    """

    def __init__(self, *, host: ExecutionHost, memory: ConversationStatus,
                 controller: ControllerSpec, allowed_capabilities: frozenset[str], select_initial_state=None):
        if type(host) is not ExecutionHost or type(memory) is not ConversationStatus or type(controller) is not ControllerSpec:
            raise ExecutionError("invalid_detection_configuration")
        if host.intake.history is not memory.observations:
            raise ExecutionError("invalid_detection_memory")
        if type(allowed_capabilities) is not frozenset:
            raise ExecutionError("invalid_capability_grants")
        if select_initial_state is not None and (not callable(select_initial_state) or _async_callable(select_initial_state)):
            raise ExecutionError("invalid_state_selector")
        self.host, self.memory, self.controller = host, memory, controller
        self.allowed_capabilities = allowed_capabilities
        self.select_initial_state = select_initial_state

    async def run(self, request):
        if type(request) is not DetectionRequest:
            raise ExecutionError("invalid_request")
        snapshot = self.memory.detector.snapshot(request.context, request.boundary)
        # Explicitly expose only Memory revision metadata to the controller. A model's
        # visible-state selector still needs to opt in to any of these fields.
        initial = encoded(dict(memory_version=snapshot.version)) if self.select_initial_state is None else self.select_initial_state(snapshot)
        if inspect.iscoroutine(initial):
            initial.close()
            raise ExecutionError("invalid_initial_state")

        def commit(invocation, outcome):
            document = outcome.to_dict()
            references = tuple(SourceReference(*key) for key in sorted({
                (ref["observation_number"], ref["part_index"])
                for group in ("supporting", "counter", "unresolved") for ref in document[group]}))
            receipt = self.memory.detector.commit(request.context, request.boundary,
                expected_version=snapshot.version, operation_id=invocation.run_id,
                writes=(StateWrite("analysis", "latest", outcome.json_bytes, references),))
            if (type(receipt) is not StateReceipt or receipt.boundary != request.boundary
                    or receipt.operation_id != invocation.run_id):
                raise StateError("state_commit_uncertain")

        return await self.host.run(request, strategy=self.controller,
            allowed_capabilities=self.allowed_capabilities, initial_state_json=initial, commit=commit)
