"""FLEURS Vietnamese audio-to-text with explicit Unicode CER conventions."""

import unicodedata

from ..contract import ContractError, Task
from ._common import condition, edit_distance, locked, object_schema, output, ratio, result
from ._media import stage, staged_bytes

FILES = {key: f"fleurs-vi/{key}-00000-of-00001.parquet" for key in ("validation", "test")}
NOTES = ("Mẫu số là tổng số ký tự chuẩn, gồm ranh giới từ. Một câu thiếu đầu ra "
         "tính toàn bộ ký tự là bị xóa. CER có thể lớn hơn 1.",
         "Chuẩn hóa cục bộ bằng Unicode NFC và bỏ dấu câu, chưa đối chiếu FST gốc.")


def _parquet(ctx, cid):
    import pyarrow.parquet as pq

    return pq.ParquetFile(ctx.path(FILES[cid]))


def _selected(ctx, cid, item_ids, column):
    wanted = set(item_ids)
    if not wanted:
        return
    ordinal = 0
    for batch in _parquet(ctx, cid).iter_batches(batch_size=8, columns=[column]):
        values = batch.column(0)
        for i in range(batch.num_rows):
            ordinal += 1
            item_id = str(ordinal)
            if item_id in wanted:
                yield item_id, values[i].as_py()
                wanted.remove(item_id)
                if not wanted:
                    return
    raise ContractError("selected FLEURS item is outside split")


def _audio(value):
    content = value["bytes"]
    if not content or content[:4] != b"RIFF" or content[8:12] != b"WAVE":
        raise ContractError("expected a WAV recording in locked FLEURS source")
    return content


def _normalized(value):
    value = unicodedata.normalize("NFC", value).lower()
    value = "".join(c for c in value if not unicodedata.category(c).startswith("P"))
    return " ".join(value.split())


class Fleurs:
    id = "fleurs-vi"
    version = "1"
    files = locked("fleurs-vi")
    reference_fields = frozenset({"transcription", "raw_transcription", "audio_path",
                                  "gender", "num_samples"})
    conditions = {
        key: condition(key, key, "Chép lời nói đọc tiếng Việt từ âm thanh.",
                       ("audio/wav", "question", "language"), object_schema(
                           transcription={"type": "string", "maxLength": 4096}),
                       ("cer",), "fleurs-vi-cer-nfc/1", "diagnostic", (path,),
                       lower=("cer",), notes=NOTES)
        for key, path in FILES.items()
    }

    def population(self, ctx, cid):
        return [str(i) for i in range(1, _parquet(ctx, cid).metadata.num_rows + 1)]

    def tasks(self, ctx, cid, item_ids):
        with stage(ctx, cid) as batch:
            for item_id, value in _selected(ctx, cid, item_ids, "audio"):
                batch.store(item_id, "audio", "audio/wav", _audio(value))
            for item_id in item_ids:
                yield Task(item_id, {"language": "vi", "question": "Chép lại nguyên văn lời nói trong bản ghi."},
                           [batch.metadata(item_id)])

    def attachment(self, ctx, cid, item_id, name):
        if name != "audio":
            raise ContractError("unknown FLEURS attachment")
        content = staged_bytes(ctx, cid, item_id)
        if content is not None:
            return content
        (_, value), = _selected(ctx, cid, [item_id], "audio")
        return _audio(value)

    def references(self, ctx, cid, item_ids):
        return {item_id: {"transcription": value}
                for item_id, value in _selected(ctx, cid, item_ids, "transcription")}

    def score(self, ctx, cid, records):
        rows = []
        total_edits, total_chars = 0, 0
        for row in records:
            ref = _normalized(row["reference"]["transcription"])
            pred = output(row)
            edits = edit_distance(ref, _normalized(pred["transcription"])) if pred else len(ref)
            rows.append({"cer": edits / len(ref) if ref else None})
            total_edits += edits
            total_chars += len(ref)
        return result(self.conditions[cid], records, rows, overrides={
            "cer": ratio(total_edits, total_chars)
        })


BENCHMARK = Fleurs()
