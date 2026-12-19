"""AVeriTeC verdict diagnostic with held-back annotated web evidence."""

from ..contract import Task
from ._common import condition, locked, object_schema, output, read_json, result

DATA = "averitec-dev/dev.json"
LABELS = ["Supported", "Refuted", "Not Enough Evidence", "Conflicting Evidence/Cherrypicking"]
METRICS = ("label_accuracy", "averitec_meteor_at_0_25", "averitec_ev2r")
REASONS = {
    "averitec_meteor_at_0_25": "Thiếu đường truy xuất kho chứng cứ web và bộ chấm HU-METEOR gốc.",
    "averitec_ev2r": "Thiếu kho chứng cứ và cấu hình EV2R với giám khảo đã được duyệt.",
}


class Averitec:
    id = "averitec"
    version = "1"
    files = locked("averitec-dev")
    reference_fields = frozenset({"gold_label", "justification", "questions", "claim_types",
                                  "fact_checking_article", "claim_date", "speaker", "required_reannotation"})
    conditions = {
        "dev": condition("dev", "dev", "Chẩn đoán nhãn AVeriTeC với mệnh đề cung cấp sẵn.",
                         ("question",), object_schema(label={"type": "string", "enum": LABELS}),
                         METRICS, "averitec-verdict-diagnostic/1", "diagnostic", (DATA,),
                         notes=("Chỉ đo trùng nhãn trên dev. Chưa đo kiểm chứng có căn cứ.",))
    }

    def _rows(self, ctx):
        return {str(i): row for i, row in enumerate(read_json(ctx, DATA))}

    def population(self, ctx, cid):
        return list(self._rows(ctx))

    def tasks(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        for item_id in item_ids:
            yield Task(item_id, {"question": rows[item_id]["claim"]})

    def references(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        return {item_id: {"gold_label": rows[item_id]["label"], "questions": rows[item_id]["questions"],
                          "justification": rows[item_id]["justification"]} for item_id in item_ids}

    def score(self, ctx, cid, records):
        rows = []
        for row in records:
            pred = output(row)
            rows.append({"label_accuracy": int(pred is not None and
                                               pred["label"] == row["reference"]["gold_label"]),
                         **dict.fromkeys(REASONS)})
        return result(self.conditions[cid], records, rows,
                      overrides={key: {"value": None, "reason": reason} for key, reason in REASONS.items()})


BENCHMARK = Averitec()
