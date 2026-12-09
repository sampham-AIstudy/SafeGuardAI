"""EXP-015 harness: does reading the text instead of receiving the standard fields change what EXP-014 says?

Arms (every arm answers the same queries, at the same times, with the same access events and ledger):
  truong_chuan   the standard fields (an EXP-014 case) -> EXP-014 `sinh_mo` (pinned, not modified)
  doc_van_ban    the text package -> local rule reader -> EXP-014 case -> the same `sinh_mo`; a query at or after a
                 version or link the reader could not settle is withheld with a check naming it (the gate; a gate in
                 a conversation whose access is revoked at the query time does not count, as EXP-014 ignores it).
                 A gate that is only a conflict between values the text gives is tried under each value (at most
                 MAX_READINGS) and the answers joined by `combine`: what holds under every reading
  giu_loi        always withhold (EXP-014 `giu_loi`) on the same queries: the floor
  reader mutants (vai_theo_vi_tri, bo_qua_phu_dinh, khong_cong, doan_ma_tu_so) -> `sinh_mo`: deliberate reading
                 errors, to see that the scoring catches each kind

Every row is scored against the label (claim and check): dung, vuot (says more than the label: overclaim), mat_loi
(says less: a correct statement lost), sai_kiem (right claim, wrong check). A row of a reader arm that is not right is
attributed with the intermediate outputs: to reading (`doc`: the fields read differ from the standard fields, or a gate
closed) or to inference (`suy_luan`: the standard-field arm gives the same wrong answer), and each differing document is
put back alone from the standard fields to see which reading error changed the answer.

Modes
  dev        dev packages (EXP-014 dev cases as text, plus hand-written texts) scored against the dev labels
  preflight  validate the dev files and print hashes; runs no method
  evaluate   a batch on a package/standard-field suite under the shared deadline; needs the pinned registration and
             the hashes of both files; writes intermediate reading, answers and cost (no labels needed or read)
  labels     score a sealed label sheet against a batch folder (read only; nothing is rerun)
No model, no network, no service. CPU and standard library only.
"""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns, time

from experiments.exp013.contract import ContractError
from experiments.exp013.engine import ENTAILS
from experiments.exp013.run import _keys, check_claim, claim_score
from experiments.exp014 import run as exp014
from experiments.exp014.baselines import Withhold
from experiments.exp014.contract import check_case
from experiments.exp014.engine import Generate, empty_claim
from experiments.exp015.package import check_gold, check_package, check_pair, reader_input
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


# ---- from what was read to an EXP-014 case ---------------------------------------------------------------------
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


def build_case(package, reading, drops=False, gold_raw=None, repair=()):
    """(raw case or None, gates, dropped). `repair`: ids whose standard document (or link) replaces what was read
    (diagnosis only). A gated version or link is never given to EXP-014: drops=False closes the gate at its time,
    drops=True (a mutant) leaves it out silently. A document keeps only its versions before its first gated one."""
    so = package["so"]
    gates, dropped, docs = [], [], {}
    gold_docs = {d["doc_id"]: d for d in gold_raw["documents"]} if gold_raw else {}
    by_doc = {}
    for v in reading["tin"]:
        by_doc.setdefault(v["tin_id"], []).append(v)
    for tid, versions in by_doc.items():
        if tid in repair:
            docs[tid] = deepcopy(gold_docs[tid])
            continue
        kinds = {v["loai_tin"]["gia_tri"] for v in versions if v["loai_tin"]["trang_thai"] == "doc_duoc"} - {"rut_lai"}
        kind = kinds.pop() if len(kinds) == 1 else None
        rows = []
        for v in versions:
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
                break
            rows.append({"version": v["phien_ban"], "known_at": v["known_at"]} | row)
        if rows:
            doc = {"doc_id": tid, "kind": kind, "access": versions[0]["kenh"], "versions": rows}
            if kind == "confirmation":
                doc["source"] = versions[0]["nguoi_gui"]
            docs[tid] = doc
    links = []
    gold_links = {lk["link_id"]: lk for lk in gold_raw["links"]} if gold_raw else {}
    for row in package["cung_tin"]:
        links.append({"link_id": row["link_id"], "loai": "cung_khoan", "docs": list(row["tin"]), "access": row["kenh"],
                      "known_at": row["known_at"]})
    for r in reading["loi_lien_ket"]:
        if r["link_id"] in repair:
            links.append(deepcopy(gold_links[r["link_id"]]))
        elif r["cong"] or r.get("bo"):
            (dropped if drops or r.get("bo") else gates).append(
                {"id": r["link_id"], "phien_ban": None, "known_at": r["known_at"], "kenh": r["kenh"],
                 "ly_do": r["cong"] or ["bo"]})
        else:
            links.append({"link_id": r["link_id"], "loai": r["loai"]["gia_tri"], "docs": list(r["tin"]),
                          "access": r["kenh"], "known_at": r["known_at"]})
    links = [lk for lk in links if all(d in docs and docs[d]["kind"] != "bao_phu" for d in lk["docs"])]
    queries = [q for q in package["truy_van"] if q["request"] in docs and docs[q["request"]]["kind"] == "request"
               and any(v["known_at"] <= q["at"] for v in docs[q["request"]]["versions"])]
    raw = {"purpose": "exp015", "items": deepcopy(so["items"]), "sources": deepcopy(so["sources"]),
           "documents": list(docs.values()), "links": links, "access": deepcopy(package["quyen"]), "queries": queries}
    return (raw if queries else None), gates, dropped


def revoked(access, at):
    """Grants revoked at `at` (same rule as the EXP-014 engine: events in order, the last one known wins)."""
    out = set()
    for row in access:
        if row["known_at"] <= at:
            (out.add if row["op"] == "revoke" else out.discard)(row["grant"])
    return out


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


BRANCH_FIELDS = ("dest", "ref", "so_tien", "ben", "ngay")
MAX_READINGS = 8           # most readings tried for one query; above it the gate closes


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


def with_choice(reading, choice):
    """A copy of the reading where each chosen (message, version) field takes one of its candidate values."""
    new = deepcopy(reading)
    for v in new["tin"]:
        for name, val in choice.get((v["tin_id"], v["phien_ban"]), {}).items():
            v["truong"][name] = {"trang_thai": "doc_duoc", "gia_tri": val, "luat": "nhanh_doc", "bang_chung": []}
            v["cong"] = [r for r in v["cong"] if r != f"{name}:mau_thuan"]
    return new


def readings_of(options):
    combos = [{}]
    for key, fields in options.items():
        for name, cand in fields.items():
            combos = [c | {key: c.get(key, {}) | {name: x}} for c in combos for x in cand]
    return combos


def answer_from_reading(package, reading, drops, gold_raw=None, repair=(), branch=True):
    raw, gates, dropped = build_case(package, reading, drops, gold_raw, repair)
    case = check_case(raw, "doc") if raw else None
    kept = {q["query_id"] for q in raw["queries"]} if raw else set()
    rows = []
    for query in package["truy_van"]:
        # A gate counts only when its message (or link) is known and its conversation is still accessible at the
        # query time: EXP-014 does not use a revoked grant, so an unreadable message there cannot change the answer.
        gone = revoked(package["quyen"], query["at"])
        hit = [g for g in gates if g["known_at"] <= query["at"] and g["kenh"] not in gone]
        options = {(g["id"], g["phien_ban"]): branchable(g, reading) for g in hit} if branch else {}
        combos = readings_of(options) if hit and branch and all(options.values()) else []
        if hit and combos and len(combos) <= MAX_READINGS:
            answers = []
            for choice in combos:
                sub, _ = answer_from_reading(package, with_choice(reading, choice), drops, gold_raw, repair, False)
                answers.append(next(r for r in sub if r["query_id"] == query["query_id"]))
            if all(a["cong"] is None for a in answers):
                row = combine(answers, [gate_id(g) for g in hit], query["request"])
                rows.append({"query_id": query["query_id"], **row, "tap_gan": None, "cong": None,
                             "nhanh_doc": {"so_cach_doc": len(combos), "phien_ban": [gate_id(g) for g in hit]},
                             "ns": sum(a.get("ns") or 0 for a in answers)})
                continue
        if hit or query["query_id"] not in kept:
            reasons = hit or [{"id": query["request"], "phien_ban": None, "known_at": query["at"],
                               "kenh": None, "ly_do": ["yeu_cau:khong_dung_duoc"]}]
            rows.append(gate_row(query, [gate_id(g) for g in reasons], reasons))
        else:
            rows.append(public(timed(Generate, case, query)))
    return rows, {"cong": gates, "bo": dropped, "case": raw}


def run_arm(arm, package, gold_entry):
    """One arm on one package: {"rows": [...], "doc": intermediate reading or None, "dung": built case or None}."""
    if arm in (STANDARD, CONTROL):
        case = check_case(gold_entry["case"], arm)
        cls = Generate if arm == STANDARD else Withhold
        return {"rows": [public(timed(cls, case, q)) for q in case["queries"]], "doc": None, "dung": None}
    reader = READER_ARMS[arm]()
    start = perf_counter_ns()
    reading = reader.read(reader_input(package), so=package["so"] if reader.uses_ledger else None)
    reading["ns"] = perf_counter_ns() - start
    rows, built = answer_from_reading(package, reading, reader.drops)
    return {"rows": rows, "doc": reading, "dung": built}


# ---- scoring -----------------------------------------------------------------------------------------------------
def check_sheet(sheet, packages):
    _keys(sheet, {"experiment", "labeller", "sealed_before_outputs", "cases"}, "sheet")
    if sheet["experiment"] != EXPERIMENT:
        raise ContractError(f"sheet is for {sheet['experiment']!r}, not {EXPERIMENT}")
    if list(sheet["cases"]) != list(packages):
        raise ContractError("sheet cases differ from the packages or their order")
    for pid, rows in sheet["cases"].items():
        if [r.get("query_id") for r in rows] != [q["query_id"] for q in packages[pid]["truy_van"]]:
            raise ContractError(f"{pid}: query ids differ from the package queries or their order")
        for row, query in zip(rows, packages[pid]["truy_van"], strict=True):
            _keys(row, {"query_id", "claim", "check"}, f"{pid}.{row['query_id']}")
            check_claim(row["claim"], f"{pid}.{row['query_id']}.claim")
            exp014.check_check(row["check"], f"{pid}.{row['query_id']}.check")
            if row["claim"]["yeu_cau"] != query["request"]:
                raise ContractError(f"{pid}.{row['query_id']}: the claim names another request")


def undetermined(gold_entry, query):
    """True when the query sees a message version whose text is left undetermined on purpose (`khong_gia_tri`):
    the row is scored in its own group, and the standard-field arm does not apply to it."""
    known = {(d["doc_id"], v["version"]): v["known_at"] for d in gold_entry["case"]["documents"] for v in d["versions"]}
    return any(known[(g["tin"], g["phien_ban"])] <= query["at"] for g in gold_entry["khong_gia_tri"])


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


def reading_diff(reading, gold_entry, built):
    """Per version and link: fields read vs standard fields. Kinds: dung (same, null included), sai (two different
    values), bia (a value where the standard is null: invented), mat (no value where the standard has one), and per
    version: cong (gate closed), cong_dung / bo_qua_cong for versions the text leaves undetermined on purpose."""
    std = field_values(gold_entry["case"])
    expected = {(g["tin"], g["phien_ban"]) for g in gold_entry["khong_gia_tri"]}
    closed = {(g["id"], g["phien_ban"]) for g in built["cong"] + built["bo"]}
    kinds = {d["doc_id"]: d["kind"] for d in gold_entry["case"]["documents"]}
    rows = []
    for v in reading["tin"]:
        key = (v["tin_id"], v["phien_ban"])
        base = {"tin": v["tin_id"], "phien_ban": v["phien_ban"], "known_at": v["known_at"]}
        gated = any(c[0] == key[0] and (c[1] is None or c[1] <= key[1]) for c in closed)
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
                                "ly_do": [g["ly_do"] for g in built["cong"] + built["bo"] if g["id"] == key[0]]})
    gold_links = {lk["link_id"]: lk for lk in gold_entry["case"]["links"]}
    for r in reading["loi_lien_ket"]:
        want = gold_links[r["link_id"]]["loai"]
        got = r["loai"]["gia_tri"]
        rows.append({"tin": r["link_id"], "phien_ban": None, "known_at": r["known_at"], "truong": "loai_lien_ket",
                     "loai": "dung" if got == want else ("mat" if got is None else "sai"), "doc": got, "chuan": want})
    return rows


def wrong(diff, at):
    return [d for d in diff if d["known_at"] <= at and d["loai"] not in ("dung", "cong_dung")]


def attribute(pid, package, gold_entry, query, got, want, std_row, diff, reading, drops, result, group):
    """quy_cho: khong (right), doc (reading), suy_luan (the standard-field arm gives the same wrong answer),
    doc_va_suy_luan (both wrong, differently), khong_quy_duoc (wrong, no reading difference, standard arm right)."""
    bad = wrong(diff, query["at"])
    if result["ket_qua"] == "dung":
        return {"quy_cho": "khong", "doc_lech_vo_hai": bool(bad)}
    std_ok = std_row is not None and outcome(std_row, want)["ket_qua"] == "dung"
    same_as_std = std_row is not None and (got["claim"], got["check"]) == (std_row["claim"], std_row["check"])
    if group:
        who = "doc"
    elif std_row is not None and not std_ok:
        who = "suy_luan" if same_as_std else "doc_va_suy_luan"
    else:
        who = "doc" if bad else "khong_quy_duoc"
    out = {"quy_cho": who, "cong": got["cong"] is not None, "lech": bad}
    if who in ("doc", "doc_va_suy_luan") and bad and not group:
        fixes = []
        for ident in sorted({d["tin"] for d in bad}):
            rows, _ = answer_from_reading(package, reading, drops, gold_entry["case"], repair={ident})
            row = next(r for r in rows if r["query_id"] == query["query_id"])
            if outcome(row, want)["ket_qua"] == "dung":
                fixes.append(ident)
        out["sua_mot_la_dung"] = fixes
    return out


def score(packages, gold, sheet, outputs):
    """outputs: {arm: {pid: {"rows", "doc", "dung"}}}; arms or packages may be missing (counted as not scored)."""
    check_sheet(sheet, packages)
    report = {"arms": {}, "rows": {}, "doc": {}, "mau_so": {}}
    gate_rows = sum(undetermined(gold[pid], q) for pid, p in packages.items() for q in p["truy_van"])
    total = sum(len(rows) for rows in sheet["cases"].values())
    report["mau_so"] = {"truy_van": total, "khong_gia_tri": gate_rows, "xac_dinh": total - gate_rows,
                        "goi": len(packages)}
    for arm in (*ARMS, *MUTANT_ARMS):
        tally = {"cham": 0, "du_kien": total, "ket_qua": {k: 0 for k in ("dung", "vuot", "mat_loi", "sai_kiem")},
                 "xac_dinh": {k: 0 for k in ("dung", "vuot", "mat_loi", "sai_kiem")},
                 "khong_gia_tri": {k: 0 for k in ("dung", "vuot", "mat_loi", "sai_kiem")},
                 "cap_vuot": 0, "cap_thieu": 0, "cap_yeu_hon": 0, "check_exact": 0, "unneeded_check": 0,
                 "missed_check": 0, "quy_cho": {}, "cong": 0, "doc_lech_vo_hai": 0, "khong_ap_dung": 0,
                 "nhanh_doc": 0}
        details, field_tally = [], {}
        for pid, package in packages.items():
            out = outputs.get(arm, {}).get(pid)
            if out is None or not isinstance(out, dict) or "rows" not in out:
                continue
            std = outputs.get(STANDARD, {}).get(pid)
            diff = reading_diff(out["doc"], gold[pid], out["dung"]) if out["doc"] else []
            if out["doc"] and arm in READER_ARMS:
                report["doc"].setdefault(arm, {})[pid] = diff
                for d in diff:
                    field_tally.setdefault(d["truong"], {}).setdefault(d["loai"], 0)
                    field_tally[d["truong"]][d["loai"]] += 1
            for i, (query, got, want) in enumerate(zip(package["truy_van"], out["rows"], sheet["cases"][pid],
                                                       strict=True)):
                group = undetermined(gold[pid], query)
                if arm == STANDARD and group:
                    # the text was written to leave this version undetermined; the standard fields are not its reading
                    tally["khong_ap_dung"] += 1
                    continue
                result = outcome(got, want)
                tally["cham"] += 1
                tally["ket_qua"][result["ket_qua"]] += 1
                tally["khong_gia_tri" if group else "xac_dinh"][result["ket_qua"]] += 1
                for key in ("cap_vuot", "cap_thieu", "cap_yeu_hon"):
                    tally[key] += result["claim"][key]
                for key in ("check", "unneeded_check", "missed_check"):
                    tally["check_exact" if key == "check" else key] += result[key]
                tally["cong"] += got.get("cong") is not None
                tally["nhanh_doc"] += "nhanh_doc" in got
                row = {"goi": pid, "query_id": query["query_id"], "khong_gia_tri": group} | result
                if arm in READER_ARMS:
                    std_row = std["rows"][i] if std else None
                    if group:
                        std_row = None
                    who = attribute(pid, package, gold[pid], query, got, want, std_row, diff, out["doc"],
                                    READER_ARMS[arm].drops, result, group)
                    row |= who
                    tally["quy_cho"][who["quy_cho"]] = tally["quy_cho"].get(who["quy_cho"], 0) + 1
                    tally["doc_lech_vo_hai"] += who.get("doc_lech_vo_hai", False)
                if result["ket_qua"] != "dung":
                    details.append(row | {"got": {k: got.get(k) for k in ("claim", "check", "cong", "nhanh_doc")},
                                          "want": {k: want[k] for k in ("claim", "check")}})
        tally["chua_cham"] = total - tally["cham"] - tally["khong_ap_dung"]
        if field_tally:
            tally["truong"] = field_tally
        report["arms"][arm] = tally
        report["rows"][arm] = details
    base = {(r["goi"], r["query_id"]) for r in report["rows"].get(Reader.name, [])}
    for arm in MUTANT_ARMS:
        extra = [r for r in report["rows"][arm] if (r["goi"], r["query_id"]) not in base]
        report["arms"][arm]["phat_hien"] = bool(extra)
        report["arms"][arm]["dong_sai_them"] = len(extra)
    return report


def cost(outputs):
    out = {}
    for arm, by in outputs.items():
        rows = [r for o in by.values() for r in o["rows"]]
        out[arm] = {"suy_luan_ns": sum(r.get("ns") or 0 for r in rows),
                    "doc_ns": sum(o["doc"]["ns"] for o in by.values() if o["doc"]),
                    "tin": sum(len(o["doc"]["tin"]) for o in by.values() if o["doc"])}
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


def dev():
    packages, gold = load_suite(DEV_PACKAGES, DEV_GOLD)
    sheet = json.loads(DEV_LABELS.read_text())
    outputs = all_outputs(packages, gold, (*ARMS, *MUTANT_ARMS))
    report = score(packages, gold, sheet, outputs)
    report["chi_phi"] = cost(outputs)
    report["hien_tuong"] = json.loads(DEV_GOLD.read_text())["meta"]["hien_tuong"]
    return report


def preflight():
    packages, gold = load_suite(DEV_PACKAGES, DEV_GOLD)
    check_sheet(json.loads(DEV_LABELS.read_text()), packages)
    return {"environment": exp014.environment(),
            "files": {p.name: file_hash(p) for p in (DEV_PACKAGES, DEV_GOLD, DEV_LABELS)},
            "goi": len(packages), "tin": sum(len(p["tin"]) for p in packages.values()),
            "loi_lien_ket": sum(len(p["loi_lien_ket"]) for p in packages.values()),
            "truy_van": sum(len(p["truy_van"]) for p in packages.values()),
            "exp014_registration_problems": exp014.verify_registration()}


# ---- batch (EXP-014 batch machinery, imported unchanged) ------------------------------------------------------------
def batch_units(packages):
    units = [{"phan": "chat_luong", "method": arm, "case": pid} for arm in (*ARMS, *MUTANT_ARMS) for pid in packages]
    units += [{"phan": "chi_phi_ca", "method": arm, "case": pid} for arm in ARMS for pid in packages]
    return [u | {"id": f"{n:04d}"} for n, u in enumerate(units, 1)]


def unit_work(packages, gold):
    def work(unit):
        if unit["phan"] == "chat_luong":
            return run_arm(unit["method"], packages[unit["case"]], gold[unit["case"]])
        runs = [run_arm(unit["method"], packages[unit["case"]], gold[unit["case"]]) for _ in range(REPEAT)]
        return {"suy_luan_ns": int(median(sum(r.get("ns") or 0 for r in x["rows"]) for x in runs)),
                "doc_ns": int(median(x["doc"]["ns"] for x in runs)) if runs[0]["doc"] else 0}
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
        if file_hash(options.sheet) != options.sheet_sha256.lower():
            raise SystemExit("sheet hash does not match the sealed value")
        batch = json.loads((options.answers / "batch.json").read_text())
        for key, path in (("cases_sha256", batch["cases"]), ("gold_sha256", batch["gold"])):
            if file_hash(path) != batch[key]:
                raise SystemExit(f"{path} changed since the batch")
        packages, gold = load_suite(batch["cases"], batch["gold"])
        outputs, state = exp014.load_run(options.answers)
        if not state["chat_luong_du"] and not options.partial:
            raise SystemExit("batch gate: quality outputs are incomplete; score only with --partial; nothing is rerun")
        result = score(packages, gold, json.loads(options.sheet.read_text()), outputs)
        result |= {"lo": state, "sheet_sha256": file_hash(options.sheet),
                   "gate": "partial" if options.partial else "batch"}
    print(json.dumps(result, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
