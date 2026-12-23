"""Python side of the eval-suite/1 contract. See CONTRACT.md.

Benchmark modules (evaluation/suite/benchmarks/) import these types.
Only the standard library is used here.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Protocol, runtime_checkable

CONTRACT_VERSION = "eval-suite/1"
IO_SCHEMA = "eval-io/1"
SAMPLE_SCHEMA = "eval-sample/1"
EVENTS_SCHEMA = "eval-events/1"

STATUSES = ("ok", "invalid_output", "error", "timeout", "missing")
SCORER_STATUSES = ("original", "diagnostic", "needs_approval", "unavailable")


class ContractError(ValueError):
    """A component broke the contract."""


@dataclass(frozen=True)
class LockedFile:
    path: str
    sha256: str
    size: int

    def __post_init__(self):
        p = PurePosixPath(self.path)
        if p.is_absolute() or ".." in p.parts or not self.path:
            raise ContractError(f"locked path must be relative without '..': {self.path!r}")
        if len(self.sha256) != 64 or any(c not in "0123456789abcdef" for c in self.sha256):
            raise ContractError(f"sha256 must be 64 lowercase hex chars: {self.path}")
        if type(self.size) is not int or self.size < 0:
            raise ContractError(f"size must be a nonnegative int: {self.path}")


@dataclass(frozen=True)
class Condition:
    id: str
    split: str
    description: str
    inputs: tuple[str, ...]
    output_schema: dict
    metrics: tuple[str, ...]
    scorer: str
    scorer_status: str
    files: tuple[str, ...]
    notes: tuple[str, ...] = ()
    lower_is_better: tuple[str, ...] = ()   # metrics where a smaller value is better (error rates)
    higher_is_better: tuple[str, ...] = ()  # undeclared metrics get no better/worse wording in comparisons
    per_message: bool = False

    def __post_init__(self):
        if not set(self.lower_is_better) | set(self.higher_is_better) <= set(self.metrics):
            raise ContractError(f"metric direction names unknown metrics: {self.id}")
        if set(self.lower_is_better) & set(self.higher_is_better):
            raise ContractError(f"metric declared both lower and higher is better: {self.id}")
        if self.scorer_status not in SCORER_STATUSES:
            raise ContractError(f"scorer_status must be one of {SCORER_STATUSES}: {self.id}")
        if not self.metrics:
            raise ContractError(f"condition {self.id} needs at least one metric")

    def as_dict(self) -> dict:
        return {"id": self.id, "split": self.split, "description": self.description,
                **({"per_message": True} if self.per_message else {}),  # preserve old fingerprints
                "inputs": list(self.inputs), "output_schema": self.output_schema,
                "metrics": list(self.metrics), "scorer": self.scorer,
                "scorer_status": self.scorer_status, "files": list(self.files), "notes": list(self.notes),
                "lower_is_better": list(self.lower_is_better), "higher_is_better": list(self.higher_is_better)}


@dataclass(frozen=True)
class Attachment:
    name: str
    media_type: str
    sha256: str
    size: int


@dataclass
class Task:
    item_id: str
    payload: dict
    attachments: list[Attachment] = field(default_factory=list)


@dataclass(frozen=True)
class DataContext:
    root: Path
    cache: Path
    locked: frozenset[str] = frozenset()

    def path(self, rel: str) -> Path:
        if rel not in self.locked:
            raise ContractError(f"{rel} is not a locked file of this benchmark")
        return self.root / rel


@runtime_checkable
class Benchmark(Protocol):
    id: str
    version: str
    files: tuple[LockedFile, ...]
    conditions: dict[str, Condition]
    reference_fields: frozenset[str]

    def population(self, ctx: DataContext, condition: str) -> list[str]: ...
    def tasks(self, ctx: DataContext, condition: str, item_ids: list[str]) -> Iterable[Task]: ...
    def references(self, ctx: DataContext, condition: str, item_ids: list[str]) -> dict[str, dict]: ...
    def score(self, ctx: DataContext, condition: str, records: list[dict]) -> dict: ...


def canonical(obj: Any) -> bytes:
    """Canonical JSON bytes for hashing."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(obj: Any) -> str:
    return hashlib.sha256(canonical(obj)).hexdigest()


def _no_dupes(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate key {k!r}")
        out[k] = v
    return out


def _no_constant(name):
    raise ValueError(f"non-finite number {name}")


def strict_json(text: str | bytes):
    """Parse JSON from a measured system: no duplicate keys, NaN or Infinity."""
    return json.loads(text, object_pairs_hook=_no_dupes, parse_constant=_no_constant,
                      parse_float=_finite_float)


def _finite_float(s: str) -> float:
    v = float(s)
    if v in (float("inf"), float("-inf")):
        raise ValueError("non-finite number")
    return v


def check_benchmark(b: Any) -> list[str]:
    """Return static contract violations of a benchmark object."""
    problems = []
    for name in ("id", "version", "files", "conditions", "reference_fields"):
        if not hasattr(b, name):
            problems.append(f"missing attribute {name}")
    for name in ("population", "tasks", "references", "score"):
        if not callable(getattr(b, name, None)):
            problems.append(f"missing method {name}()")
    if problems:
        return problems
    if not isinstance(b.id, str) or not b.id or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in b.id):
        problems.append(f"bad id {b.id!r}")
    paths = set()
    for f in b.files:
        if not isinstance(f, LockedFile):
            problems.append(f"files entry is not LockedFile: {f!r}")
        elif f.path in paths:
            problems.append(f"duplicate locked file {f.path}")
        else:
            paths.add(f.path)
    for cid, c in b.conditions.items():
        if not isinstance(c, Condition) or c.id != cid:
            problems.append(f"condition key {cid} does not match Condition.id")
            continue
        for p in c.files:
            if p not in paths:
                problems.append(f"condition {cid} reads unlocked file {p}")
    if not isinstance(b.reference_fields, (set, frozenset)) or not b.reference_fields:
        problems.append("reference_fields must be a nonempty set")
    return problems


def leaked_keys(payload: Any, forbidden: Iterable[str], where: str = "payload") -> list[str]:
    """Paths of forbidden keys anywhere in a JSON value."""
    forbidden = set(forbidden)
    out = []
    if isinstance(payload, dict):
        for k, v in payload.items():
            if k in forbidden:
                out.append(f"{where}.{k}")
            out += leaked_keys(v, forbidden, f"{where}.{k}")
    elif isinstance(payload, list):
        for i, v in enumerate(payload):
            out += leaked_keys(v, forbidden, f"{where}[{i}]")
    return out


def prediction_error(pred: dict, schema: dict) -> tuple[str, str] | None:
    """Check the same prediction contract for tasks and individual checkpoints."""
    if pred.get("error"):
        return "error", str(pred["error"])[:2000]
    if pred.get("output") is None:
        return "invalid_output", "prediction has no output"
    problems = validate_output(pred["output"], schema)
    if problems:
        return "invalid_output", "; ".join(problems[:10])
    return None


def validate_output(output: Any, schema: dict) -> list[str]:
    """Check a JSON value against a small JSON Schema subset.

    Supported: type (string, number, integer, boolean, object, array, null or a list),
    enum, required, properties, additionalProperties false, items, minLength, maxLength.
    """
    return _validate(output, schema or {}, "output")


_TYPES = {"string": str, "boolean": bool, "object": dict, "array": list}


def _is(value, t: str) -> bool:
    if t == "null":
        return value is None
    if t == "integer":
        return type(value) is int
    if t == "number":
        return type(value) in (int, float)
    return isinstance(value, _TYPES[t]) and not (t != "boolean" and isinstance(value, bool))


def _validate(value, schema: dict, where: str) -> list[str]:
    out = []
    t = schema.get("type")
    if t is not None:
        types = t if isinstance(t, list) else [t]
        if not any(_is(value, x) for x in types):
            return [f"{where}: expected {t}"]
    if "enum" in schema and value not in schema["enum"]:
        out.append(f"{where}: not in enum")
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            out.append(f"{where}: shorter than {schema['minLength']}")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            out.append(f"{where}: longer than {schema['maxLength']}")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for k in schema.get("required", []):
            if k not in value:
                out.append(f"{where}: missing {k}")
        for k, v in value.items():
            if k in props:
                out += _validate(v, props[k], f"{where}.{k}")
            elif schema.get("additionalProperties") is False:
                out.append(f"{where}: unexpected {k}")
    if isinstance(value, list) and "items" in schema:
        for i, v in enumerate(value):
            out += _validate(v, schema["items"], f"{where}[{i}]")
    return out
