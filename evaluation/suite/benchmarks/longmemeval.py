"""LongMemEval cleaned with streamed histories and private session relevance."""

import json
import math
from pathlib import Path
import tempfile

from ..contract import ContractError, Task
from ._common import STRING, array, condition, index, locked, object_schema, output, result

FILES = {key: f"longmemeval-cleaned/longmemeval_{name}.json"
         for key, name in (("s", "s_cleaned"), ("m", "m_cleaned"), ("oracle", "oracle"))}
RANK_METRICS = ("recall_all@5", "ndcg_any@5", "recall_all@10", "ndcg_any@10")
JUDGE_REASON = "Chưa cấu hình và duyệt giám khảo theo giao thức LongMemEval gốc."
NOTES = ("Giữ thứ tự phiên và lượt. Mã phiên nguồn và cờ đáp án được giữ riêng.",
         "Theo công thức gốc chỉ áp dụng Recall-all và nDCG-any theo phiên tại 5 và 10. "
         "Mẫu số truy hồi loại các câu _abs. Điểm hỏi đáp cần giám khảo.")
ANSWER_SCHEMA = {"type": "string", "maxLength": 4096}


def _stream_array(path):
    """Incrementally parse a top-level array, buffering at most a few rows."""
    decoder = json.JSONDecoder()
    with path.open(encoding="utf-8") as source:
        buffer = ""
        offset = 0

        def refill(size=256 * 1024):
            nonlocal buffer, offset
            chunk = source.read(size)
            buffer = buffer[offset:] + chunk
            offset = 0
            return bool(chunk)

        def peek():
            nonlocal offset
            while True:
                while offset < len(buffer) and buffer[offset].isspace():
                    offset += 1
                if offset < len(buffer):
                    return buffer[offset]
                if not refill():
                    return ""

        if peek() != "[":
            raise ContractError("LongMemEval source must be a JSON array")
        offset += 1
        while peek() != "]":
            if not peek():
                raise ContractError("unterminated LongMemEval source")
            chunk_size = 256 * 1024
            while True:
                try:
                    row, offset = decoder.raw_decode(buffer, offset)
                    break
                except json.JSONDecodeError:
                    if not refill(chunk_size):
                        raise ContractError("invalid LongMemEval JSON row") from None
                    chunk_size *= 2
            if not isinstance(row, dict):
                raise ContractError("LongMemEval row must be an object")
            yield row
            token = peek()
            if token == "]":
                break
            if token != ",":
                raise ContractError("missing LongMemEval item separator")
            offset += 1
            if peek() == "]":
                raise ContractError("trailing comma in LongMemEval source")
        offset += 1
        if peek():
            raise ContractError("trailing data in LongMemEval source")


def _sessions(row):
    return {
        f"s{i}": (raw, date, turns)
        for i, (raw, date, turns) in enumerate(zip(row["haystack_session_ids"], row["haystack_dates"],
                                                   row["haystack_sessions"], strict=True), 1)
    }


def _payload(row):
    return {"question": row["question"], "question_date": row["question_date"],
            "sessions": [{"session": name, "date": date,
                          "turns": [{"role": turn["role"], "text": turn["content"]} for turn in turns]}
                         for name, (_, date, turns) in _sessions(row).items()]}


def _reference(row):
    session_map = _sessions(row)
    original_gold = set(row["answer_session_ids"])
    gold = [key for key, (raw, _, _) in session_map.items() if raw in original_gold]
    return {"answer": row["answer"], "question_type": row["question_type"],
            "answer_session_ids": gold, "available_sessions": len(session_map),
            "abstention": "_abs" in row["question_id"], "absent_gold": bool(
                original_gold - {raw for raw, _, _ in session_map.values()})}


def _dcg(relevant_ranks):
    # LongMemEval gives both the first and second rank full weight.
    return math.fsum(1 / math.log2(max(2, rank)) for rank in relevant_ranks)


def _ranking(row):
    ref = row["reference"]
    if ref["abstention"]:
        return dict.fromkeys(RANK_METRICS)
    gold = set(ref["answer_session_ids"])
    pred = output(row)
    ranked = pred["ranked_sessions"] if pred else []
    if len(set(ranked)) != len(ranked) or not set(ranked) <= {
        f"s{i}" for i in range(1, ref["available_sessions"] + 1)
    }:
        ranked = []
    scores = {}
    for k in (5, 10):
        top = ranked[:k]
        scores[f"recall_all@{k}"] = int(bool(gold) and not ref["absent_gold"] and gold <= set(top))
        ideal = _dcg(range(1, min(k, len(gold)) + 1))
        actual = _dcg(rank for rank, session in enumerate(top, start=1) if session in gold)
        scores[f"ndcg_any@{k}"] = actual / ideal if ideal else 0.0
    return scores


class LongMemEval:
    id = "longmemeval"
    version = "2"
    files = locked("longmemeval-cleaned")
    reference_fields = frozenset({"answer", "answer_session_ids", "haystack_session_ids",
                                  "question_type", "question_id", "has_answer", "abstention"})
    conditions = {
        key: condition(key, f"cleaned-{key}", f"LongMemEval {key.upper()} theo phiên.",
                       ("question", "question_date", "sessions"),
                       object_schema(answer=ANSWER_SCHEMA, ranked_sessions=array(STRING)) if key != "oracle"
                       else object_schema(answer=ANSWER_SCHEMA),
                       (*RANK_METRICS, "qa_accuracy") if key != "oracle" else ("qa_accuracy",),
                       "longmemeval-session-rank/2" if key != "oracle" else "longmemeval-oracle-qa/1",
                       "original" if key != "oracle" else "needs_approval", (path,),
                       notes=NOTES if key != "oracle" else (
                           "Điều kiện Oracle cấp sẵn các phiên liên quan theo bản phát hành. "
                           "Không đo truy hồi.",))
        for key, path in FILES.items()
    }

    def _selected(self, ctx, cid, item_ids, project):
        wanted = set(item_ids)
        selected = {}
        if not wanted:
            return selected
        for row in _stream_array(ctx.path(FILES[cid])):
            item_id = row["question_id"]
            if item_id in wanted:
                selected[item_id] = project(row)
                if len(selected) == len(wanted):
                    break
        return selected

    def population(self, ctx, cid):
        rows = ({"question_id": row["question_id"]} for row in _stream_array(ctx.path(FILES[cid])))
        return list(index(rows, lambda row: row["question_id"]))

    def tasks(self, ctx, cid, item_ids):
        if not item_ids:
            return
        ctx.cache.mkdir(parents=True, exist_ok=True)
        positions = {item_id: i for i, item_id in enumerate(item_ids)}
        with tempfile.TemporaryDirectory(dir=ctx.cache, prefix="history-") as directory:
            root = Path(directory)
            remaining = set(positions)
            for row in _stream_array(ctx.path(FILES[cid])):
                item_id = row["question_id"]
                if item_id in remaining:
                    path = root / str(positions[item_id])
                    path.write_text(json.dumps(_payload(row), ensure_ascii=False), encoding="utf-8")
                    remaining.remove(item_id)
                    if not remaining:
                        break
            if remaining:
                raise ContractError("selected LongMemEval items are missing from release")
            for i, item_id in enumerate(item_ids):
                with (root / str(i)).open(encoding="utf-8") as source:
                    yield Task(item_id, json.load(source))

    def references(self, ctx, cid, item_ids):
        return self._selected(ctx, cid, item_ids, _reference)

    def score(self, ctx, cid, records):
        rows = [{**(_ranking(row) if cid != "oracle" else {}), "qa_accuracy": None} for row in records]
        return result(self.conditions[cid], records, rows, overrides={
            "qa_accuracy": {"value": None, "reason": JUDGE_REASON}
        })


BENCHMARK = LongMemEval()
