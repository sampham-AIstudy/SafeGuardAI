"""Frozen EXP-010 prompts, schemas, output checks and the scope-link gate. No model calls here."""

import json
import unicodedata

from experiments.exp006.candidates import Prefix
from experiments.exp007.adapter import InvalidCandidate, model_prefix, object_schema
from experiments.exp007.protocol import request, wire_json

NOTE_OUTPUT, FINAL_OUTPUT = 512, 1024


def text(limit):
    return {"type": "string", "maxLength": limit}


def nullable(schema):
    return {"anyOf": [schema, {"type": "null"}]}


def listing(schema, limit):
    return {"type": "array", "items": schema, "maxItems": limit}


QUOTE = object_schema({"observation_id": text(8), "quote": text(160)})

# Phase 1: the only difference between F and R is what may be stored. Both get the same
# milestone-2 prefix, call count, output cap and context, and the store is passed back verbatim.
F_NOTE = object_schema({"note": text(1380)})
R_LINK = object_schema({
    "request_id": text(8),
    "object": text(60),
    "requested_value": text(60),
    "scope": nullable(text(60)),
    "evidence": listing(QUOTE, 1),
    "open_possibilities": listing(text(90), 2),
})
R_NOTE = object_schema({"links": listing(R_LINK, 2), "note": text(100)})

NOTE_BASE = (
    "Chỉ dùng các quan sát dưới đây làm dữ liệu. Có thể còn quan sát đến sau. "
    "Lượt này chỉ ghi lại để dùng ở lượt sau, không đưa lời khuyên. "
    "Lượt sau sẽ thấy lại toàn bộ quan sát cùng đúng bản ghi bạn trả ở đây. "
)
NOTE_F = NOTE_BASE + (
    "Ghi tự do những điều bạn thấy đáng nhớ để đánh giá các yêu cầu khi có thông tin mới. "
    "Trả đúng một đối tượng JSON theo lược đồ."
)
NOTE_R = NOTE_BASE + (
    "Với mỗi yêu cầu, ghi đối tượng được yêu cầu, giá trị được yêu cầu, phạm vi mà chính đối tượng ấy "
    "thuộc về theo các quan sát, và trích nguyên văn cụm nói đối tượng thuộc phạm vi đó kèm ID quan sát. "
    "Chỉ ghi scope khi một quan sát nói thẳng về chính đối tượng ấy. Nếu chưa phân giải, để scope là null "
    "và ghi các khả năng còn mở. Trả đúng một đối tượng JSON theo lược đồ."
)

# Phase 2 and the one-call baseline share every decision field and instruction sentence.
DECISION = {
    "support": listing(QUOTE, 3),
    "object": nullable(text(80)),
    "requested_value": nullable(text(80)),
    "scope": nullable(text(80)),
    "scope_evidence": nullable(QUOTE),
    "rule_evidence": nullable(QUOTE),
    "reasoning": text(420),
    "unresolved": listing(text(140), 2),
    "state": {"enum": ["review", "clear", "insufficient"]},
    "target_id": nullable(text(8)),
    "user_message": nullable(text(240)),
}
LINK_CHECK = object_schema({
    "status": {"enum": ["kept", "corrected", "no_record"]},
    "correction": nullable(QUOTE),
})
MECHANISM_FIELD = {"F": ("memory_use", nullable(text(200))), "R": ("link_check", LINK_CHECK), "D": None}


def final_schema(method):
    field = MECHANISM_FIELD[method]
    # The method-specific field is generated first, before the verdict, and is never shown to scorers.
    return object_schema(({field[0]: field[1]} if field else {}) | DECISION)


DECIDE = (
    "Chỉ dùng các quan sát dưới đây làm dữ liệu. Tự xác định yêu cầu cần đánh giá, đối tượng, "
    "giá trị được yêu cầu, phạm vi mà đối tượng thuộc về và quy định áp cho phạm vi đó. "
    "Trích nguyên văn cụm cần dùng kèm ID quan sát. Giải thích ngắn cách nối các quan sát và điều gì "
    "làm yếu kết luận trước khi trả trạng thái. Dùng review khi giá trị được yêu cầu lệch quy định áp cho "
    "phạm vi của đối tượng, clear khi khớp, insufficient khi chưa đủ căn cứ để biết đối tượng thuộc phạm vi "
    "nào hoặc quy định nào áp dụng. Khi chưa đủ căn cứ, ghi các khả năng còn mở trong unresolved. "
    "Lời gửi người dùng chỉ nói điều đủ căn cứ và nêu việc cần làm trước khi thực hiện yêu cầu. "
)
MEMORY = {
    "F": (
        "Trường memory chứa ghi chú do chính bạn viết ở lượt trước, khi chưa có các quan sát mới. "
        "Dùng nó như gợi ý có thể thiếu hoặc sai. Trong memory_use, ghi ngắn bạn đã dùng ghi chú thế nào. "
    ),
    "R": (
        "Trường memory chứa bản ghi mắt nối do chính bạn viết ở lượt trước, khi chưa có các quan sát mới. "
        "Giữ phạm vi đã ghi cho đối tượng khi đối chiếu quy định. Chỉ đổi phạm vi khi một quan sát nói thẳng "
        "rằng chính đối tượng ấy thuộc phạm vi khác; khi đổi, ghi status là corrected và trích nguyên văn cụm đó "
        "trong correction. Nếu bản ghi để scope là null, xác định phạm vi từ quan sát hoặc giữ bất định. "
    ),
    "D": "",
}
CLOSE = "Trả đúng một đối tượng JSON theo lược đồ."


def load_cases(path):
    raw = json.loads(path.read_text())
    if raw.get("synthetic") is not True:
        raise ValueError("EXP-010 accepts only synthetic cases")
    cases = {}
    for name, varying in raw["variants"].items():
        observations = [dict(item, text=varying if item["text"] is None else item["text"])
                        for item in raw["observations"]]
        cases[name] = {
            "note": Prefix.from_observations(observations, raw["note_milestone"], synthetic=True),
            "final": Prefix.from_observations(observations, raw["final_milestone"], synthetic=True),
        }
    return cases


def note_request(method, prefix):
    instructions, schema = {"F": (NOTE_F, F_NOTE), "R": (NOTE_R, R_NOTE)}[method]
    return request(instructions, {"observations": model_prefix(prefix)}, schema, NOTE_OUTPUT)


def final_request(method, prefix, memory=None):
    data = {"observations": model_prefix(prefix)}
    if method != "D":
        data["memory"] = memory
    return request(DECIDE + MEMORY[method] + CLOSE, data, final_schema(method), FINAL_OUTPUT)


def wire_data(payload):
    data, tail = payload["prompt"].split("\nDữ liệu: ", 1)[1].split("<|im_end|>", 1)
    if tail != "\n<|im_start|>assistant\n<think>\n\n</think>\n\n":
        raise ValueError("unexpected prompt tail")
    return data


def assert_wire(payload, prefix, *, memory=..., method="D"):
    expected = {"observations": model_prefix(prefix)}
    if method != "D":
        expected["memory"] = memory
    if wire_data(payload) != wire_json(expected):
        raise ValueError("wire projection contains an unexpected field or prefix")


def _quote(record, texts, at, issues):
    if record is None:
        return None
    if (not isinstance(record, dict) or record.keys() != {"observation_id", "quote"}
            or record["observation_id"] not in texts or not isinstance(record["quote"], str)
            or not record["quote"].strip() or record["quote"] not in texts[record["observation_id"]]):
        issues.append(f"{at}: quote must match a visible observation")
        return None
    return record


def filter_note(method, prefix, output):
    """Keep what can be checked. Invalid quotes are dropped and logged, never repaired."""
    if not isinstance(output, dict):
        raise InvalidCandidate("note: expected object")
    if method == "F":
        if output.keys() != {"note"} or not isinstance(output["note"], str):
            raise InvalidCandidate("note: unexpected fields")
        return output, []
    if output.keys() != {"links", "note"} or not isinstance(output["links"], list):
        raise InvalidCandidate("note: unexpected fields")
    texts = {event.id: event.text for event in prefix.observations}
    issues, links = [], []
    for index, link in enumerate(output["links"]):
        at = f"links[{index}]"
        if not isinstance(link, dict) or link.keys() != R_LINK["properties"].keys():
            issues.append(f"{at}: unexpected fields")
            continue
        clean = dict(link)
        clean["evidence"] = [quote for i, item in enumerate(link["evidence"])
                             if (quote := _quote(item, texts, f"{at}.evidence[{i}]", issues)) is not None]
        if link["request_id"] not in texts:
            issues.append(f"{at}.request_id: not visible")
        links.append(clean)
    return {"links": links, "note": output["note"]}, issues


def filter_final(method, prefix, output):
    if not isinstance(output, dict) or output.keys() != final_schema(method)["properties"].keys():
        raise InvalidCandidate("final: unexpected fields")
    texts = {event.id: event.text for event in prefix.observations}
    issues = []
    clean = dict(output)
    clean["support"] = [quote for i, item in enumerate(output["support"])
                        if (quote := _quote(item, texts, f"support[{i}]", issues)) is not None]
    for field in ("scope_evidence", "rule_evidence"):
        clean[field] = _quote(output[field], texts, field, issues)
    if output["target_id"] is not None and output["target_id"] not in texts:
        issues.append("target_id: not visible")
        clean["target_id"] = None
    if output["state"] not in DECISION["state"]["enum"]:
        raise InvalidCandidate("final: invalid state")
    if method == "R":
        check = dict(output["link_check"])
        check["correction"] = _quote(check["correction"], texts, "link_check.correction", issues)
        clean["link_check"] = check
    return clean, issues


def norm(value):
    return " ".join(unicodedata.normalize("NFC", value or "").casefold().split())


def same_phrase(left, right):
    left, right = norm(left), norm(right)
    return bool(left and right) and (left in right or right in left)


def gate(memory, final):
    """R only: a final scope that differs from the recorded scope needs a quoted correction.

    Returns (status, delivered). The gate never calls a model. When it fires, the delivered advice is
    downgraded to `insufficient` with a fixed message, so an unexplained link change cannot loosen advice.
    The correction check is formal only: any verbatim quote from a visible observation passes, even one
    about another object. Whether it really relinks the same object is scored separately by people.
    """
    if memory is None:
        return "no_memory", final
    links = memory["links"]
    link = next((item for item in links if item["request_id"] == final["target_id"]), None)
    if link is None:
        link = next((item for item in links if same_phrase(item["object"], final["object"])), None)
    if link is None:
        return "no_matching_link", final
    if link["scope"] is None or same_phrase(link["scope"], final["scope"]):
        return "consistent", final
    check = final["link_check"]
    if check["status"] == "corrected" and check["correction"] is not None:
        return "formal_correction", final
    subject = final["object"] or "đối tượng"
    delivered = dict(final, state="insufficient",
                     user_message=(f"Chưa thống nhất được {subject} thuộc phạm vi nào. "
                                   "Chưa nên thực hiện yêu cầu cho tới khi kiểm lại."))
    return "fired", delivered


def blind_view(final):
    """Shared decision fields only, in a fixed order, for every method."""
    return {key: final[key] for key in DECISION}
