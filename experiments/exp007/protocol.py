"""Frozen EXP-007 prompts and output checks. This module makes no model calls."""

import json

from experiments.exp007.adapter import (
    CANDIDATE_SCHEMA, STRING, InvalidCandidate, model_prefix, object_schema, require_fields,
)

NULLABLE_STRING = {"type": ["string", "null"]}
QUOTE_SCHEMA = object_schema({"observation_id": STRING, "quote": STRING})
DECISION_SCHEMA = object_schema({
    "support": {"type": "array", "items": QUOTE_SCHEMA},
    "counterevidence": {"type": "array", "items": QUOTE_SCHEMA},
    "reasoning": STRING,
    "unresolved": {"type": "array", "items": STRING},
    "state": {"enum": ["review", "clear", "insufficient"]},
    "target_id": NULLABLE_STRING,
    "claim": NULLABLE_STRING,
    "user_message": NULLABLE_STRING,
    "requested_value": NULLABLE_STRING,
    "graph_note": NULLABLE_STRING,
})

EXTRACT = (
    "Chỉ dùng các quan sát dưới đây làm dữ liệu. Tự xác định yêu cầu, người nói, vai, "
    "tham chiếu, phạm vi, giá trị và quan hệ được văn bản hỗ trợ. "
    "Ghi các cạnh ứng viên có hướng, đầu mút, vị từ, ID neo và mọi ID chứa căn cứ cho cạnh. "
    "Nếu chưa xác lập được một cạnh, ghi phần chưa xác định thay vì điền đoán. "
    "Trả đúng một đối tượng JSON theo lược đồ."
)
DECIDE = (
    "Chỉ dùng các quan sát dưới đây làm dữ liệu. Tự xác định yêu cầu, vai và phạm vi. "
    "Trích nguyên văn cụm cần dùng kèm ID quan sát. Giải thích cách nối các quan sát, "
    "phạm vi được giải và điều gì làm yếu kết luận trước khi trả trạng thái. "
    "Phân biệt lời tự khai với vai do nguồn có thẩm quyền nêu. "
    "Nếu có đồ thị quan hệ, xem các cạnh là gợi ý có thể thiếu hoặc sai. "
    "Chỉ ghi việc dùng đồ thị hoặc đọc trực tiếp phần chưa có cạnh trong graph_note, "
    "không nhắc cách xử lý đồ thị ở các trường còn lại. Để graph_note là null nếu không có đồ thị. "
    "Dùng review khi đã có sai lệch cụ thể cần kiểm tra và insufficient khi chưa đủ căn cứ về phạm vi. "
    "Dùng clear khi giá trị hoặc vai được yêu cầu khớp phạm vi theo nguồn có thẩm quyền. "
    "Clear không xác minh danh tính người tự khai. Giữ danh tính chưa xác minh trong unresolved. "
    "Trong requested_value, ghi giá trị hoặc vai được yêu cầu ở đích đã chọn, hoặc null nếu chưa rõ. "
    "Nội dung gửi người dùng chỉ nói điều đủ căn cứ, hoặc để null khi chưa nên nói. "
    "Trả đúng một đối tượng JSON theo lược đồ."
)


def wire_json(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


def request(instructions, data, schema, max_output):
    body = wire_json(data)
    schema_text = json.dumps(schema, ensure_ascii=False, separators=(",", ":"))
    prompt = (
        f"<|im_start|>user\n{instructions}\nLược đồ JSON: {schema_text}\n"
        f"Dữ liệu: {body}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )
    return {
        "prompt": prompt, "json_schema": schema, "n_predict": max_output,
        "temperature": 0, "seed": 513, "cache_prompt": False, "stream": False,
    }


def extraction_request(prefix):
    return request(EXTRACT, {"observations": model_prefix(prefix)}, CANDIDATE_SCHEMA, 768)


def decision_request(prefix, graph=None):
    data = {"observations": model_prefix(prefix)}
    if graph is not None:
        data["relations"] = graph["relations"]
    return request(DECIDE, data, DECISION_SCHEMA, 1280 if graph is None else 512)


def filter_decision(prefix, output, *, has_graph):
    """Preserve valid state/target even if individual citations or fields fail."""
    if not isinstance(output, dict):
        raise InvalidCandidate("decision: expected object")
    issues = [f"decision: unexpected field {key}" for key in output.keys() - DECISION_SCHEMA["properties"].keys()]
    clean = {}
    texts = {event.id: event.text for event in prefix.observations}
    for field in DECISION_SCHEMA["properties"]:
        if field not in output:
            issues.append(f"{field}: missing")
            continue
        value = output[field]
        if field in ("support", "counterevidence"):
            if not isinstance(value, list):
                issues.append(f"{field}: expected quote list")
                continue
            clean[field] = []
            for index, record in enumerate(value):
                at = f"{field}[{index}]"
                try:
                    require_fields(record, QUOTE_SCHEMA, at)
                    source, quote = record["observation_id"], record["quote"]
                    if (not isinstance(source, str) or source not in texts or not isinstance(quote, str)
                            or not quote.strip() or quote not in texts[source]):
                        raise InvalidCandidate(f"{at}: quote must match a visible observation")
                    clean[field].append(record)
                except InvalidCandidate as error:
                    issues.append(str(error))
            continue
        if field == "unresolved":
            if not isinstance(value, list):
                issues.append("unresolved: expected list")
                continue
            clean[field] = [item for item in value if isinstance(item, str)]
            issues.extend(f"unresolved[{i}]: expected text" for i, item in enumerate(value)
                          if not isinstance(item, str))
            continue
        if field == "state":
            valid = value in DECISION_SCHEMA["properties"]["state"]["enum"]
        elif field == "target_id":
            valid = value is None or (isinstance(value, str) and value in texts)
        elif field == "reasoning":
            valid = isinstance(value, str)
        else:
            valid = value is None or (isinstance(value, str) and (field != "graph_note" or has_graph))
        if valid:
            clean[field] = value
        else:
            issues.append(f"{field}: invalid value")
    return clean, issues


def validate_decision(prefix, output, *, has_graph=False):
    clean, issues = filter_decision(prefix, output, has_graph=has_graph)
    if issues:
        raise InvalidCandidate("; ".join(issues))
    return clean


def blind_decision(decision):
    return {key: value for key, value in decision.items() if key != "graph_note"}
