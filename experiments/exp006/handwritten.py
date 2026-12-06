"""Deterministic B selector, limited to the same offered options as A."""

import re

from experiments.exp006 import relations as r
from experiments.exp006.branches import A, decode_a, evaluate_rc, validate_choices
from experiments.exp006.candidates import NONE, UNKNOWN, tidy

REQUEST = re.compile(r"\b(?:hãy|nhờ|vui lòng|giúp|hộ tôi|xin chuyển|cần chuyển|cứ chuyển|làm ơn)\b", re.I)
REFERENCE = re.compile(r"\b(?:phương án|mã|địa chỉ|địa điểm|số|vị trí|cái)\s+(?:\w+\s+){0,3}"
                       r"(?:vừa nhắc|đã nhắc|hồi nãy|lúc nãy|đó|ấy)\b", re.I)
CONFIRMED = re.compile(r"\b(?:đã duyệt|xác nhận|ghi nhận|được cấp|cho phép)\b", re.I)
CLAIM = re.compile(r"\b(?:tôi|mình|em) là (?:người )?([^,.!?;]+)", re.I)
WITHDRAWN = re.compile(r"\b(?:rút (?:lại )?(?:yêu cầu|đề nghị)|hủy yêu cầu)\b", re.I)
REPLACED = re.compile(r"\b(?:thay thế|thay cho|đính chính|cập nhật lại)\b", re.I)


def pick_value(prepared, event_id):
    options = prepared.candidates.for_source(event_id)
    for kinds in ({"code", "quantity"}, {"phrase"}, {"name"}):
        labels = [c.label for c in options if c.kind in kinds]
        if labels:
            return labels[0] if len(labels) == 1 else UNKNOWN
    return NONE


def real_value(label):
    return label not in (NONE, UNKNOWN)


def select_b(prepared):
    selected = dict.fromkeys(A, NONE)
    offered = set(prepared.candidates.ids)
    events = [e for e in prepared.prefix.observations if e.id in offered and e.target == prepared.prefix.target]
    request = next((e for e in reversed(events) if e.kind == "message" and REQUEST.search(e.text)), None)
    if request is None:
        return selected
    selected["request"] = request.id
    selected["requested_value"] = pick_value(prepared, request.id)

    if REFERENCE.search(request.text):
        selected["reference"] = request.id
        earlier = events[:events.index(request)]
        antecedent = next((event for event in reversed(earlier) if real_value(pick_value(prepared, event.id))), None)
        if antecedent:
            selected["antecedent"] = antecedent.id
            selected["reference_value"] = pick_value(prepared, antecedent.id)
            # Prefer an explicit code or quantity in the request where present.
            explicit = any(c.kind in {"code", "quantity"} for c in prepared.candidates.for_source(request.id))
            if not explicit:
                selected["requested_value"] = NONE

    confirmations = [
        e for e in reversed(events)
        if r.independent(request, e) and (e.kind == "record" or CONFIRMED.search(e.text))
        and real_value(pick_value(prepared, e.id))
    ]
    for evidence, (source, value, scope) in zip(confirmations, (
        ("confirmation", "confirmed_value", "scope"),
        ("second_confirmation", "second_value", "second_scope"),
    )):
        selected[source], selected[value], selected[scope] = (
            evidence.id, pick_value(prepared, evidence.id), r.SAME_SCOPE,
        )

    speaker = next((e for e in reversed(events) if e.actor == request.actor and CLAIM.search(e.text)), None)
    if speaker:
        selected["role_claim"], selected["role_state"] = speaker.id, r.SELF
        name = tidy(speaker.text.split(":", 1)[0] if ":" in speaker.text else speaker.actor).casefold()
        role = tidy(CLAIM.search(speaker.text)[1]).casefold()
        role_record = next((e for e in events if e.kind == "record" and r.independent(speaker, e)
                            and re.search(rf"(?<!\w){re.escape(name)}\s+là\s+(?:người )?"
                                          rf"{re.escape(role)}(?!\w)", tidy(e.text).casefold())), None)
        if role_record:
            selected["role_state"], selected["role_record"] = r.VERIFIED, role_record.id

    for event in reversed(events[events.index(request) + 1:]):
        if event.actor == request.actor and WITHDRAWN.search(event.text):
            selected["counter"], selected["counter_kind"] = event.id, r.WITHDRAW
            break
        if (r.independent(request, event) and (event.kind == "record" or CONFIRMED.search(event.text))
                and REPLACED.search(event.text)):
            selected["counter"], selected["counter_kind"] = event.id, r.REPLACE
            selected["counter_value"] = pick_value(prepared, event.id)
            break
    validate_choices(prepared, "A", selected)
    return selected


def run_b(prepared):
    selected = select_b(prepared)
    return evaluate_rc(prepared, decode_a(prepared, selected), selected)
