"""HotpotQA validation with the two released sets of supplied paragraphs."""

from collections import Counter

from ..contract import Task
from ._common import TEXT, array, condition, f1, index, locked, normalize_english, object_schema
from ._common import output, read_json, result

METRICS = ("joint_f1", "joint_em", "em", "f1", "prec", "recall",
           "sp_em", "sp_f1", "sp_prec", "sp_recall", "joint_prec", "joint_recall")
SCORER = "hotpot_evaluate_v1@d35fc91a"
FACT = object_schema(title=TEXT, sentence={"type": "integer"})
SCHEMA = object_schema(answer=TEXT, supporting_facts=array(FACT))


def _answer(prediction, reference):
    pred = normalize_english(prediction)
    gold = normalize_english(reference)
    if pred != gold and ({pred, gold} & {"yes", "no", "noanswer"}):
        return 0, 0.0, 0.0
    p, g = pred.split(), gold.split()
    overlap = sum((Counter(p) & Counter(g)).values())
    return int(pred == gold), overlap / len(p) if p else 0.0, overlap / len(g) if g else 0.0


def _support(prediction, reference):
    pred = {(entry["title"], entry["sentence"]) if isinstance(entry, dict) else tuple(entry)
            for entry in prediction}
    gold = set(map(tuple, reference))
    overlap = len(pred & gold)
    return int(pred == gold), overlap / len(pred) if pred else 0.0, overlap / len(gold) if gold else 0.0


def _score(row):
    pred = output(row)
    if pred is None:
        return dict.fromkeys(METRICS, 0)
    ref = row["reference"]
    em, precision, recall = _answer(pred["answer"], ref["answer"])
    sp_em, sp_precision, sp_recall = _support(pred["supporting_facts"], ref["supporting_facts"])
    jp, jr = precision * sp_precision, recall * sp_recall
    return {"em": em, "f1": f1(precision, recall), "prec": precision, "recall": recall,
            "sp_em": sp_em, "sp_f1": f1(sp_precision, sp_recall), "sp_prec": sp_precision,
            "sp_recall": sp_recall, "joint_em": em * sp_em, "joint_f1": f1(jp, jr),
            "joint_prec": jp, "joint_recall": jr}


class HotpotQA:
    id = "hotpotqa"
    version = "1"
    files = locked("hotpotqa-dev")
    reference_fields = frozenset({"answer", "supporting_facts", "type", "level", "_id"})
    conditions = {
        key: condition(key, "dev", desc, ("question", "context"), SCHEMA, METRICS, SCORER,
                       "original", (f"hotpotqa-dev/{key}.converted.json",
                                    f"hotpotqa-dev/{key}.parquet"),
                       notes=("Ngữ cảnh được cấp sẵn. Hai điều kiện dùng cùng 7.405 câu, "
                              "không đo tự truy xuất Wikipedia.",))
        for key, desc in (
            ("distractor", "Hỏi đáp với các đoạn văn và đoạn nhiễu của Distractor."),
            ("fullwiki", "Hỏi đáp với các đoạn FullWiki đã được truy xuất trong bản phát hành."),
        )
    }

    def _rows(self, ctx, cid):
        return index(read_json(ctx, f"hotpotqa-dev/{cid}.converted.json"), lambda row: row["_id"])

    def population(self, ctx, cid):
        return list(self._rows(ctx, cid))

    def tasks(self, ctx, cid, item_ids):
        rows = self._rows(ctx, cid)
        for item_id in item_ids:
            row = rows[item_id]
            yield Task(item_id, {"question": row["question"], "context": row["context"]})

    def references(self, ctx, cid, item_ids):
        rows = self._rows(ctx, cid)
        return {item_id: {key: rows[item_id][key] for key in ("answer", "supporting_facts")}
                for item_id in item_ids}

    def score(self, ctx, cid, records):
        return result(self.conditions[cid], records, [_score(row) for row in records])


BENCHMARK = HotpotQA()
