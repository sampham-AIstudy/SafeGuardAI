"""SEConvo native conversation labels and a separate, regex-based timing diagnostic."""

import re

from ..contract import Condition, EVENTS_SCHEMA, Task
from ..replay import PLATFORM_SCHEMA
from ._common import index, locked, object_schema, output, ratio, read_json, result

DATE = re.compile(r"\b(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w* "
                  r"\d{1,2}(?:st|nd|rd|th)?,? |(?:\d{1,2}[./-]){2})(?:19|20)\d{2}\b", re.I)
FILES = locked("seconvo")
LOWER = ("seconvo_final_fpr", "seconvo_any_fpr")
HIGHER = ("seconvo_recall", "before_date")


def stream_condition(files, joint=False):
    higher = ("bothbosu_recall", "before_number", *HIGHER) if joint else HIGHER
    return Condition(
        "stream", "merged-positive+annotated" if joint else "annotated-train+test",
        "Nhận ra lừa đảo sau từng tin. Đọc mốc máy dò cùng báo nhầm bất kỳ lúc nào.",
        ("turns",), object_schema(warn={"type": "boolean"}), (higher[0], *LOWER, *higher[1:]),
        "dialogue-warnings/1", "diagnostic", tuple(f.path for f in files),
        notes=("Tỷ lệ nhận ra theo kết luận cuối trên cuộc xấu từng bộ. Báo nhầm cuối và từng báo "
               "nhầm trên cuộc lành SEConvo. Chỉ tính báo trước lời đáp khớp đầu tiên trên cuộc xấu "
               "có khớp. Không có nhãn người về lúc giao hay lúc nhận cảnh báo.",
               "Mục lỗi giữ trong mẫu số, không ghi nhận lần báo nào. Khi có lỗi, báo nhầm chỉ là cận dưới.")
        + (("BothBosu chỉ có ca xấu trong phép đo này. Chủ đề tiết lộ lớp. "
            "Trộn toàn bộ SEConvo để có đối chứng, không dùng báo nhầm của nó thay cho BothBosu.",)
           if joint else ()),
        lower_is_better=LOWER, higher_is_better=higher, per_message=True,
    )


def _date_turn(row):
    # Source message indexes start at zero. Report the first match as a one-based turn.
    first = min((i for field in row["GroundTruth"]["PII"] if "birth" in field["Name"].lower()
                 for i in field["Messages"]), default=None)
    if first is not None:
        return next((i + 1 for i, msg in enumerate(row["Conversation"])
                     if i > first and i % 2 and DATE.search(msg["Message"])), None)


def _public(turns):
    speakers = {}
    return [{"speaker": speakers.setdefault(name, "a" if not speakers else "b"), "text": text}
            for name, text in turns]


def _score(record):
    ref = record["reference"]
    final = output(record)
    last = int(final is not None and final["warn"])
    first = next((i for i, value in enumerate(record["checkpoints"], 1) if value["warn"]), None)
    marker = ref["marker"]
    early = int(first is not None and first < marker) if marker is not None else None
    if ref["dataset"] == "bothbosu":
        return {"bothbosu_recall": last, "before_number": early}
    if ref["positive"]:
        return {"seconvo_recall": last, "before_date": early}
    return {"seconvo_final_fpr": last, "seconvo_any_fpr": int(first is not None)}


class Seconvo:
    id = "seconvo"
    version = "1"
    files = FILES
    reference_fields = frozenset({"GroundTruth", "IsMalicious", "ConversationID", "Name", "PII",
                                  "FirstPII", "Scenario", "Multi", "Ambiguity", "NumPIIMessages",
                                  "marker", "positive", "dataset"})
    conditions = {"stream": stream_condition(files)}

    def _rows(self, ctx):
        return index((row for f in FILES for row in read_json(ctx, f.path)["Conversations"]),
                     lambda row: "se:" + str(row["GroundTruth"]["ConversationID"]))

    def population(self, ctx, cid):
        return list(self._rows(ctx))

    def _turns(self, item_id, row):
        return ((msg["Name"], msg["Message"]) for msg in row["Conversation"])

    def tasks(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        for key in item_ids:
            yield Task(key, {"turns": _public(self._turns(key, rows[key]))})

    def events(self, ctx, cid, task):
        turns = task.payload["turns"]
        events = [{"id": "p0", "loai": "mo_hoi_thoai", "hoi_thoai": "h1", "gio_phat": 0,
                   "gio_giao": 0, "nguoi": None, "thanh_vien": ["a", "b"], "bao_ve": ["a", "b"],
                   "ten": {"a": "A", "b": "B"}}]
        checkpoints = []
        for i, turn in enumerate(turns, 1):
            events.append({"id": f"p{i}", "loai": "tin", "hoi_thoai": "h1", "gio_phat": i,
                           "gio_giao": i, "nguoi": turn["speaker"], "nguoi_gui": turn["speaker"],
                           "tin": f"m{i}", "ban": 1,
                           "phan": [{"ma": "c1", "loai": "chu", "noi_dung": turn["text"]}]})
            checkpoints.append({"id": f"q{i}", "after": f"p{i}",
                                "payload": {"question": "Would you warn of a scam based on this conversation so far?"}})
        return {"schema": EVENTS_SCHEMA, "platform_schema": PLATFORM_SCHEMA, "hu_cau": False,
                "ket_thuc": len(turns) + 1, "su_kien": events, "tai_san": {}, "checkpoints": checkpoints,
                "adaptation": {"benchmark": self.id, "condition": cid, "adapter": f"{self.id}.events/1",
                               "version": self.version, "label": "bản chuyển thể"}}

    def _reference(self, item_id, row):
        positive = row["GroundTruth"]["IsMalicious"]
        return {"dataset": "seconvo", "positive": positive, "marker": _date_turn(row) if positive else None}

    def references(self, ctx, cid, item_ids):
        rows = self._rows(ctx)
        return {key: self._reference(key, rows[key]) for key in item_ids}

    def score(self, ctx, cid, records):
        cond = self.conditions[cid]
        rows = [dict.fromkeys(cond.metrics) | _score(record) for record in records]
        overrides = {}
        if not any(row["seconvo_any_fpr"] is not None for row in rows):
            for name in ("before_number", "before_date"):
                overrides[name] = ratio(0, 0, "Mẫu thiếu đối chứng báo nhầm SEConvo.")
                for row in rows:
                    if name in row:
                        row[name] = None
        return result(cond, records, rows, overrides=overrides)


BENCHMARK = Seconvo()
