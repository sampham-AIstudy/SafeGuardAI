"""Decide and persist local warning actions from scoped Detection results."""

from dataclasses import asdict, dataclass

from safeguard.detection.assessment import ScamAssessment
from safeguard.detection.execution_host import DetectionOutcome
from safeguard.detection.intake import DetectionRequest
from safeguard.detection.model_contract import encoded
from safeguard.detection.service import read_committed_assessment
from safeguard.memory.conversation_status import HistoryError, SourceReference, StateError, StateProfile, StateWrite


@dataclass(frozen=True, slots=True)
class WarningNotice:
    rationale: str
    observed_count: int
    supporting: tuple[SourceReference, ...]


@dataclass(frozen=True, slots=True)
class WarningDecision:
    action: str
    reason: str
    active: WarningNotice | None
    correction: WarningNotice | None = None


def _notice(value):
    if value is None:
        return None
    if (type(value) is not dict or set(value) != {"rationale", "observed_count", "supporting"}
            or type(value["rationale"]) is not str or not value["rationale"].strip()
            or type(value["observed_count"]) is not int or value["observed_count"] < 1
            or type(value["supporting"]) is not list or not value["supporting"]):
        raise ValueError("invalid_warning_notice")
    refs = tuple(SourceReference(**ref) for ref in value["supporting"])
    if len(set(refs)) != len(refs) or any(ref.observation_number > value["observed_count"] for ref in refs):
        raise ValueError("invalid_warning_notice")
    return WarningNotice(value["rationale"], value["observed_count"], refs)


_STORED_REASONS = {
    "warn": {"scam"},
    "update": {"new_evidence"},
    "retract": {"counterevidence"},
    "no_action": {"no_scam_evidence", "insufficient_evidence", "same_evidence", "warnings_disabled"},
}


def _validate_warning(value):
    fields = {"assessment_run_id", "action", "reason", "active"}
    retracting = value.get("action") == "retract"
    if retracting:
        fields.add("correction")
    if (set(value) != fields
            or type(value["assessment_run_id"]) is not str or not value["assessment_run_id"]
            or value["reason"] not in _STORED_REASONS.get(value["action"], ())):
        raise ValueError("invalid_warning_decision")
    active = _notice(value["active"])
    if active is None and value["action"] in {"warn", "update"}:
        raise ValueError("invalid_warning_decision")
    if retracting and (active is not None or _notice(value["correction"]) is None):
        raise ValueError("invalid_warning_decision")


WARNING_PROFILE = StateProfile("warning-decision", "1.0", _validate_warning)


def _decision(assessment, observed_count, active, warn_on_scam):
    verdict = assessment.verdict
    if verdict == "no_scam_evidence" and active is not None:
        refs = tuple(ref for ref in assessment.counter if ref.observation_number > active.observed_count)
        if refs:
            correction = WarningNotice(assessment.rationale, observed_count, refs)
            return WarningDecision("retract", "counterevidence", None, correction)
    if verdict != "scam":
        return WarningDecision("no_action", verdict, active)
    if not warn_on_scam:
        return WarningDecision("no_action", "warnings_disabled", active)
    refs = assessment.supporting
    if active is not None:
        new_support = set(refs).difference(active.supporting)
        new_counter = any(ref.observation_number > active.observed_count for ref in assessment.counter)
        if not new_support and not new_counter:
            return WarningDecision("no_action", "same_evidence", active)
    notice = WarningNotice(assessment.rationale, observed_count, refs)
    return WarningDecision("warn", "scam", notice) if active is None else WarningDecision("update", "new_evidence", notice)


class WarningPolicy:
    """Apply a scoped result only while its committed analysis and prefix are current."""

    def __init__(self, memory, *, warn_on_scam: bool):
        if type(warn_on_scam) is not bool:
            raise ValueError("invalid_warning_settings")
        self._memory = memory
        self._warn_on_scam = warn_on_scam

    def _current_notice(self, context, key, field):
        head = self._memory.observations.head(context, key)
        snapshot = self._memory.warning_history.snapshot(context, head)
        record = next((record for record in snapshot.records if record.record_id == "latest"), None)
        return None if record is None else _notice(record.payload().get(field))

    def current(self, context, key):
        return self._current_notice(context, key, "active")

    def current_correction(self, context, key):
        return self._current_notice(context, key, "correction")

    def _repeats_active_support(self, request, assessment, active):
        """Recognize a single, consecutive copy without weakening evidence checks."""
        count = request.boundary.observed_count
        if count != active.observed_count + 1 or len(active.supporting) != 1:
            return False
        old, = active.supporting
        new = SourceReference(count, old.part_index)
        if (old.observation_number != count - 1 or set(assessment.supporting) - {old} != {new}
                or any(ref.observation_number == count for ref in assessment.counter)):
            return False
        try:
            snapshot = self._memory.observations.snapshot(request.context, request.boundary)
        except HistoryError:
            # The regular update is still authorized when the optional comparison is unavailable.
            return False
        previous, current = snapshot.messages[-2:]
        return (previous["sender_id"] == current["sender_id"] and not current["is_from_observed_account"]
                and not previous["assets"] and not current["assets"]
                and previous["content_parts"] == current["content_parts"]
                and all(part["kind"] == "text" for part in current["content_parts"]))

    def apply(self, request: DetectionRequest, outcome: DetectionOutcome) -> WarningDecision:
        if type(request) is not DetectionRequest or type(outcome) is not DetectionOutcome:
            raise ValueError("invalid_warning_input")
        boundary, context = request.boundary, request.context
        head = self._memory.observations.head(context, boundary.key)
        snapshot = self._memory.warning_history.snapshot(context, head)
        latest = next((record.payload() for record in snapshot.records if record.record_id == "latest"), None)
        active = None if latest is None else _notice(latest["active"])
        if head != boundary:
            return WarningDecision("no_action", "stale_boundary", active)
        if outcome.status != "completed":
            return WarningDecision("unavailable", "detection_failed", active)
        saved = read_committed_assessment(self._memory, request, expected=outcome)
        if saved is None:
            return WarningDecision("no_action", "uncommitted_assessment", active)
        try:
            assessment = ScamAssessment.from_outcome(saved)
        except ValueError:
            return WarningDecision("unavailable", "unsupported_assessment_profile", active)
        if latest is not None and latest["assessment_run_id"] == assessment.operation_id:
            return WarningDecision("no_action", "duplicate_assessment", active)
        decision = _decision(assessment, boundary.observed_count, active, self._warn_on_scam)
        if decision.action == "update" and self._repeats_active_support(request, assessment, active):
            decision = WarningDecision("no_action", "same_evidence", active)
        payload = dict(asdict(decision), assessment_run_id=assessment.operation_id)
        if decision.correction is None:
            del payload["correction"]
        notice = decision.correction or decision.active
        references = () if notice is None else notice.supporting
        try:
            self._memory.warning_history.commit(context, boundary, expected_version=snapshot.version,
                operation_id=assessment.operation_id, writes=(StateWrite("warnings", "latest", encoded(payload), references),))
        except StateError:
            return WarningDecision("unavailable", "warning_storage_failed", active)
        return decision
