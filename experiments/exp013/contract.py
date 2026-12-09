"""EXP-013 input contract: fictional structured facts about payment items, request versions, confirmation sources,
authority, validity, access and the still-admissible assignments of documents to items.

A case gives facts only. It carries no verdict, no expected claim, no true item and no statement of whether any advice
is right; `forbidden_keys` checks that. The assignment set is supplied upstream (see plan §4): this contract does not
form it, it only checks that it is well typed.
"""

import re
import unicodedata

NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]*")   # no '#': it marks the version variable "R#phien_ban"
CASE_KEYS = {"purpose", "items", "sources", "documents", "access", "assignments", "queries"}
# Keys that would hand the mechanism an answer. Checked recursively in every case file.
FORBIDDEN = {"expected", "label", "labels", "truth", "true_item", "correct", "is_correct", "verdict", "verdicts",
             "claim", "claims", "check", "checks", "advice", "answer", "answers", "risk", "outcome", "gold"}


class ContractError(ValueError):
    pass


def name(value, what):
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise ContractError(f"{what}: bad name {value!r}")
    return value


def tick(value, what):
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ContractError(f"{what}: tick must be a non-negative int, got {value!r}")
    return value


def code(value, what):
    """Destination codes are compared exactly after NFC and trimming. No case folding, no fuzzy match."""
    if not isinstance(value, str):
        raise ContractError(f"{what}: code must be a string")
    text = unicodedata.normalize("NFC", value).strip()
    if not text:
        raise ContractError(f"{what}: empty code")
    return text


def interval(value, what):
    """Half-open [start, end); end None means open."""
    if not isinstance(value, list) or len(value) != 2:
        raise ContractError(f"{what}: interval must be [start, end]")
    start = tick(value[0], what)
    end = None if value[1] is None else tick(value[1], what)
    if end is not None and end <= start:
        raise ContractError(f"{what}: empty interval")
    return start, end


def contains(iv, at):
    start, end = iv
    return start <= at and (end is None or at < end)


def forbidden_keys(node, path="$"):
    found = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key in FORBIDDEN:
                found.append(f"{path}.{key}")
            found.extend(forbidden_keys(value, f"{path}.{key}"))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            found.extend(forbidden_keys(value, f"{path}[{i}]"))
    return found


def exact(obj, keys, what):
    if not isinstance(obj, dict) or set(obj) != set(keys):
        got = sorted(obj) if isinstance(obj, dict) else type(obj).__name__
        raise ContractError(f"{what}: keys must be {sorted(keys)}, got {got}")


def nondecreasing(rows, what):
    last = -1
    for row in rows:
        if row["known_at"] < last:
            raise ContractError(f"{what}: known_at goes backwards")
        last = row["known_at"]


def check_case(case, where="case"):
    """Validate and normalise one case. Returns a new dict; never mutates the input."""
    exact(case, CASE_KEYS, where)
    bad = forbidden_keys(case)
    if bad:
        raise ContractError(f"{where}: forbidden keys {bad}")
    items = [name(i, f"{where}.items") for i in case["items"]]
    if not items or len(set(items)) != len(items):
        raise ContractError(f"{where}: items must be non-empty and unique")
    sources = {}
    for source, grants in case["sources"].items():
        name(source, f"{where}.sources")
        rows = []
        for g in grants:
            exact(g, {"items", "valid"}, f"{where}.sources.{source}")
            scope = [name(i, f"{where}.sources.{source}") for i in g["items"]]
            if not set(scope) <= set(items):
                raise ContractError(f"{where}.sources.{source}: unknown item")
            rows.append({"items": sorted(set(scope)), "valid": interval(g["valid"], f"{where}.sources.{source}")})
        sources[source] = rows
    documents = {}
    for d in case["documents"]:
        what = f"{where}.documents"
        if not isinstance(d, dict) or "kind" not in d:
            raise ContractError(f"{what}: document needs a kind")
        if d["kind"] == "request":
            exact(d, {"doc_id", "kind", "item", "access", "versions"}, what)
        elif d["kind"] == "confirmation":
            exact(d, {"doc_id", "kind", "item", "access", "source", "versions"}, what)
            if d["source"] not in sources:
                raise ContractError(f"{what}: unknown source {d['source']!r}")
        else:
            raise ContractError(f"{what}: unknown kind {d['kind']!r}")
        doc = name(d["doc_id"], what)
        if doc in documents:
            raise ContractError(f"{what}: duplicate doc_id {doc}")
        if d["item"] is not None and d["item"] not in items:
            raise ContractError(f"{what}.{doc}: unknown item")
        versions, last = [], 0
        for v in d["versions"]:
            vw = f"{what}.{doc}.versions"
            if d["kind"] == "request":
                exact(v, {"version", "known_at", "dest"}, vw)
                row = {"dest": code(v["dest"], vw)}
            elif v.get("retracted") is True:
                exact(v, {"version", "known_at", "retracted"}, vw)
                row = {"retracted": True}
            else:
                exact(v, {"version", "known_at", "dests", "exhaustive", "valid"}, vw)
                dests = [code(x, vw) for x in v["dests"]]
                if not dests or len(set(dests)) != len(dests) or not isinstance(v["exhaustive"], bool):
                    raise ContractError(f"{vw}: dests must be non-empty and unique; exhaustive must be bool")
                row = {"retracted": False, "dests": sorted(dests), "exhaustive": v["exhaustive"],
                       "valid": interval(v["valid"], vw)}
            if not isinstance(v["version"], int) or v["version"] <= last:
                raise ContractError(f"{vw}: versions must be increasing positive ints")
            last = v["version"]
            versions.append({"version": v["version"], "known_at": tick(v["known_at"], vw)} | row)
        if not versions:
            raise ContractError(f"{what}.{doc}: no versions")
        nondecreasing(versions, f"{what}.{doc}")
        documents[doc] = {"doc_id": doc, "kind": d["kind"], "item": d["item"], "access": name(d["access"], what),
                          "source": d.get("source"), "versions": versions}
    access = []
    for a in case["access"]:
        exact(a, {"known_at", "grant", "op"}, f"{where}.access")
        if a["op"] not in ("revoke", "grant"):
            raise ContractError(f"{where}.access: op must be revoke or grant")
        access.append({"known_at": tick(a["known_at"], f"{where}.access"), "grant": name(a["grant"], "grant"),
                       "op": a["op"]})
    nondecreasing(access, f"{where}.access")
    open_docs = {doc for doc, d in documents.items() if d["item"] is None}
    assignments = []
    for s in case["assignments"]:
        what = f"{where}.assignments"
        exact(s, {"known_at", "variables", "options"}, what)
        variables = [name(x, what) for x in s["variables"]]
        if len(set(variables)) != len(variables) or not set(variables) <= open_docs:
            raise ContractError(f"{what}: variables must be unique documents whose item is null")
        options, seen = [], set()
        for o in s["options"]:
            if not isinstance(o, dict) or not set(o) <= set(variables) or not set(o.values()) <= set(items):
                raise ContractError(f"{what}: option assigns an unknown variable or item: {o!r}")
            frozen = tuple(sorted(o.items()))
            if frozen in seen:
                raise ContractError(f"{what}: duplicate option {o!r}")
            seen.add(frozen)
            options.append(dict(sorted(o.items())))
        assignments.append({"known_at": tick(s["known_at"], what), "variables": sorted(variables),
                            "options": options})
    nondecreasing(assignments, f"{where}.assignments")
    queries, ids, last = [], set(), -1
    for q in case["queries"]:
        what = f"{where}.queries"
        exact(q, {"query_id", "at", "request", "anchored"}, what)
        qid = name(q["query_id"], what)
        if qid in ids:
            raise ContractError(f"{what}: duplicate query_id {qid}")
        ids.add(qid)
        request = documents.get(q["request"])
        if request is None or request["kind"] != "request":
            raise ContractError(f"{what}.{qid}: request must name a request document")
        at = tick(q["at"], what)
        if at < last:
            raise ContractError(f"{what}: queries must be in time order")
        last = at
        if not any(v["known_at"] <= at for v in request["versions"]):
            raise ContractError(f"{what}.{qid}: no version of the request is known at {at}")
        if not isinstance(q["anchored"], bool):
            raise ContractError(f"{what}.{qid}: anchored must be bool")
        queries.append({"query_id": qid, "at": at, "request": q["request"], "anchored": q["anchored"]})
    if not queries:
        raise ContractError(f"{where}: no queries")
    return {"purpose": case["purpose"], "items": items, "sources": sources, "documents": documents,
            "access": access, "assignments": assignments, "queries": queries}
