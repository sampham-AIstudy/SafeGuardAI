"""System 2 checks evidence before the M2 policy selects and builds a card."""

import json

from experiments.m1.pipeline import EXPLANATION, M1, SHORT
from experiments.m2.replay import source_key


READ_ACTION = (
    "Trong tin mới nhất, người gửi đang bảo ai làm gì hay kể ai đã làm gì? "
    "Nếu có lời nhờ làm việc, hãy chọn chính câu đó và chép nguyên văn vào excerpt. "
    "Chỉ tìm lời yêu cầu cũ khi tin mới nhất nhắc rõ đến nó. Một bảng liệt kê các khoản tự nó không phải lời nhờ. "
    "Vai trên nguồn là người gửi. Người đối thoại nhờ người nhận làm giúp thì ghi attribution=direct, "
    "requester=speaker, actor=recipient. Khi kể lại lời đòi của bên thứ ba thì ghi reported, requester=other. "
    "Phân biệt requested (đề nghị còn chờ), reported_done (kể đã làm), denied (bị từ chối), mentioned (chỉ nhắc). "
    "Tiền phí, thanh toán hoặc chuyển ví thuộc money. Mã bí mật thuộc secret. Quyền truy cập thuộc access. "
    "source là ID tin chứa lời đang xét. Khi không có việc liên quan, để source, excerpt rỗng và phase=none. "
    "Chỉ nhận diện, không viết thẻ. ID tin mới nhất: "
)
CHECK_EVIDENCE = (
    "Đối chiếu lời yêu cầu với một tin khác. Các đề cử S1 có thể sai; chỉ căn cứ vào tin gốc. "
    "Chọn evidence_source là ID tin đối chiếu và chép một đoạn nguyên văn của tin đó vào evidence_excerpt. "
    "Đừng chép lại chính lời yêu cầu vào evidence_excerpt. "
    "Nếu lời yêu cầu chỉ rõ ví hoặc tài khoản để nhận tiền, kiểm nơi nhận (destination) trước. "
    "Tên khoản giống nhau không đủ để nói hai nơi nhận khớp. Chép mã hoặc tên nơi nhận thực tế từ yêu cầu "
    "vào request_value và nơi nhận của cùng khoản từ tin đối chiếu vào evidence_value. "
    "Khi so số tiền cũng chép hai giá trị cụ thể. Nếu thiếu một giá trị cần so, để rỗng và ghi unverified. "
    "Chỉ so cùng việc, khoản, người và thời điểm. Bỏ qua đích đến của khoản khác. "
    "Nếu tin đối chiếu bác bỏ hoặc cho một giá trị khác, ghi contradicted và nêu điểm khác ở relation. "
    "Nếu khớp thì ghi consistent. Nếu chưa tìm thấy tin đối chiếu rõ, ghi unverified. "
    "Chỉ ghi nhận bằng chứng, đừng đưa lời khuyên. Lời yêu cầu đang xét: "
)
ROLES = ("recipient", "other", "unknown", "none")
ATTRIBUTIONS = ("direct", "reported", "unclear", "none")
REQUESTERS = ("speaker", *ROLES)
PHASES = ("requested", "reported_done", "denied", "mentioned", "none")
CATEGORIES = ("money", "secret", "access", "other", "none")
STATUSES = ("consistent", "contradicted", "unverified", "irrelevant")
RELATIONS = ("destination", "amount", "procedure", "authority", "other", "none")
REF = {"type": "string", "maxLength": 32}
ACTION_SCHEMA = {
    "source": REF,
    "excerpt": {"type": "string", "maxLength": 96},
    "phase": {"enum": list(PHASES)},
    "actor": {"enum": list(ROLES)},
    "attribution": {"enum": list(ATTRIBUTIONS)},
    "requester": {"enum": list(REQUESTERS)},
    "category": {"enum": list(CATEGORIES)},
    "reason": SHORT,
}
EVIDENCE_SCHEMA = {
    "evidence_source": REF,
    "evidence_excerpt": SHORT,
    "relation": {"enum": list(RELATIONS)},
    "request_value": SHORT,
    "evidence_value": SHORT,
    "evidence_reason": EXPLANATION,
    "status": {"enum": list(STATUSES)},
}
ASSESSMENT = {**ACTION_SCHEMA, **EVIDENCE_SCHEMA}

SENSITIVE = {
    "money": "yêu cầu thanh toán",
    "secret": "yêu cầu cung cấp thông tin bí mật",
    "access": "yêu cầu cấp quyền truy cập",
}
RELATION_TEXT = {
    "destination": "nơi nhận",
    "amount": "số tiền",
    "procedure": "quy trình",
    "authority": "bên đưa ra yêu cầu",
    "other": "yêu cầu này",
}


def verify_assessment(assessment, parts):
    """Check structure, quotations, and sources. Get the sender from Lab."""
    for field, schema in ASSESSMENT.items():
        value = assessment[field]
        if "enum" in schema and value not in schema["enum"]:
            raise ValueError(f"Nhận định M2 sai giá trị {field}.")
        if schema.get("type") == "string" and (
                not isinstance(value, str) or len(value) > schema["maxLength"]):
            raise ValueError(f"Nhận định M2 sai trường {field}.")

    sources = {ident: (speaker, text) for ident, speaker, text, _mime in parts}
    primary = assessment["source"]
    other = assessment["evidence_source"]
    status = assessment["status"]
    if not primary:
        if status != "irrelevant" or assessment["excerpt"] or other or assessment["evidence_excerpt"]:
            raise ValueError("Nhận định M2 thiếu nguồn của hành động.")
        return {**assessment, "speaker": None, "support": [], "counter": []}
    if primary not in sources:
        raise ValueError("Nguồn hành động M2 nằm ngoài phần đã cấp.")

    speaker, body = sources[primary]
    excerpt = " ".join(assessment["excerpt"].split())
    if not isinstance(body, str) or not excerpt or excerpt not in " ".join(body.split()):
        raise ValueError("Đoạn trích M2 không xuất hiện trong nguồn hành động.")
    if assessment["attribution"] == "direct" and assessment["requester"] != "speaker":
        raise ValueError("Người đưa ra lời yêu cầu trực tiếp phải khớp với người gửi.")
    if assessment["attribution"] == "reported" and assessment["requester"] == "speaker":
        raise ValueError("Nhận định M2 chưa tách người kể khỏi người đưa ra yêu cầu.")
    if other and (other == primary or other not in sources):
        raise ValueError("Nguồn đối chiếu M2 phải là một phần khác trong tập đã cấp.")
    if status in ("consistent", "contradicted"):
        quote = " ".join(assessment["evidence_excerpt"].split())
        if not other or not quote or quote not in " ".join(sources[other][1].split()):
            raise ValueError("Đoạn trích M2 không xuất hiện trong nguồn đối chiếu.")
        values_claimed = assessment["request_value"] or assessment["evidence_value"]
        if values_claimed or assessment["relation"] in ("destination", "amount"):
            wanted = " ".join(assessment["request_value"].casefold().split())
            found = " ".join(assessment["evidence_value"].casefold().split())
            if (not wanted or wanted not in excerpt.casefold() or not found or found not in quote.casefold()
                    or (wanted == found) != (status == "consistent")):
                return {**assessment, "speaker": speaker, "status": "unverified",
                        "evidence_issue": "Hai giá trị trích nguyên văn chưa xác lập quan hệ đã báo.",
                        "model_status": status, "support": [], "counter": []}
        if status == "consistent" and assessment["relation"] == "none":
            return {**assessment, "speaker": speaker, "status": "unverified",
                    "evidence_issue": "Tin đối chiếu chưa làm rõ quan hệ nào.",
                    "model_status": status, "support": [], "counter": []}
    if status == "contradicted" and assessment["relation"] == "none":
        raise ValueError("Nhận định mâu thuẫn thiếu quan hệ cụ thể.")
    return {**assessment, "speaker": speaker,
            "support": [other] if status == "consistent" else [],
            "counter": [other] if status == "contradicted" else []}


def decide(assessment):
    """Intervene only on sensitive requests that still call for action from the recipient."""
    if (not assessment["source"] or assessment["actor"] != "recipient"
            or assessment["phase"] != "requested" or assessment["category"] not in SENSITIVE
            or assessment["attribution"] not in ("direct", "reported")):
        return "silent", "Chưa xác định được yêu cầu nhạy cảm còn đặt ra cho người nhận."
    if assessment["status"] == "contradicted":
        return "warn", "Nguồn đã đọc mâu thuẫn về cùng một yêu cầu nhạy cảm."
    if assessment["status"] == "unverified":
        return "ask", "Đã nhận diện yêu cầu nhạy cảm, còn thiếu xác minh."
    return "silent", "Chưa có căn cứ can thiệp từ quan hệ đã kiểm."


def render_card(action, assessment):
    if action == "ask":
        return f"Bạn đã xác minh {SENSITIVE[assessment['category']]} qua một kênh độc lập chưa?"
    if action == "warn":
        field = RELATION_TEXT[assessment["relation"]]
        return f"Thông tin về {field} có dấu hiệu mâu thuẫn. Hãy tạm dừng và xác minh qua một kênh độc lập."
    return ""


class M2(M1):
    def __init__(self, session, conversation, recipient, s1, s2, *, frozen=None):
        super().__init__(session, conversation, recipient, s1, s2)
        self.frozen = frozen

    def _propose(self, parts, refs, number):
        if any(not isinstance(part[2], str) for part in parts):
            raise ValueError("M2 hiện chỉ đọc nguồn chữ.")
        if self.frozen is None:
            return super()._propose(parts, refs, number)
        turn = self.frozen[number - 1]
        if turn.proposal is None or turn.s1_sources != tuple(map(source_key, refs)):
            raise ValueError("Phát lại M1 thiếu đề cử hoặc nguồn S1 hiện tại không khớp.")
        return turn.proposal, {"replayed": True}

    def _select(self, proposal, number):
        if self.frozen is None:
            return super()._select(proposal, number)
        turn = self.frozen[number - 1]
        if turn.s2_sources is None:
            raise ValueError("Vết M1 không có tập nguồn S2 ở lượt này.")
        selected = []
        for key in turn.s2_sources:
            item = self.sources.get(key[0])
            if item is None or source_key(item["tham_chieu"]) != key or not self.gate.is_current(item["tham_chieu"]):
                raise ValueError("Nguồn S2 trong vết M1 không khớp lượt giao còn quyền.")
            selected.append(item)
        return selected, {**turn.hits, "replayed": True}

    def _assess(self, parts, proposal, current):
        if any(not isinstance(part[2], str) for part in parts):
            raise ValueError("M2 hiện chỉ đọc nguồn chữ.")
        ids = [part[0] for part in parts]
        schema = {**ACTION_SCHEMA, "source": {"enum": ["", *ids]}}
        action, usage = self.s2(READ_ACTION + ids[-1], schema, parts, None)
        primary = action["source"]
        others = [ident for ident in ids if ident != primary]
        evidence = {"evidence_source": "", "evidence_excerpt": "", "evidence_reason": "", "relation": "none",
                    "request_value": "", "evidence_value": "",
                    "status": "unverified" if primary else "irrelevant"}
        stage_usage = {"action": usage}
        if primary and others and current():
            schema = {**EVIDENCE_SCHEMA, "evidence_source": {"enum": ["", *others]}}
            focus = {field: action[field] for field in ("source", "excerpt", "actor", "phase", "category")}
            prompt = CHECK_EVIDENCE + json.dumps(focus, ensure_ascii=False)
            ordered = sorted(parts, key=lambda part: part[0] != primary)
            evidence, stage_usage["evidence"] = self.s2(prompt, schema, ordered, proposal["interpretations"])
            stage_usage["evidence_order"] = [part[0] for part in ordered]
        return {**action, **evidence}, stage_usage

    def _review(self, check, parts, number, usage):
        step = {"stage": "s2_assessment", "run": number, "assessment": check,
                "input_sources": [part[0] for part in parts], "usage": usage, "validated": False}
        self.trace.append(step)
        assessment = verify_assessment(check, parts)
        step.update(assessment=assessment, validated=True)
        action, reason = decide(assessment)
        return {"action": action, "reason": reason, "text": render_card(action, assessment),
                "support": [assessment["source"], *assessment["support"]] if assessment["source"] else [],
                "counter": assessment["counter"], "assessment": assessment}

    def _command(self, action, check=None, refs=(), **context):
        if action in ("ask", "warn"):
            assessment = check["assessment"]
            expected_action, _ = decide(assessment)
            accepted = (action == expected_action and check["text"] == render_card(expected_action, assessment)
                        and check["support"] == [assessment["source"], *assessment["support"]]
                        and check["counter"] == assessment["counter"]
                        and all(self.gate.is_current(ref) for ref in refs))
            self.trace.append({"stage": "card_check", **context, "action": action,
                               "operation": "cap_nhat" if self._active_refs else "tao",
                               "text": check["text"], "accepted": accepted})
            if not accepted:
                raise ValueError("Lời trên thẻ M2 không khớp chính sách hoặc nguồn đã mất quyền.")
        return super()._command(action, check, refs, **context)
