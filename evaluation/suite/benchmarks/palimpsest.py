"""Paired, retrospective current-value QA after targeted retractions (PALIMPSEST 1.0)."""

import json
import re
import zipfile

from ..contract import Task
from ._common import STRING, condition, locked, object_schema, output, result

FILES = locked("palimpsest")
ANSWER = object_schema(status={"type": "string", "enum": ["established", "unknown", "unresolved"]},
                       assertion={"type": ["string", "boolean", "null", "array"], "items": STRING})
METRICS = ("pair_change", "pair_keep", "after_change", "after_keep")

# Flag wording follows nl/adjudicator.py and the contract/shared_prompt.md example.
# The default is declared in revise_stream/model.py.
INSTRUCTIONS = """PALIMPSEST authors' conventions for current values (adapted from contract/shared_prompt.md):
Report only what the admitted observations justify under the declared attribute rules.
- established: every admissible reading gives the same value. Return it as assertion using the given vocabulary.
  For a multi-valued attribute return a sorted list. If every reading justifies no values (none reported
  or all withdrawn), return established with assertion [].
- unresolved: admissible readings give different values or sets, including disagreement about whether
  a value exists. Set assertion to null.
- unknown: no candidate for a single-valued attribute, or an undeclared entity or attribute. Set assertion to null.

An undated value holds at least at report time and persists until a different value is reported.
Conflicting single values allow both a change and a reporting error unless a change or correction is stated.
Neither recency nor lower source reliability alone settles a conflict.
For multiple values, coexistence, expiry of the earlier value or error in either report may be admissible
according to the attribute rules.
competing_values: false means differing values coexist and do not count against each other. When the flag is absent, differing values compete.
A retraction withdraws the targeted observation or all observations from the targeted source.
Do not rely on withdrawn observations. Conclusions based solely on them lose their support.
A derived value requires its rule's conditions to hold and no declared exception to apply.
An earlier belief uses only observations available at that time.

Local paired-question format:
Answer before and after separately, each through the end of its own day tau (t <= tau).
For before, exclude all later observations, including later retractions.
Return one JSON object with before and after, each containing only status and assertion."""


def _key(row):
    return row.get("entity"), row.get("attr")


def _pairs(stream):
    observations = {o["id"]: o for o in stream["observations"]}
    current = [q for q in stream["queries"] if q["slot"] == "current"]
    pre = {(_key(q), q["tau"]): q for q in current if "pre" in q["tags"]}
    for q in current:
        if "retraction_consequence" not in q["tags"]:
            continue
        previous = pre.get((_key(q), q["tau"] - 1))
        if previous is None:
            continue
        today = [o for o in observations.values() if o["t"] == q["tau"]]
        if any(_key(o) == _key(q) for o in today):
            continue
        if any(o["kind"] == "retract" and _key(observations.get(o["target"], {})) == _key(q)
               for o in today):
            yield previous, q


def _rows(archive, cid):
    rows = {}
    prefix = f"palimpsest-v1.0/data/{cid}/"
    for name in sorted(archive.namelist()):
        if name.startswith(prefix) and re.fullmatch(r"s[23]_Q?\d+\.json", name[len(prefix):]):
            stream = json.loads(archive.read(name))
            for before, after in _pairs(stream):
                rows[f'{stream["stream_id"]}:{after["id"]}'] = (name, stream, before, after)
    return rows


def _public(query):
    return {k: query[k] for k in ("slot", "tau", "entity", "attr")}


def _value(answer):
    value = answer["assertion"]
    return answer["status"], sorted(value) if isinstance(value, list) else value


def _score(row):
    ref, pred = row["reference"], output(row)
    group = "keep" if ref["before"] == ref["after"] else "change"
    after = pred is not None and _value(pred["after"]) == ref["after"]
    both = after and _value(pred["before"]) == ref["before"]
    return dict.fromkeys(METRICS) | {f"pair_{group}": int(both), f"after_{group}": int(after)}


class Palimpsest:
    id = "palimpsest"
    version = "3"
    files = FILES
    reference_fields = frozenset({"tags", "meta", "stream_id", "status", "assertion", "alternatives",
                                  "warranted", "resolvable", "gold"})
    conditions = {
        cid: condition(cid, cid, "Hỏi lại giá trị trước và sau khi rút căn cứ.",
                       ("instructions", "question", "sources", "attribute", "observations"),
                       object_schema(before=ANSWER, after=ANSWER), METRICS,
                       "palimpsest-retraction/1", "diagnostic", (FILES[0].path,),
                       notes=("Mẫu số riêng cho câu phải đổi và phải giữ theo trạng thái và giá trị gốc. "
                              "Chấm cả cặp và riêng ngày sau. Câu cùng chuỗi phụ thuộc nhau. "
                              "Hỏi hồi cứu trên lịch sử đến ngày sau, không đo cập nhật trực tuyến.",))
        for cid in ("setting2_100", "setting3")
    }

    def population(self, ctx, cid):
        with zipfile.ZipFile(ctx.path(FILES[0].path)) as archive:
            return list(_rows(archive, cid))

    def tasks(self, ctx, cid, item_ids):
        with zipfile.ZipFile(ctx.path(FILES[0].path)) as archive:
            rows = _rows(archive, cid)
        for key in item_ids:
            _, stream, before, after = rows[key]
            history = [o for o in stream["observations"] if o["t"] <= after["tau"]]
            observed = {o["source"] for o in history}
            yield Task(key, {"instructions": INSTRUCTIONS,
                             "question": {"before": _public(before), "after": _public(after)},
                             "attribute": stream["domain"]["attributes"][after["attr"]],
                             "sources": {k: v for k, v in stream["sources"].items()
                                         if k in observed},
                             "observations": history})

    def references(self, ctx, cid, item_ids):
        refs = {}
        with zipfile.ZipFile(ctx.path(FILES[0].path)) as archive:
            rows = _rows(archive, cid)
            for key in item_ids:
                name, _, before, after = rows[key]
                gold = json.loads(archive.read(name.removesuffix(".json") + ".gold.json"))
                refs[key] = {"before": _value(gold[before["id"]]), "after": _value(gold[after["id"]])}
        return refs

    def score(self, ctx, cid, records):
        return result(self.conditions[cid], records, [_score(row) for row in records])


BENCHMARK = Palimpsest()
