"""Independent brute-force reference for EXP-014 assignment sets (open world). Used by the tests and by the dev
expectation builder; never by a method, never on the evaluation cases.

It shares no code with `engine.py` except the interval test of EXP-013. Instead of searching document by document it
enumerates *realisations* directly: every partition of the documents into items, and every labelling of the parts
(a distinct ledger item, a distinct named outside item, or a fresh unnamed outside item); then it checks the whole
realisation against every usable observation, coverage statement and link at once.
"""

from experiments.exp013.contract import contains
from experiments.exp014.contract import ANON_PREFIX, NAMED_PREFIX

FRESH = object()


def partitions(seq):
    if not seq:
        yield []
        return
    first, rest = seq[0], seq[1:]
    for p in partitions(rest):
        yield [[first]] + p
        for i in range(len(p)):
            yield p[:i] + [[first] + p[i]] + p[i + 1:]


def labellings(n, labels):
    """Each of n parts gets a distinct label from `labels` or FRESH (FRESH may repeat)."""
    if n == 0:
        yield []
        return
    for tail in labellings(n - 1, labels):
        yield [FRESH] + tail
        for x in labels:
            if x not in tail:
                yield [x] + tail


def evidence(case, query, version):
    """What may be used at the query time, read straight from the normalised case."""
    at = query["at"]
    revoked = set()
    for row in case["access"]:
        if row["known_at"] <= at:
            if row["op"] == "revoke":
                revoked.add(row["grant"])
            else:
                revoked.discard(row["grant"])
    ledger = {i: r for i, r in case["items"].items() if r["known_at"] <= at}
    docs = sorted(d for d, doc in case["documents"].items() if doc["kind"] != "bao_phu"
                  and any(v["known_at"] <= at for v in doc["versions"]))
    key, attrs = {}, {}
    for d in docs:
        doc = case["documents"][d]
        attrs[d] = {}
        if doc["access"] in revoked:
            continue
        if d == query["request"]:
            v = version
        else:
            v = [x for x in doc["versions"] if x["known_at"] <= at][-1]
        if v.get("retracted"):
            continue
        obs = v["obs"]
        if obs["ref"] is not None:
            key[d] = obs["ref"] if obs["ref"] in ledger else NAMED_PREFIX + obs["ref"]
        attrs[d] = {f: obs[f] for f in ("so_tien", "ben", "ngay") if obs[f] is not None}
    coverage = []
    for doc in case["documents"].values():
        if doc["kind"] == "bao_phu" and doc["access"] not in revoked:
            known = [x for x in doc["versions"] if x["known_at"] <= at]
            if known and not known[-1]["retracted"]:
                coverage.append(known[-1])
    links = [l for l in case["links"] if l["known_at"] <= at and l["access"] not in revoked
             and set(l["docs"]) <= set(docs)]
    return ledger, docs, key, attrs, coverage, links


def usable_ids(case, query, version):
    """Constraint ids whose observed basis is usable at the query time for this request version: the observation was
    read (field not null) on a known, unretracted version of a document whose access is not revoked (the request: this
    version's own observation; others: their current version); a coverage statement known, not retracted, accessible;
    a link known and accessible between documents known by then. Used by the scorer to check every id of a conflict."""
    ledger, docs, key, attrs, _, links = evidence(case, query, version)
    request = query["request"]
    out = set()
    for d in docs:
        tag = f"{d}@{version['version']}" if d == request else d
        if d in key:
            out.add(f"khoa:{tag}")
        out |= {f"{f}:{tag}" for f in attrs[d]}
    at, revoked = query["at"], set()
    for row in case["access"]:
        if row["known_at"] <= at:
            (revoked.add if row["op"] == "revoke" else revoked.discard)(row["grant"])
    for c, doc in case["documents"].items():
        if doc["kind"] == "bao_phu" and doc["access"] not in revoked:
            known = [x for x in doc["versions"] if x["known_at"] <= at]
            if known and not known[-1]["retracted"]:
                out.add(f"bao_phu:{c}")
    out |= {f"{link['loai']}:{link['link_id']}" for link in links}
    return out


def holds(realisation, ledger, key, attrs, coverage, links):
    for d, k in key.items():
        if realisation[d] != k:
            return False
    items = {}
    for d, x in realisation.items():
        items.setdefault(x, []).append(d)
    for x, members in items.items():
        values = {}
        if x in ledger:
            values = {f: {ledger[x][f]} for f in ("so_tien", "ben") if ledger[x][f] is not None}
        for d in members:
            for f, v in attrs[d].items():
                values.setdefault(f, set()).add(v)
        if any(len(v) > 1 for v in values.values()):
            return False
        ben = next(iter(values["ben"])) if "ben" in values else None
        ngay = next(iter(values["ngay"])) if "ngay" in values else None
        for c in coverage:
            if ben == c["ben"] and ngay is not None and contains(c["ngay"], ngay) and x not in c["items"]:
                return False
    for l in links:
        a, b = (realisation[d] for d in l["docs"])
        if (a == b) != (l["loai"] == "cung_khoan"):
            return False
    return True


def canonical_form(realisation, docs):
    rename, out = {}, {}
    for d in docs:
        x = realisation[d]
        if isinstance(x, tuple):
            x = rename.setdefault(x, f"{ANON_PREFIX}{len(rename) + 1}")
        out[d] = x
    return tuple(sorted(out.items()))


def assignment_sets(case, query):
    """{request version: sorted list of every realisation (canonical options) that satisfies all usable evidence}."""
    request = case["documents"][query["request"]]
    known = [v for v in request["versions"] if v["known_at"] <= query["at"]]
    out = {}
    for version in ([known[-1]] if query["anchored"] else known):
        ledger, docs, key, attrs, coverage, links = evidence(case, query, version)
        labels = sorted(ledger) + sorted({k for k in key.values() if k not in ledger})
        found = set()
        for parts in partitions(docs):
            for labelling in labellings(len(parts), labels):
                realisation = {}
                for n, (part, label) in enumerate(zip(parts, labelling)):
                    for d in part:
                        realisation[d] = ("fresh", n) if label is FRESH else label
                if holds(realisation, ledger, key, attrs, coverage, links):
                    found.add(canonical_form(realisation, docs))
        out[version["version"]] = [dict(r) for r in sorted(found)]
    return out
