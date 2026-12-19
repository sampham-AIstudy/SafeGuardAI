"""Text-history diagnostic for the locally available LoCoMo release."""

import re

from ..contract import Task
from ._common import STRING, array, condition, locked, normalize_english, object_schema
from ._common import output, ratio, read_json, result

DATA = "locomo/locomo10.json"
METRICS = ("diagnostic_exact_or_abstain", "diagnostic_evidence_recall", "original_qa")
SESSION = re.compile(r"session_(\d+)$")


def _turns(conversation):
    sessions = []
    for key, turns in conversation.items():
        match = SESSION.fullmatch(key)
        if match:
            sessions.append((int(match[1]), {"date_time": conversation[key + "_date_time"],
                          "turns": [{"turn": turn["dia_id"], "speaker": turn["speaker"],
                                     "text": turn["text"]} for turn in turns]}))
    return [value for _, value in sorted(sessions)]


def _score(row):
    pred = output(row)
    ref = row["reference"]
    match = False
    if pred is not None:
        if ref["category"] == 5:
            match = pred["abstain"]
        elif not pred["abstain"]:
            match = normalize_english(pred["answer"]) == normalize_english(str(ref["answer"]))
    evidence = set(ref["evidence"])
    retrieved = set(pred["evidence"]) if pred else set()
    # Category 5 is adversarial QA, with evidence labels of a different role.
    recall = len(retrieved & evidence) / len(evidence) if ref["category"] != 5 and evidence else None
    return {"diagnostic_exact_or_abstain": int(match),
            "diagnostic_evidence_recall": recall, "original_qa": None}


class Locomo:
    id = "locomo"
    version = "1"
    files = locked("locomo")
    reference_fields = frozenset({"answer", "evidence", "category", "adversarial_answer",
                                  "event_summary", "session_summary", "observation", "img_url"})
    conditions = {
        "text-qa": condition("text-qa", "locomo10", "Hỏi đáp trên lịch sử chữ LoCoMo.",
                             ("question", "sessions"), object_schema(answer=STRING,
                              abstain={"type": "boolean"}, evidence=array(STRING)),
                             METRICS, "locomo-text-diagnostic/1", "diagnostic", (DATA,),
                             notes=("Câu hỏi trong cùng hội thoại phụ thuộc nhau. Không có ảnh gốc.",
                                    "Thu hồi căn cứ chỉ tính câu loại 1–4 có căn cứ được chú giải."))
    }

    def _rows(self, ctx):
        return {f"{i + 1}:{j + 1}": (entry["conversation"], qa)
                for i, entry in enumerate(read_json(ctx, DATA))
                for j, qa in enumerate(entry["qa"])}

    def population(self, ctx, cid):
        return list(self._rows(ctx))

    def tasks(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        for item_id in item_ids:
            conversation, qa = rows[item_id]
            yield Task(item_id, {"question": qa["question"], "sessions": _turns(conversation)})

    def references(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        refs = {}
        for item_id in item_ids:
            qa = rows[item_id][1]
            refs[item_id] = {"answer": qa.get("answer"), "category": qa["category"],
                             "evidence": qa["evidence"],
                             "dialogue": item_id.split(":", maxsplit=1)[0]}
        return refs

    def score(self, ctx, cid, records):
        return result(self.conditions[cid], records, [_score(row) for row in records], overrides={
            "original_qa": ratio(0, 0, "Chưa tích hợp scorer gốc có PorterStemmer và xử lý theo loại câu.")
        })


BENCHMARK = Locomo()
