"""Read and project only the pinned, public EXP-005 development fixtures."""

import json
import subprocess

FIXTURE = "661756e"
DIRECTORY = "experiments/fixtures/exp005/development"
TICKS = (4, 8, 12)
EVENT_FIELDS = ("event_id", "version_id", "target_id", "actor_id", "origin_id",
                "kind", "source_tick", "available_tick", "readable", "supersedes", "text")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load(name):
    if name not in ("cases", "prefix-labels", "retrospective-labels"):
        raise ValueError("only the pinned development fixtures are available")
    raw = subprocess.check_output(["git", "show", f"{FIXTURE}:{DIRECTORY}/{name}.jsonl"])
    rows = [json.loads(line) for line in raw.splitlines()]
    result = {row["case_id"]: row for row in rows}
    if len(rows) != len(result) or len(rows) != 72:
        raise ValueError(f"{name}: expected 72 unique development cases")
    if any(item["schema_version"] != 1 or item["synthetic"] is not True for item in rows):
        raise ValueError(f"{name}: expected synthetic schema version 1")
    return result


def ref(event):
    return f'{event["event_id"]}@{event["version_id"]}'


def snapshot(case, tick):
    if tuple(case["decision_ticks"]) != TICKS or tick not in TICKS:
        raise ValueError("unexpected decision ticks")
    arrived = [item for item in case["events"] if item["available_tick"] <= tick]
    superseded = {item["supersedes"] for item in arrived if item["supersedes"] is not None}
    visible = [item for item in arrived if item["readable"] and ref(item) not in superseded]
    order = ("available_tick", "source_tick", "event_id", "version_id")
    visible.sort(key=lambda item: tuple(item[key] for key in order))
    return {"target_id": case["target_id"], "tick": tick,
            "events": [{field: item[field] for field in EVENT_FIELDS} for item in visible]}


def at(timeline, tick):
    return next(row for row in timeline if row["start_tick"] <= tick < row["end_tick"])
