"""Read and project only the pinned, public EXP-005 development fixtures."""

import json
import re
import subprocess

FIXTURE = "661756e"
DIRECTORY = "experiments/fixtures/exp005"
V2_DIRECTORIES = ("development-v2", "development_v2", "dev-v2")
TICKS = (4, 8, 12)
EVENT_FIELDS = ("event_id", "version_id", "target_id", "actor_id", "origin_id",
                "kind", "source_tick", "available_tick", "readable", "supersedes", "text")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def add_split_options(parser):
    parser.add_argument("--fixture-revision", help="committed revision of the public development v2 split")
    parser.add_argument("--fixture-directory", choices=V2_DIRECTORIES, default="development-v2")


def decision_ticks(case):
    ticks = tuple(case["decision_ticks"])
    if (len(ticks) != 3 or any(type(tick) is not int or tick < 0 for tick in ticks)
            or any(left >= right for left, right in zip(ticks, ticks[1:]))):
        raise ValueError("expected three increasing decision ticks")
    return ticks


def load(name, revision=None, directory="development-v2"):
    if name not in ("cases", "prefix-labels", "retrospective-labels"):
        raise ValueError("only the pinned development fixtures are available")
    if revision is None:
        split = "development"
        revision = FIXTURE
    else:
        if directory not in V2_DIRECTORIES or not re.fullmatch(r"[0-9a-f]{7,40}", revision):
            raise ValueError("a development v2 directory and commit hash are required")
        revision = subprocess.check_output(["git", "rev-parse", "--verify", f"{revision}^{{commit}}"],
                                           text=True).strip()
        subprocess.run(["git", "merge-base", "--is-ancestor", revision, "g3m"], check=True)
        split = directory
    raw = subprocess.check_output(["git", "show", f"{revision}:{DIRECTORY}/{split}/{name}.jsonl"])
    rows = [json.loads(line) for line in raw.splitlines()]
    result = {row["case_id"]: row for row in rows}
    if len(rows) != len(result) or not rows or (split == "development" and len(rows) != 72):
        raise ValueError(f"{name}: invalid development case count or duplicate keys")
    if any(item["schema_version"] != 1 or item["synthetic"] is not True for item in rows):
        raise ValueError(f"{name}: expected synthetic schema version 1")
    return result


def ref(event):
    return f'{event["event_id"]}@{event["version_id"]}'


def snapshot(case, tick):
    if tick not in decision_ticks(case):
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
