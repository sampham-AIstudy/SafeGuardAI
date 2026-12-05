"""Replay observable facts and persist the reusable retrieval state."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from unicodedata import normalize

from experiments.exp004.bm25 import BM25


K = 3
ALGORITHM = "exp004-bm25-v1"
CODE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
CLOCKS = ("source_tick", "received_tick", "available_tick", "effective_tick")


def canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def fingerprint(value) -> str:
    return sha256(canonical(value)).hexdigest()


def identifier(value):
    if not isinstance(value, str) or not CODE.fullmatch(value):
        raise ValueError(f"invalid case-sensitive identifier: {value!r}")
    return value


def key(value):
    if not isinstance(value, list) or len(value) != 4:
        raise ValueError(f"expected a four-part evidence key: {value!r}")
    return tuple(map(identifier, value))


def tick(value):
    if type(value) is not int or value < 0:
        raise ValueError(f"invalid nonnegative tick: {value!r}")
    return value


def project_query(value):
    return {"text": normalize("NFC", value["text"]), "object_id": identifier(value["object_id"]),
            "scope_id": identifier(value["scope_id"])}


def validate_events(events):
    event_ids, versions = set(), set()
    for event in events:
        event_id = identifier(event["event_id"])
        if event_id in event_ids:
            raise ValueError(f"duplicate event ID: {event_id}")
        event_ids.add(event_id)
        source, received, available, _ = (tick(event[name]) for name in CLOCKS)
        if not source <= received <= available:
            raise ValueError(f"invalid observation clocks: {event_id}")
        kind = event["kind"]
        if kind in {"grant", "revoke"}:
            identifier(event["scope_id"])
        elif kind == "retire":
            key(event["key"])
        elif kind == "put":
            version = key(event["key"])
            if version in versions:
                raise ValueError(f"duplicate evidence version: {version!r}")
            versions.add(version)
            identifier(event["origin_id"])
            identifier(event["object_id"])
            if event["source_kind"] not in {"register", "notice", "other"}:
                raise ValueError(f"unknown source kind: {event['source_kind']}")
            if event["statement"] not in {"review", "clear", None}:
                raise ValueError(f"unknown evidence statement: {event['statement']}")
        else:
            raise ValueError(f"unknown source event: {kind}")


def observed_index(events, query, at):
    available = sorted(
        (event for event in events if max(event["available_tick"], event["effective_tick"]) <= at),
        key=lambda event: (event["effective_tick"], event["available_tick"], event["event_id"]),
    )
    rights, current = set(), {}
    for event in available:
        kind = event["kind"]
        if kind == "grant":
            rights.add(event["scope_id"])
        elif kind == "revoke":
            rights.discard(event["scope_id"])
        elif kind == "retire":
            current.pop(key(event["key"]), None)
        elif kind == "put":
            current[key(event["key"])] = event

    scope = query["scope_id"]
    chosen = {version: row for version, row in current.items() if version[0] == scope and scope in rights}
    model = BM25({version: event["text"] for version, event in chosen.items()})
    rows = [
        {
            "key": list(version), "event_id": row["event_id"], "origin_id": row["origin_id"],
            "object_id": row["object_id"], "source_kind": row["source_kind"], "statement": row["statement"],
            "text": normalize("NFC", row["text"]), "scope_id": scope, "eligible": True, "priority": 0,
            "terms": dict(model.terms[version]), "length": model.lengths[version],
            **{name: row[name] for name in CLOCKS},
        }
        for version, row in sorted(chosen.items())
    ]
    return {"permissions": sorted(rights), "rows": rows,
            "bm25": {"mean_length": model.mean_length, "idf": model.idf, "size": len(rows)}}


def rank(index, query):
    rows = {tuple(row["key"]): row for row in index["rows"]}
    scores = BM25.from_index(index["rows"], index["bm25"]).score(query["text"], rows)
    # IDs use the public ASCII alphabet, so tuple order is also UTF-8 byte order.
    sorted_keys = sorted(rows, key=lambda version: (-rows[version]["priority"], -scores[version], version))
    return [{"key": list(version), "priority": rows[version]["priority"], "score": scores[version]}
            for version in sorted_keys]


def cache_key(index, query):
    return fingerprint({"algorithm": ALGORITHM, "query": query, "index": index})


def eligible_cache(entry, index, query):
    if entry is None or entry["key"] != cache_key(index, query):
        return False
    expected = min(K, len(index["rows"]))
    versions = {tuple(item["key"]) for item in entry["top"]}
    return (len(entry["top"]) == len(versions) == expected
            and versions <= {tuple(item["key"]) for item in index["rows"]})


@dataclass(frozen=True)
class Store:
    path: Path

    def write(self, name, value):
        staged = self.path / f"{name}.part"
        staged.write_bytes(canonical(value))
        staged.replace(self.path / name)

    def read(self, name):
        path = self.path / name
        return json.loads(path.read_bytes()) if path.exists() else None


def assess(query, context):
    matches = [row for row in context if row["scope_id"] == query["scope_id"]
               and row["object_id"] == query["object_id"]
               and row["source_kind"] in {"register", "notice"} and row["statement"] is not None]
    values = {row["statement"] for row in matches}
    registers = {row["origin_id"] for row in matches if row["source_kind"] == "register"}
    notices = {row["origin_id"] for row in matches if row["source_kind"] == "notice"}
    accepted = len(values) == 1 and bool(registers and notices) and len(registers | notices) > 1
    return {
        "verdict": next(iter(values)) if accepted else "insufficient",
        "support": sorted(row["key"] for row in matches) if accepted else [],
    }
