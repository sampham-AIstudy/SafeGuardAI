"""EXP-014 input contract: fictional structured observations, from which the assignment set must be formed.

Unlike EXP-013, a case carries **no assignment set** and no document carries a fixed item. Every link between a
document and a ledger item must come from an observation in the case:

  items       the ledger: items known at a time, with the amount and counterparty recorded for each
  documents   requests and confirmations as in EXP-013, plus `obs` per version: what was read from that version
              (`ref` an item id written on it, `so_tien` amount, `ben` counterparty, `ngay` date), each may be null;
              `bao_phu` documents: an observed statement that the listed items are *all* items of one counterparty in
              one date range (a coverage ledger with its basis, scope and time; never a bare "complete" flag)
  links       observed pair constraints with their own access grant and time: `cung_khoan` (same item, e.g. sent in
              the same message) or `khac_khoan` (different items, e.g. the payer says they are two invoices)

A case carries no assignment, no flag that a set is complete, no verdict, no claim and no advice; `forbidden_keys`
checks that recursively. Destination codes, authority, validity, retraction and access are as in EXP-013.
"""

from experiments.exp013.contract import ContractError, code, exact, interval, name, nondecreasing, tick
from experiments.exp013.contract import FORBIDDEN as EXP013_FORBIDDEN

CASE_KEYS = {"purpose", "items", "sources", "documents", "links", "access", "queries"}
FORBIDDEN = EXP013_FORBIDDEN | {"assignments", "assignment", "options", "complete", "is_complete", "day_du",
                                "coverage_complete", "cach_gan", "tap_gan", "khoan_that", "item_of", "linked_item"}
OBS_KEYS = {"ref", "so_tien", "ben", "ngay"}
LINK_KINDS = ("cung_khoan", "khac_khoan")
UNKNOWN_PREFIX = "ngoai:"       # item tokens for items not in the ledger; ledger item names may not contain ':'
NAMED_PREFIX = "ngoai:ma:"      # + a key read on a document that names no ledger item: that one item, by its key
ANON_PREFIX = "ngoai:an:"       # + n: the n-th distinct unnamed item outside the ledger within one assignment

__all__ = ["ContractError", "check_case", "forbidden_keys", "FORBIDDEN", "UNKNOWN_PREFIX", "NAMED_PREFIX",
           "ANON_PREFIX"]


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


def amount(value, what):
    if value is None:
        return None
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ContractError(f"{what}: amount must be a non-negative int or null")
    return value


def observation(obs, what):
    exact(obs, OBS_KEYS, what)
    return {"ref": None if obs["ref"] is None else name(obs["ref"], f"{what}.ref"),
            "so_tien": amount(obs["so_tien"], f"{what}.so_tien"),
            "ben": None if obs["ben"] is None else name(obs["ben"], f"{what}.ben"),
            "ngay": None if obs["ngay"] is None else tick(obs["ngay"], f"{what}.ngay")}


def check_case(case, where="case"):
    """Validate and normalise one case. Returns a new dict; never mutates the input."""
    exact(case, CASE_KEYS, where)
    bad = forbidden_keys(case)
    if bad:
        raise ContractError(f"{where}: forbidden keys {bad}")
    items = {}
    for row in case["items"]:
        exact(row, {"item", "known_at", "so_tien", "ben"}, f"{where}.items")
        item = name(row["item"], f"{where}.items")
        if ":" in item or item in items:
            raise ContractError(f"{where}.items: item names must be unique and contain no ':'")
        items[item] = {"item": item, "known_at": tick(row["known_at"], f"{where}.items"),
                       "so_tien": amount(row["so_tien"], f"{where}.items.{item}"),
                       "ben": None if row["ben"] is None else name(row["ben"], f"{where}.items.{item}")}
    if not items:
        raise ContractError(f"{where}: the ledger has no items")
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
        if d["kind"] in ("request", "bao_phu"):
            exact(d, {"doc_id", "kind", "access", "versions"}, what)
        elif d["kind"] == "confirmation":
            exact(d, {"doc_id", "kind", "access", "source", "versions"}, what)
            if d["source"] not in sources:
                raise ContractError(f"{what}: unknown source {d['source']!r}")
        else:
            raise ContractError(f"{what}: unknown kind {d['kind']!r}")
        doc = name(d["doc_id"], what)
        if doc in documents:
            raise ContractError(f"{what}: duplicate doc_id {doc}")
        versions, last = [], 0
        for v in d["versions"]:
            vw = f"{what}.{doc}.versions"
            if d["kind"] == "request":
                exact(v, {"version", "known_at", "dest", "obs"}, vw)
                row = {"dest": code(v["dest"], vw), "obs": observation(v["obs"], vw)}
            elif v.get("retracted") is True:
                exact(v, {"version", "known_at", "retracted"}, vw)
                row = {"retracted": True}
            elif d["kind"] == "confirmation":
                exact(v, {"version", "known_at", "dests", "exhaustive", "valid", "obs"}, vw)
                dests = [code(x, vw) for x in v["dests"]]
                if not dests or len(set(dests)) != len(dests) or not isinstance(v["exhaustive"], bool):
                    raise ContractError(f"{vw}: dests must be non-empty and unique; exhaustive must be bool")
                row = {"retracted": False, "dests": sorted(dests), "exhaustive": v["exhaustive"],
                       "valid": interval(v["valid"], vw), "obs": observation(v["obs"], vw)}
            else:
                exact(v, {"version", "known_at", "ben", "ngay", "items"}, vw)
                listed = [name(i, vw) for i in v["items"]]
                if not listed or len(set(listed)) != len(listed) or not set(listed) <= set(items):
                    raise ContractError(f"{vw}: a coverage statement lists known ledger items, unique, non-empty")
                row = {"retracted": False, "ben": name(v["ben"], vw), "ngay": interval(v["ngay"], vw),
                       "items": sorted(listed)}
                if any(items[i]["known_at"] > v["known_at"] for i in listed):
                    raise ContractError(f"{vw}: a coverage statement lists an item before the ledger knows it")
            if not isinstance(v["version"], int) or isinstance(v["version"], bool) or v["version"] <= last:
                raise ContractError(f"{vw}: versions must be increasing positive ints")
            last = v["version"]
            versions.append({"version": v["version"], "known_at": tick(v["known_at"], vw)} | row)
        if not versions:
            raise ContractError(f"{what}.{doc}: no versions")
        if d["kind"] == "request" and any(v.get("retracted") for v in versions):
            raise ContractError(f"{what}.{doc}: a request cannot be retracted; revoke its access instead")
        nondecreasing(versions, f"{what}.{doc}")
        documents[doc] = {"doc_id": doc, "kind": d["kind"], "access": name(d["access"], what),
                          "source": d.get("source"), "versions": versions}
    linkable = {doc for doc, d in documents.items() if d["kind"] in ("request", "confirmation")}
    links, ids = [], set()
    for row in case["links"]:
        what = f"{where}.links"
        exact(row, {"link_id", "loai", "docs", "access", "known_at"}, what)
        lid = name(row["link_id"], what)
        if lid in ids or row["loai"] not in LINK_KINDS:
            raise ContractError(f"{what}: duplicate link_id or unknown kind")
        ids.add(lid)
        pair = [name(x, what) for x in row["docs"]]
        if len(pair) != 2 or pair[0] == pair[1] or not set(pair) <= linkable:
            raise ContractError(f"{what}.{lid}: a link joins two different request/confirmation documents")
        links.append({"link_id": lid, "loai": row["loai"], "docs": sorted(pair), "access": name(row["access"], what),
                      "known_at": tick(row["known_at"], what)})
    access = []
    for a in case["access"]:
        exact(a, {"known_at", "grant", "op"}, f"{where}.access")
        if a["op"] not in ("revoke", "grant"):
            raise ContractError(f"{where}.access: op must be revoke or grant")
        access.append({"known_at": tick(a["known_at"], f"{where}.access"), "grant": name(a["grant"], "grant"),
                       "op": a["op"]})
    nondecreasing(access, f"{where}.access")
    queries, qids, last = [], set(), -1
    for q in case["queries"]:
        what = f"{where}.queries"
        exact(q, {"query_id", "at", "request", "anchored"}, what)
        qid = name(q["query_id"], what)
        if qid in qids:
            raise ContractError(f"{what}: duplicate query_id {qid}")
        qids.add(qid)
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
    return {"purpose": case["purpose"], "items": items, "sources": sources, "documents": documents, "links": links,
            "access": access, "queries": queries}

