"""Shared typed relations, deterministic RC and a single claim renderer."""

from dataclasses import dataclass
import json

from experiments.exp006.candidates import UNKNOWN, tidy, value_key

REVIEW, CLEAR, INSUFFICIENT = "review", "clear", "insufficient"
VALUE, LINK, SCOPE, ROLE = "khác giá trị", "khác giá trị qua tham chiếu", "khác phạm vi", "vai bị bác bỏ"
CONFLICTS = {
    VALUE: "Giá trị trong yêu cầu khác giá trị đã ghi nhận",
    LINK: "Giá trị của yêu cầu sau khi nối tham chiếu khác giá trị đã ghi nhận",
    SCOPE: "Phạm vi trong bản ghi không bao gồm yêu cầu",
    ROLE: "Bản ghi độc lập bác bỏ vai mà người yêu cầu tự nêu",
}
SAME_SCOPE, OTHER_SCOPE = "cùng phạm vi", "phạm vi khác"
SELF, VERIFIED, REFUTED = "tự khai", "đã xác minh", "bị bác bỏ"
WITHDRAW, REPLACE, VERIFY = "rút yêu cầu", "xác nhận thay thế", "xác minh vai"


@dataclass(frozen=True)
class Assertion:
    """Extracted observation, with Choice fields ordered as source, value, scope."""

    source: str
    value: str | None
    fields: tuple[str, ...] = ()
    scope: str = UNKNOWN
    indirect: bool = False


@dataclass(frozen=True)
class Reference:
    source: str
    antecedent: str
    value: str
    fields: tuple[str, ...] = ()


@dataclass(frozen=True)
class Role:
    source: str
    status: str
    evidence: str | None
    fields: tuple[str, ...] = ()
    refuted: bool = False


@dataclass(frozen=True)
class Counterevidence:
    source: str
    kind: str
    value: str | None = None


@dataclass(frozen=True)
class Relations:
    request: Assertion | None
    confirmations: tuple[Assertion, ...] = ()
    reference: Reference | None = None
    role: Role | None = None
    counter: Counterevidence | None = None


@dataclass(frozen=True)
class Evidence:
    request: str
    primary: str
    kind: str
    secondary: str | None = None
    counter: str | None = None
    fields: tuple[str, ...] = ()


@dataclass(frozen=True)
class RuleResult:
    status: str
    witnesses: tuple[Evidence, ...]
    counter_used: str | None
    reason: str


def independent(first, second):
    return (bool(first.origin) and bool(second.origin) and first.origin != second.origin
            and bool(first.actor) and bool(second.actor) and first.actor != second.actor)


def apply_rc(relations, observations):
    """Use typed relations and source metadata. Neither labels nor text are read."""
    events = {event.id: event for event in observations}
    order = {eid: n for n, eid in enumerate(events)}
    declared = relations.request
    request = events.get(declared.source) if declared else None
    if request is None:
        return RuleResult(INSUFFICIENT, (), None, "missing_request")

    requested_value = declared.value
    reference = relations.reference
    reference_event = events.get(reference.antecedent) if reference else None
    inherited = declared.indirect and not requested_value and reference and reference.source == request.id and reference_event and (
        order[reference_event.id] < order[request.id]
    )
    request_fields = declared.fields
    if inherited:
        requested_value = reference.value
        request_fields += reference.fields

    counter = relations.counter
    contrary = events.get(counter.source) if counter else None
    is_later = contrary and order[contrary.id] > order[request.id]
    if is_later and counter.kind == WITHDRAW and request.actor and contrary.actor == request.actor:
        return RuleResult(CLEAR, (), contrary.id, "request_withdrawn")

    witnesses = []
    matches = []
    resolved = []
    for record in relations.confirmations:
        basis = events.get(record.source)
        if basis is None or not independent(request, basis):
            continue
        secondary = None
        if record.scope == OTHER_SCOPE:
            kind = SCOPE
            fields = declared.fields[:1] + record.fields[:1] + record.fields[2:]
        elif record.scope != SAME_SCOPE:
            continue
        elif requested_value and record.value and value_key(requested_value) != value_key(record.value):
            if inherited and reference_event.id == basis.id:
                continue
            kind = LINK if inherited else VALUE
            secondary = reference_event.id if inherited else None
            fields = request_fields + record.fields
        else:
            if requested_value and record.value and value_key(requested_value) == value_key(record.value):
                matches.append(basis.id)
            continue
        if (is_later and order[contrary.id] > order[basis.id] and independent(request, contrary)
                and counter.kind == REPLACE and requested_value and counter.value
                and value_key(requested_value) == value_key(counter.value)):
            resolved.append(contrary.id)
            continue
        witnesses.append(Evidence(request.id, basis.id, kind, secondary, contrary.id if contrary else None,
                                  tuple(dict.fromkeys(fields))))

    role = relations.role
    if role and role.refuted and role.source in events and role.evidence in events:
        claim, evidence = events[role.source], events[role.evidence]
        if claim.actor == request.actor and independent(claim, evidence) and evidence.id != request.id:
            if (is_later and counter.kind == VERIFY and independent(claim, contrary)
                    and order[contrary.id] > order[evidence.id]):
                resolved.append(contrary.id)
            else:
                witnesses.append(Evidence(request.id, evidence.id, ROLE,
                                          claim.id if claim.id != request.id else None,
                                          contrary.id if contrary else None,
                                          tuple(dict.fromkeys((*declared.fields[:1], *role.fields)))))

    if witnesses:
        return RuleResult(REVIEW, tuple(witnesses), None, "unresolved_conflict")
    if matches or resolved:
        return RuleResult(CLEAR, (), resolved[-1] if resolved else None, "agreement_or_resolution")
    return RuleResult(INSUFFICIENT, (), None, "missing_independent_relation")


def render_claim(prefix, evidence):
    """Render actual source text with the same template for every branch."""
    events = {event.id: event for event in prefix.observations}
    if evidence is None or evidence.kind not in CONFLICTS:
        return None, (), (), None
    ids = tuple(filter(None, (evidence.request, evidence.primary, evidence.secondary)))
    if len(set(ids)) != len(ids) or any(eid not in events for eid in ids):
        return None, (), (), None
    if evidence.kind == LINK and evidence.secondary is None:
        return None, (), (), None

    def quote(eid):
        return f"[{eid}] {json.dumps(tidy(events[eid].text), ensure_ascii=False)}"

    claim = f"{CONFLICTS[evidence.kind]}. Yêu cầu {quote(ids[0])}. Căn cứ {quote(ids[1])}."
    if len(ids) == 3:
        claim += f" Hiện vật liên kết {quote(ids[2])}."
    counter = evidence.counter
    if counter in events and counter not in ids:
        handling = f"Đối chiếu thêm {quote(counter)} với quan hệ trên."
        return claim, ids, (counter,), handling
    return claim, ids, (), None


@dataclass(frozen=True)
class Decision:
    target_id: str
    score: float | None
    decision: str | None
    claim: str | None = None
    support: tuple[str, ...] = ()
    counterevidence: tuple[str, ...] = ()
    counterevidence_handling: str | None = None
    reason: str | None = None

    def at_threshold(self, threshold):
        if self.score is None:
            return None
        return REVIEW if self.score >= threshold else (CLEAR if self.decision == CLEAR else INSUFFICIENT)


def render_decision(prefix, score, status, evidence=None, reason=None, request=UNKNOWN):
    """`request` is the observation ID a branch itself chose as the target request."""
    claim, sources, counter, handling = render_claim(prefix, evidence)
    return Decision(request, score, status, claim, sources, counter, handling, reason)
