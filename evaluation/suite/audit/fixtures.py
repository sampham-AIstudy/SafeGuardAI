"""Tiny wire-format controls. Never read or rewrite the project's datasets here."""

import csv
import io
import json
import tarfile
import wave
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = "REF_ONLY_8360"
PATH_MARK = "private_source_8360"
SIZES = {"seconvo": 2, "bothbosu": 3}  # every other condition below holds one item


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


def make_dialogues(root):
    """One bad and one benign SEConvo talk, one bad BothBosu call. Both markers sit at turn 4."""
    def talk(messages, positive, asks):
        return dict(Conversation=[dict(Name=MARK + str(i % 2), Message=m) for i, m in enumerate(messages)],
                    GroundTruth=dict(IsMalicious=positive, ConversationID=PATH_MARK + str(positive),
                                     PII=[dict(Name="Birth " + MARK, Messages=asks)], Scenario=MARK))

    # The date at turn 2 precedes the request, so it must not become the marker.
    bad = talk(["a", "1/2/2000", "b", "May 2nd, 2000", "c"], True, [2])
    store(root, "seconvo/annotated_train.json", {"Conversations": [bad]})
    store(root, "seconvo/annotated_test.json", {"Conversations": [talk(["a", "b"], False, [])]})
    path = root / "bothbosu/agent_conversation_all.csv"
    path.parent.mkdir()
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f)
        out.writerow(["dialogue", "personality", "type", "labels"])
        out.writerow(["Innocent: " + MARK, MARK, MARK, 0])
        out.writerow(["Suspect: 000-00-0000 Innocent: a Suspect: b Innocent: 000-00-0000", MARK, MARK, 1])


def make_retractions(root):
    """One pair per setting. The answer changes in setting2_100 and stays in setting3."""
    query = dict(slot="current", entity="e", attr="x")
    claim = dict(source="s", t=1, kind="assert", entity="e", attr="x", value="v")
    stream = dict(stream_id=PATH_MARK, meta=MARK, sources={"s": {}, MARK: {}},
                  domain={"attributes": {"x": {}}},
                  observations=[dict(claim, id="o1"), dict(claim, id="o2"),
                                dict(source="s", t=2, id="r", kind="retract", target="o1"),
                                dict(claim, id="z", t=3, source=MARK, value=MARK)],
                  queries=[dict(query, id="i", tau=1, tags=["pre", MARK]),
                           dict(query, id="j", tau=2, tags=["retraction_consequence", MARK])])
    known = dict(status="established", assertion="v", alternatives=[MARK])
    lost = dict(status="unknown", assertion=None, alternatives=[MARK])
    path = root / "palimpsest/palimpsest-v1.0.zip"
    path.parent.mkdir()
    with zipfile.ZipFile(path, "w") as z:
        for name, after in (("setting2_100/s2_1", lost), ("setting3/s3_1", known)):
            name = "palimpsest-v1.0/data/" + name
            z.writestr(name + ".json", json.dumps(stream))
            z.writestr(name + ".gold.json", json.dumps({"i": known, "j": after}))
            z.writestr(name + ".hidden.json", MARK)


def make_all(root):
    for make in (make_text, make_media, make_dialogues, make_retractions):
        make(root)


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
