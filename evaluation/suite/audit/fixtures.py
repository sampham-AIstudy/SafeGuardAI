"""Tiny wire-format controls. Never read or rewrite the project's datasets here."""

import io
import json
import tarfile
import wave
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = "REF_ONLY_8360"
PATH_MARK = "private_source_8360"


def store(root, name, rows, *, lines=False):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        if lines:
            for row in rows:
                print(json.dumps(row), file=f)
        else:
            json.dump(rows, f)


def make_text(root):
    hp = {"_id": "a", "question": "q", "context": [["p", ["x"]]],
          "supporting_facts": [[MARK, 0]], "level": MARK, "type": MARK, "answer": MARK}
    for mode in ("distractor", "fullwiki"):
        store(root, f"hotpotqa-dev/{mode}.converted.json", [hp])
    store(root, "fever/shared_task_dev.jsonl",
          [{"id": 1, "claim": "q", "label": "SUPPORTS", "evidence": [[[1, 1, MARK, 0]]]}],
          lines=True)
    with zipfile.ZipFile(root / "fever/wiki-pages.zip", "w") as z:
        z.writestr("wiki-pages/wiki-001.jsonl", json.dumps(dict(id="p", text="x", lines="0\tx")) + "\n")
    store(root, "averitec-dev/dev.json", [
        dict(claim="q", label="Supported", justification=MARK, questions=[{"question": MARK}],
             claim_date=None, original_claim_url=None, speaker=None, reporting_source=MARK,
             fact_checking_article=MARK, claim_types=[MARK], fact_checking_strategies=[MARK])])
    memory = dict(question_id="secret_abs", question_type=MARK, question="q",
                  answer=MARK, answer_session_ids=["answer_8360"], question_date="d",
                  haystack_session_ids=["answer_8360"], haystack_dates=["d"],
                  haystack_sessions=[[dict(role="user", content="x", has_answer=True)]])
    for variant in ("s_cleaned", "m_cleaned", "oracle"):
        store(root, f"longmemeval-cleaned/longmemeval_{variant}.json", [memory])
    store(root, "locomo/locomo10.json", [
        dict(sample_id="x", conversation=dict(speaker_a="x", speaker_b="y",
             session_1_date_time="d", session_1=[dict(dia_id="D1:1", speaker="x", text="x")]),
             event_summary=MARK, session_summary=MARK, observation=MARK,
             qa=[dict(question="q", answer=MARK, evidence=[MARK], category=1)])])


def make_media(root):
    import pyarrow as pa
    import pyarrow.parquet as pq

    sound = io.BytesIO()
    with wave.open(sound, "wb") as wav:
        wav.setparams((1, 2, 16000, 0, "NONE", ""))
        wav.writeframes(bytes(32))
    audio = root / "fleurs-vi"
    audio.mkdir()
    row = dict(id=1, num_samples=16, path=PATH_MARK, gender=0, lang_id=1, language="Vietnamese",
               audio=dict(bytes=sound.getvalue(), path=PATH_MARK), transcription=MARK,
               raw_transcription=MARK, lang_group_id=1)
    for split in ("validation", "test"):
        pq.write_table(pa.Table.from_pylist([row]), audio / f"{split}-00000-of-00001.parquet")
    docs = root / "spdocvqa"
    docs.mkdir()
    name = PATH_MARK + ".png"
    data = dict(questionId=1, question="q", answers=[MARK], question_types=[MARK],
                image="documents/" + name, docId=1, data_split="val")
    with zipfile.ZipFile(docs / "spdocvqa_qas.zip", "w") as z:
        z.writestr("val_v1.0_withQT.json", json.dumps({"data": [data]}))
    # One transparent pixel for the file transfer check.
    png = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c02"
                        "0000000b49444154789c636060000000030001b8ad3a630000000049454e44ae426082")
    with tarfile.open(docs / "spdocvqa_images.tar.gz", "w:gz") as tar:
        info = tarfile.TarInfo(name)
        info.size = len(png)
        tar.addfile(info, io.BytesIO(png))


class Wire:
    """Small adapter double exercising the public runner independently of any dataset."""

    id = "audit"
    version = "1"
    reference_fields = frozenset({"reference"})

    def __init__(self, root, n=5):
        import hashlib
        from ..contract import Condition, LockedFile

        self.ids = ["raw_8360_" + str(i) for i in range(n)]
        self.files = (LockedFile("marker", hashlib.sha256(b"x").hexdigest(), 1),)
        (root / "marker").write_bytes(b"x")
        self.conditions = {cid: Condition(
            cid, "dev", "Technical check", ("text",),
            {"type": "object", "properties": {"word": {"type": "string", "minLength": 1}},
             "required": ["word"], "additionalProperties": False},
            ("match",), "technical/1", "diagnostic", ("marker",)) for cid in ("plain", "aided")}
        self.read_after_seal = False

    def population(self, ctx, condition):
        return self.ids.copy()

    def tasks(self, ctx, condition, item_ids):
        from ..contract import Task

        for i in item_ids:
            yield Task(i, {"question": "q", "text": "x"})

    def references(self, ctx, condition, item_ids):
        self.read_after_seal = any(ctx.root.rglob("seal.json"))
        return {i: {"reference": MARK} for i in item_ids}

    def score(self, ctx, condition, records):
        self.received = records
        items = [{"item_id": r["item_id"], "scores": {"match": int(
            r["status"] == "ok" and r["output"]["word"] == r["reference"]["reference"]
        )}} for r in records]
        c = sum(x["scores"]["match"] for x in items)
        return {"scorer": "technical/1", "per_item": items, "notes": [],
                "metrics": {"match": {"value": c/len(items), "numerator": c, "denominator": len(items)}}}
