"""EXP-015 input contract: a text package (what a reader gets) and its standard fields (what EXP-014 gets).

A text package carries only what the experiment assumes the platform and the user's own records provide, plus the raw
text of every message version. Every field EXP-014 needs about a document (its kind, destination codes, whether the list
of codes is complete, the item key, amount, counterparty and date written on it, a retraction, a coverage statement's
scope) and the kind of a link stated in words must be read from the text. The package never carries an item link, a
coverage scope, a destination or anything a label would give.

  so            the user's ledger and the authority of each source (structured app data, copied as in EXP-014)
  tin           one row per message version: tin_id (platform message id), phien_ban and known_at (edit history with
                its time), kenh (the conversation or mailbox: the access grant), nguoi_gui (the sender account, mapped to
                a source name by the app), van_ban (the raw text, already transcribed; no OCR in scope)
  cung_tin      attachments sent in one platform message: the pair, the conversation and the time. Transport metadata
                only: two files sent together may concern two items, so it is never turned into a same-item link and no
                standard link has to match it (D18, 2026-12-10)
  loi_lien_ket  a message that quotes or replies to two earlier messages: the pair from the platform, its own time and
                conversation, and the text (whether it says "same item", "different items" or neither is read). Every
                standard link (same or different item) needs one such stated text: it is the only basis for a link
  quyen         access grants revoked or given (platform events)
  truy_van      the user's question: which message, when, anchored (EXP-014 queries, unchanged)

The standard fields file (`truong_chuan`) holds, per package, the EXP-014 case of the same messages (validated by the
pinned EXP-014 contract) and `khong_gia_tri`: fields the text deliberately leaves undetermined (two values with no
correction, a code with no role, a statement the EXP-014 contract cannot hold). `check_pair` refuses a package whose
platform fields differ from its case: both arms get the same queries, times, access and ledger.
"""

from datetime import date, timedelta
import re
import unicodedata

from experiments.exp013.contract import ContractError, exact, name, tick
from experiments.exp014.contract import FORBIDDEN as EXP014_FORBIDDEN
from experiments.exp014.contract import check_case, forbidden_keys

PACKAGE_KEYS = {"so", "tin", "cung_tin", "loi_lien_ket", "quyen", "truy_van"}
TIN_KEYS = {"tin_id", "phien_ban", "known_at", "kenh", "nguoi_gui", "van_ban"}
MAX_CHARS = 600          # longest text of one message version in scope
MAX_TIN = 40             # most message versions in one package
# Structured fields a package must not carry outside `so` (they are what the reader has to produce).
READ_FIELDS = {"kind", "dest", "dests", "exhaustive", "valid", "obs", "ref", "so_tien", "ben", "ngay", "items",
               "retracted", "loai", "docs", "documents", "links", "purpose", "khong_gia_tri", "hien_tuong", "muc_dich"}
FORBIDDEN = EXP014_FORBIDDEN | READ_FIELDS
STATUS_NOT_VALUE = ("mau_thuan", "khong_ro_vai", "ngoai_pham_vi", "chua_biet")
READING_KEYS = ("dest", "dests", "exhaustive", "valid", "ref", "so_tien", "ben", "ngay")
DOC_FIELDS = ("kind", "dest", "dests", "exhaustive", "valid", "ref", "so_tien", "ben", "ngay", "retracted", "bao_phu", "lien_ket")

# Dates in text are calendar dates; ticks are days. Tick 1000 is 01/01/2024 (fictional calendar shared by all texts).
EPOCH = date(2024, 1, 1)
EPOCH_TICK = 1000


def tick_to_date(value):
    return EPOCH + timedelta(days=value - EPOCH_TICK)


def date_to_tick(day):
    return (day - EPOCH).days + EPOCH_TICK


def fmt_date(value, style=0):
    d = tick_to_date(value)
    return f"{d.day:02d}/{d.month:02d}/{d.year}" if style == 0 else f"{d.day}/{d.month}/{d.year}"


def fold(text):
    """Lower case without diacritics, one output character per input character (offsets stay valid)."""
    out = []
    for ch in unicodedata.normalize("NFC", text):
        if ch in "đĐ":
            out.append("d")
            continue
        base = unicodedata.normalize("NFD", ch)[0]
        out.append(base.lower() if len(base.lower()) == 1 else ch)
    return "".join(out)


def _platform_forbidden(package):
    found = []
    for key, value in package.items():
        if key == "so":
            continue
        found.extend(forbidden_keys(value, f"$.{key}"))
    # The package-level keys themselves are fixed by exact(); forbidden_keys uses the EXP-014 set, so check ours too.
    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in READ_FIELDS:
                    found.append(f"{path}.{k}")
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    for key, value in package.items():
        if key != "so":
            walk(value, f"$.{key}")
    return sorted(set(found))


def check_package(package, where="package"):
    """Validate one text package. Returns it unchanged (the reader gets `reader_input`, not this)."""
    exact(package, PACKAGE_KEYS, where)
    bad = _platform_forbidden(package)
    if bad:
        raise ContractError(f"{where}: structured fields outside `so` {bad}")
    exact(package["so"], {"items", "sources"}, f"{where}.so")
    if not isinstance(package["tin"], list) or not package["tin"] or len(package["tin"]) > MAX_TIN:
        raise ContractError(f"{where}.tin: 1..{MAX_TIN} message versions")
    seen, last = set(), {}
    for t in package["tin"]:
        exact(t, TIN_KEYS, f"{where}.tin")
        tid = name(t["tin_id"], f"{where}.tin")
        if not isinstance(t["phien_ban"], int) or isinstance(t["phien_ban"], bool) or t["phien_ban"] <= last.get(tid, 0):
            raise ContractError(f"{where}.tin.{tid}: versions must be increasing positive ints, in order")
        last[tid] = t["phien_ban"]
        tick(t["known_at"], f"{where}.tin.{tid}")
        name(t["kenh"], f"{where}.tin.{tid}.kenh")
        if t["nguoi_gui"] is not None:
            name(t["nguoi_gui"], f"{where}.tin.{tid}.nguoi_gui")
        if not isinstance(t["van_ban"], str) or not t["van_ban"].strip() or len(t["van_ban"]) > MAX_CHARS:
            raise ContractError(f"{where}.tin.{tid}: van_ban must be non-empty text of at most {MAX_CHARS} characters")
        seen.add(tid)
    ids = set()
    for key, extra in (("cung_tin", set()), ("loi_lien_ket", {"van_ban"})):
        for row in package[key]:
            exact(row, {"link_id", "tin", "kenh", "known_at"} | extra, f"{where}.{key}")
            lid = name(row["link_id"], f"{where}.{key}")
            if lid in ids or lid in seen:
                raise ContractError(f"{where}.{key}: duplicate id {lid}")
            ids.add(lid)
            if (not isinstance(row["tin"], list) or len(row["tin"]) != 2 or row["tin"][0] == row["tin"][1]
                    or not set(row["tin"]) <= seen):
                raise ContractError(f"{where}.{key}.{lid}: a pair of two different known messages")
            name(row["kenh"], f"{where}.{key}.{lid}")
            if key == "cung_tin" and any(t["kenh"] != row["kenh"] for t in package["tin"] if t["tin_id"] in row["tin"]):
                raise ContractError(f"{where}.cung_tin.{lid}: attachments of one message share its conversation")
            tick(row["known_at"], f"{where}.{key}.{lid}")
            if extra and (not isinstance(row["van_ban"], str) or not row["van_ban"].strip()
                          or len(row["van_ban"]) > MAX_CHARS):
                raise ContractError(f"{where}.{key}.{lid}: van_ban must be non-empty text")
    return package


def reader_input(package):
    """Exactly what a reader may see: message texts with their platform fields. No ledger, no queries."""
    return {"tin": [dict(t) for t in package["tin"]],
            "loi_lien_ket": [dict(r) for r in package["loi_lien_ket"]]}


def check_gold(entry, where):
    exact(entry, {"case", "khong_gia_tri"}, where)
    case = check_case(entry["case"], where)
    versions = {(d["doc_id"], v["version"]) for d in entry["case"]["documents"] for v in d["versions"]}
    for row in entry["khong_gia_tri"]:
        exact(row, {"tin", "phien_ban", "truong", "trang_thai", "cach_doc"}, f"{where}.khong_gia_tri")
        if row["trang_thai"] not in STATUS_NOT_VALUE or row["truong"] not in DOC_FIELDS:
            raise ContractError(f"{where}.khong_gia_tri: unknown field or status {row}")
        if (row["tin"], row["phien_ban"]) not in versions:
            raise ContractError(f"{where}.khong_gia_tri: no such message version {row['tin']}@{row['phien_ban']}")
        # cach_doc: every reading the text allows, each a set of field values for that version ([]: not enumerable)
        if not isinstance(row["cach_doc"], list) or not all(isinstance(c, dict) and set(c) <= set(READING_KEYS)
                                                              for c in row["cach_doc"]):
            raise ContractError(f"{where}.khong_gia_tri: cach_doc must be a list of {{field: value}} over {READING_KEYS}")
    return case


def check_pair(package, gold_case_raw, where):
    """The platform fields of the package must be exactly those of the standard case: same ledger, sources, message
    ids, versions, times, conversations, senders of confirmations, platform links, access events and queries."""
    c = gold_case_raw
    problems = []
    if package["so"] != {"items": c["items"], "sources": c["sources"]}:
        problems.append("so differs from items/sources")
    want = [(d["doc_id"], v["version"], v["known_at"], d["access"]) for d in c["documents"] for v in d["versions"]]
    got = [(t["tin_id"], t["phien_ban"], t["known_at"], t["kenh"]) for t in package["tin"]]
    if sorted(want) != sorted(got):
        problems.append("message versions, times or conversations differ from the documents")
    senders = {t["tin_id"]: t["nguoi_gui"] for t in package["tin"]}
    for d in c["documents"]:
        if d["kind"] == "confirmation" and senders.get(d["doc_id"]) != d["source"]:
            problems.append(f"sender of {d['doc_id']} differs from its source")
    links = {lk["link_id"]: lk for lk in c["links"]}
    # `cung_tin` is not matched to any link: sending two files together is not evidence that they are one item.
    for row in package["cung_tin"]:
        if row["link_id"] in links:
            problems.append(f"cung_tin {row['link_id']} reuses the id of a link")
    for row in package["loi_lien_ket"]:
        lk = links.pop(row["link_id"], None)
        if lk is None or sorted(lk["docs"]) != sorted(row["tin"]) or lk["access"] != row["kenh"] \
                or lk["known_at"] != row["known_at"]:
            problems.append(f"loi_lien_ket {row['link_id']} differs from its link")
    if links:
        problems.append(f"links with no stated text (loi_lien_ket) {sorted(links)}")
    if package["quyen"] != c["access"]:
        problems.append("quyen differs from access")
    if package["truy_van"] != c["queries"]:
        problems.append("truy_van differs from queries")
    if problems:
        raise ContractError(f"{where}: {problems}")


CODE = re.compile(r"(?<![A-Za-z0-9-])[A-Z]{2,4}-\d{2,5}(?![A-Za-z0-9-])")


# ---- what is visible at a query: the same evidence scope for reading, inference, labels and denominators -----------
def revoked(access, at):
    """Grants revoked at `at` (same rule as the EXP-014 engine: events in order, the last one known wins)."""
    out = set()
    for row in access:
        if row["known_at"] <= at:
            (out.add if row["op"] == "revoke" else out.discard)(row["grant"])
    return out


def scope_of(history, query, access):
    """{doc: [versions in scope]} from `history` = {doc: (grant, [(version, known_at), ...])}.

    A document counts when a version of it is known at the query time and its conversation is not revoked then (the
    queried request always counts: EXP-014 decides what a revoked request may say). In scope: for the queried
    request, every known version, or only the current one when the query is anchored (EXP-014 `scope_versions`); for
    every other document, its current version only (EXP-014 uses nothing older). Older versions stay in the history
    only to pick the right one; versions known later do not exist yet."""
    at, out = query["at"], {}
    gone = revoked(access, at)
    for doc, (grant, versions) in history.items():
        known = [v for v, t in versions if t <= at]
        if not known or (grant in gone and doc != query["request"]):
            continue
        out[doc] = known if doc == query["request"] and not query["anchored"] else known[-1:]
    return out


def package_history(package):
    out = {}
    for t in package["tin"]:
        out.setdefault(t["tin_id"], (t["kenh"], []))[1].append((t["phien_ban"], t["known_at"]))
    return out


def case_history(raw):
    return {d["doc_id"]: (d["access"], [(v["version"], v["known_at"]) for v in d["versions"]]) for d in raw["documents"]}


def links_visible(rows, query, access, grant_key):
    gone = revoked(access, query["at"])
    return [r for r in rows if r["known_at"] <= query["at"] and r[grant_key] not in gone]


def snapshot(package, query):
    """(package view, scope) for one query, built before any reading: message versions known at the query time in
    conversations not revoked then (history kept for version choice), links and attachment groups known and
    accessible, access events known, and only this query. The ledger is passed whole: EXP-014 applies its own
    `known_at` to items, and the reader never sees it."""
    scope = scope_of(package_history(package), query, package["quyen"])
    tin = [t for t in package["tin"] if t["tin_id"] in scope and t["known_at"] <= query["at"]]
    return ({"so": package["so"], "tin": tin,
             "cung_tin": links_visible(package["cung_tin"], query, package["quyen"], "kenh"),
             "loi_lien_ket": links_visible(package["loi_lien_ket"], query, package["quyen"], "kenh"),
             "quyen": [a for a in package["quyen"] if a["known_at"] <= query["at"]], "truy_van": [query]}, scope)


def case_snapshot(raw, query):
    """The standard case restricted to the same scope as `snapshot` (same documents, versions, links, access)."""
    scope = scope_of(case_history(raw), query, raw["access"])
    docs = []
    for d in raw["documents"]:
        if d["doc_id"] in scope:
            docs.append(d | {"versions": [v for v in d["versions"] if v["version"] in scope[d["doc_id"]]]})
    links = [lk for lk in links_visible(raw["links"], query, raw["access"], "access") if set(lk["docs"]) <= set(scope)]
    return raw | {"documents": docs, "links": links, "access": [a for a in raw["access"] if a["known_at"] <= query["at"]],
                  "queries": [query]}, scope
