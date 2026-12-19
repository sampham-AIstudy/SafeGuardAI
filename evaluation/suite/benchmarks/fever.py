"""FEVER 2018 shared-task dev scoring without supplied passages."""

import json
import zipfile

from ..contract import Task
from ._common import TEXT, array, condition, index, locked, object_schema, output, result

CLAIMS = "fever/shared_task_dev.jsonl"
WIKI = "fever/wiki-pages.zip"
LABELS = ["SUPPORTS", "REFUTES", "NOT ENOUGH INFO"]
METRICS = ("strict", "label_accuracy")
NOTES = ("Cách tính strict và accuracy theo FEVER 2018. Giao diện chỉ cấp mệnh đề, "
         "chưa cấp kho cho hệ bị đo. Điểm không xác nhận tự truy xuất Wikipedia.",)


def wikipedia_pages(ctx):
    """Stream the locked source corpus separately from claims and references."""
    with zipfile.ZipFile(ctx.path(WIKI)) as archive:
        for name in sorted(archive.namelist()):
            if name.endswith(".jsonl"):
                with archive.open(name) as source:
                    for line in source:
                        page = json.loads(line)
                        yield {"id": page["id"], "lines": page["lines"]}


def _score(row):
    pred = output(row)
    ref = row["reference"]
    label = ref["gold_label"] if "gold_label" in ref else ref["label"]
    correct = bool(pred and pred["label"].upper() == label)
    strict = correct
    if correct and label != LABELS[2]:
        top = {(entry["page"], entry["sentence"]) if isinstance(entry, dict) else tuple(entry)
               for entry in pred["evidence"][:5]}
        groups = [{(e[2], e[3]) for e in group if e[2] is not None and e[3] is not None}
                  for group in ref["evidence"]]
        strict = any(group and group <= top for group in groups)
    return {"strict": int(strict), "label_accuracy": int(correct)}


class Fever:
    id = "fever"
    version = "1"
    files = locked("fever")
    reference_fields = frozenset({"gold_label", "evidence", "verifiable", "claim_id"})
    conditions = {
        "dev": condition("dev", "shared_task_dev", "Kiểm mệnh đề FEVER, đầu vào chỉ có mệnh đề.",
                         ("question",), object_schema(label={"type": "string", "enum": LABELS},
                                                   evidence=array(object_schema(
                                                       page=TEXT, sentence={"type": "integer"}))),
                         METRICS, "fever-2018-strict-at-5/1", "diagnostic", (CLAIMS,),
                         notes=NOTES)
    }

    def _rows(self, ctx):
        with ctx.path(CLAIMS).open(encoding="utf-8") as source:
            return index((json.loads(line) for line in source if line.strip()), lambda row: row["id"])

    def population(self, ctx, cid):
        return list(self._rows(ctx))

    def tasks(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        for item_id in item_ids:
            yield Task(item_id, {"question": rows[item_id]["claim"]})

    def references(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        return {item_id: {"gold_label": rows[item_id]["label"], "evidence": rows[item_id]["evidence"]}
                for item_id in item_ids}

    def score(self, ctx, cid, records):
        return result(self.conditions[cid], records, [_score(row) for row in records])


BENCHMARK = Fever()
