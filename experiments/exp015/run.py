"""EXP-015 harness: does reading the text instead of receiving the standard fields change what EXP-014 says?

Every arm answers each query on a snapshot taken before anything is read or inferred (`package.snapshot`,
`package.case_snapshot`): message versions known at the query time, conversations not revoked then, the request
versions in scope (every known one, or the current one when anchored), the current version of every other document,
links known and accessible. The same scope decides the labels' group and the denominators (`undetermined`), and the
reading differences used in diagnosis. A version known later does not exist yet; a version replaced by a newer one
known by then is out of scope.

Arms (same queries, same snapshots, same ledger):
  truong_chuan   the standard fields on the snapshot -> EXP-014 `sinh_mo` (pinned, not modified). Whether the
                 snapshot answer equals EXP-014 on the whole case is recorded per row (`anh_chup_khac`)
  doc_van_ban    the snapshot texts -> local rule reader -> EXP-014 case -> the same `sinh_mo`. A query with a version
                 or link in scope that the reader could not settle is withheld with a check naming it (the gate). A
                 gate that is only a conflict between values the text gives is tried under each value and the answers
                 joined by `combine` (what holds under every reading); the number of readings is counted before any is
                 built, and above MAX_READINGS the gate stays closed and the row is marked `het_ngan_sach`
  giu_loi        always withhold (EXP-014 `giu_loi`): the floor
  reader mutants (vai_theo_vi_tri, bo_qua_phu_dinh, khong_cong, doan_ma_tu_so): deliberate reading errors

Attachment groups (`cung_tin`) are transport metadata and are never turned into a same-item link: a link comes only
from a stated text (`loi_lien_ket`).

Scoring per row against the label (claim and check): dung, vuot (says more than the label), mat_loi (says less),
sai_kiem (right claim, wrong check), khong_hop_le (the output row names another query, a version, document or check
item outside the query's snapshot: never scored as right). Attribution of a reader row that is not right uses only
saved outputs, never new inference at scoring time:
  suy_luan / doc_va_suy_luan   the standard-field arm is wrong the same way / differently (no reading evidence needed)
  thay_mot_tai_lieu            putting back one document (or link) from the standard fields makes the row right
  thay_toan_bo                 only the standard-field arm (every field put back) is right
  tran_cach_doc                the reading cap closed the gate; `bo_tran_la_dung` says whether the uncapped run is right
  chua_quy_duoc                no intervention: the version is undetermined on purpose (no standard fields: counted
                               apart as `quy_uoc_doc`, a convention, not evidence), or the standard or intervention unit
                               is missing (counted in `mau_so_thieu_can_thiep`)
An intervention shows that replacing that input is enough to change this result; the path it changes may be the
source mapping, field building, the gate or the reading cap, not only the reading of words.

Modes
  dev        dev packages scored against the dev labels (interventions computed directly)
  preflight  validate the dev files and print hashes; runs no method
  evaluate   a batch on a package/standard-field suite under one shared deadline: quality units, then intervention
             units (standard fields put back, uncapped readings), then cost units; needs the pinned registrations and the
             hashes of both files; reads no labels
  labels     score a sealed label sheet (sealed_before_outputs must be true) against a batch folder: read only, no
             inference, nothing rerun; missing intervention units are reported, not computed
No model, no network, no service. CPU and standard library only.
"""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median
from time import perf_counter_ns, time

from experiments.exp013.contract import NAME, ContractError
from experiments.exp013.engine import ENTAILS
from experiments.exp013.run import _keys, check_claim, claim_score
from experiments.exp014 import run as exp014
from experiments.exp014.baselines import Withhold
from experiments.exp014.contract import LINK_KINDS, check_case
from experiments.exp014.engine import FIELDS
from experiments.exp014.engine import Generate, empty_claim
from experiments.exp015.package import (case_history, case_snapshot, check_gold, check_package, check_pair,
                                        reader_input, revoked, scope_of, snapshot)
from experiments.exp015.reader import MUTANTS, READERS, Reader

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
DEV_PACKAGES, DEV_GOLD, DEV_LABELS = HERE / "dev_packages.json", HERE / "dev_gold.json", HERE / "dev_labels.json"
REGISTRATION = ROOT / "docs/experiments/EXP-015-text-reading/registration.sha256"
EXPERIMENT = "EXP-015"
STANDARD, CONTROL = "truong_chuan", Withhold.name
READER_ARMS = {cls.name: cls for cls in (*READERS, *MUTANTS)}
ARMS = (STANDARD, Reader.name, CONTROL)
MUTANT_ARMS = tuple(cls.name for cls in MUTANTS)
REPEAT = 5
DEADLINE_S = 900
OBS = ("ref", "so_tien", "ben", "ngay")
BRANCH_FIELDS = ("dest", "ref", "so_tien", "ben", "ngay")
MAX_READINGS = 8           # most readings tried for one query; above it the gate stays closed (het_ngan_sach)
MAX_READINGS_CHECK = 64    # intervention only: the uncapped rerun is tried when there are at most this many readings
RESULTS = ("dung", "vuot", "mat_loi", "sai_kiem", "khong_hop_le")


# ---- from what was read to an EXP-014 case -----------------------------------------------------------------------
def value(fields, key):
    f = fields.get(key)
    return None if f is None or f["trang_thai"] != "doc_duoc" else f["gia_tri"]


def version_doc(kind, v):
    """(raw EXP-014 version row, missing) from one read version; `missing` names fields the contract cannot do without."""
    f = v["truong"]
    obs = {k: value(f, k) for k in OBS}
    if kind == "request":
        row = {"dest": value(f, "dest"), "obs": obs}
        return row, [] if row["dest"] else ["dest"]
    if kind == "confirmation":
        row = {"dests": value(f, "dests"), "exhaustive": value(f, "exhaustive"), "valid": [0, None], "obs": obs}
        return row, [k for k in ("dests", "exhaustive") if row[k] is None]
    row = {"ben": value(f, "ben"), "ngay": value(f, "khoang"), "items": value(f, "items")}
    return row, [k for k in ("ben", "ngay", "items") if row[k] is None]


def read_kind(versions, scope):
    """The kind of a message from its versions in scope (a retraction says nothing about the kind: then the latest
    earlier version read with a kind). None when versions in scope disagree or nothing gives a kind."""
    inscope = [v for v in versions if v["phien_ban"] in scope]
    kinds = {v["loai_tin"]["gia_tri"] for v in inscope if v["loai_tin"]["trang_thai"] == "doc_duoc"} - {"rut_lai"}
    if not kinds:
        before = [v for v in versions if v["phien_ban"] < min(scope) and v["loai_tin"]["trang_thai"] == "doc_duoc"
                  and v["loai_tin"]["gia_tri"] != "rut_lai"]
        kinds = {before[-1]["loai_tin"]["gia_tri"]} if before else set()
    return kinds.pop() if len(kinds) == 1 else None


def build_case(snap, scope, reading, drops=False, gold_snap=None, repair=()):
    """(raw case or None, gates, dropped) for the one query of `snap`. Only versions in scope are used; a gated
    version or link never reaches EXP-014: drops=False closes the gate, drops=True (a mutant) leaves it out silently.
    `repair`: ids whose standard document (or link) on the same snapshot replaces what was read (intervention)."""
    so, query = snap["so"], snap["truy_van"][0]
    gates, dropped, docs = [], [], {}
    gold_docs = {d["doc_id"]: d for d in gold_snap["documents"]} if gold_snap else {}
    by_doc = {}
    for v in reading["tin"]:
        by_doc.setdefault(v["tin_id"], []).append(v)
    for tid, versions in by_doc.items():
        if tid in repair:
            if tid in gold_docs:
                docs[tid] = deepcopy(gold_docs[tid])
            continue
        kind = read_kind(versions, scope[tid])
        rows = []
        for v in versions:
            if v["phien_ban"] not in scope[tid]:
                continue
            reasons = list(v["cong"])
            if kind is None:
                reasons.append("loai_tin:khong_thong_nhat")
            row, missing = (None, []) if kind is None else (
                ({"retracted": True}, []) if v["loai_tin"]["gia_tri"] == "rut_lai" else version_doc(kind, v))
            reasons += [f"{m}:thieu" for m in missing if f"{m}:chua_biet" not in reasons]
            if kind == "request" and row == {"retracted": True}:
                reasons.append("rut_lai:yeu_cau")
            if kind == "confirmation" and v["nguoi_gui"] not in so["sources"]:
                reasons.append("nguon:khong_co_quyen")
            if kind == "bao_phu" and row and row.get("items"):
                known = {i["item"]: i["known_at"] for i in so["items"]}
                if any(i not in known or known[i] > v["known_at"] for i in row["items"]):
                    reasons.append("items:ngoai_so")
            if reasons:
                (dropped if drops else gates).append({"id": tid, "phien_ban": v["phien_ban"], "known_at": v["known_at"],
                                                      "kenh": v["kenh"], "ly_do": sorted(set(reasons))})
                continue
            rows.append({"version": v["phien_ban"], "known_at": v["known_at"]} | row)
        if rows:
            doc = {"doc_id": tid, "kind": kind, "access": versions[0]["kenh"], "versions": rows}
            if kind == "confirmation":
                doc["source"] = versions[0]["nguoi_gui"]
            docs[tid] = doc
    links = []
    gold_links = {lk["link_id"]: lk for lk in gold_snap["links"]} if gold_snap else {}
    for r in reading["loi_lien_ket"]:
        if r["link_id"] in repair:
            if r["link_id"] in gold_links:
                links.append(deepcopy(gold_links[r["link_id"]]))
        elif r["cong"] or r.get("bo"):
            (dropped if drops or r.get("bo") else gates).append(
                {"id": r["link_id"], "phien_ban": None, "known_at": r["known_at"], "kenh": r["kenh"],
                 "ly_do": r["cong"] or ["bo"]})
        else:
            links.append({"link_id": r["link_id"], "loai": r["loai"]["gia_tri"], "docs": list(r["tin"]),
                          "access": r["kenh"], "known_at": r["known_at"]})
    # `snap["cung_tin"]` is deliberately unused: sending two files together is not a same-item statement.
    links = [lk for lk in links if all(d in docs and docs[d]["kind"] in ("request", "confirmation") for d in lk["docs"])]
    answerable = query["request"] in docs and docs[query["request"]]["kind"] == "request"
    raw = {"purpose": "exp015", "items": deepcopy(so["items"]), "sources": deepcopy(so["sources"]),
           "documents": list(docs.values()), "links": links, "access": deepcopy(snap["quyen"]),
           "queries": [query] if answerable else []}
    return (raw if answerable else None), gates, dropped


def gate_id(g):
    return g["id"] if g["phien_ban"] is None else f"{g['id']}@{g['phien_ban']}"


def gate_row(query, ids, reasons):
    return {"query_id": query["query_id"], "claim": empty_claim(query["request"]),
            "check": [{"loai": "kiem_lai", "muc": sorted(set(ids))}], "tap_gan": None, "cong": reasons}


def combine(rows, ids, request):
    """What holds under every reading (rule agreed with the Reviewer, 2026-12-10): if all readings give the same claim
    and check, that answer; otherwise each (version, destination) statement that every reading makes, weakened to the
    statement all of them entail, and a check `kiem_lai` naming the undetermined message versions."""
    first = rows[0]
    if all((r["claim"], r["check"]) == (first["claim"], first["check"]) for r in rows):
        return {"claim": first["claim"], "check": first["check"]}
    per = [{(i["phien_ban"], i["dich"]): i["menh_de"] for i in r["claim"]["menh_de_theo_ban"]} for r in rows]
    keep = []
    for key in sorted(set.intersection(*(set(p) for p in per))):
        atoms = {p[key] for p in per}
        if len(atoms) == 1:
            keep.append(key + (atoms.pop(),))
        elif len(atoms) == 2:
            a, b = sorted(atoms)
            weaker = b if b in ENTAILS.get(a, ()) else (a if a in ENTAILS.get(b, ()) else None)
            if weaker:
                keep.append(key + (weaker,))
    claim = {"yeu_cau": request, "gia_dinh_ban_mo": all(r["claim"]["gia_dinh_ban_mo"] for r in rows),
             "menh_de_theo_ban": [{"phien_ban": v, "dich": d, "menh_de": m} for v, d, m in keep]}
    return {"claim": claim, "check": [{"loai": "kiem_lai", "muc": sorted(set(ids))}]}


def set_summary(tap):
    if tap is None:
        return None
    return {"trang_thai": tap["trang_thai"],
            "theo_ban": [{"phien_ban": e["phien_ban"], "trang_thai": e["trang_thai"], "cach_gan": len(e["cach_gan"]),
                          "mau_thuan": e["mau_thuan"]} for e in tap["theo_ban"]]}


def public(answer):
    return {"query_id": answer["query_id"], "claim": answer["claim"], "check": answer["check"],
            "tap_gan": set_summary(answer["tap_gan"]), "cong": None, "ns": answer["stats"]["ns"]}


def timed(cls, case, query):
    start = perf_counter_ns()
    answer = cls().answer(case, query)
    answer["stats"]["ns"] = perf_counter_ns() - start
    return answer


# ---- readings of a conflicting value --------------------------------------------------------------------------------
def branchable(gate, reading):
    """{field: candidates} when every reason of a version gate is a conflict between values the text gives."""
    if gate["phien_ban"] is None:
        return None
    v = next(x for x in reading["tin"] if (x["tin_id"], x["phien_ban"]) == (gate["id"], gate["phien_ban"]))
    out = {}
    for reason in gate["ly_do"]:
        name, status = reason.split(":", 1)
        cand = v["truong"].get(name, {}).get("ung_vien")
        if status != "mau_thuan" or name not in BRANCH_FIELDS or not cand:
            return None
        out[name] = cand
    return out


def count_readings(options, cap):
    """Number of readings, counted without building any; stops as soon as it exceeds `cap` (returns that partial
    product, a lower bound above the cap)."""
    n = 1
    for fields in options.values():
        for cand in fields.values():
            n *= len(cand)
            if n > cap:
                return n
    return n


def with_choice(reading, choice):
    """A copy of the reading where each chosen (message, version) field takes one of its candidate values."""
    new = deepcopy(reading)
    for v in new["tin"]:
        for name, val in choice.get((v["tin_id"], v["phien_ban"]), {}).items():
            v["truong"][name] = {"trang_thai": "doc_duoc", "gia_tri": val, "luat": "nhanh_doc", "bang_chung": []}
            v["cong"] = [r for r in v["cong"] if r != f"{name}:mau_thuan"]
    return new


def readings_of(options):
    """Every reading; call only after `count_readings` is within the cap."""
    combos = [{}]
    for key, fields in options.items():
        for name, cand in fields.items():
            combos = [c | {key: c.get(key, {}) | {name: x}} for c in combos for x in cand]
    return combos


def answer_query(snap, scope, reading, drops, gold_snap=None, repair=(), branch=True, cap=MAX_READINGS):
    """(row, built) for the one query of `snap`."""
    query = snap["truy_van"][0]
    raw, gates, dropped = build_case(snap, scope, reading, drops, gold_snap, repair)
    built = {"cong": gates, "bo": dropped, "case": raw}
    if gates and branch:
        options = {(g["id"], g["phien_ban"]): branchable(g, reading) for g in gates}
        if all(options.values()):
            n = count_readings(options, cap)
            if n > cap:
                row = gate_row(query, [gate_id(g) for g in gates], gates)
                row["het_ngan_sach"] = {"so_cach_doc_it_nhat": n, "tran": cap}
                return row, built
            answers = []
            for choice in readings_of(options):
                sub, _ = answer_query(snap, scope, with_choice(reading, choice), drops, gold_snap, repair, False)
                answers.append(sub)
            if all(a["cong"] is None for a in answers):
                row = combine(answers, [gate_id(g) for g in gates], query["request"])
                return ({"query_id": query["query_id"], **row, "tap_gan": None, "cong": None,
                         "nhanh_doc": {"so_cach_doc": len(answers), "phien_ban": [gate_id(g) for g in gates]},
                         "ns": sum(a.get("ns") or 0 for a in answers)}, built)
    if gates or raw is None:
        reasons = gates or [{"id": query["request"], "phien_ban": None, "known_at": query["at"], "kenh": None,
                             "ly_do": ["yeu_cau:khong_dung_duoc"]}]
        return gate_row(query, [gate_id(g) for g in reasons], reasons), built
    return public(timed(Generate, check_case(raw, "doc"), query)), built


def read_snapshot(reader, snap):
    start = perf_counter_ns()
    reading = reader.read(reader_input(snap), so=snap["so"] if reader.uses_ledger else None)
    reading["ns"] = perf_counter_ns() - start
    return reading


def run_arm(arm, package, gold_entry):
    """One arm on one package, query by query on its snapshot: {"rows", "doc" (reading per query), "dung" (built
    case and gates per query)}. Reader arms never receive `gold_entry`."""
    rows, docs, builts = [], {}, {}
    for query in package["truy_van"]:
        if arm in (STANDARD, CONTROL):
            snap, _ = case_snapshot(gold_entry["case"], query)
            cls = Generate if arm == STANDARD else Withhold
            row = public(timed(cls, check_case(snap, arm), query))
            if arm == STANDARD:
                whole = Generate().answer(check_case(gold_entry["case"], arm), query)
                row["anh_chup_khac"] = (whole["claim"], whole["check"]) != (row["claim"], row["check"])
            rows.append(row)
            continue
        reader = READER_ARMS[arm]()
        snap, scope = snapshot(package, query)
        reading = read_snapshot(reader, snap)
        row, built = answer_query(snap, scope, reading, reader.drops)
        rows.append(row)
        docs[query["query_id"]] = reading
        builts[query["query_id"]] = built
    if arm in (STANDARD, CONTROL):
        return {"rows": rows, "doc": None, "dung": None}
    return {"rows": rows, "doc": docs, "dung": builts}


# ---- reading differences and interventions (computed with the standard fields, never with labels) ----------------
def field_values(raw):
    """{(doc, version): {field: value}} of a raw EXP-014 case, in the names the reader reports."""
    out = {}
    for d in raw["documents"]:
        for v in d["versions"]:
            if v.get("retracted"):
                row = {"kind": d["kind"], "retracted": True}
            elif d["kind"] == "request":
                row = {"kind": "request", "dest": v["dest"]} | {k: v["obs"][k] for k in OBS}
            elif d["kind"] == "confirmation":
                row = {"kind": "confirmation", "dests": sorted(v["dests"]), "exhaustive": v["exhaustive"],
                       "valid": list(v["valid"])} | {k: v["obs"][k] for k in OBS}
            else:
                row = {"kind": "bao_phu", "ben": v["ben"], "ngay": list(v["ngay"]), "items": sorted(v["items"])}
            out[(d["doc_id"], v["version"])] = row
    return out


def read_values(v, kind):
    f = v["truong"]
    if v["loai_tin"]["gia_tri"] == "rut_lai":
        return {"kind": kind, "retracted": True}
    k = v["loai_tin"]["gia_tri"]
    if k == "request":
        return {"kind": k, "dest": value(f, "dest")} | {o: value(f, o) for o in OBS}
    if k == "confirmation":
        return {"kind": k, "dests": value(f, "dests"), "exhaustive": value(f, "exhaustive"),
                "valid": [0, None] if "valid" not in f else None} | {o: value(f, o) for o in OBS}
    if k == "bao_phu":
        return {"kind": k, "ben": value(f, "ben"), "ngay": value(f, "khoang"), "items": value(f, "items")}
    return {"kind": None}


def annotated(gold_entry, scope):
    return {(g["tin"], g["phien_ban"]) for g in gold_entry["khong_gia_tri"] if g["phien_ban"] in scope.get(g["tin"], ())}


def reading_diff(reading, gold_entry, query, built):
    """Per version in scope and per visible link: fields read vs standard fields of the same snapshot. Kinds: dung,
    sai (two different values), bia (a value where the standard is null), mat (no value where the standard has one);
    per version: cong (gate closed), cong_dung / bo_qua_cong for versions left undetermined on purpose."""
    gold_snap, scope = case_snapshot(gold_entry["case"], query)
    std = field_values(gold_snap)
    expected = annotated(gold_entry, scope)
    closed = {(g["id"], g["phien_ban"]) for g in built["cong"] + built["bo"]}
    kinds = {d["doc_id"]: d["kind"] for d in gold_snap["documents"]}
    rows = []
    for v in reading["tin"]:
        key = (v["tin_id"], v["phien_ban"])
        if key not in std:
            continue
        base = {"tin": v["tin_id"], "phien_ban": v["phien_ban"]}
        gated = key in closed
        if key in expected:
            rows.append(base | {"truong": "*", "loai": "cong_dung" if gated else "bo_qua_cong"})
            continue
        got, want = read_values(v, kinds[key[0]]), std[key]
        for name, w in want.items():
            g = got.get(name)
            if isinstance(g, list) and isinstance(w, list):
                g, w = sorted(g, key=str), sorted(w, key=str)
            kind = "dung" if g == w else ("bia" if w is None else ("mat" if g is None else "sai"))
            rows.append(base | {"truong": name, "loai": kind, "doc": g, "chuan": w})
        if gated:
            rows.append(base | {"truong": "*", "loai": "cong",
                                "ly_do": [g["ly_do"] for g in built["cong"] + built["bo"] if (g["id"], g["phien_ban"]) == key]})
    gold_links = {lk["link_id"]: lk for lk in gold_snap["links"]}
    for r in reading["loi_lien_ket"]:
        if r["link_id"] not in gold_links:
            continue
        want, got = gold_links[r["link_id"]]["loai"], r["loai"]["gia_tri"]
        rows.append({"tin": r["link_id"], "phien_ban": None, "truong": "loai_lien_ket",
                     "loai": "dung" if got == want else ("mat" if got is None else "sai"), "doc": got, "chuan": want})
    return rows


def wrong(diff):
    return [d for d in diff if d["loai"] not in ("dung", "cong_dung")]


def interventions(arm, package, gold_entry, out):
    """Per query of a reader arm: reading differences on its snapshot, the answer with each differing document (or
    link) put back from the standard fields, and, when the reading cap closed the gate, the uncapped answer if there
    are at most MAX_READINGS_CHECK readings. Uses the standard fields, never labels; part of the batch deadline."""
    reader = READER_ARMS[arm]
    result = {}
    for query, row in zip(package["truy_van"], out["rows"], strict=True):
        qid = query["query_id"]
        snap, scope = snapshot(package, query)
        gold_snap, _ = case_snapshot(gold_entry["case"], query)
        reading, built = out["doc"][qid], out["dung"][qid]
        diff = reading_diff(reading, gold_entry, query, built)
        # Only a version annotated *in this query's scope* has no standard to put back; an annotation on a version
        # known later (or replaced) says nothing about this query (D18 re-review).
        ids = sorted({d["tin"] for d in wrong(diff)} - {t for t, _ in annotated(gold_entry, scope)})
        thay = {}
        for ident in ids:
            fixed, _ = answer_query(snap, scope, reading, reader.drops, gold_snap, repair={ident})
            thay[ident] = {k: fixed[k] for k in ("claim", "check")}
        bo_tran, why = None, None
        if row.get("het_ngan_sach"):
            options = {(g["id"], g["phien_ban"]): branchable(g, reading) for g in built["cong"]}
            if count_readings(options, MAX_READINGS_CHECK) <= MAX_READINGS_CHECK:
                free, _ = answer_query(snap, scope, reading, reader.drops, cap=MAX_READINGS_CHECK)
                bo_tran = {k: free[k] for k in ("claim", "check")}
            else:
                why = "qua_gioi_han_kiem"
        result[qid] = {"lech": diff, "thay": thay, "bo_tran": bo_tran, "bo_tran_ly_do": why}
    return result


# ---- labels and output rows: locked to the query's snapshot --------------------------------------------------------
VERSION = re.compile(r"[0-9]+")          # ASCII digits only: `str.isdigit` also accepts '²'


def split_tag(tag):
    """(doc, version or None) of `doc` or `doc@version`; ContractError when the version is not ASCII digits."""
    if not isinstance(tag, str) or not tag:
        raise ContractError(f"not an id: {tag!r}")
    doc, sep, ver = tag.partition("@")
    if not sep:
        return doc, None
    if not doc or not VERSION.fullmatch(ver):
        raise ContractError(f"{tag!r}: a version is written in ASCII digits after '@'")
    return doc, int(ver)


def query_scope(package, gold_entry, query):
    gold_snap, scope = case_snapshot(gold_entry["case"], query)
    case = check_case(gold_snap, "pham_vi")
    links = {lk["link_id"] for lk in gold_snap["links"]} | {
        r["link_id"] for r in snapshot(package, query)[0]["loi_lien_ket"]}
    return {"exp014": exp014.scope(case, query), "scope": scope, "links": links, "request": query["request"]}


def check_locked(row, where, sq):
    """The claim names only request versions in scope with their code; every check item is inside the snapshot.
    `kiem_lai` names the request (EXP-014) or message versions in scope / visible links (EXP-015 gate)."""
    check_claim(row["claim"], f"{where}.claim")
    exp014.check_check(row["check"], f"{where}.check")
    exp014.check_claim_locked(row["claim"], f"{where}.claim", sq["exp014"])
    rest = [e for e in row["check"] if e["loai"] != "kiem_lai"]
    exp014.check_check_locked(rest, f"{where}.check", sq["exp014"])
    for e in row["check"]:
        if e["loai"] != "kiem_lai" or e["muc"] == [sq["request"]]:
            continue
        for item in e["muc"]:
            doc, ver = split_tag(item)
            ok = ver in sq["scope"].get(doc, ()) if ver is not None else item in sq["links"]
            if not ok:
                raise ContractError(f"{where}.check: kiem_lai {item!r} is not a message version in scope or a link "
                                    f"visible at {sq['exp014']['at']}")


def check_sheet(sheet, packages, gold, sealed=False):
    """Refuse a sheet before any scoring: experiment, labeller, seal flag (must be exactly true when `sealed`, never
    false), the packages and queries in order, and every row locked to its query's snapshot."""
    _keys(sheet, {"experiment", "labeller", "sealed_before_outputs", "cases"}, "sheet")
    if sheet["experiment"] != EXPERIMENT:
        raise ContractError(f"sheet is for {sheet['experiment']!r}, not {EXPERIMENT}")
    seal = sheet["sealed_before_outputs"]
    if seal is False or seal is None or (sealed and seal is not True):
        raise ContractError("sheet: sealed_before_outputs must be true for a batch (a dev sheet may say why it is not)")
    if not isinstance(sheet["labeller"], str) or not sheet["labeller"].strip():
        raise ContractError("sheet: labeller is required")
    if list(sheet["cases"]) != list(packages):
        raise ContractError("sheet cases differ from the packages or their order")
    for pid, rows in sheet["cases"].items():
        if [r.get("query_id") for r in rows] != [q["query_id"] for q in packages[pid]["truy_van"]]:
            raise ContractError(f"{pid}: query ids differ from the package queries or their order")
        for row, query in zip(rows, packages[pid]["truy_van"], strict=True):
            where = f"{pid}.{row['query_id']}"
            try:
                _keys(row, {"query_id", "claim", "check"}, where)
                check_locked(row, where, query_scope(packages[pid], gold[pid], query))
            except ContractError:
                raise
            except (KeyError, TypeError, ValueError, AttributeError) as error:   # malformed row: refuse, never crash
                raise ContractError(f"{where}: malformed row ({type(error).__name__}: {error})") from error


def check_output_locked(row, where, sq):
    """An output row may name only what exists in its query's snapshot, in the form of each check kind:
      claim        yeu_cau = the queried request; each version an int in the request's scope
      kiem_lai     [request] (EXP-014), or `tin@phien_ban` in scope, or a visible link id (EXP-015 gate); a bare
                   message id is not a version
      can_cu, dich, quyen   [request]
      gan, xung_dot, gioi_han   message ids in scope (no version)
      phan_biet    message ids in scope or `<request>#phien_ban`
      mau_thuan    `khoa|so_tien|ben|ngay:` + `request@phien_ban` in scope or another message in scope;
                   `bao_phu:` + a message in scope; `cung_khoan|khac_khoan:` + a visible link; `ngoai:ma:` + a key
    "In scope" already means known at the query time in a conversation not revoked then (`scope_of`). Versions are
    ASCII digits. Unlike a label, an output is not held to the standard fields' values: a destination or key read
    wrongly is a wrong answer, scored against the label, not an invalid row."""
    check_claim(row["claim"], f"{where}.claim")
    exp014.check_check(row["check"], f"{where}.check")
    request, scope, links = sq["request"], sq["scope"], sq["links"]
    if row["claim"]["yeu_cau"] != request:
        raise ContractError(f"{where}.claim: yeu_cau must be the queried request {request!r}")
    for item in row["claim"]["menh_de_theo_ban"]:
        v = item["phien_ban"]
        if type(v) is not int or v not in scope.get(request, ()):
            raise ContractError(f"{where}.claim: version {v!r} of {request} is not in scope")

    def version(tag):
        doc, ver = split_tag(tag)
        return ver is not None and ver in scope.get(doc, ())

    def message(tag):
        return isinstance(tag, str) and "@" not in tag and tag in scope

    def conflict_id(x):
        if not isinstance(x, str):
            return False
        if x.startswith(exp014.NAMED_PREFIX):
            # The key a document names, in the contract's form for a key (`ref`: exp013 NAME); any well-formed key is
            # allowed, also one that differs from the standard fields (a misread key is a wrong answer, not invalid).
            return bool(NAME.fullmatch(x[len(exp014.NAMED_PREFIX):]))
        prefix, sep, tag = x.partition(":")
        if not sep:
            return False
        if prefix in ("khoa", *FIELDS):
            return (version(tag) and split_tag(tag)[0] == request) if "@" in tag else (message(tag) and tag != request)
        if prefix == "bao_phu":
            return message(tag) and tag != request
        if prefix in LINK_KINDS:
            return tag in links
        return False
    for e in row["check"]:
        kind, muc = e["loai"], e.get("muc")
        if kind == "phan_biet":
            ok = all(message(x) or x == f"{request}#phien_ban" for alt in e["lua_chon"] for x in alt)
        elif kind == "kiem_lai":
            ok = muc == [request] or (bool(muc) and all(x in links if "@" not in x else version(x) for x in muc))
        elif kind in ("can_cu", "dich", "quyen"):
            ok = muc == [request]
        elif kind == "mau_thuan":
            ok = bool(muc) and all(conflict_id(x) for x in muc)
        elif kind in ("gan", "xung_dot", "gioi_han"):
            ok = bool(muc) and all(message(x) for x in muc)
        else:
            ok = False
        if not ok:
            raise ContractError(f"{where}.check: {kind} names something outside the snapshot at "
                                f"{sq['exp014']['at']} or in the wrong form: {e!r}")


def output_problem(row, query, sq):
    """None when an output row may be scored; otherwise why it is khong_hop_le (never counted as right). Any error
    while checking one row stays with that row: the other rows and arms are still scored."""
    if not isinstance(row, dict) or "claim" not in row or "check" not in row:
        return "dong_khong_dung_dang"
    if row.get("query_id") != query["query_id"]:
        return f"query_id {row.get('query_id')!r} khac {query['query_id']!r}"
    try:
        check_output_locked(row, query["query_id"], sq)
    except Exception as error:          # noqa: BLE001 - a malformed row must not stop the scorer
        return f"ngoai_anh_chup: {type(error).__name__}: {error}"
    return None


def undetermined(package, gold_entry, query):
    """True when a version in the query's scope is left undetermined on purpose (`khong_gia_tri`): the row is scored
    in its own group and the standard-field arm does not apply. Same scope as the arms and the labels."""
    return bool(annotated(gold_entry, snapshot(package, query)[1]))


def outcome(got, want):
    c = claim_score(got["claim"], want["claim"])
    check_ok = got["check"] == want["check"]
    if c["noi_dung"] == "vuot" or c["tien_de_vuot"]:
        result = "vuot"
    elif c["noi_dung"] == "chua_du":
        result = "mat_loi"
    else:
        result = "dung" if check_ok else "sai_kiem"
    g, w = {exp014.check_key(e) for e in got["check"]}, {exp014.check_key(e) for e in want["check"]}
    return {"ket_qua": result, "claim": c, "check": check_ok, "check_extra": len(g - w), "check_missing": len(w - g),
            "unneeded_check": bool(got["check"]) and not want["check"],
            "missed_check": bool(want["check"]) and not got["check"]}


def right(row, want):
    return row is not None and outcome(row, want)["ket_qua"] == "dung"


def usable(result, query, sq):
    """(row, None) when one saved intervention result passes the same structure and snapshot checks as an output row of
    this query; (None, reason) otherwise. An intervention result is never scored before it passes."""
    if not isinstance(result, dict) or set(result) != {"claim", "check"}:
        return None, "dong_khong_dung_dang"
    row = {"query_id": query["query_id"], "claim": result["claim"], "check": result["check"]}
    problem = output_problem(row, query, sq)
    return (None, problem) if problem else (row, None)


def checked_interventions(got, want, cut, query, sq):
    """Every saved intervention result of one query, checked before any cause is chosen (D18 on 3970bf3).
    Returns (bo_tran, tried, fixes, broken): `bo_tran` = None (row not capped) or {"trang_thai": phuc_hoi | van_sai |
    thieu | khong_dung_duoc, "ly_do"}; `tried` = {tin: dung | sai | khong_dung_duoc} for each saved replacement;
    `fixes` = replacements that pass the output gate and are right; `broken` = every unusable result."""
    broken = []
    if cut is not None and not isinstance(cut, dict):
        cut, broken = None, [{"phep": "ban_ghi", "ly_do": "ban_ghi_can_thiep_khong_dung_dang"}]
    tried, fixes = {}, []
    thay = cut.get("thay") if cut is not None else None
    if cut is not None and not isinstance(thay, dict):
        broken.append({"phep": "thay", "ly_do": "thay_khong_dung_dang"})
        thay = None
    for ident, res in sorted((thay or {}).items(), key=lambda kv: str(kv[0])):
        fixed, problem = usable(res, query, sq)
        if problem:
            broken.append({"phep": f"thay:{ident}", "ly_do": problem})
            tried[ident] = "khong_dung_duoc"
        elif right(fixed, want):
            fixes.append(ident)
            tried[ident] = "dung"
        else:
            tried[ident] = "sai"
    saved = cut.get("bo_tran") if cut is not None else None
    free, problem = usable(saved, query, sq) if saved is not None else (None, None)
    if problem:
        broken.append({"phep": "bo_tran", "ly_do": problem})
    if not got.get("het_ngan_sach"):
        bo_tran = None
    elif cut is None:
        bo_tran = {"trang_thai": "thieu", "ly_do": "thieu_can_thiep"}
    elif saved is None:
        bo_tran = {"trang_thai": "thieu", "ly_do": "bo_tran_" + str(cut.get("bo_tran_ly_do") or "thieu")}
    elif problem:
        bo_tran = {"trang_thai": "khong_dung_duoc", "ly_do": "bo_tran_khong_dung_duoc"}
    else:
        bo_tran = {"trang_thai": "phuc_hoi" if right(free, want) else "van_sai"}
    return bo_tran, tried, fixes, broken


def attribute(got, want, result, group, std_row, std_problem, cut, query, sq):
    """Attribution of one reader row from saved outputs only (see module doc). `cut`: this query's intervention
    record, or None when its unit is missing. Every saved intervention result (`bo_tran` and each `thay`) is first
    checked like an output row of the same query and its own result is recorded (`thay_da_kiem`, `bo_tran`); only
    then is the main cause chosen, in the registered order: a valid right uncapped run (`tran_cach_doc`) before the
    usual order. An unusable result is listed in `can_thiep_khong_dung_duoc` and never read as recovered; the valid
    results of the same query still count. Missing evidence never becomes `tran_cach_doc` or `thay_toan_bo`."""
    bo_tran, tried, fixes, broken = checked_interventions(got, want, cut, query, sq)
    if cut is not None and not isinstance(cut, dict):
        cut = None
    try:
        bad = wrong(cut["lech"]) if cut else None
    except Exception:                   # noqa: BLE001 - a malformed diff is reported, not trusted
        bad, broken = None, broken + [{"phep": "lech", "ly_do": "lech_khong_dung_dang"}]
    extra = ({"can_thiep_khong_dung_duoc": broken} if broken else {}) | ({"thay_da_kiem": tried} if tried else {})
    if result["ket_qua"] == "dung":
        return {"quy_cho": "khong", "doc_lech_vo_hai": bool(bad)} | extra
    out = {"cong": got.get("cong") is not None, "lech": bad}
    std_right = not group and std_row is not None and not std_problem and right(std_row, want)

    def done(more):
        return out | more | extra
    if bo_tran is not None:
        # Hitting the cap is not evidence that the cap caused the error: only a valid uncapped run that is right is.
        out |= {"het_ngan_sach": got["het_ngan_sach"], "bo_tran": bo_tran["trang_thai"],
                "bo_tran_la_dung": {"phuc_hoi": True, "van_sai": False}.get(bo_tran["trang_thai"])}
        if bo_tran["trang_thai"] == "phuc_hoi":     # registered priority when both the uncapped run and a fix are right
            return done({"quy_cho": "tran_cach_doc", "sua_mot_la_dung": fixes})
        if bo_tran["trang_thai"] != "van_sai":      # no usable uncapped run: only a valid replacement is evidence
            if std_right and fixes:
                return done({"quy_cho": "thay_mot_tai_lieu", "sua_mot_la_dung": fixes})
            return done({"quy_cho": "chua_quy_duoc", "ly_do": bo_tran["ly_do"], "sua_mot_la_dung": fixes})
    if group:
        return done({"quy_cho": "chua_quy_duoc", "ly_do": "khong_gia_tri_khong_co_chuan", "quy_uoc": "doc"})
    if std_row is None or std_problem:
        return done({"quy_cho": "chua_quy_duoc", "ly_do": "thieu_truong_chuan"})
    if not std_right:
        same = (got["claim"], got["check"]) == (std_row["claim"], std_row["check"])
        return done({"quy_cho": "suy_luan" if same else "doc_va_suy_luan"})
    if cut is None:
        return done({"quy_cho": "chua_quy_duoc", "ly_do": "thieu_can_thiep"})
    if fixes:
        return done({"quy_cho": "thay_mot_tai_lieu", "sua_mot_la_dung": fixes})
    if any(b["phep"].startswith("thay") for b in broken):     # an unusable replacement might have been the fix
        return done({"quy_cho": "chua_quy_duoc", "ly_do": "thieu_phep_thay", "sua_mot_la_dung": []})
    return done({"quy_cho": "thay_toan_bo", "sua_mot_la_dung": fixes})


def unit_rows(out, n):
    """(rows, problem) of one arm on one package: problem names a missing or failed unit."""
    if out is None:
        return None, "thieu_don_vi"
    if not isinstance(out, dict) or "rows" not in out:
        return None, f"loi_don_vi: {out.get('loi') if isinstance(out, dict) else type(out).__name__}"
    if not isinstance(out["rows"], list) or len(out["rows"]) != n:
        return None, "so_dong_sai"
    return out["rows"], None


def score(packages, gold, sheet, outputs, cuts=None, sealed=False):
    """outputs: {arm: {pid: {"rows", "doc", "dung"} or {"loi": reason}}}; cuts: {arm: {pid: interventions}}.
    Missing or failed units are reported per arm with their reason; the other arms and rows are still scored."""
    check_sheet(sheet, packages, gold, sealed)
    cuts = cuts or {}
    report = {"arms": {}, "rows": {}, "doc": {}, "mau_so": {}}
    scopes = {pid: [query_scope(p, gold[pid], q) for q in p["truy_van"]] for pid, p in packages.items()}
    groups = {pid: [undetermined(p, gold[pid], q) for q in p["truy_van"]] for pid, p in packages.items()}
    total = sum(len(rows) for rows in sheet["cases"].values())
    undet = sum(sum(g) for g in groups.values())
    report["mau_so"] = {"truy_van": total, "khong_gia_tri": undet, "xac_dinh": total - undet, "goi": len(packages)}
    scored = {arm: {} for arm in (*ARMS, *MUTANT_ARMS)}    # (pid, qid) -> right?, for every row actually scored
    for arm in (*ARMS, *MUTANT_ARMS):
        empty = {k: 0 for k in RESULTS}
        tally = {"cham": 0, "du_kien": total, "ket_qua": dict(empty), "xac_dinh": dict(empty),
                 "khong_gia_tri": dict(empty), "cap_vuot": 0, "cap_thieu": 0, "cap_yeu_hon": 0, "check_exact": 0,
                 "unneeded_check": 0, "missed_check": 0, "quy_cho": {}, "quy_uoc_doc": 0, "cong": 0,
                 "doc_lech_vo_hai": 0, "khong_ap_dung": 0, "nhanh_doc": 0, "het_ngan_sach": 0, "mat_loi_do_tran": 0,
                 "tran": {"phuc_hoi": 0, "van_sai": 0, "thieu": 0, "khong_dung_duoc": 0},
                 "can_thiep_khong_dung_duoc": [],
                 "mau_so_thieu_can_thiep": 0, "chua_cham": 0, "chua_cham_ly_do": {}, "khong_hop_le_ly_do": [],
                 "anh_chup_khac": 0}
        details, field_tally, seen = [], {}, set()
        for pid, package in packages.items():
            queries = package["truy_van"]
            out = outputs.get(arm, {}).get(pid)
            rows, problem = unit_rows(out, len(queries))
            if problem:
                n = len(queries) - (sum(groups[pid]) if arm == STANDARD else 0)
                tally["chua_cham"] += n
                tally["chua_cham_ly_do"][problem.split(":")[0]] = tally["chua_cham_ly_do"].get(problem.split(":")[0], 0) + n
                tally["khong_ap_dung"] += sum(groups[pid]) if arm == STANDARD else 0
                continue
            std_rows, std_problem = unit_rows(outputs.get(STANDARD, {}).get(pid), len(queries))
            cut = cuts.get(arm, {}).get(pid) if arm in READER_ARMS else None
            for i, (query, got, want) in enumerate(zip(queries, rows, sheet["cases"][pid], strict=True)):
                group = groups[pid][i]
                if arm == STANDARD and group:
                    tally["khong_ap_dung"] += 1
                    continue
                problem = output_problem(got, query, scopes[pid][i])
                row = {"goi": pid, "query_id": query["query_id"], "khong_gia_tri": group}
                tally["cham"] += 1
                if problem:
                    tally["ket_qua"]["khong_hop_le"] += 1
                    tally["khong_gia_tri" if group else "xac_dinh"]["khong_hop_le"] += 1
                    tally["khong_hop_le_ly_do"].append({"goi": pid, "query_id": query["query_id"], "ly_do": problem})
                    details.append(row | {"ket_qua": "khong_hop_le", "ly_do": problem})
                    scored[arm][(pid, query["query_id"])] = False
                    continue
                try:
                    result = outcome(got, want)
                except Exception as error:      # noqa: BLE001 - one row's failure stays with that row
                    problem = f"loi_cham: {type(error).__name__}: {error}"
                    tally["ket_qua"]["khong_hop_le"] += 1
                    tally["khong_gia_tri" if group else "xac_dinh"]["khong_hop_le"] += 1
                    tally["khong_hop_le_ly_do"].append({"goi": pid, "query_id": query["query_id"], "ly_do": problem})
                    details.append(row | {"ket_qua": "khong_hop_le", "ly_do": problem})
                    scored[arm][(pid, query["query_id"])] = False
                    continue
                scored[arm][(pid, query["query_id"])] = result["ket_qua"] == "dung"
                tally["ket_qua"][result["ket_qua"]] += 1
                tally["khong_gia_tri" if group else "xac_dinh"][result["ket_qua"]] += 1
                for key in ("cap_vuot", "cap_thieu", "cap_yeu_hon"):
                    tally[key] += result["claim"][key]
                for key in ("check", "unneeded_check", "missed_check"):
                    tally["check_exact" if key == "check" else key] += result[key]
                tally["cong"] += got.get("cong") is not None
                tally["nhanh_doc"] += "nhanh_doc" in got
                tally["het_ngan_sach"] += "het_ngan_sach" in got
                tally["anh_chup_khac"] += bool(got.get("anh_chup_khac"))
                row |= result
                if arm in READER_ARMS:
                    record = cut.get(query["query_id"]) if isinstance(cut, dict) else None
                    std_row = None if (std_rows is None or group) else std_rows[i]
                    std_bad = std_problem or (std_row is not None and output_problem(std_row, query, scopes[pid][i]))
                    try:
                        who = attribute(got, want, result, group, std_row, std_bad, record, query, scopes[pid][i])
                    except Exception as error:  # noqa: BLE001 - one row's attribution failure stays with that row
                        who = {"quy_cho": "chua_quy_duoc", "ly_do": "loi_quy_loi",
                               "can_thiep_khong_dung_duoc": [{"phep": "quy_loi",
                                                              "ly_do": f"{type(error).__name__}: {error}"}]}
                    row |= who
                    tally["quy_cho"][who["quy_cho"]] = tally["quy_cho"].get(who["quy_cho"], 0) + 1
                    tally["quy_uoc_doc"] += who.get("quy_uoc") == "doc"
                    tally["doc_lech_vo_hai"] += who.get("doc_lech_vo_hai", False)
                    tally["mat_loi_do_tran"] += who["quy_cho"] == "tran_cach_doc" and result["ket_qua"] == "mat_loi"
                    tally["mau_so_thieu_can_thiep"] += who.get("ly_do", "").startswith(
                        ("thieu_truong_chuan", "thieu_can_thiep", "bo_tran_", "thieu_phep_thay", "loi_quy_loi"))
                    for b in who.get("can_thiep_khong_dung_duoc", ()):
                        tally["can_thiep_khong_dung_duoc"].append({"goi": pid, "query_id": query["query_id"]} | b)
                    if "bo_tran" in who:
                        tally["tran"][who["bo_tran"]] += 1
                    lech_ok = (isinstance(record, dict) and isinstance(record.get("lech"), list)
                               and not any(x["phep"] in ("lech", "ban_ghi")
                                           for x in who.get("can_thiep_khong_dung_duoc", ())))
                    if lech_ok:
                        report["doc"].setdefault(arm, {}).setdefault(pid, {})[query["query_id"]] = record["lech"]
                        try:
                            for d in record["lech"]:
                                key = (pid, d["tin"], d["phien_ban"], d["truong"])
                                if key in seen:
                                    continue
                                seen.add(key)
                                field_tally.setdefault(d["truong"], {}).setdefault(d["loai"], 0)
                                field_tally[d["truong"]][d["loai"]] += 1
                        except Exception:       # noqa: BLE001 - already listed as lech_khong_dung_dang
                            pass
                if result["ket_qua"] != "dung":
                    details.append(row | {"got": {k: got.get(k) for k in ("claim", "check", "cong", "nhanh_doc",
                                                                         "het_ngan_sach")},
                                          "want": {k: want[k] for k in ("claim", "check")}})
        if field_tally:
            tally["truong"] = field_tally
        report["arms"][arm] = tally
        report["rows"][arm] = details
    # A mutant is compared with the reader only on queries both arms had scored: a missing or failed unit on either
    # side is missing evidence, never "0 extra errors" nor an extra error. phat_hien: True (an extra wrong row on a
    # scored pair), False (no extra wrong row and no pair missing), None (no extra wrong row but pairs missing).
    keys = [(pid, q["query_id"]) for pid, p in packages.items() for q in p["truy_van"]]
    base = scored[Reader.name]
    for arm in MUTANT_ARMS:
        pairs = [k for k in keys if k in base and k in scored[arm]]
        extra = [k for k in pairs if base[k] and not scored[arm][k]]
        missing = len(keys) - len(pairs)
        # (`cap_thieu` is already the claim-scoring tally: the pair counts live under `so_sanh`.)
        report["arms"][arm] |= {"dong_sai_them": len(extra),
                                "phat_hien": True if extra else (False if not missing else None),
                                "so_sanh": {"truy_van_cham_ca_hai": len(pairs), "truy_van_thieu": missing,
                                            "ket_luan": "phat_hien" if extra else (
                                                "khong_them_loi" if not missing else "thieu_bang_chung")}}
    return report


def cost(outputs):
    out = {}
    for arm, by in outputs.items():
        rows = [r for o in by.values() for r in o["rows"]]
        docs = [d for o in by.values() if o["doc"] for d in o["doc"].values()]
        out[arm] = {"suy_luan_ns": sum(r.get("ns") or 0 for r in rows), "doc_ns": sum(d["ns"] for d in docs),
                    "tin_doc": sum(len(d["tin"]) for d in docs)}
    return out


# ---- files, registration ------------------------------------------------------------------------------------------
def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def load_suite(packages_path, gold_path):
    packages = json.loads(Path(packages_path).read_text())
    gold = json.loads(Path(gold_path).read_text())["cases"]
    if list(packages) != list(gold):
        raise ContractError("packages and standard fields name different cases or order")
    for pid, package in packages.items():
        check_package(package, pid)
        check_gold(gold[pid], pid)
        check_pair(package, gold[pid]["case"], pid)
    return packages, gold


def verify_registration(path=REGISTRATION):
    problems = exp014.verify_registration()
    for line in Path(path).read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            target = ROOT / name.strip()
            if not target.exists() or file_hash(target) != digest:
                problems.append(name.strip())
    return problems


def all_outputs(packages, gold, arms):
    return {arm: {pid: run_arm(arm, packages[pid], gold[pid]) for pid in packages} for arm in arms}


def all_cuts(packages, gold, outputs):
    return {arm: {pid: interventions(arm, packages[pid], gold[pid], outputs[arm][pid]) for pid in packages}
            for arm in outputs if arm in READER_ARMS}


def dev():
    packages, gold = load_suite(DEV_PACKAGES, DEV_GOLD)
    sheet = json.loads(DEV_LABELS.read_text())
    outputs = all_outputs(packages, gold, (*ARMS, *MUTANT_ARMS))
    report = score(packages, gold, sheet, outputs, all_cuts(packages, gold, outputs))
    report["chi_phi"] = cost(outputs)
    report["hien_tuong"] = json.loads(DEV_GOLD.read_text())["meta"]["hien_tuong"]
    return report


def preflight():
    packages, gold = load_suite(DEV_PACKAGES, DEV_GOLD)
    check_sheet(json.loads(DEV_LABELS.read_text()), packages, gold)
    return {"environment": exp014.environment(),
            "files": {p.name: file_hash(p) for p in (DEV_PACKAGES, DEV_GOLD, DEV_LABELS)},
            "goi": len(packages), "tin": sum(len(p["tin"]) for p in packages.values()),
            "cung_tin": sum(len(p["cung_tin"]) for p in packages.values()),
            "loi_lien_ket": sum(len(p["loi_lien_ket"]) for p in packages.values()),
            "truy_van": sum(len(p["truy_van"]) for p in packages.values()),
            "khong_gia_tri": sum(undetermined(p, gold[pid], q) for pid, p in packages.items() for q in p["truy_van"]),
            "exp014_registration_problems": exp014.verify_registration()}


# ---- batch (EXP-014 batch machinery, imported unchanged) ------------------------------------------------------------
def batch_units(packages):
    """Quality first (every arm and mutant on every package), then interventions (reader arms), then cost."""
    units = [{"phan": "chat_luong", "method": arm, "case": pid} for arm in (*ARMS, *MUTANT_ARMS) for pid in packages]
    units += [{"phan": "can_thiep", "method": arm, "case": pid} for arm in (Reader.name, *MUTANT_ARMS)
              for pid in packages]
    units += [{"phan": "chi_phi_ca", "method": arm, "case": pid} for arm in ARMS for pid in packages]
    return [u | {"id": f"{n:04d}"} for n, u in enumerate(units, 1)]


def unit_work(packages, gold):
    def work(unit):
        package, entry = packages[unit["case"]], gold[unit["case"]]
        if unit["phan"] == "chat_luong":
            return run_arm(unit["method"], package, entry)
        if unit["phan"] == "can_thiep":
            return interventions(unit["method"], package, entry, run_arm(unit["method"], package, entry))
        runs = [run_arm(unit["method"], package, entry) for _ in range(REPEAT)]
        return {"suy_luan_ns": int(median(sum(r.get("ns") or 0 for r in x["rows"]) for x in runs)),
                "doc_ns": int(median(sum(d["ns"] for d in x["doc"].values()) for x in runs)) if runs[0]["doc"] else 0}
    return work


def evaluate(out_dir, packages_path, packages_sha256, gold_path, gold_sha256, deadline=None):
    problems = verify_registration()
    if problems:
        raise SystemExit(f"registration does not match: {problems}")
    for path, digest in ((packages_path, packages_sha256), (gold_path, gold_sha256)):
        if not digest or file_hash(path) != digest.lower():
            raise SystemExit(f"{path}: hash missing or different from the one given")
    packages, gold = load_suite(packages_path, gold_path)
    deadline = deadline if deadline is not None else time() + DEADLINE_S
    units = batch_units(packages)
    meta = {"experiment": EXPERIMENT, "environment": exp014.environment(), "cases": str(packages_path),
            "cases_sha256": file_hash(packages_path), "gold": str(gold_path), "gold_sha256": file_hash(gold_path),
            "registration_sha256": file_hash(REGISTRATION), "repeat": REPEAT}
    status = exp014.run_batch(out_dir, units, unit_work(packages, gold), deadline, meta)
    _, state = exp014.load_run(out_dir)
    return {"out": str(out_dir), "trang_thai": status["trang_thai"], "state": state}


def load_cuts(out_dir):
    """Intervention units saved in a batch folder: {arm: {pid: payload}}; a failed unit is kept as {"loi": reason}."""
    batch = json.loads((out_dir / "batch.json").read_text())
    cuts = {}
    for unit in batch["units"]:
        if unit["phan"] != "can_thiep":
            continue
        kind, payload = exp014.read_unit(out_dir, unit)
        if kind == "ket_qua":
            cuts.setdefault(unit["method"], {})[unit["case"]] = payload
    return cuts


def labels(sheet_path, sheet_sha256, answers, partial):
    """Score a batch folder: read only. Interventions come from the batch's own units (inside its deadline); nothing
    is computed here, so a unit cut by the deadline shows up as `thieu_can_thiep`, never as a late result."""
    if file_hash(sheet_path) != sheet_sha256.lower():
        raise SystemExit("sheet hash does not match the sealed value")
    batch = json.loads((answers / "batch.json").read_text())
    for key, path in (("cases_sha256", batch["cases"]), ("gold_sha256", batch["gold"])):
        if file_hash(path) != batch[key]:
            raise SystemExit(f"{path} changed since the batch")
    packages, gold = load_suite(batch["cases"], batch["gold"])
    outputs, state = exp014.load_run(answers)
    if not state["chat_luong_du"] and not partial:
        raise SystemExit("batch gate: quality outputs are incomplete; score only with --partial; nothing is rerun")
    result = score(packages, gold, json.loads(Path(sheet_path).read_text()), outputs, load_cuts(answers), sealed=True)
    phases = state["theo_phan"]
    result |= {"lo": state, "sheet_sha256": file_hash(sheet_path),
               "can_thiep_du": phases.get("can_thiep", {}).get("ket_qua") == phases.get("can_thiep", {}).get("du_kien"),
               "gate": "partial" if partial else "batch"}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("dev")
    sub.add_parser("preflight")
    ev = sub.add_parser("evaluate")
    ev.add_argument("--out", type=Path,
                    default=ROOT / ".local/exp015" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S"))
    for name in ("packages", "gold"):
        ev.add_argument(f"--{name}", type=Path, required=True)
        ev.add_argument(f"--{name}-sha256", required=True)
    ev.add_argument("--deadline-epoch", type=float)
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
                          options.deadline_epoch)
    else:
        result = labels(options.sheet, options.sheet_sha256, options.answers, options.partial)
    print(json.dumps(result, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
