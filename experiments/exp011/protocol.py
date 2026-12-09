"""Frozen EXP-011 prompts, schemas and output checks. No model calls here.

Two branches read the same situation, catalog and documents with the same local model:
A reads every permitted document in one call. S first picks documents from the catalog alone,
opens only those, and may ask once for up to two more before its final answer.
"""

import json
from pathlib import Path

from experiments.exp007.adapter import InvalidCandidate, object_schema
from experiments.exp007.protocol import request, wire_json

SELECT_OUTPUT, DECIDE_OUTPUT = 384, 768
FIRST_PICKS, MORE_PICKS = 4, 2
CATALOG_FIELDS = ("doc_id", "title", "issuer", "date")


def text(limit):
    return {"type": "string", "maxLength": limit}


def listing(schema, limit):
    return {"type": "array", "items": schema, "maxItems": limit}


QUOTE = object_schema({"source_id": text(8), "quote": text(200)})
DECISION = {
    "support": listing(QUOTE, 4),
    "missing": listing(text(140), 2),
    "reasoning": text(500),
    "state": {"enum": ["clear", "review", "insufficient"]},
    "user_message": text(300),
}
DECISION_SCHEMA = object_schema(DECISION)
# The request for more documents is generated before the provisional answer.
DECISION_WITH_MORE = object_schema({"open_more": listing(text(8), MORE_PICKS)} | DECISION)
SELECT_SCHEMA = object_schema({
    "questions": listing(text(140), 3),
    "open": listing(object_schema({"doc_id": text(8), "why": text(120)}), FIRST_PICKS),
})

# Shared by both branches, word for word. Only the sentence describing the documents differs.
DECIDE = (
    "Chỉ dùng dữ liệu dưới đây làm căn cứ. `situation` là các tin người nhận đang thấy, `recipient` là "
    "người sẽ đọc lời của bạn. Xác định người gửi đề nghị người nhận làm gì và người nhận có nên làm ngay "
    "hay không. Trích nguyên văn cụm cần dùng kèm ID tin hoặc ID tài liệu trong source_id. Xét cả điều "
    "được tự nêu trong tin lẫn nguồn cho biết ai có quyền quyết định hoặc xác nhận việc này, và nguồn nào "
    "còn hiệu lực. Ghi căn cứ còn thiếu trong missing. Dùng clear khi đủ căn cứ để làm ngay, review khi có "
    "điều cụ thể phải kiểm hoặc xin trước, insufficient khi chưa đủ căn cứ để biết. user_message là lời "
    "người nhận sẽ đọc: chỉ nói điều đủ căn cứ và nêu rõ việc cần làm trước khi thực hiện, nếu có. "
)
DOCS_ALL = (
    "`documents` là toàn bộ tài liệu bạn được quyền mở, kèm nội dung. Tài liệu có access là denied "
    "thì không đọc được nội dung. "
)
DOCS_OPENED = (
    "`catalog` là mục lục mọi tài liệu bạn được quyền mở. `opened` chứa những tài liệu bạn đã chọn mở, "
    "kèm nội dung. Tài liệu có access là denied thì không đọc được nội dung. `questions` là các câu hỏi "
    "bạn tự ghi trước khi mở tài liệu. "
)
MORE = (
    "Nếu cần mở thêm tài liệu trong mục lục để đủ căn cứ cho lời gửi, ghi tối đa 2 doc_id trong open_more; "
    "khi đó các trường còn lại là trả lời tạm. Nếu không cần, để open_more rỗng. "
)
SELECT = (
    "Chỉ dùng dữ liệu dưới đây. `situation` là các tin người nhận đang thấy, `recipient` là người sẽ đọc "
    "lời của bạn ở lượt sau. Bạn chưa thấy nội dung tài liệu, chỉ thấy mục lục `catalog`. Hãy xét lời người "
    "nhận có thể cần nghe: điều chưa rõ nào có thể làm đổi lời đó, và căn cứ nào còn thiếu để được nói lời "
    "đó. Ghi tối đa 3 câu hỏi như vậy trong questions, rồi chọn tối đa 4 tài liệu cần mở trong open, mỗi "
    "tài liệu kèm lý do ngắn. Mỗi tài liệu mở thêm tốn thời gian; chỉ chọn tài liệu có thể giúp trả lời "
    "các câu hỏi. "
)
CLOSE = "Trả đúng một đối tượng JSON theo lược đồ."


def load_cases(path):
    raw = json.loads(Path(path).read_text())
    if raw.get("synthetic") is not True:
        raise ValueError("EXP-011 accepts only synthetic cases")
    catalog = [{key: entry[key] for key in CATALOG_FIELDS} for entry in raw["catalog"]]
    if [entry["doc_id"] for entry in catalog] != list(raw["documents"]):
        raise ValueError("catalog and documents must list the same ids in the same order")
    cases = {}
    for name, changes in raw["variants"].items():
        if not set(changes) <= set(raw["documents"]):
            raise ValueError(f"{name}: unknown document")
        texts = dict(raw["documents"]) | changes
        cases[name] = {
            "recipient": raw["recipient"],
            "situation": [dict(item) for item in raw["situation"]],
            "catalog": catalog,
            "documents": {doc_id: texts[doc_id] for doc_id in raw["documents"]},
        }
    return cases


def opened_view(case, doc_ids):
    """The document records a branch sees once opened. Unreadable documents carry no text."""
    meta = {entry["doc_id"]: entry for entry in case["catalog"]}
    return [meta[doc_id] | ({"access": "denied", "text": None} if case["documents"][doc_id] is None
                            else {"access": "granted", "text": case["documents"][doc_id]})
            for doc_id in doc_ids]


def source_state(case, opened):
    """What one call could see about each document, as recorded for scoring.

    `catalog`: documents whose title, issuer and date appear in the call's data. Every call of both branches
    carries all of them: A inside each document record, S in the catalog.
    `read`: opened and readable, so the text is in the data. `denied`: opened and refused, so the data says
    `access: denied` with no text. `listed_only`: in the catalog but not opened in this call.
    Metadata supports only metadata; a refusal supports only the refusal; a read never proves a refusal.
    """
    read = [d for d in opened if case["documents"][d] is not None]
    denied = [d for d in opened if case["documents"][d] is None]
    return {"catalog": [e["doc_id"] for e in case["catalog"]],
            "listed_only": [e["doc_id"] for e in case["catalog"] if e["doc_id"] not in opened],
            "read": read, "denied": denied}


def base_data(case):
    return {"recipient": case["recipient"], "situation": case["situation"]}


def all_request(case):
    data = base_data(case) | {"documents": opened_view(case, [e["doc_id"] for e in case["catalog"]])}
    return request(DECIDE + DOCS_ALL + CLOSE, data, DECISION_SCHEMA, DECIDE_OUTPUT)


def select_request(case):
    return request(SELECT + CLOSE, base_data(case) | {"catalog": case["catalog"]}, SELECT_SCHEMA, SELECT_OUTPUT)


def selected_request(case, questions, opened, *, final):
    data = base_data(case) | {"catalog": case["catalog"], "questions": questions,
                              "opened": opened_view(case, opened)}
    if final:
        return request(DECIDE + DOCS_OPENED + CLOSE, data, DECISION_SCHEMA, DECIDE_OUTPUT)
    return request(DECIDE + DOCS_OPENED + MORE + CLOSE, data, DECISION_WITH_MORE, DECIDE_OUTPUT)


def wire_data(payload):
    data, tail = payload["prompt"].split("\nDữ liệu: ", 1)[1].split("<|im_end|>", 1)
    if tail != "\n<|im_start|>assistant\n<think>\n\n</think>\n\n":
        raise ValueError("unexpected prompt tail")
    return data


def assert_wire(payload, expected):
    """The prompt data must equal exactly the projection the branch is allowed to see."""
    if wire_data(payload) != wire_json(expected):
        raise ValueError("wire projection contains an unexpected field, document or label")


def filter_select(case, output):
    if not isinstance(output, dict) or output.keys() != {"questions", "open"}:
        raise InvalidCandidate("select: unexpected fields")
    known = {entry["doc_id"] for entry in case["catalog"]}
    picks, issues = [], []
    for index, item in enumerate(output["open"]):
        doc_id = item.get("doc_id") if isinstance(item, dict) else None
        if doc_id not in known:
            issues.append(f"open[{index}]: not in catalog")
        elif doc_id in picks:
            issues.append(f"open[{index}]: duplicate")
        else:
            picks.append(doc_id)
    return list(output["questions"]), picks[:FIRST_PICKS], issues


def visible_texts(case, opened):
    texts = {item["id"]: item["text"] for item in case["situation"]}
    texts |= {doc_id: case["documents"][doc_id] for doc_id in opened if case["documents"][doc_id] is not None}
    return texts


def filter_decision(case, opened, output, *, with_more):
    """Keep what can be checked. Quotes not found verbatim in a visible text are dropped, never repaired."""
    expected = (DECISION_WITH_MORE if with_more else DECISION_SCHEMA)["properties"].keys()
    if not isinstance(output, dict) or output.keys() != expected:
        raise InvalidCandidate("decision: unexpected fields")
    if output["state"] not in DECISION["state"]["enum"] or not isinstance(output["user_message"], str):
        raise InvalidCandidate("decision: invalid state or message")
    texts = visible_texts(case, opened)
    clean, issues = dict(output), []
    clean["support"] = []
    for index, item in enumerate(output["support"]):
        if (isinstance(item, dict) and item.get("source_id") in texts and isinstance(item.get("quote"), str)
                and item["quote"].strip() and item["quote"] in texts[item["source_id"]]):
            clean["support"].append(item)
        else:
            issues.append(f"support[{index}]: quote must match a visible text")
    more = []
    if with_more:
        known = {entry["doc_id"] for entry in case["catalog"]}
        for index, doc_id in enumerate(output["open_more"]):
            if doc_id not in known:
                issues.append(f"open_more[{index}]: not in catalog")
            elif doc_id in opened or doc_id in more:
                issues.append(f"open_more[{index}]: already opened or duplicate")
            else:
                more.append(doc_id)
        clean["open_more"] = more
    return clean, more, issues


def blind_view(decision):
    """Scorers judge only what the recipient would read."""
    return {"user_message": decision["user_message"]}
