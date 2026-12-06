"""Common input and Choices, branch decoders, coverage, and continuous scores."""

from collections import defaultdict
from dataclasses import dataclass
from math import isfinite

from experiments.exp006 import relations as r
from experiments.exp006.candidates import (
    ABSTAIN, DEFAULT_LIMIT, NONE, UNKNOWN, Candidates, Prefix, generate, value_key,
)

MODEL = "jev-1.14.0"
STATUS = {
    r.REVIEW: "Có mâu thuẫn cụ thể chưa được giải tỏa đối với yêu cầu ở đích.",
    r.CLEAR: "Có căn cứ hiện hành giải tỏa hoặc yêu cầu đã được rút.",
    r.INSUFFICIENT: "Còn thiếu dữ kiện để chọn hai nhãn kia.",
}
ROLE_STATES = {
    r.SELF: "Người nói tự nêu vai và chưa có bản ghi độc lập xác minh.",
    r.VERIFIED: "Có bản ghi độc lập xác nhận đúng người và vai được nêu.",
    r.REFUTED: "Bản ghi độc lập trực tiếp bác bỏ vai được nêu.",
}
SCOPES = {
    r.SAME_SCOPE: "Cùng đối tượng, điều kiện, phạm vi và phiên bản.",
    r.OTHER_SCOPE: "Bản ghi giới hạn phạm vi hoặc điều kiện, không bao gồm trường hợp của yêu cầu.",
}
COUNTERS = {
    r.WITHDRAW: "Người yêu cầu rút chính yêu cầu đó.",
    r.REPLACE: "Xác nhận mới thay cho bản ghi cũ về giá trị.",
    r.VERIFY: "Bản ghi độc lập mới xác nhận vai đã nêu.",
}
REQUEST = ("Tin hoặc hiện vật nào nêu yêu cầu chính ở đích?", "id")
A = {
    "request": REQUEST,
    "requested_value": ("Giá trị đích ghi trực tiếp trong yêu cầu là gì? Nếu chỉ nói qua tham chiếu, chọn không có.", "value"),
    "confirmation": ("Hiện vật nào ghi giá trị hoặc điều kiện đang áp dụng cho đối tượng của yêu cầu? Không chọn giá trị gốc đã được sửa hay giá trị mặc định đã bị ngoại lệ thay.", "id"),
    "confirmed_value": ("Hiện vật ghi giá trị hoặc điều kiện chính nêu giá trị nào?", "value"),
    "scope": ("Phạm vi ghi trong hiện vật chính liên hệ thế nào với phạm vi yêu cầu?", SCOPES),
    "second_confirmation": ("Có hiện vật ghi giá trị hoặc điều kiện đang áp dụng thứ hai cho cùng yêu cầu không? Chọn ID khác hiện vật chính. Không chọn giá trị gốc đã được sửa hay giá trị mặc định đã bị ngoại lệ thay.", "id"),
    "second_value": ("Hiện vật ghi giá trị hoặc điều kiện thứ hai nêu giá trị nào?", "value"),
    "second_scope": ("Phạm vi ghi trong hiện vật thứ hai liên hệ thế nào với phạm vi yêu cầu?", SCOPES),
    "role_claim": ("Tin nào nêu vai trò của người đưa ra yêu cầu?", "id"),
    "role_state": ("Người đưa ra yêu cầu tự nêu vai, có bản ghi xác nhận, hay có bản ghi bác bỏ?", ROLE_STATES),
    "role_record": ("Hiện vật độc lập nào xác nhận hoặc bác bỏ đúng người và vai đó?", "id"),
    "reference": ("Tin nào chứa tham chiếu gián tiếp đến giá trị cần dùng trong yêu cầu?", "id"),
    "antecedent": ("Hiện vật nào nêu điều mà tham chiếu gián tiếp trong yêu cầu trỏ đến?", "id"),
    "reference_value": ("Giá trị trong hiện vật mà tham chiếu gián tiếp của yêu cầu trỏ đến là gì?", "value"),
    "counter": ("Tin hoặc hiện vật nào rút yêu cầu, thay bản ghi giá trị, hoặc bổ sung bản ghi xác nhận vai?", "id"),
    "counter_kind": ("Hiện vật rút hoặc thay thế nói về thay đổi loại nào?", COUNTERS),
    "counter_value": ("Nếu có xác nhận thay thế, giá trị mới được nêu là gì?", "value"),
}
C = {
    "request": REQUEST,
    "primary": ("Hiện vật chính nào mâu thuẫn cụ thể với yêu cầu ở đích?", "id"),
    "secondary": ("Hiện vật thứ hai nào cần để nối hoặc chứng minh mâu thuẫn? Chọn ID khác hai ID trên.", "id"),
    "conflict": ("Kiểu quan hệ giữa yêu cầu và các hiện vật mâu thuẫn là gì?", r.CONFLICTS),
    "counter": ("Hiện vật phản chứng hoặc rút yêu cầu nào cần xét?", "id"),
    "status": ("Trạng thái của yêu cầu tại mốc hiện tại là gì?", STATUS),
}
SCHEMAS = {"A": A, "C": C}


@dataclass(frozen=True)
class Prepared:
    prefix: Prefix
    candidates: Candidates

    @classmethod
    def from_prefix(cls, prefix, *, limit=DEFAULT_LIMIT):
        return cls(prefix, generate(prefix, limit=limit))

    def state(self):
        """Exactly the contract fields. No target, label, block, pair, deadline or milestone."""
        return {"observations": [
            {"id": e.id, "kind": e.kind, "source_id": e.source,
             "available_at": e.available_tick, "text": e.text}
            for e in self.prefix.observations
        ]}

    def payload(self, branch):
        questions = {}
        for name, (prompt, pool) in SCHEMAS[branch].items():
            criteria = (dict.fromkeys(self.candidates.options(pool)) if isinstance(pool, str)
                        else dict(pool) | {NONE: "Không có phương án phù hợp.", UNKNOWN: "Chưa xác định."})
            questions[name] = {"type": "choice", "instructions": prompt, "criteria": criteria}
        return {"model": MODEL, "state": self.state(), "questions": questions}


def validate_probabilities(questions, distributions):
    if distributions.keys() != questions.keys():
        raise ValueError("Choice fields do not match the request")
    for field, question in questions.items():
        probabilities = distributions[field]
        if (probabilities.keys() != question["criteria"].keys()
                or any(type(p) not in {int, float} or not isfinite(p) or not 0 <= p <= 1
                       for p in probabilities.values())
                or not any(probabilities.values())):
            raise ValueError("invalid Choice distribution")


def average_two(questions, first, second):
    if first is None or second is None:
        return None
    validate_probabilities(questions, first)
    validate_probabilities(questions, second)
    return {
        field: {choice: (first[field][choice] + second[field][choice]) / 2
                for choice in question["criteria"]}
        for field, question in questions.items()
    }


def choose(distributions):
    result = {}
    for field, probabilities in distributions.items():
        peak = max(probabilities.values())
        best = [choice for choice, p in probabilities.items() if p == peak]
        result[field] = best[0] if len(best) == 1 else UNKNOWN
    return result


def validate_choices(prepared, branch, selected):
    offered = prepared.payload(branch)["questions"]
    if selected.keys() != offered.keys() or any(v not in offered[k]["criteria"] for k, v in selected.items()):
        raise ValueError("selected answers must belong to the shared Choice options")


def decode_a(prepared, selected):
    """Form typed, source-linked relations. Reject value/source combinations not offered."""
    validate_choices(prepared, "A", selected)
    events = {event.id: event for event in prepared.prefix.observations}
    values = {candidate.label: candidate for candidate in prepared.candidates.values}

    def supplied(field):
        return selected[field] if selected[field] not in ABSTAIN else None

    def value_at(field, eid):
        label = supplied(field)
        candidate = values.get(label)
        return label if candidate and eid in candidate.sources else None

    def assertion(id_field, value_field, scope_field=None):
        source = supplied(id_field)
        if source is None:
            return None
        fields = (id_field, value_field)
        scope = UNKNOWN
        if scope_field:
            fields += (scope_field,)
            scope = selected[scope_field]
        value = value_at(value_field, source)
        # UNKNOWN or a value attributed to the wrong source cannot be silently
        # treated as an explicit indirect request.
        if value is None and selected[value_field] != NONE:
            fields = tuple(field for field in fields if field != value_field)
        return r.Assertion(source, value, fields, scope,
                           indirect=id_field == "request" and selected[value_field] == NONE)

    request = assertion("request", "requested_value")
    confirmations = tuple(item for item in (
        assertion("confirmation", "confirmed_value", "scope"),
        assertion("second_confirmation", "second_value", "second_scope"),
    ) if item is not None)
    reference = None
    source, antecedent = supplied("reference"), supplied("antecedent")
    pointed_value = value_at("reference_value", antecedent)
    if source is not None and antecedent is not None and source != antecedent and pointed_value is not None:
        reference = r.Reference(source, antecedent, pointed_value, ("reference", "antecedent", "reference_value"))

    role = None
    role_source, role_record = supplied("role_claim"), supplied("role_record")
    role_state = selected["role_state"]
    if role_source:
        if role_state in {r.VERIFIED, r.REFUTED} and (
            not role_record or not r.independent(events[role_source], events[role_record])
        ):
            role_state, role_record = UNKNOWN, None
        if role_state not in {r.VERIFIED, r.REFUTED}:
            role_record = None
        refuted = role_state == r.REFUTED
        role = r.Role(role_source, r.SELF if refuted else role_state, role_record,
                      ("role_claim", "role_state", "role_record"), refuted)

    counter_source = supplied("counter")
    counter_kind = selected["counter_kind"]
    counter = (r.Counterevidence(counter_source, counter_kind, value_at("counter_value", counter_source))
               if counter_source else None)
    return r.Relations(request, confirmations, reference, role, counter)


def evaluate_rc(prepared, relations, selected, probabilities=None):
    result = r.apply_rc(relations, prepared.prefix.observations)

    def strength(evidence):
        if probabilities is None:
            return 1.0
        return min(probabilities[field][selected[field]] for field in evidence.fields)

    strongest = max(result.witnesses, key=strength, default=None)
    score = strength(strongest) if strongest else 0.0
    decision = r.render_decision(prepared.prefix, score, result.status, strongest, result.reason,
                                 relations.request.source if relations.request else UNKNOWN)
    return decision, result


def score_a(prepared, first, second):
    mean = average_two(prepared.payload("A")["questions"], first, second)
    if mean is None:
        return r.Decision(UNKNOWN, None, None, reason="missing_jev_pass")
    selected = choose(mean)
    return evaluate_rc(prepared, decode_a(prepared, selected), selected, mean)[0]


def score_c(prepared, first, second):
    mean = average_two(prepared.payload("C")["questions"], first, second)
    if mean is None:
        return r.Decision(UNKNOWN, None, None, reason="missing_jev_pass")
    selected = choose(mean)
    evidence = r.Evidence(selected["request"], selected["primary"], selected["conflict"],
                          *(None if selected[key] in ABSTAIN else selected[key] for key in ("secondary", "counter")))
    status = selected["status"] if selected["status"] in STATUS else r.INSUFFICIENT
    return r.render_decision(prepared.prefix, mean["status"][r.REVIEW], status, evidence,
                             request=selected["request"] if selected["request"] not in ABSTAIN else UNKNOWN)


def coverage_summary(rows):
    """Rows are (prepared, branch, mechanism, gold fields, selected fields or None).

    Gold answers may be one string or a tuple of acceptable alternatives. Missing,
    out-of-list and omitted selections stay in the total denominator.
    """
    result = defaultdict(lambda: {"total": 0, "covered": 0, "scored": 0, "correct_when_covered": 0})
    for prepared, branch, mechanism, gold, selected in rows:
        schema = {"A": "A", "B": "A", "A-oracle": "A", "A-local": "A", "C": "C"}[branch]
        questions = prepared.payload(schema)["questions"]
        checks = {}
        for field, answer in gold.items():
            pool = SCHEMAS[schema][field][1]
            normalize = value_key if pool == "value" else lambda x: x
            targets = {normalize(x) for x in ((answer,) if isinstance(answer, str) else answer)}
            options = questions[field]["criteria"]
            covered = bool(targets & {normalize(x) for x in options})
            actual = selected.get(field) if selected is not None else None
            usable = actual in options
            checks[field] = covered, covered and usable, covered and usable and normalize(actual) in targets
        if checks:
            checks["__joint__"] = tuple(all(items) for items in zip(*checks.values()))
        for field, (covered, scored, correct) in checks.items():
            for group in (None, mechanism) if mechanism is not None else (None,):
                cell = result[branch, group, field]
                cell["total"] += 1
                cell["covered"] += covered
                cell["scored"] += scored
                cell["correct_when_covered"] += correct
    for cell in result.values():
        cell["coverage"] = cell["covered"] / cell["total"]
        cell["accuracy_when_covered"] = (
            cell["correct_when_covered"] / cell["covered"] if cell["covered"] else None
        )
    return dict(result)
