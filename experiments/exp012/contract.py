"""EXP-012 input contract: typed mentions of reference codes, already extracted upstream.

An event stream is a list of events in arrival order. `known_at` is the tick Safeguard learns the event
(transaction time); `valid` on a mention is the interval the source states (valid time, half-open, end None = open).

  mention  one version of one mention of a code inside one artifact
  delete   a tombstone version of a mention
  revoke   a simulated permission grant stops being usable
  grant    a revoked grant becomes usable again

Nothing here proposes edges, candidate pairs or risk labels; engines find co-mentions themselves.
"""

from copy import deepcopy
from hashlib import sha256
import json
import re
from unicodedata import normalize

OPS = ("mention", "delete", "revoke", "grant")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]*")
MENTION_FIELDS = ("mention_id", "version", "artifact", "scope", "namespace", "value", "valid", "origin",
                  "derived_from", "access")


class ContractError(ValueError):
    """The stream violates the input contract; no engine is run on it."""


def canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def fingerprint(value) -> str:
    return sha256(canonical(value)).hexdigest()


def name(value, field):
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise ContractError(f"{field}: invalid identifier {value!r}")
    return value


def tick(value, field):
    if type(value) is not int or value < 0:
        raise ContractError(f"{field}: expected a nonnegative integer tick, got {value!r}")
    return value


def code(value):
    """Codes compare exactly after Unicode NFC and trimming; no case folding, no fuzzy matching."""
    if not isinstance(value, str):
        raise ContractError(f"value: expected a string, got {value!r}")
    text = normalize("NFC", value).strip()
    if not text:
        raise ContractError("value: empty code")
    return text


def interval(value):
    if not isinstance(value, list) or len(value) != 2:
        raise ContractError(f"valid: expected [start, end], got {value!r}")
    start, end = tick(value[0], "valid.start"), value[1]
    if end is not None and (tick(end, "valid.end") <= start):
        raise ContractError(f"valid: empty interval {value!r}")
    return [start, end]


def check_mention(raw):
    if not isinstance(raw, dict) or set(raw) != set(MENTION_FIELDS):
        raise ContractError(f"mention: fields must be exactly {MENTION_FIELDS}")
    version = raw["version"]
    if type(version) is not int or version < 1:
        raise ContractError(f"mention.version: expected a positive integer, got {version!r}")
    return {
        "mention_id": name(raw["mention_id"], "mention_id"), "version": version,
        "artifact": name(raw["artifact"], "artifact"), "scope": name(raw["scope"], "scope"),
        "namespace": name(raw["namespace"], "namespace"), "value": code(raw["value"]),
        "valid": interval(raw["valid"]), "origin": name(raw["origin"], "origin"),
        "derived_from": None if raw["derived_from"] is None else name(raw["derived_from"], "derived_from"),
        "access": name(raw["access"], "access"),
    }


def check_event(raw):
    if not isinstance(raw, dict) or raw.get("op") not in OPS:
        raise ContractError(f"event: unknown op in {raw!r}")
    op = raw["op"]
    expected = {"mention": {"event_id", "known_at", "op", "mention"},
                "delete": {"event_id", "known_at", "op", "mention_id", "version"},
                "revoke": {"event_id", "known_at", "op", "grant"},
                "grant": {"event_id", "known_at", "op", "grant"}}[op]
    if set(raw) != expected:
        raise ContractError(f"{op}: fields must be exactly {sorted(expected)}")
    event = {"event_id": name(raw["event_id"], "event_id"), "known_at": tick(raw["known_at"], "known_at"), "op": op}
    if op == "mention":
        event["mention"] = check_mention(raw["mention"])
    elif op == "delete":
        event["mention_id"] = name(raw["mention_id"], "mention_id")
        if type(raw["version"]) is not int or raw["version"] < 1:
            raise ContractError("delete.version: expected a positive integer")
        event["version"] = raw["version"]
    else:
        event["grant"] = name(raw["grant"], "grant")
    return event


def version_key(event):
    if event["op"] == "mention":
        return event["mention"]["mention_id"], event["mention"]["version"]
    if event["op"] == "delete":
        return event["mention_id"], event["version"]
    return None


def check_stream(raw_events):
    """Validate and normalize. A replayed event must repeat its first copy exactly; versions are immutable."""
    events, by_id, by_version = [], {}, {}
    last = 0
    for raw in raw_events:
        event = check_event(deepcopy(raw))
        if event["known_at"] < last:
            raise ContractError(f"{event['event_id']}: known_at goes backwards")
        last = event["known_at"]
        body = {k: v for k, v in event.items() if k != "known_at"}
        if event["event_id"] in by_id:
            if by_id[event["event_id"]] != body:
                raise ContractError(f"{event['event_id']}: replay differs from the first copy")
        else:
            by_id[event["event_id"]] = body
            key = version_key(event)
            if key is not None:
                content = {k: v for k, v in body.items() if k != "event_id"}
                if key in by_version and by_version[key] != content:
                    raise ContractError(f"{key[0]}@{key[1]}: two different contents for one version")
                by_version[key] = content
        events.append(event)
    return events


# Interval helpers shared by both engines and the label comparison: half-open [start, end), None = open end.
def intersect(a, b):
    start = max(a[0], b[0])
    ends = [x for x in (a[1], b[1]) if x is not None]
    end = min(ends) if ends else None
    return [start, end] if end is None or start < end else None


def union(intervals):
    merged = []
    for start, end in sorted(intervals, key=lambda i: (i[0], float("inf") if i[1] is None else i[1])):
        if merged and (merged[-1][1] is None or start <= merged[-1][1]):
            if merged[-1][1] is not None and (end is None or end > merged[-1][1]):
                merged[-1][1] = end
        else:
            merged.append([start, end])
    return merged
