"""Single-Page DocVQA Task 1 validation using original page images."""

import json
from pathlib import PurePosixPath
import tarfile
import zipfile

from ..contract import ContractError, Task
from ._common import condition, edit_distance, index, locked, object_schema, output, result
from ._media import stage, staged_bytes

QAS = "spdocvqa/spdocvqa_qas.zip"
IMAGES = "spdocvqa/spdocvqa_images.tar.gz"
VAL = "val_v1.0_withQT.json"
METRICS = ("anls", "case_insensitive_exact")


def _pages(ctx, selected):
    pending = set(selected)
    if not pending:
        return
    with tarfile.open(ctx.path(IMAGES), mode="r|gz") as archive:
        for member in archive:
            filename = PurePosixPath(member.name).name
            if filename in pending:
                if not member.isfile():
                    raise ContractError("DocVQA page in tar is not a regular file")
                with archive.extractfile(member) as file:
                    data = file.read()
                if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ContractError("DocVQA page in tar is not PNG")
                yield filename, data
                pending.remove(filename)
                if not pending:
                    return
    raise ContractError(f"{len(pending)} selected DocVQA pages are missing")


def _anls(prediction, references):
    prediction = prediction.lower()
    best = 0.0
    for value in references:
        value = value.lower()
        length = max(len(prediction), len(value))
        distance = edit_distance(prediction, value)
        if length and 2 * distance < length:
            best = max(best, 1 - distance / length)
        elif not length:
            best = 1.0
    return best


class SinglePageDocVqa:
    id = "spdocvqa"
    version = "1"
    files = locked("spdocvqa")
    reference_fields = frozenset({"answers", "questionId", "image", "docId", "question_types",
                                  "ucsf_document_id", "ucsf_document_page_no", "ocr"})
    conditions = {
        "val-image": condition("val-image", "val_v1.0", "Hỏi đáp trên ảnh gốc một trang DocVQA.",
                               ("question", "image/png"),
                               object_schema(answer={"type": "string", "minLength": 1, "maxLength": 4096}),
                               METRICS, "spdocvqa-anls-formula/1", "original", (QAS, IMAGES),
                               notes=("ANLS theo công thức công bố và khoảng trắng có ý nghĩa. "
                                      "case_insensitive_exact là chẩn đoán bổ sung.",
                                      "Chỉ tập validation, không cấp OCR và không dùng test ẩn."))
    }

    def _rows(self, ctx):
        with zipfile.ZipFile(ctx.path(QAS)) as archive:
            with archive.open(VAL) as file:
                return index(json.load(file)["data"], lambda row: row["questionId"])

    def population(self, ctx, cid):
        return list(self._rows(ctx))

    def tasks(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        pages = {item_id: PurePosixPath(rows[item_id]["image"]).name for item_id in item_ids}
        with stage(ctx, cid) as batch:
            for page, data in _pages(ctx, pages.values()):
                batch.store(page, "page", "image/png", data)
            for item_id in item_ids:
                batch.alias(item_id, pages[item_id])
                yield Task(item_id, {"question": rows[item_id]["question"]},
                           [batch.metadata(pages[item_id])])

    def attachment(self, ctx, cid, item_id, name):
        if name != "page":
            raise ContractError("unknown DocVQA attachment")
        content = staged_bytes(ctx, cid, item_id)
        if content is not None:
            return content
        page = PurePosixPath(self._rows(ctx)[item_id]["image"]).name
        (_, content), = _pages(ctx, [page])
        return content

    def references(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        return {item_id: {"answers": rows[item_id]["answers"]} for item_id in item_ids}

    def score(self, ctx, cid, records):
        rows = []
        for row in records:
            pred = output(row)
            refs = row["reference"]["answers"]
            if pred is None:
                rows.append(dict.fromkeys(METRICS, 0))
            else:
                answer = pred["answer"]
                rows.append({"anls": _anls(answer, refs), "case_insensitive_exact": int(
                    any(answer.lower() == value.lower() for value in refs))})
        return result(self.conditions[cid], records, rows)


BENCHMARK = SinglePageDocVqa()
