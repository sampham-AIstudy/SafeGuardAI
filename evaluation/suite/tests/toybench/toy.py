"""Toy arithmetic benchmark: a minimal technical fixture, not evaluation data."""

import hashlib
import json

from evaluation.suite.contract import Attachment, Condition, LockedFile, Task

ROWS = [{"id": f"i{n:02d}", "a": n, "b": 2 * n, "answer": 3 * n} for n in range(1, 13)]
NOTE = b"toy attachment bytes\n"
ITEMS = ("\n".join(json.dumps(r, sort_keys=True) for r in ROWS) + "\n").encode()
FILES = {"toy/items.jsonl": ITEMS, "toy/note.txt": NOTE}


def write_data(root):
    for rel, raw in FILES.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)


OUTPUT = {"type": "object", "required": ["answer"], "additionalProperties": False,
          "properties": {"answer": {"type": "integer"}}}


class Toy:
    id = "toy"
    version = "1"
    files = tuple(LockedFile(rel, hashlib.sha256(raw).hexdigest(), len(raw)) for rel, raw in FILES.items())
    conditions = {"add": Condition(id="add", split="dev", description="cộng hai số", inputs=("question", "a", "b"),
                                   output_schema=OUTPUT, metrics=("accuracy",), scorer="toy-exact@1",
                                   scorer_status="original", files=("toy/items.jsonl", "toy/note.txt"),
                                   higher_is_better=("accuracy",))}
    reference_fields = frozenset({"answer"})
    leak = False

    def _rows(self, ctx):
        return [json.loads(l) for l in ctx.path("toy/items.jsonl").read_text().splitlines()]

    def population(self, ctx, condition):
        return [r["id"] for r in self._rows(ctx)]

    def tasks(self, ctx, condition, item_ids):
        rows = {r["id"]: r for r in self._rows(ctx)}
        for i in item_ids:
            r = rows[i]
            payload = {"question": "a+b", "a": r["a"], "b": r["b"]}
            if self.leak:
                payload["meta"] = {"answer": r["answer"]}
            atts = [Attachment("note.txt", "text/plain", hashlib.sha256(NOTE).hexdigest(), len(NOTE))] \
                if r["a"] % 4 == 0 else []
            yield Task(i, payload, atts)

    def attachment(self, ctx, condition, item_id, name):
        return ctx.path("toy/note.txt").read_bytes()

    def references(self, ctx, condition, item_ids):
        rows = {r["id"]: r for r in self._rows(ctx)}
        return {i: {"answer": rows[i]["answer"]} for i in item_ids}

    def score(self, ctx, condition, records):
        per = []
        for r in records:
            ok = r["status"] == "ok" and r["output"]["answer"] == r["reference"]["answer"]
            per.append({"item_id": r["item_id"], "scores": {"accuracy": int(ok)}})
        num = sum(p["scores"]["accuracy"] for p in per)
        return {"scorer": "toy-exact@1", "per_item": per,
                "metrics": {"accuracy": {"value": num / len(per), "numerator": num, "denominator": len(per)}},
                "notes": []}


BENCHMARK = Toy()
