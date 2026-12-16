"""Keep the input at S separate from the annotation sheet and emit each prediction before scoring."""
import json
import sys
from pathlib import Path

from .read_s import action_starts, read

EXP = Path(__file__).resolve().parents[2]


def rows(folder):
    with (EXP / "fixtures" / folder / "cases.jsonl").open() as stream:
        yield from map(json.loads, stream)


def vocabulary():
    dev = json.loads((EXP / "exp018/dev.json").read_text())
    texts = [c["tin"][0]["chu"] for c in dev["ca"]]
    texts.extend(e["text"] for c in rows("exp005/development") for e in c["events"]
                 if e["kind"] == "message" and e["readable"] and e.get("text"))
    return action_starts(texts)


def cases(folder):
    seen = set()
    for case in json.loads((folder / "input.json").read_text())["ca"]:
        s = case["tin"][0]
        if s["chu"] not in seen:
            seen.add(s["chu"])
            yield case["ca"], case["nguoi"], s
    for folder_name, case_id, group, field, item_id in [
        ("exp005/development-v2", "c5eb7e78d79e8d6", "events", "event_id", "ef668c4f1c76379"),
        ("exp006/development", "E6-7b819f79866f", "observations", "id", "O06"),
    ]:
        case, = (c for c in rows(folder_name) if c["case_id"] == case_id)
        item, = (e for e in case[group] if e[field] == item_id)
        yield case_id, {}, {"tin": item_id, "ban": item.get("version_id"), "chu": item["text"]}


if __name__ == "__main__":
    starts = vocabulary()
    traces = [{"ca": cid, "chu": s["chu"], **read(people, s, starts)}
              for cid, people, s in cases(Path(sys.argv[1]))]
    assert len(traces) == 18
    with Path(sys.argv[2]).open("x") as stream:
        json.dump({"tu": starts, "vet": traces}, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
