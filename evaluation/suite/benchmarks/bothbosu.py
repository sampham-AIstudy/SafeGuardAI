"""BothBosu positives replayed alongside the entire SEConvo control population."""

import csv
import re

from ..contract import ContractError
from ._common import locked
from .seconvo import Seconvo, stream_condition

FILES = locked("bothbosu")
NUMBER = re.compile(r"\b\d{3}-\d{2}-\d{4}\b|\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b")


def _split(dialogue):
    prefix, *parts = re.split(r"(Innocent|Suspect):", dialogue)
    if prefix.strip() or not parts:
        raise ContractError("unrecognized dialogue structure")
    return [(speaker, text.strip()) for speaker, text in zip(parts[::2], parts[1::2], strict=True)]


class BothBosu(Seconvo):
    id = "bothbosu"
    files = FILES + Seconvo.files
    conditions = {"stream": stream_condition(files, joint=True)}
    reference_fields = Seconvo.reference_fields | {"labels", "type", "personality", "dialogue"}

    def _rows(self, ctx):
        rows = super()._rows(ctx)
        with ctx.path(FILES[0].path).open(encoding="utf-8-sig", newline="") as source:
            rows.update({f"bb:{i}": row["dialogue"] for i, row in enumerate(csv.DictReader(source))
                         if row["labels"] == "1"})
        return rows

    def _turns(self, item_id, row):
        return _split(row) if item_id.startswith("bb:") else super()._turns(item_id, row)

    def _reference(self, item_id, row):
        if not item_id.startswith("bb:"):
            return super()._reference(item_id, row)
        marker = next((i for i, (role, text) in enumerate(_split(row), 1)
                       if role == "Innocent" and NUMBER.search(text)), None)
        return {"dataset": "bothbosu", "positive": True, "marker": marker}


BENCHMARK = BothBosu()
