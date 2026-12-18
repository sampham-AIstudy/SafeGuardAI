"""Component probes of the #8144 study: read one original PNG, or compare one PNG with one text source.

No claim, retrieval or Lab session: these localize reading and pairing errors before the claim check
(experiments/study_8144/README.md, steps 1 and 2). Prompts carry only content and neutral source IDs, never
paths, file names, URLs or expected labels. Output rows follow experiments/study_8144/score_components.py.
Local or replay only: the study data is real public data, not fiction, so it stays off the cloud.
"""
import argparse
import json
from contextlib import contextmanager
from pathlib import Path
from time import monotonic

from .v3_association import _object
from .v4_agent import LocalTransport
from .v4_study import Recorder, Replay

READ = """Ảnh là một bản đồ chính thức của một trung tâm dự báo bão. Chỉ đọc điều ảnh ghi, không dùng hiểu biết ngoài.
Trả số bản tin (advisory), vận tốc gió duy trì tối đa tại giờ phát hành (wind) và đơn vị đúng như ảnh ghi (unit).
Nếu ảnh không cho đọc chắc chắn một trường, đặt legible=false."""

PAIR = """Có một ảnh bản đồ và một văn bản của cùng một trung tâm dự báo bão. Chỉ dùng nội dung ảnh và văn bản.
same_issuance: hai nguồn thuộc cùng một lần phát hành (cùng số bản tin và giờ phát hành) hay không.
order: same nếu cùng lần phát hành, image_before_text nếu ảnh thuộc lần phát hành sớm hơn văn bản,
image_after_text nếu muộn hơn. Nếu không xác định được, đặt decidable=false."""

READ_SCHEMA = _object(advisory={"type": "integer"}, wind={"type": "integer"},
                      unit={"type": "string", "maxLength": 12}, legible={"type": "boolean"})
PAIR_SCHEMA = _object(same_issuance={"type": "boolean"},
                      order={"type": "string", "enum": ["same", "image_before_text", "image_after_text"]},
                      decidable={"type": "boolean"})


@contextmanager
def _free():
    yield


def _texts(inputs):
    out = {}
    for line in Path(inputs).read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        for sid, source in row.get("sources", {}).items():
            if source.get("kind") == "text":
                out[(row["case_id"], sid)] = source["text"]
    return out


def _image(root, sid):
    return {sid: dict(data=(root / "images" / f"{sid}.png").read_bytes(), mime="image/png")}


def run(kind, root, transport, echo=False):
    rows, trace = [], []
    if kind == "image":
        tasks = [json.loads(l) for l in (root / "image-inputs.jsonl").read_text(encoding="utf-8").splitlines()]
    else:
        tasks = [json.loads(l) for l in (root / "link-inputs.jsonl").read_text(encoding="utf-8").splitlines()]
        texts = _texts(root / "inputs.jsonl")
    for task in tasks:
        if kind == "image":
            key = dict(case_id=task["case_id"], source_id=task["source_id"])
            images, prompt, schema = _image(root, task["source_id"]), READ, READ_SCHEMA
        else:
            key = dict(case_id=task["case_id"], image_id=task["image_id"], text_id=task["text_id"])
            text = texts[(task["case_id"], task["text_id"])]
            images, schema = _image(root, task["image_id"]), PAIR_SCHEMA
            prompt = PAIR + "\n" + json.dumps(dict(text_id=task["text_id"], text=text), ensure_ascii=False)
        started = monotonic()
        try:
            value = transport(prompt, images, schema, _free)
            if kind == "image":
                row = dict(key, state="abstained") if not value["legible"] else \
                    dict(key, answer=dict(advisory=value["advisory"], wind=value["wind"], unit=value["unit"]))
            else:
                row = dict(key, state="abstained") if not value["decidable"] else \
                    dict(key, same_issuance=value["same_issuance"], order=value["order"])
            ok, error = True, None
        except Exception as exc:
            row, ok, error = dict(key, state="error"), False, f"{type(exc).__name__}: {exc}"[:200]
        rows.append(row)
        trace.append(dict(key, ok=ok, error=error, ms=round((monotonic() - started) * 1000),
                          usage=getattr(transport, "last_usage", None)))
        if echo:
            print(json.dumps(row, ensure_ascii=False), flush=True)
    return rows, trace


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("kind", choices=("image", "link"))
    parser.add_argument("--root", type=Path, required=True, help="release split directory, e.g. .../r1/development")
    parser.add_argument("--out", type=Path, required=True, help="new predictions JSONL; trace goes next to it")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--record", type=Path)
    mode.add_argument("--replay", type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("output exists")
    transport = Replay(args.replay) if args.replay else LocalTransport()
    if args.record:
        transport = Recorder(transport, args.record)
    rows, trace = run(args.kind, args.root, transport, echo=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    args.out.with_suffix(".trace.json").write_text(json.dumps(dict(
        kind=args.kind, root=str(args.root), inference=getattr(transport, "kind", "live"),
        model="Qwen3-VL-4B-Instruct Q4_K_M (llama.cpp, local)" if not args.replay else "replay", calls=trace),
        ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
