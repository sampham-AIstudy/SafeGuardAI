"""Common wire types and arithmetic for the locked benchmark protocols."""

import json
import math
import re
import string
from pathlib import Path

from ..contract import Condition, ContractError, LockedFile

LOCK = {
    row["path"]: LockedFile(**row)
    for row in json.loads(Path(__file__).with_name("data-lock.v1.json").read_text())["files"]
}

STRING = {"type": "string"}
TEXT = {"type": "string", "minLength": 1}


def array(items):
    return {"type": "array", "items": items}


def object_schema(**fields):
    return {"type": "object", "properties": fields, "required": list(fields),
            "additionalProperties": False}


def condition(key, split, description, inputs, output, metrics, scorer, status, files,
              *, lower=(), notes=()):
    return Condition(key, split, description, inputs, output, metrics, scorer, status, files,
                     notes, lower, tuple(metric for metric in metrics if metric not in lower))


def locked(prefix):
    return tuple(f for f in LOCK.values() if f.path.startswith(prefix + "/"))


def read_json(ctx, filename):
    with ctx.path(filename).open(encoding="utf-8") as source:
        return json.load(source)


def index(rows, key):
    indexed = {}
    for row in rows:
        item_id = str(key(row))
        if item_id in indexed:
            raise ContractError("duplicate benchmark item ID in source")
        indexed[item_id] = row
    return indexed


def output(row):
    return row["output"] if row["status"] == "ok" else None


def ratio(num, den, reason="Không có mục thuộc mẫu số của chỉ số."):
    if not den:
        return {"value": None, "reason": reason}
    return {"value": num / den, "numerator": num, "denominator": den}


def result(cond, records, rows, *, overrides=None, notes=()):
    per_item = [{"item_id": record["item_id"], "scores": row}
                for record, row in zip(records, rows, strict=True)]
    metrics = {}
    for metric in cond.metrics:
        if overrides and metric in overrides:
            metrics[metric] = overrides[metric]
        else:
            values = [row[metric] for row in rows if row[metric] is not None]
            metrics[metric] = ratio(math.fsum(values), len(values))
    return {"scorer": cond.scorer, "metrics": metrics, "per_item": per_item,
            "notes": [*cond.notes, *notes]}


def normalize_english(value):
    value = value.lower().translate(str.maketrans("", "", string.punctuation))
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", value).split())


def f1(precision, recall):
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def edit_distance(left, right):
    """Unit-cost Levenshtein distance, using one row of memory."""
    if len(left) < len(right):
        left, right = right, left
    previous = list(range(len(right) + 1))
    for i, char in enumerate(left, 1):
        current = [i]
        for j, other in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[j] + 1,
                               previous[j - 1] + (char != other)))
        previous = current
    return previous[-1]
