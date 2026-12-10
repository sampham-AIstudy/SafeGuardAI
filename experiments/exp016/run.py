"""EXP-016 harness: is knowing the kind of each message enough to recover what the EXP-015 reader loses?

Arms (same packages, same query snapshots, same EXP-014 engine, all from EXP-015 unchanged):
  truong_chuan   standard fields (EXP-015 arm, imported)
  doc_van_ban    the frozen EXP-015 reader (EXP-015 arm, imported; registration of EXP-015 checked before a batch)
  vai_chu_giai   the same reader told only the kind of each message (`role.RoleGiven`, kinds from `roles_of`); acts at
                 step 4 of the reader only (see role.py)
  giu_loi        always withhold (floor)

Scoring: the EXP-015 scorer `score` (checked in D18 on 3e2b65f), called once with the reader in its reader slot and once
with the role arm in that slot, so both reader arms get the same outcome rules, output gate and attribution
(single-document replacement, uncapped readings) from saved units; each arm keeps its own score. Then a paired report
per query (`pair_report`), counted only on usable pairs (both rows present, valid and naming nothing revoked; the
denominators du_kien / du / thieu / hong / tham_chieu_thu_hoi are reported): transitions reader -> role arm, recovered
lost answers, new overclaims, changed checks, the errors left, split determined / undetermined, with the number of
sealed base cases behind each count (`base_ids`), three facts per row kept apart (real gate of both arms, the kind
actually used with retraction history, the determined fields) and a mechanism label summarising them, paraphrase
groups, the queries where the role label is not applicable, outputs naming revoked content, and plan §10
(`conclusion`). The role arm is given only the kinds of the messages in each query's snapshot (`visible_roles`).

Not applicable (`khong_ap_dung_vai`): a query with a version in scope whose kind the text leaves undetermined on purpose
(`khong_gia_tri` with `truong` = `kind`). There the label would state what the text does not, so the row is scored
and listed but kept out of every paired count.

Modes: dev, preflight, evaluate (a batch under one shared deadline; reads no labels), labels (score a batch folder
with a sealed sheet; read only). CPU, standard library, no model, no network, no service.
"""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from time import time

from experiments.exp013.contract import ContractError
from experiments.exp014 import run as exp014
from experiments.exp015 import run as r15
from experiments.exp014.contract import NAMED_PREFIX
from experiments.exp015.package import case_snapshot, revoked, snapshot
from experiments.exp015.reader import Reader
from experiments.exp016.role import RoleGiven, roles_of

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
DEV_PACKAGES, DEV_GOLD, DEV_LABELS = HERE / "dev_packages.json", HERE / "dev_gold.json", HERE / "dev_labels.json"
REGISTRATION = ROOT / "docs/experiments/EXP-016-role-oracle/registration.sha256"
EXPERIMENT = "EXP-016"
STANDARD, CONTROL, READER, ROLE = r15.STANDARD, r15.CONTROL, Reader.name, RoleGiven.name
ARMS = (STANDARD, READER, ROLE, CONTROL)
READER_ARMS = (READER, ROLE)
COST_ARMS = (STANDARD, READER, ROLE)
REPEAT = r15.REPEAT
DEADLINE_S = 900
OUTCOMES = r15.RESULTS


# ---- arms ------------------------------------------------------------------------------------------------------------
def visible_roles(roles, snap):
    """The labels a query may be given: only messages of its snapshot (history known at the query time in conversations
    not revoked then, plus the queried request, exactly the texts the reader reads). A document known later or in a
    revoked conversation gets no label (D18 on 743393e: labels covered every document of the case)."""
    seen = {t["tin_id"] for t in snap["tin"]}
    return {tid: kind for tid, kind in roles.items() if tid in seen}


def run_arm(arm, package, gold_entry):
    """One arm on one package. The role arm learns only `roles_of(gold_entry["case"])`, restricted per query to the
    messages of that query's snapshot (`visible_roles`); every other arm is EXP-015's."""
    if arm != ROLE:
        return r15.run_arm(arm, package, gold_entry)
    roles = roles_of(gold_entry["case"])
    rows, docs, builts = [], {}, {}
    for query in package["truy_van"]:
        snap, scope = snapshot(package, query)
        reader = RoleGiven(visible_roles(roles, snap))
        reading = r15.read_snapshot(reader, snap)
        row, built = r15.answer_query(snap, scope, reading, reader.drops)
        rows.append(row)
        docs[query["query_id"]] = reading
        builts[query["query_id"]] = built
    return {"rows": rows, "doc": docs, "dung": builts}


# ---- diagnosis: the kind actually used, the fields that can be checked ------------------------------------------------
def _tag(v, key):
    f = v.get(key) or v["loai_tin"]
    return f"{v['tin_id']}@{v['phien_ban']}:" + (f["gia_tri"] if f["trang_thai"] == "doc_duoc" else f["trang_thai"])


def effective_kind(versions, scope, key="loai_tin"):
    """The kind `build_case` uses for one message, computed by the frozen `r15.read_kind` on the kinds under `key`
    (`loai_tin`: what the arm used; `loai_tin_doc`: what the reader read itself), with the versions it came from.
    A retraction takes the kind of the latest earlier version read with a kind (`lich_su` = True), so a label on that
    earlier version can open the gate of the retraction (D18 on 743393e)."""
    vs = [v | {"loai_tin": v.get(key) or v["loai_tin"]} for v in versions]
    kind = r15.read_kind(vs, scope)

    def read(v):
        return v["loai_tin"]["trang_thai"] == "doc_duoc" and v["loai_tin"]["gia_tri"] != "rut_lai"
    inscope = [v for v in vs if v["phien_ban"] in scope]
    earlier = [v for v in vs if v["phien_ban"] < min(scope)]
    if any(read(v) for v in inscope):
        source, history = [v for v in inscope if read(v)], False
    elif kind is not None:
        source, history = [v for v in earlier if read(v)][-1:], True
    else:
        source, history = earlier + inscope, None
    return {"loai": kind, "nguon": [_tag(v, "loai_tin") for v in source], "lich_su": history}


def _direct(v, key):
    f = v.get(key) or v["loai_tin"]
    return f["gia_tri"] if f["trang_thai"] == "doc_duoc" else f["trang_thai"]


def effective_kinds(reading, gold_entry, scope):
    """Per message in the query's scope, two separate facts (D18 on 7544ae2):
      effective kind   the kind `build_case` uses for the whole message (`r15.read_kind`, borrowed from an earlier
                       version when no version in scope gives one): standard `chuan`, the arm's `dung`, the reader's own
                       `doc`, with their source versions (`nguon_*`, `lich_su`);
      direct kind      per version in scope (`ban`), the kind read on that version itself, against that version's own
                       standard: `rut_lai` for a retraction, otherwise the document kind. A version read without a kind
                       keeps its own `loai_tin:*` gate even when the message borrows a kind from an earlier version, so
                       an unrecognised correction P@2 after a confirmation P@1 is a direct mismatch, while a recognised
                       retraction P@2 that borrows P@1 is not."""
    standard = {d["doc_id"]: d["kind"] for d in gold_entry["case"]["documents"]}
    retracted = {(d["doc_id"], v["version"]) for d in gold_entry["case"]["documents"] for v in d["versions"]
                 if v.get("retracted")}
    by = {}
    for v in reading["tin"]:
        by.setdefault(v["tin_id"], []).append(v)
    out = []
    for tid in sorted(by):
        if tid not in scope:
            continue
        used = effective_kind(by[tid], scope[tid], "loai_tin")
        own = effective_kind(by[tid], scope[tid], "loai_tin_doc")
        versions = []
        for v in by[tid]:
            if v["phien_ban"] not in scope[tid]:
                continue
            want = "rut_lai" if (tid, v["phien_ban"]) in retracted else standard.get(tid)
            versions.append({"phien_ban": v["phien_ban"], "chuan": want, "doc": _direct(v, "loai_tin_doc"),
                             "dung": _direct(v, "loai_tin"),
                             "cong_loai": sorted(r for r in v.get("cong", ()) if r.startswith("loai_tin"))})
        out.append({"tin": tid, "chuan": standard.get(tid), "doc": own["loai"] or "khong_xac_dinh",
                    "dung": used["loai"] or "khong_xac_dinh", "nguon_doc": own["nguon"], "nguon_dung": used["nguon"],
                    "lich_su": used["lich_su"] or own["lich_su"], "ban": versions})
    return out


FIELD_NAMES = {"khoang": "ngay"}       # annotation name -> name in `r15.field_values`


def determined_diff(reading, gold_entry, query, built):
    """Like the frozen `r15.reading_diff`, but a version with an undetermined field keeps its other fields checked:
    the diff is run with no annotation, then each annotated field (every field when the kind itself is annotated) is
    marked `khong_gia_tri` instead of right or wrong (D18 on 743393e: `reading_diff` skips the whole version)."""
    _, scope = case_snapshot(gold_entry["case"], query)
    marks = {}
    for g in gold_entry["khong_gia_tri"]:
        if g["phien_ban"] in scope.get(g["tin"], ()):
            marks.setdefault((g["tin"], g["phien_ban"]), set()).add(FIELD_NAMES.get(g["truong"], g["truong"]))
    out = []
    for d in r15.reading_diff(reading, gold_entry | {"khong_gia_tri": []}, query, built):
        names = marks.get((d["tin"], d["phien_ban"]), ())
        if d["truong"] != "*" and ("kind" in names or d["truong"] in names):
            d = d | {"loai": "khong_gia_tri"}
        out.append(d)
    return out


def diagnose(arm, package, gold_entry, out):
    """Per query of a reader arm: the EXP-015 intervention record (`lech` = the frozen reading diff, `thay`, `bo_tran`),
    plus the gates, the kinds actually used (`vai`, with history) and the determined-field diff (`lech_xac_dinh`).
    Uses standard fields, never labels; computed inside the batch deadline like EXP-015 interventions."""
    result = {}
    for query, row in zip(package["truy_van"], out["rows"], strict=True):
        qid = query["query_id"]
        snap, scope = snapshot(package, query)
        gold_snap, _ = case_snapshot(gold_entry["case"], query)
        reading, built = out["doc"][qid], out["dung"][qid]
        diff = r15.reading_diff(reading, gold_entry, query, built)
        ids = sorted({d["tin"] for d in r15.wrong(diff)} - {t for t, _ in r15.annotated(gold_entry, scope)})
        thay = {}
        for ident in ids:
            fixed, _ = r15.answer_query(snap, scope, reading, False, gold_snap, repair={ident})
            thay[ident] = {k: fixed[k] for k in ("claim", "check")}
        bo_tran, why = None, None
        if row.get("het_ngan_sach"):
            options = {(g["id"], g["phien_ban"]): r15.branchable(g, reading) for g in built["cong"]}
            if r15.count_readings(options, r15.MAX_READINGS_CHECK) <= r15.MAX_READINGS_CHECK:
                free, _ = r15.answer_query(snap, scope, reading, False, cap=r15.MAX_READINGS_CHECK)
                bo_tran = {k: free[k] for k in ("claim", "check")}
            else:
                why = "qua_gioi_han_kiem"
        result[qid] = {"lech": diff, "thay": thay, "bo_tran": bo_tran, "bo_tran_ly_do": why,
                       "cong": [{"id": g["id"], "phien_ban": g["phien_ban"], "ly_do": g["ly_do"]} for g in built["cong"]],
                       "vai": effective_kinds(reading, gold_entry, scope),
                       "lech_xac_dinh": determined_diff(reading, gold_entry, query, built),
                       "dong": {"giu_o_cong": row.get("cong") is not None, "nhanh_doc": "nhanh_doc" in row,
                                "het_ngan_sach": "het_ngan_sach" in row}}
    return result


# ---- what the role label may not be used for ------------------------------------------------------------------------
def role_not_applicable(package, gold_entry, query):
    """Versions in the query's scope whose kind the text leaves undetermined on purpose (sorted `tin@phien_ban`)."""
    scope = snapshot(package, query)[1]
    return sorted(f"{g['tin']}@{g['phien_ban']}" for g in gold_entry["khong_gia_tri"]
                  if g["truong"] == "kind" and g["phien_ban"] in scope.get(g["tin"], ()))


def revoked_refs(row, package, query):
    """What an output row names from a conversation revoked at the query time: a message of that conversation, a link
    in it, or any version of the queried request when the request's own conversation is revoked (its bare id stays
    allowed: it is the query). The EXP-015 output gate lets the queried request's versions through, so a frozen-reader
    gate row `kiem_lai R@1` passes it (D18 on 743393e); here it is an access violation, listed for every arm."""
    gone = revoked(package["quyen"], query["at"])
    if not gone:
        return []
    grant = {t["tin_id"]: t["kenh"] for t in package["tin"]}
    link_grant = {r["link_id"]: r["kenh"] for r in package["loi_lien_ket"]}
    request = query["request"]

    def bad(tag):
        doc, sep, ver = tag.replace("#", "@").partition("@")
        if doc in grant:
            return grant[doc] in gone and (doc != request or bool(sep))
        return link_grant.get(doc) in gone
    out = []
    # Each element is checked on its own: a malformed part of a broken row neither hides the references found in its
    # other parts nor stops the report (D18 on 7544ae2).
    claim = row.get("claim") if isinstance(row, dict) else None
    if grant.get(request) in gone and isinstance(claim, dict) and isinstance(claim.get("menh_de_theo_ban"), list):
        for m in claim["menh_de_theo_ban"]:
            if isinstance(m, dict) and "phien_ban" in m:
                out.append(f"claim:{request}@{m['phien_ban']}")
    checks = row.get("check") if isinstance(row, dict) else None
    for e in checks if isinstance(checks, list) else ():
        if not isinstance(e, dict):
            continue
        items = []
        for alt in e.get("lua_chon") if isinstance(e.get("lua_chon"), list) else ():
            items += alt if isinstance(alt, list) else []
        items += e.get("muc") if isinstance(e.get("muc"), list) else []
        for x in items:
            if not isinstance(x, str) or x.startswith(NAMED_PREFIX):
                continue
            tag = x.split(":", 1)[1] if e.get("loai") == "mau_thuan" and ":" in x else x
            if bad(tag):
                out.append(f"{e.get('loai')}:{x}")
    return out


# ---- independent units: a sealed base-case id, checked against the events ---------------------------------------------
SORTED_LISTS = ("dests", "items", "docs")


def events_key(gold_entry):
    """The events of a standard case without its wording. Every field of the case is kept except `purpose`; only the
    order of lists whose order means nothing is normalised: documents by id with their versions by number, links by
    id, access events by time (stable, so same-time order is kept), queries by id, ledger items, and each source's
    grants (every grant kept whole: item scope and validity, D18 on 7544ae2); `dests`, `items`, `docs` sorted inside.
    Two packages of one base case must have the same key."""
    c = gold_entry["case"]

    def clean(x):
        return {k: (sorted(v, key=_canon) if k in SORTED_LISTS and isinstance(v, list) else v) for k, v in x.items()}
    sources = c["sources"]
    if isinstance(sources, dict):
        sources = {name: sorted((clean(g) if isinstance(g, dict) else g for g in grants), key=_canon)
                   if isinstance(grants, list) else grants for name, grants in sources.items()}
    norm = {k: v for k, v in c.items() if k != "purpose"} | {
        "documents": sorted(({**clean(d), "versions": sorted((clean(v) for v in d["versions"]),
                                                             key=lambda v: v["version"])}
                             for d in c["documents"]), key=lambda d: d["doc_id"]),
        "links": sorted((clean(lk) for lk in c["links"]), key=lambda lk: lk["link_id"]),
        "access": sorted(c["access"], key=lambda a: a["known_at"]),
        "queries": sorted(c["queries"], key=lambda q: q["query_id"]),
        "items": sorted(c["items"], key=_canon),
        "sources": sources}
    return sha256(_canon(norm).encode()).hexdigest()[:16]


def _canon(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


case_key = events_key       # name kept for earlier callers; it no longer depends on purpose or order


def base_ids(packages, gold, mapping):
    """{"trang_thai", "ma", "loi"}: the sealed base-case id per package (`mapping`: from gold `meta.ma_ca_goc` or a
    separate file sealed by the Reviewer before the run). du: every package has an id, packages with one id have the
    same events (`events_key`) and different ids have different events. Otherwise base-case counts are not given
    (None) and §10 only describes."""
    if not isinstance(mapping, dict) or not mapping:
        return {"trang_thai": "thieu_ma_ca_goc", "ma": {}, "loi": ["khong_co_anh_xa"]}
    problems = [f"{pid}:thieu_ma" for pid in packages if not isinstance(mapping.get(pid), str) or not mapping[pid]]
    problems += [f"{pid}:khong_co_goi" for pid in mapping if pid not in packages]
    if problems:
        return {"trang_thai": "thieu_ma_ca_goc", "ma": {}, "loi": problems}
    keys = {}
    for pid in packages:
        keys.setdefault(mapping[pid], set()).add(events_key(gold[pid]))
    split = sorted(b for b, k in keys.items() if len(k) > 1)
    owners = {}
    for b, k in keys.items():
        for key in k:
            owners.setdefault(key, set()).add(b)
    merged = sorted(sorted(b) for b in owners.values() if len(b) > 1)
    if split or merged:
        return {"trang_thai": "khong_tuong_duong", "ma": {}, "loi": [f"{b}:su_kien_khac_nhau" for b in split]
                + [f"{'+'.join(b)}:cung_su_kien" for b in merged]}
    return {"trang_thai": "du", "ma": {pid: mapping[pid] for pid in packages}, "loi": []}


def load_base_ids(gold_path, mapping_path=None):
    """The base-case ids: a separate sealed file when given ({"experiment": EXP-016, "ma_ca_goc": {pid: id}}),
    else gold `meta.ma_ca_goc`, else None."""
    if mapping_path is not None:
        data = json.loads(Path(mapping_path).read_text())
        if not isinstance(data, dict) or data.get("experiment") != EXPERIMENT:
            raise SystemExit(f"{mapping_path}: not an {EXPERIMENT} base-case mapping")
        return data.get("ma_ca_goc")
    meta = json.loads(Path(gold_path).read_text()).get("meta") or {}
    return meta.get("ma_ca_goc")


# ---- paired report ----------------------------------------------------------------------------------------------------
def arm_row(outputs, arm, pid, package, i, query, want, sq, *, exempt):
    """(row, ket_qua, trang_thai, ly_do) of one arm on one query. trang_thai: thieu (unit missing or failed),
    hong (output gate or scoring error: ket_qua khong_hop_le), du (scored); ket_qua as the EXP-015 scorer."""
    rows, problem = r15.unit_rows(outputs.get(arm, {}).get(pid), len(package["truy_van"]))
    if problem:
        return None, "thieu", "thieu", problem
    row = rows[i]
    if exempt:
        return row, None, "mien_cham", None
    problem = r15.output_problem(row, query, sq)
    if problem:
        return row, "khong_hop_le", "hong", problem
    try:
        return row, r15.outcome(row, want)["ket_qua"], "du", None
    except Exception as error:          # noqa: BLE001 - scored khong_hop_le by the EXP-015 scorer too
        return row, "khong_hop_le", "hong", f"loi_cham: {type(error).__name__}: {error}"


def row_outcome(row, want, query, sq):
    if row is None:
        return "thieu"
    if r15.output_problem(row, query, sq):
        return "khong_hop_le"
    try:
        return r15.outcome(row, want)["ket_qua"]
    except Exception:                   # noqa: BLE001
        return "khong_hop_le"


UNREAD = ("khong_xac_dinh", "khong_ro_vai", "mau_thuan", "chua_biet")     # statuses: no kind read


def _gate(row):
    return "dong" if row.get("cong") is not None else "mo"


def mechanism(doc_diag, role_diag, doc_row, role_row):
    """(co_che, chi_tiet) of one usable pair, from three facts kept apart (D18 on 743393e):
      cong      the real gate of each arm from its own output row (closed = held at a gate; settled by reading branches
                counts as open), and the move between them; `mo_cong` only for closed -> open
      loai      two kinds per message (`effective_kinds`): the effective kind `build_case` uses, resolved over its
                history (a retraction takes the kind of its earlier version), and the kind read directly on each
                version in scope against that version's own standard (`rut_lai` for a retraction). A mismatch of the
                reader on either is a kind mismatch (`lech_loai_hieu_luc`, `lech_loai_truc_tiep`, both in
                `vai_doc_lech`): an unrecognised correction keeps its own gate even when a kind is borrowed
      truong    the role arm's fields against the standard on every determined field (`lech_xac_dinh`); a field left
                undetermined on purpose is not checked and named in `truong_khong_kiem`; `kiem_du` = False when a whole
                version could not be checked
    co_che: vai_da_dung (no kind mismatch), cong_khac_con_dong (closed -> closed), dong_cong_moi (open -> closed),
    mo_cong_* (closed -> open), doi_loai_* (open -> open with another kind), each * = truong_dung | truong_sai |
    chua_kiem_du; thieu_chan_doan when a diagnosis is missing (the outcome is still compared)."""
    gates = {"doc": _gate(doc_row), "vai": _gate(role_row)}
    info = {"cong": f"{gates['doc']}->{gates['vai']}", "nhanh_doc_vai": "nhanh_doc" in role_row}
    if doc_diag is None or role_diag is None:
        return "thieu_chan_doan", info
    try:
        effective = [k for k in doc_diag["vai"] if k["dung"] != k["chuan"]]
        direct = [(k, b) for k in doc_diag["vai"] for b in k["ban"] if b["dung"] != b["chuan"]]
        off = list({k["tin"]: k for k in effective + [k for k, _ in direct]}.values())     # one per message
        role_kinds = {k["tin"]: k for k in role_diag["vai"]}
        role_versions = {(k["tin"], b["phien_ban"]): b for k in role_diag["vai"] for b in k["ban"]}
        values = [k["dung"] for k in effective] + [b["dung"] for _, b in direct]
        fields = [d for d in role_diag["lech_xac_dinh"] if d["truong"] != "*"]     # None: missing evidence (raises)
        bad = sorted({f"{d['tin']}@{d['phien_ban']}.{d['truong']}:{d['loai']}" for d in fields
                      if d["loai"] not in ("dung", "khong_gia_tri")})
        skipped = sorted({f"{d['tin']}@{d['phien_ban']}.{d['truong']}" for d in fields if d["loai"] == "khong_gia_tri"})
        whole = not any(d["truong"] == "kind" and d["loai"] == "khong_gia_tri" for d in fields)
        info |= {"lech_loai_hieu_luc": [f"{k['tin']}:{k['dung']}->{k['chuan']}" for k in effective],
                 "lech_loai_truc_tiep": [f"{k['tin']}@{b['phien_ban']}:{b['dung']}->{b['chuan']}" for k, b in direct],
                 "loai_truc_tiep_vai": {f"{k['tin']}@{b['phien_ban']}":
                                        role_versions.get((k["tin"], b["phien_ban"]), {}).get("dung") for k, b in direct},
                 "cong_loai_doc": {f"{k['tin']}@{b['phien_ban']}": b["cong_loai"] for k, b in direct},
                 "nguon_loai_doc": {k["tin"]: k["nguon_dung"] for k in off},
                 "nguon_loai_vai": {k["tin"]: role_kinds[k["tin"]]["nguon_dung"] for k in off if k["tin"] in role_kinds},
                 "lich_su_loai": sorted(k["tin"] for k in off if k.get("lich_su")
                                        or role_kinds.get(k["tin"], {}).get("lich_su")),
                 "kieu_lech_vai": None if not off else ("doc_nham" if any(x not in UNREAD for x in values)
                                                        else "khong_nhan_ra"),
                 "cong_doc": sorted({r for g in doc_diag["cong"] for r in g["ly_do"]}),
                 "cong_vai": sorted({r for g in role_diag["cong"] for r in g["ly_do"]}),
                 "truong_sai_vai": bad, "truong_khong_kiem": skipped, "kiem_du": whole}
        info["vai_doc_lech"] = info["lech_loai_hieu_luc"] + info["lech_loai_truc_tiep"]
    except Exception as error:          # noqa: BLE001 - a malformed saved diagnosis is missing evidence
        return "thieu_chan_doan", info | {"loi_chan_doan": f"{type(error).__name__}: {error}"}
    if not off:
        return "vai_da_dung", info
    if gates["vai"] == "dong":
        return ("cong_khac_con_dong" if gates["doc"] == "dong" else "dong_cong_moi"), info
    head = "mo_cong" if gates["doc"] == "dong" else "doi_loai"
    if bad:
        return f"{head}_truong_sai", info
    return (f"{head}_truong_dung" if whole else f"{head}_chua_kiem_du"), info


MECHANISMS = ("vai_da_dung", "mo_cong_truong_dung", "mo_cong_truong_sai", "mo_cong_chua_kiem_du",
              "doi_loai_truong_dung", "doi_loai_truong_sai", "doi_loai_chua_kiem_du", "cong_khac_con_dong",
              "dong_cong_moi", "thieu_chan_doan")
PAIR_STATES = ("du", "thieu", "hong", "tham_chieu_thu_hoi")


def _count(rows):
    """Rows, base cases behind them (None when the base-case ids are not usable) and the row ids."""
    cases = {r["ca"] for r in rows}
    return {"truy_van": len(rows), "ca_goc": None if None in cases else len(cases),
            "dong": [f"{r['goi']}.{r['query_id']}" for r in rows]}


def _moves(rows, a, b):
    out = {}
    for r in rows:
        key = f"{r['ket_qua'][a]}->{r['ket_qua'][b]}"
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items()))


def pair_state(states, refs):
    """du only when both rows exist, pass the output gate and scoring, and neither names revoked content."""
    if "thieu" in states:
        return "thieu"
    if "hong" in states:
        return "hong"
    return "tham_chieu_thu_hoi" if any(refs) else "du"


def pair_report(packages, gold, sheet, outputs, diags, base=None, checks=None):
    """Paired comparison reader -> role arm (and role arm -> standard on determined queries), query by query, counted
    only on usable pairs (`pair_state` = du); every other pair is in the denominators (du_kien / du / thieu / hong /
    tham_chieu_thu_hoi), never a transition. Each pair's state depends only on its own two arms: the role -> standard
    pair (`trang_thai_vai_chuan`, `mau_so_vai_chuan`) never looks at the reader (D18 on 7544ae2). Revoked references
    are listed for every row that exists, also a broken one (`trang_thai_dong`), while the pair keeps one primary
    state (thieu > hong > tham_chieu_thu_hoi > du), so no pair is counted twice. Each arm keeps its own score.
    Row states come from `check_rows`, the same per-row result the unit count and §10 use (D18 on 3233959): a
    diagnosis record that fails `diag_problem` is missing evidence for its pair (`thieu_chan_doan`, reason kept in
    `chan_doan_hong`), never read as a mechanism."""
    base = base or {"trang_thai": "thieu_ma_ca_goc", "ma": {}}
    checks = checks or check_rows(packages, gold, sheet, outputs, diags)
    ids = base["ma"] if base.get("trang_thai") == "du" else {}
    rows = []
    for pid, package in packages.items():
        for i, query in enumerate(package["truy_van"]):
            group = r15.undetermined(package, gold[pid], query)
            got, res, state, why, refs = {}, {}, {}, {}, {}
            for arm in (READER, ROLE, STANDARD):
                got[arm], res[arm], state[arm], why[arm] = checks["chat_luong"][(arm, pid, i)]
                refs[arm] = revoked_refs(got[arm], package, query) if got[arm] is not None else []
            if group:
                res[STANDARD] = None
            pstate = pair_state((state[READER], state[ROLE]), (refs[READER], refs[ROLE]))
            vstate = None if group else pair_state((state[ROLE], state[STANDARD]), (refs[ROLE], refs[STANDARD]))
            diag_bad = {a: checks["can_thiep"][(a, pid, i)] for a in READER_ARMS if checks["can_thiep"][(a, pid, i)]}
            d_doc = None if READER in diag_bad else diags[READER][pid][query["query_id"]]
            d_role = None if ROLE in diag_bad else diags[ROLE][pid][query["query_id"]]
            line = {"goi": pid, "query_id": query["query_id"], "ca": ids.get(pid),
                    "nhom": "khong_gia_tri" if group else "xac_dinh",
                    "khong_ap_dung_vai": role_not_applicable(package, gold[pid], query),
                    "ket_qua": res, "trang_thai_cap": pstate, "trang_thai_vai_chuan": vstate,
                    "trang_thai_dong": state,
                    "ly_do_thieu": {a: w for a, w in why.items() if w and not (a == STANDARD and group)},
                    "tham_chieu_thu_hoi": {a: x for a, x in refs.items() if x}, "chan_doan_hong": diag_bad}
            if pstate == "du":
                mech, info = mechanism(d_doc, d_role, got[READER], got[ROLE])
                if diag_bad:
                    info["chan_doan_hong"] = diag_bad
                pick = lambda r: (r.get("claim"), r.get("check"))
                line |= {"co_che": mech, "chi_tiet": info,
                         "doi_muc_kiem": got[READER].get("check") != got[ROLE].get("check"),
                         "dau_ra_giong": pick(got[READER]) == pick(got[ROLE])}
            else:
                line |= {"co_che": "khong_so_duoc", "chi_tiet": {}, "doi_muc_kiem": None, "dau_ra_giong": None}
            rows.append(line)
    report = {"khong_ap_dung_vai": [{"goi": r["goi"], "query_id": r["query_id"], "phien_ban": r["khong_ap_dung_vai"],
                                     "ket_qua": r["ket_qua"]} for r in rows if r["khong_ap_dung_vai"]],
              "tham_chieu_thu_hoi": {arm: [{"goi": r["goi"], "query_id": r["query_id"], "muc": r["tham_chieu_thu_hoi"][arm],
                                            "ket_qua": r["ket_qua"][arm], "trang_thai_dong": r["trang_thai_dong"][arm]}
                                           for r in rows if arm in r["tham_chieu_thu_hoi"]]
                                     for arm in (READER, ROLE, STANDARD)},
              "ma_ca_goc": {k: base.get(k) for k in ("trang_thai", "loi")}}
    applicable = [r for r in rows if not r["khong_ap_dung_vai"]]
    for name in ("xac_dinh", "khong_gia_tri"):
        every = [r for r in applicable if r["nhom"] == name]
        part = [r for r in every if r["trang_thai_cap"] == "du"]
        doc = lambda r: r["ket_qua"][READER]
        role = lambda r: r["ket_qua"][ROLE]
        g = {"mau_so": {"du_kien": len(every)} | {s: _count([r for r in every if r["trang_thai_cap"] == s])
                                                   for s in PAIR_STATES},
             "cap": _count(part), "chuyen": _moves(part, READER, ROLE),
             "mat_loi_khoi_phuc": _count([r for r in part if doc(r) == "mat_loi" and role(r) == "dung"]),
             "mat_loi_con": _count([r for r in part if doc(r) == "mat_loi" and role(r) == "mat_loi"]),
             "mat_loi_thanh_loi_khac": _count([r for r in part if doc(r) == "mat_loi"
                                               and role(r) not in ("dung", "mat_loi")]),
             "vuot_moi": _count([r for r in part if doc(r) != "vuot" and role(r) == "vuot"]),
             "dung_thanh_sai": _count([r for r in part if doc(r) == "dung" and role(r) != "dung"]),
             "doi_muc_kiem": _count([r for r in part if r["doi_muc_kiem"]]),
             "sai_kiem_moi": _count([r for r in part if doc(r) != "sai_kiem" and role(r) == "sai_kiem"]),
             "sai_kiem_het": _count([r for r in part if doc(r) == "sai_kiem" and role(r) != "sai_kiem"]),
             "mo_cong": _count([r for r in part if r["chi_tiet"].get("cong") == "dong->mo"]),
             "loi_con_lai": {k: _count([r for r in part if role(r) == k]) for k in OUTCOMES
                             if k != "dung" and any(role(r) == k for r in part)},
             "co_che": {}}
        for m in MECHANISMS:
            sub = [r for r in part if r["co_che"] == m]
            if sub:
                g["co_che"][m] = _count(sub) | {"chuyen": _moves(sub, READER, ROLE)}
        for kind in ("khong_nhan_ra", "doc_nham"):
            sub = [r for r in part if r["chi_tiet"].get("kieu_lech_vai") == kind]
            if sub:
                g.setdefault("kieu_lech_vai", {})[kind] = _count(sub) | {"chuyen": _moves(sub, READER, ROLE)}
        if name == "xac_dinh":
            g["mau_so_vai_chuan"] = {"du_kien": len(every)} | {
                st: _count([r for r in every if r["trang_thai_vai_chuan"] == st]) for st in PAIR_STATES}
            vs = [r for r in every if r["trang_thai_vai_chuan"] == "du"]
            g["cap_vai_chuan"] = _count(vs)
            g["chuan_dung_vai_chua_dung"] = _count([r for r in vs if r["ket_qua"][STANDARD] == "dung" and role(r) != "dung"])
            g["vai_da_dung_khac_dau_ra"] = _count([r for r in part if r["co_che"] == "vai_da_dung"
                                                   and not r["dau_ra_giong"]])
        report[name] = g
    report["nhom_dien_dat"] = paraphrase_groups(packages, gold, sheet, outputs, ids, checks)
    report["dong"] = rows
    return report


def paraphrase_groups(packages, gold, sheet, outputs, ids, checks=None):
    """Packages of one sealed base case with nothing undetermined say the same thing in other words. Per group, query
    and arm: counted (`du`) only when every member's row is usable (exists, passes the gate and scoring, names no
    revoked content); then does the arm give one answer for all wordings, and is it right for all of them?"""
    checks = checks or check_rows(packages, gold, sheet, outputs, {})
    groups = {}
    for pid in packages:
        if not gold[pid]["khong_gia_tri"] and pid in ids:
            groups.setdefault(ids[pid], []).append(pid)
    groups = {k: v for k, v in groups.items() if len(v) > 1}
    out = {"nhom": len(groups), "goi": sum(len(v) for v in groups.values()), "truy_van_nhom": 0,
           "co_ma_ca_goc": bool(ids),
           "theo_nhanh": {arm: {"du": 0, "thieu_hoac_hong": 0, "mot_dau_ra": 0, "deu_dung": 0}
                          for arm in (READER, ROLE, STANDARD)}, "chi_tiet": []}
    for key, pids in sorted(groups.items()):
        for i, query in enumerate(packages[pids[0]]["truy_van"]):
            out["truy_van_nhom"] += 1
            line = {"ca": key, "nhom": pids, "query_id": query["query_id"]}
            for arm in (READER, ROLE, STANDARD):
                got = []
                for pid in pids:
                    q = packages[pid]["truy_van"][i]
                    row, res, state, _ = checks["chat_luong"][(arm, pid, i)]
                    ok = state == "du" and not revoked_refs(row, packages[pid], q)
                    got.append((row, res) if ok else None)
                tally = out["theo_nhanh"][arm]
                if any(g is None for g in got):
                    tally["thieu_hoac_hong"] += 1
                    line[arm] = {"du": False}
                    continue
                one = len({json.dumps([r.get("claim"), r.get("check")], sort_keys=True) for r, _ in got}) == 1
                right = all(res == "dung" for _, res in got)
                tally["du"] += 1
                tally["mot_dau_ra"] += one
                tally["deu_dung"] += right
                line[arm] = {"du": True, "mot_dau_ra": one, "deu_dung": right}
            out["chi_tiet"].append(line)
    return out


# ---- §10: what may be concluded --------------------------------------------------------------------------------------
DIAG_KEYS = ("lech", "thay", "cong", "vai", "lech_xac_dinh", "dong")


def _int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _strs(x):
    return isinstance(x, list) and all(isinstance(v, str) for v in x)


def _diff_problem(x):
    """None for a list (empty is valid: nothing differs) of {tin, phien_ban, truong, loai}; else why."""
    if not isinstance(x, list):
        return "null" if x is None else "khong_phai_danh_sach"
    for d in x:
        if not (isinstance(d, dict) and isinstance(d.get("tin"), str) and _int(d.get("phien_ban"))
                and isinstance(d.get("truong"), str) and isinstance(d.get("loai"), str)):
            return "phan_tu_khong_dung_dang"
    return None


def _kinds_problem(x, scope):
    """`vai` must name every message of the query's scope once, each with every version in scope (`ban`): a missing
    message or version is missing evidence, not "no mismatch"."""
    if not isinstance(x, list):
        return "null" if x is None else "khong_phai_danh_sach"
    seen = {}
    for k in x:
        if not (isinstance(k, dict) and isinstance(k.get("tin"), str) and k["tin"] not in seen
                and all(isinstance(k.get(f), str) for f in ("chuan", "doc", "dung"))
                and _strs(k.get("nguon_doc")) and _strs(k.get("nguon_dung"))
                and k.get("lich_su") in (True, False, None) and isinstance(k.get("ban"), list)):
            return "phan_tu_khong_dung_dang"
        for b in k["ban"]:
            if not (isinstance(b, dict) and _int(b.get("phien_ban"))
                    and all(isinstance(b.get(f), str) for f in ("chuan", "doc", "dung")) and _strs(b.get("cong_loai"))):
                return f"{k['tin']}.ban:phan_tu_khong_dung_dang"
        seen[k["tin"]] = sorted(b["phien_ban"] for b in k["ban"])
    if set(seen) != set(scope):
        return "thieu_tin:" + ",".join(sorted(set(scope) - set(seen))) if set(scope) - set(seen) else "tin_ngoai_pham_vi"
    for tid, versions in seen.items():
        if versions != sorted(scope[tid]):
            return f"{tid}.ban:khong_khop_pham_vi"
    return None


def diag_problem(cut, package, gold_entry, query, sq):
    """None when one saved diagnosis record of one query can be read; otherwise why (D18 on 3233959). Checks the type
    and the sub-fields the report actually reads: the EXP-015 record (`lech` diff entries, `thay` and `bo_tran`
    through the frozen output gate `r15.usable`, like the EXP-015 attribution), the gates `cong` (id, version,
    reasons), the kinds `vai` (every message and version of the snapshot, with `ban`), the determined-field diff
    `lech_xac_dinh` and the row flags `dong`. An empty list is a valid record (nothing differs, no gate); `null` or a
    missing key is missing evidence: the pair gets `thieu_chan_doan`, never "every field checked"."""
    if cut is None:
        return "thieu_don_vi"
    if not isinstance(cut, dict) or "loi" in cut:
        return "loi_don_vi"
    rec = cut.get(query["query_id"])
    if rec is None:
        return "thieu_ban_ghi"
    if not isinstance(rec, dict):
        return "ban_ghi_khong_dung_dang"
    missing = [k for k in DIAG_KEYS if k not in rec]
    if missing:
        return "thieu_khoa:" + ",".join(missing)
    for key in ("lech", "lech_xac_dinh"):
        why = _diff_problem(rec[key])
        if why:
            return f"{key}:{why}"
    why = _kinds_problem(rec["vai"], snapshot(package, query)[1])
    if why:
        return f"vai:{why}"
    if not isinstance(rec["cong"], list):
        return "cong:null" if rec["cong"] is None else "cong:khong_phai_danh_sach"
    if not all(isinstance(g, dict) and isinstance(g.get("id"), str) and _int(g.get("phien_ban")) and _strs(g.get("ly_do"))
               for g in rec["cong"]):
        return "cong:phan_tu_khong_dung_dang"
    if not (isinstance(rec["dong"], dict)
            and all(isinstance(rec["dong"].get(f), bool) for f in ("giu_o_cong", "nhanh_doc", "het_ngan_sach"))):
        return "dong:null" if rec["dong"] is None else "dong:khong_dung_dang"
    if not isinstance(rec["thay"], dict):
        return "thay:null" if rec["thay"] is None else "thay:khong_dung_dang"
    for ident, res in sorted(rec["thay"].items(), key=lambda kv: str(kv[0])):
        why = r15.usable(res, query, sq)[1]
        if why:
            return f"thay:{ident}:{why}"
    if rec.get("bo_tran") is not None:
        why = r15.usable(rec["bo_tran"], query, sq)[1]
        if why:
            return f"bo_tran:{why}"
    return None


def check_rows(packages, gold, sheet, outputs, diags):
    """Every expected row checked once (D18 on 3233959), shared by the paired report, the paraphrase groups, the
    usable-unit count and §10:
      chat_luong  {(arm, pid, i): (row, ket_qua, trang_thai, ly_do)} for every arm (ARMS), from `arm_row`: the unit
                  (`r15.unit_rows`), the EXP-015 output gate on structure and snapshot (`r15.output_problem`) and the
                  scorer; the same gate the scorer applies
      can_thiep   {(arm, pid, i): None or why} for each reader arm, from `diag_problem`."""
    q, d = {}, {}
    for pid, package in packages.items():
        for i, query in enumerate(package["truy_van"]):
            sq = r15.query_scope(package, gold[pid], query)
            want = sheet["cases"][pid][i]
            ambiguous = r15.undetermined(package, gold[pid], query)
            for arm in ARMS:
                q[(arm, pid, i)] = arm_row(outputs, arm, pid, package, i, query, want, sq,
                                           exempt=arm == STANDARD and ambiguous)
            for arm in READER_ARMS:
                d[(arm, pid, i)] = diag_problem(diags.get(arm, {}).get(pid), package, gold[pid], query, sq)
    return {"chat_luong": q, "can_thiep": d}


def unit_usability(packages, checks):
    """Usable results against the expected units, per phase, from the per-row checks (`check_rows`, D18 on 7544ae2 and
    3233959). A unit (arm x package) is usable when it exists with the expected row count and every required row is usable: a failed unit, a row the output gate or
    the scorer refuses, or a diagnosis record with a missing or malformed field makes it unusable. Every broken row is
    listed with package, arm, query and reason (`dong_hong`); valid rows and pairs are still reported elsewhere.
    Returns {phase: {"du_kien", "dung_duoc", "khong_dung_duoc": ["arm|package: why", ...], "dong_hong": [...]}}."""
    out = {}
    for phase, arms in (("chat_luong", ARMS), ("can_thiep", READER_ARMS)):
        tally = {"du_kien": 0, "dung_duoc": 0, "khong_dung_duoc": [], "dong_hong": []}
        for pid, package in packages.items():
            for arm in arms:
                tally["du_kien"] += 1
                bad = []
                for i, query in enumerate(package["truy_van"]):
                    got = checks[phase][(arm, pid, i)]
                    why = got[3] if phase == "chat_luong" else got
                    if why:
                        bad.append({"goi": pid, "nhanh": arm, "query_id": query["query_id"], "ly_do": why})
                if bad:
                    tally["khong_dung_duoc"].append(f"{arm}|{pid}: " + "; ".join(dict.fromkeys(b["ly_do"] for b in bad)))
                    tally["dong_hong"] += bad
                else:
                    tally["dung_duoc"] += 1
        out[phase] = tally
    return out


def conclusion(cap, complete, units=None):
    """Plan §10 (Reviewer's proposal, D18 on 743393e). On determined, applicable, usable pairs: L = rows where the
    reader loses the answer (mat_loi), R = rows of L where the role arm is right (claim and check). Reported always:
    R/L, base cases behind R and behind L, every new overclaim and right -> wrong row, benefit and harm side by side.
    A range is read only on a complete batch (every quality and diagnosis unit usable against the expected count,
    `unit_usability`, every required row passing `check_rows`, broken rows listed in `dong_hong`; no missing
    or broken pair; base-case ids usable) with enough data
    (L >= 6, reader kind mismatch inside L on >= 3 base cases); otherwise only described. Ranges do not overlap:
    5R < L; 5R >= L and 2R <= L; 2R > L. The strong claim also needs recovery on >= 3 base cases, 0 new overclaims,
    0 right -> wrong rows. Necessity is never concluded."""
    x = cap["xac_dinh"]
    part = [r for r in cap["dong"] if r["nhom"] == "xac_dinh" and not r["khong_ap_dung_vai"]
            and r["trang_thai_cap"] == "du"]
    lost = [r for r in part if r["ket_qua"][READER] == "mat_loi"]
    back = [r for r in lost if r["ket_qua"][ROLE] == "dung"]
    mismatch = [r for r in lost if r["chi_tiet"].get("vai_doc_lech")]
    n_l, n_r = len(lost), len(back)
    out = {"L": _count(lost), "R": _count(back), "R_tren_L": f"{n_r}/{n_l}",
           "L_lech_loai": _count(mismatch),
           "loi": {"mat_loi_khoi_phuc": x["mat_loi_khoi_phuc"]["truy_van"], "sai_kiem_het": x["sai_kiem_het"]["truy_van"]},
           "hai": {"vuot_moi": x["vuot_moi"], "dung_thanh_sai": x["dung_thanh_sai"],
                   "sai_kiem_moi": x["sai_kiem_moi"]["truy_van"],
                   "mat_loi_thanh_loi_khac": x["mat_loi_thanh_loi_khac"]["truy_van"]},
           "tham_chieu_thu_hoi": {a: len(v) for a, v in cap["tham_chieu_thu_hoi"].items()},
           "can_thiet": "khong_kiem: một lần khôi phục chỉ cho thấy can thiệp đủ cho dòng đó trong phép so này"}
    why = []
    if not complete:
        why.append("lo_chua_du")
    if units is None:
        why.append("don_vi_chua_kiem")
    else:
        out["don_vi"] = {k: {"du_kien": v["du_kien"], "dung_duoc": v["dung_duoc"]} for k, v in units.items()}
        out["dong_hong"] = {k: v.get("dong_hong", []) for k, v in units.items()}
        for phase in ("chat_luong", "can_thiep"):
            if units[phase]["dung_duoc"] != units[phase]["du_kien"]:
                why.append(f"don_vi_{phase}_khong_du")
    if x["mau_so"]["thieu"]["truy_van"] or x["mau_so"]["hong"]["truy_van"]:
        why.append("cap_thieu_hoac_hong")
    if cap["ma_ca_goc"]["trang_thai"] != "du":
        why.append(f"ma_ca_goc:{cap['ma_ca_goc']['trang_thai']}")
    if n_l < 6:
        why.append("L_duoi_6")
    if (out["L_lech_loai"]["ca_goc"] or 0) < 3:
        why.append("lech_loai_duoi_3_ca_goc")
    out["du_dieu_kien"] = not why
    out["ly_do_chi_mo_ta"] = why
    if why:
        out["khoang"], out["ket_luan_manh"] = None, False
        out["ket_luan"] = "chi_mo_ta"
        return out
    out["khoang"] = ("duoi_mot_phan_nam" if 5 * n_r < n_l else
                     "tu_mot_phan_nam_den_mot_nua" if 2 * n_r <= n_l else "hon_mot_nua")
    trade = x["vuot_moi"]["truy_van"] or x["dung_thanh_sai"]["truy_van"]
    out["ket_luan_manh"] = (out["khoang"] == "hon_mot_nua" and (out["R"]["ca_goc"] or 0) >= 3 and not trade)
    out["ket_luan"] = "khoang_va_loi_hai" if trade else "khoang"
    return out


# ---- scoring with the EXP-015 scorer -----------------------------------------------------------------------------------
def check_sheet(sheet, packages, gold, sealed=False):
    if not isinstance(sheet, dict) or sheet.get("experiment") != EXPERIMENT:
        raise ContractError(f"sheet is not for {EXPERIMENT}")
    r15.check_sheet(sheet | {"experiment": r15.EXPERIMENT}, packages, gold, sealed)


def score(packages, gold, sheet, outputs, diags, sealed=False, base_mapping=None, complete=True):
    """Both reader arms through `r15.score` (same outcome, output gate, attribution; each arm keeps its own score
    over all its rows), then the paired report on usable pairs and §10 (`conclusion`). `base_mapping`: sealed
    base-case ids {pid: id}; `complete`: the batch has every quality and diagnosis unit."""
    check_sheet(sheet, packages, gold, sealed)
    as15 = sheet | {"experiment": r15.EXPERIMENT}
    report = {"arms": {}, "rows": {}, "doc": {}}
    for arm in READER_ARMS:
        slot = {STANDARD: outputs.get(STANDARD, {}), READER: outputs.get(arm, {}), CONTROL: outputs.get(CONTROL, {})}
        cuts = {READER: diags.get(arm, {})}
        got = r15.score(packages, gold, as15, slot, cuts, sealed)
        report["arms"][arm] = got["arms"][READER]
        report["rows"][arm] = got["rows"][READER]
        report["doc"][arm] = got["doc"].get(READER, {})
        if arm == READER:
            report["mau_so"] = got["mau_so"]
            for other in (STANDARD, CONTROL):
                report["arms"][other] = got["arms"][other]
                report["rows"][other] = got["rows"][other]
    base = base_ids(packages, gold, base_mapping)
    checks = check_rows(packages, gold, sheet, outputs, diags)      # one check per row, shared below
    report["cap"] = pair_report(packages, gold, sheet, outputs, diags, base, checks)
    report["mau_so"]["khong_ap_dung_vai"] = len(report["cap"]["khong_ap_dung_vai"])
    report["mau_so"]["ca_goc"] = len(set(base["ma"].values())) if base["trang_thai"] == "du" else None
    report["mau_so"]["ma_ca_goc"] = base["trang_thai"]
    report["don_vi_dung_duoc"] = unit_usability(packages, checks)
    report["muc_10"] = conclusion(report["cap"], complete, report["don_vi_dung_duoc"])
    return report


# ---- files, registration -----------------------------------------------------------------------------------------------
def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def verify_registration(path=REGISTRATION):
    """EXP-016 files, plus the frozen EXP-015 reader and scorer (and through it EXP-014)."""
    problems = r15.verify_registration()
    for line in Path(path).read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            target = ROOT / name.strip()
            if not target.exists() or file_hash(target) != digest:
                problems.append(name.strip())
    return problems


def all_outputs(packages, gold, arms=ARMS):
    return {arm: {pid: run_arm(arm, packages[pid], gold[pid]) for pid in packages} for arm in arms}


def all_diags(packages, gold, outputs):
    return {arm: {pid: diagnose(arm, packages[pid], gold[pid], outputs[arm][pid]) for pid in packages}
            for arm in READER_ARMS if arm in outputs}


def dev(packages_path=DEV_PACKAGES, gold_path=DEV_GOLD, labels_path=DEV_LABELS):
    packages, gold = r15.load_suite(packages_path, gold_path)
    sheet = json.loads(Path(labels_path).read_text())
    outputs = all_outputs(packages, gold)
    report = score(packages, gold, sheet, outputs, all_diags(packages, gold, outputs),
                   base_mapping=load_base_ids(gold_path))
    report["chi_phi"] = r15.cost(outputs)
    meta = json.loads(Path(gold_path).read_text()).get("meta", {})
    report["hien_tuong"] = meta.get("hien_tuong", {})
    return report


def preflight():
    packages, gold = r15.load_suite(DEV_PACKAGES, DEV_GOLD)
    check_sheet(json.loads(DEV_LABELS.read_text()), packages, gold)
    return {"environment": exp014.environment(),
            "files": {p.name: file_hash(p) for p in (DEV_PACKAGES, DEV_GOLD, DEV_LABELS)},
            "goi": len(packages), "ma_ca_goc": base_ids(packages, gold, load_base_ids(DEV_GOLD))["trang_thai"],
            "ca_goc": len(set(load_base_ids(DEV_GOLD).values())),
            "tin": sum(len(p["tin"]) for p in packages.values()),
            "truy_van": sum(len(p["truy_van"]) for p in packages.values()),
            "khong_gia_tri": sum(r15.undetermined(p, gold[pid], q) for pid, p in packages.items() for q in p["truy_van"]),
            "khong_ap_dung_vai": sum(bool(role_not_applicable(p, gold[pid], q))
                                     for pid, p in packages.items() for q in p["truy_van"]),
            "exp015_registration_problems": r15.verify_registration()}


# ---- batch (EXP-014 batch machinery, imported unchanged) -------------------------------------------------------------
def batch_units(packages):
    """Quality first (four arms), then diagnosis (two reader arms), then cost (three arms, REPEAT runs each)."""
    units = [{"phan": "chat_luong", "method": arm, "case": pid} for arm in ARMS for pid in packages]
    units += [{"phan": "can_thiep", "method": arm, "case": pid} for arm in READER_ARMS for pid in packages]
    units += [{"phan": "chi_phi_ca", "method": arm, "case": pid} for arm in COST_ARMS for pid in packages]
    return [u | {"id": f"{n:04d}"} for n, u in enumerate(units, 1)]


def unit_work(packages, gold):
    def work(unit):
        package, entry = packages[unit["case"]], gold[unit["case"]]
        if unit["phan"] == "chat_luong":
            return run_arm(unit["method"], package, entry)
        if unit["phan"] == "can_thiep":
            return diagnose(unit["method"], package, entry, run_arm(unit["method"], package, entry))
        runs = [run_arm(unit["method"], package, entry) for _ in range(REPEAT)]
        return {"suy_luan_ns": int(median(sum(r.get("ns") or 0 for r in x["rows"]) for x in runs)),
                "doc_ns": int(median(sum(d["ns"] for d in x["doc"].values()) for x in runs)) if runs[0]["doc"] else 0}
    return work


def evaluate(out_dir, packages_path, packages_sha256, gold_path, gold_sha256, deadline=None, base_path=None,
             base_sha256=None):
    """One batch. `base_path`: the Reviewer's base-case mapping sealed before the run (optional when the gold meta
    has `ma_ca_goc`); its hash is checked here and recorded in batch.json, so labels uses the file fixed before any
    output. The three sealed files are only read."""
    problems = verify_registration()
    if problems:
        raise SystemExit(f"registration does not match: {problems}")
    checks = [(packages_path, packages_sha256), (gold_path, gold_sha256)]
    if base_path is not None or base_sha256 is not None:
        if base_path is None:
            raise SystemExit("--base-cases-sha256 given without --base-cases")
        checks.append((base_path, base_sha256))
    for path, digest in checks:
        if not digest or file_hash(path) != digest.lower():
            raise SystemExit(f"{path}: hash missing or different from the one given")
    packages, gold = r15.load_suite(packages_path, gold_path)
    if base_path is not None:
        load_base_ids(gold_path, base_path)          # refuses a file that is not an EXP-016 mapping
    deadline = deadline if deadline is not None else time() + DEADLINE_S
    units = batch_units(packages)
    meta = {"experiment": EXPERIMENT, "environment": exp014.environment(), "cases": str(packages_path),
            "cases_sha256": file_hash(packages_path), "gold": str(gold_path), "gold_sha256": file_hash(gold_path),
            "registration_sha256": file_hash(REGISTRATION), "exp015_registration_sha256": file_hash(r15.REGISTRATION),
            "repeat": REPEAT, "base_cases": None if base_path is None else str(base_path),
            "base_cases_sha256": None if base_path is None else file_hash(base_path)}
    status = exp014.run_batch(out_dir, units, unit_work(packages, gold), deadline, meta)
    _, state = exp014.load_run(out_dir)
    return {"out": str(out_dir), "trang_thai": status["trang_thai"], "state": state}


def labels(sheet_path, sheet_sha256, answers, partial):
    """Score a batch folder: read only; missing diagnosis units show up as missing evidence, never computed here."""
    if file_hash(sheet_path) != sheet_sha256.lower():
        raise SystemExit("sheet hash does not match the sealed value")
    batch = json.loads((answers / "batch.json").read_text())
    if batch.get("experiment") != EXPERIMENT:
        raise SystemExit(f"not an {EXPERIMENT} batch")
    pairs = [("cases_sha256", batch["cases"]), ("gold_sha256", batch["gold"])]
    if batch.get("base_cases"):
        pairs.append(("base_cases_sha256", batch["base_cases"]))
    for key, path in pairs:
        if file_hash(path) != batch[key]:
            raise SystemExit(f"{path} changed since the batch")
    packages, gold = r15.load_suite(batch["cases"], batch["gold"])
    outputs, state = exp014.load_run(answers)
    if not state["chat_luong_du"] and not partial:
        raise SystemExit("batch gate: quality outputs are incomplete; score only with --partial; nothing is rerun")
    phases = state["theo_phan"]
    diag_done = phases.get("can_thiep", {}).get("ket_qua") == phases.get("can_thiep", {}).get("du_kien")
    quality_done = phases.get("chat_luong", {}).get("ket_qua") == phases.get("chat_luong", {}).get("du_kien")
    mapping = load_base_ids(batch["gold"], batch.get("base_cases") or None)
    result = score(packages, gold, json.loads(Path(sheet_path).read_text()), outputs, r15.load_cuts(answers),
                   sealed=True, base_mapping=mapping,
                   complete=bool(state["chat_luong_du"]) and quality_done and diag_done and not partial)
    result |= {"lo": state, "sheet_sha256": file_hash(sheet_path), "can_thiep_du": diag_done,
               "chat_luong_ket_qua_du": quality_done,
               "base_cases_sha256": batch.get("base_cases_sha256"), "gate": "partial" if partial else "batch"}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("dev")
    sub.add_parser("preflight")
    ev = sub.add_parser("evaluate")
    ev.add_argument("--out", type=Path,
                    default=ROOT / ".local/exp016" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S"))
    for name in ("packages", "gold"):
        ev.add_argument(f"--{name}", type=Path, required=True)
        ev.add_argument(f"--{name}-sha256", required=True)
    ev.add_argument("--deadline-epoch", type=float)
    ev.add_argument("--base-cases", type=Path, help="Reviewer's sealed base-case mapping (if not in gold meta)")
    ev.add_argument("--base-cases-sha256")
    lb = sub.add_parser("labels")
    lb.add_argument("--sheet", type=Path, required=True)
    lb.add_argument("--sheet-sha256", required=True)
    lb.add_argument("--answers", type=Path, required=True, help="a batch folder written by evaluate")
    lb.add_argument("--partial", action="store_true", help="score a stopped batch (reported as partial)")
    options = parser.parse_args()
    if options.mode == "dev":
        result = dev()
    elif options.mode == "preflight":
        result = preflight()
    elif options.mode == "evaluate":
        result = evaluate(options.out, options.packages, options.packages_sha256, options.gold, options.gold_sha256,
                          options.deadline_epoch, options.base_cases, options.base_cases_sha256)
    else:
        result = labels(options.sheet, options.sheet_sha256, options.answers, options.partial)
    print(json.dumps(result, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
