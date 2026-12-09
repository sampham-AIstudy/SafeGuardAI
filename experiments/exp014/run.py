"""EXP-014 harness: forming the assignment set from observations, against key-only linking and an always-withhold control.

Modes
  dev         dev cases (scored against the author's dev expectations) and dev-seed synthetic cases
  preflight   validate the registered inputs and print their hashes and fingerprints; runs no method on them
  evaluate    the registered batch (evaluation cases + registered synthetic cases); needs the pinned registration
  template    empty hand-label sheet for the evaluation cases (Reviewer fills it before seeing any output)
  labels      score a sealed hand-label sheet against the answers written by `evaluate`; every registered query must
              be labelled (none skipped) unless --partial; --sheet-sha256 checks the seal

The claim and check of each query are derived by the EXP-013 mechanism (`experiments/exp013/engine.py`, pinned in this
experiment's registration and not modified), through `engine.PerVersion`, which pairs each request version only with
the assignments formed from that version's own observation. Labels and outputs are locked to their query: the request,
its versions in scope, the documents known at the query time, the items valid then and the constraint ids of the case. No model, no network. CPU and standard library only.
"""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import random
from statistics import median
import sys
from time import perf_counter_ns
import tracemalloc

from experiments.exp013.run import _keys, _strs, check_claim, check_issues, claim_score, export_leaks
from experiments.exp014.baselines import KeyOnly, KeyOnlyUnassigned, Withhold
from experiments.exp014.contract import NAMED_PREFIX, ContractError, check_case, forbidden_keys
from experiments.exp014.engine import (FIELDS, Closed, Generate, Limited, anon, canonical, is_anon,
                                       overall_status)
from experiments.exp014.mutants import MUTANTS

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
DEV_CASES = HERE / "dev_cases.json"
DEV_EXPECTED = HERE / "dev_expected.json"
EVAL_CASES = HERE / "cases.json"
REGISTRATION = ROOT / "docs/experiments/EXP-014-assignment-coverage/registration.sha256"
EXPERIMENT = "EXP-014"
METHODS = (Generate, Closed, Limited, KeyOnly, KeyOnlyUnassigned, Withhold)
REFERENCE = Generate.name
EVAL_SEEDS = (14011, 14012, 14013)
EVAL_SIZES = (1, 2, 3, 4, 5)
DEV_SEED, DEV_SIZES = 7, (1, 2, 3)
REPEAT = 5
STATUSES = ("xet_het", "mau_thuan", "gioi_han")
CHECK_KINDS = {"phan_biet", "gan", "can_cu", "dich", "xung_dot", "quyen", "kiem_lai", "mau_thuan", "gioi_han"}


# ---- inputs ----------------------------------------------------------------------------------------------------
def load_cases(path):
    raw = json.loads(Path(path).read_text())
    return {name: check_case(case, name) for name, case in raw.items()}


def fingerprint(obj):
    return sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=list).encode()).hexdigest()


def obs(ref=None, so_tien=None, ben=None, ngay=None):
    return {"ref": ref, "so_tien": so_tien, "ben": ben, "ngay": ngay}


def synthetic_case(seed, k):
    """A random but reproducible case: three ledger items, a request, one keyed confirmation per item, k photos without
    a key and with partial observations, and random coverage and links. Facts only; nothing in it says what is true."""
    rng = random.Random(seed * 1000 + k)
    pool = ["SX-01", "SX-02", "SX-03", "SX-04"]
    items = [{"item": f"I{i}", "known_at": 1, "so_tien": a, "ben": "NB"} for i, a in enumerate((500, 500, 700))]
    keyed = rng.random() < 0.5
    request = {"doc_id": "R", "kind": "request", "access": "g0", "versions": [
        {"version": 1, "known_at": 10, "dest": rng.choice(pool),
         "obs": obs(ref=rng.choice(["I0", "I1"]) if keyed else None, so_tien=rng.choice([500, None]),
                    ben=rng.choice(["NB", None]), ngay=rng.choice([100, 200]))}]}
    docs = [request]
    for i in range(3):
        docs.append({"doc_id": f"C{i}", "kind": "confirmation", "access": "g1", "source": "S", "versions": [
            {"version": 1, "known_at": 5, "dests": sorted(rng.sample(pool, rng.choice([1, 2]))),
             "exhaustive": rng.random() < 0.6, "valid": [0, None], "obs": obs(ref=f"I{i}")}]})
    for j in range(k):
        docs.append({"doc_id": f"P{j}", "kind": "confirmation", "access": rng.choice(["g1", "g2"]), "source": "S",
                     "versions": [{"version": 1, "known_at": 6 + j % 3, "dests": [rng.choice(pool)],
                                   "exhaustive": rng.random() < 0.5, "valid": [0, None],
                                   "obs": obs(so_tien=rng.choice([500, 700, None]), ben=rng.choice(["NB", None]),
                                              ngay=rng.choice([100, 200, None]))}]})
    if rng.random() < 0.5:
        docs.append({"doc_id": "BP", "kind": "bao_phu", "access": "g3", "versions": [
            {"version": 1, "known_at": 8, "ben": "NB", "ngay": [50, 150], "items": ["I0", "I1", "I2"]}]})
    links = []
    open_docs = ["R"] + [f"P{j}" for j in range(k)]
    for n in range(rng.choice([0, 1, 2])):
        a, b = rng.sample(open_docs + ["C0"], 2)
        links.append({"link_id": f"L{n}", "loai": rng.choice(["cung_khoan", "khac_khoan"]), "docs": [a, b],
                      "access": "g4", "known_at": 9})
    access = [{"known_at": 14, "grant": "g2", "op": "revoke"}] if rng.random() < 0.5 else []
    case = {"purpose": f"synthetic seed={seed} k={k}", "items": items,
            "sources": {"S": [{"items": ["I0", "I1", "I2"], "valid": [0, None]}]}, "documents": docs, "links": links,
            "access": access, "queries": [{"query_id": "neo", "at": 16, "request": "R", "anchored": True},
                                          {"query_id": "khong_neo", "at": 16, "request": "R", "anchored": False}]}
    return check_case(case, case["purpose"])


# ---- running -----------------------------------------------------------------------------------------------------
def public(answer):
    return {k: answer[k] for k in ("query_id", "tap_gan", "claim", "check")}


def run_method(cls, case, repeat=1, detail=False):
    rows = []
    for query in case["queries"]:
        times = []
        for _ in range(repeat):
            start = perf_counter_ns()
            answer = cls().answer(case, query, detail=detail)
            times.append(perf_counter_ns() - start)
        answer["stats"]["ns"] = int(median(times))
        rows.append(answer)
    return rows


def peak_memory(cls, case):
    tracemalloc.start()
    try:
        for query in case["queries"]:
            cls().answer(case, query)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def answers_for(cases, classes, repeat=1):
    return {cls.name: {name: run_method(cls, case, repeat=repeat) for name, case in cases.items()} for cls in classes}


def derived_view(case, query):
    """EXP-013 view of a query with no assignment; used by the export leak check."""
    gen = Generate()
    return gen.derived_case(case, query, gen.variables(case, query["at"]), {})


def words_on(case, query, theo_ban):
    """What the pinned EXP-013 step says on the given per-version sets (each version with its own set)."""
    gen = Generate()
    tap = {"bien": gen.variables(case, query["at"]),
           "theo_ban": [{"phien_ban": e["phien_ban"], "cach_gan": e["cach_gan"]} for e in theo_ban]}
    inner = gen.words(case, query, tap)
    return {"claim": inner["claim"], "check": inner["check"]}


# ---- what a row may name: locked to the case, the query time, the request and its versions ------------------------
def scope(case, query):
    gen, at = Generate(), query["at"]
    variables = gen.variables(case, at)
    ledger = set(gen.known_items(case, at))
    request = case["documents"][query["request"]]
    known = [v for v in request["versions"] if v["known_at"] <= at]
    versions = [v["version"] for v in gen.scope_versions(case, query)]
    keys = {v["obs"]["ref"] for doc in case["documents"].values() if doc["kind"] != "bao_phu"
            for v in doc["versions"] if v["known_at"] <= at and not v.get("retracted") and v["obs"]["ref"]}
    ids = set()
    for d in variables:
        tags = [f"{d}@{v}" for v in versions] if d == query["request"] else [d]
        ids |= {f"{f}:{t}" for f in ("khoa", *FIELDS) for t in tags}
    ids |= {f"bao_phu:{d}" for d, doc in case["documents"].items() if doc["kind"] == "bao_phu"}
    ids |= {f"{link['loai']}:{link['link_id']}" for link in case["links"]}
    return {"request": query["request"], "at": at, "variables": variables, "versions": versions,
            "dests": {v["version"]: v["dest"] for v in known}, "ledger": ledger,
            "named": {NAMED_PREFIX + k for k in keys if k not in ledger}, "ids": ids,
            "version_var": f"{query['request']}#phien_ban"}


def check_options(options, where, sc):
    if not isinstance(options, list):
        raise ContractError(f"{where}: must be a list of options")
    for o in options:
        if not isinstance(o, dict) or set(o) != set(sc["variables"]):
            raise ContractError(f"{where}: every option assigns exactly the documents known at the query time "
                                f"{sc['variables']}")
        unnamed = 0
        for d in sc["variables"]:
            x = o[d]
            if not isinstance(x, str):
                raise ContractError(f"{where}: item tokens are strings")
            if is_anon(x):
                if x == anon(unnamed + 1):
                    unnamed += 1
                elif x not in {anon(n) for n in range(1, unnamed + 1)}:
                    raise ContractError(f"{where}: unnamed outside items must be numbered by first appearance in "
                                        f"variable order (got {x!r} at {d})")
            elif x not in sc["ledger"] and x not in sc["named"]:
                raise ContractError(f"{where}: {x!r} is neither a ledger item known at {sc['at']} nor a key read "
                                    "by then")
    if options != canonical(options):
        raise ContractError(f"{where}: options must be sorted, each sorted, without duplicates")


def check_tap(tap, where, sc, label=False):
    _keys(tap, {"trang_thai", "theo_ban"} | (set() if label else {"bien"}), where)
    if not label and tap["bien"] != sc["variables"]:
        raise ContractError(f"{where}.bien: must be the documents known at the query time {sc['variables']}")
    entries = tap["theo_ban"]
    if not isinstance(entries, list) or [e.get("phien_ban") if isinstance(e, dict) else None
                                         for e in entries] != sc["versions"]:
        raise ContractError(f"{where}.theo_ban: one entry per request version in scope {sc['versions']}, in order")
    allowed = ("xet_het", "mau_thuan") if label else STATUSES
    for e in entries:
        w = f"{where}.theo_ban[{e['phien_ban']}]"
        _keys(e, {"phien_ban", "trang_thai", "cach_gan", "mau_thuan"}, w)
        if e["trang_thai"] not in allowed:
            raise ContractError(f"{w}.trang_thai: must be one of {allowed}")
        check_options(e["cach_gan"], f"{w}.cach_gan", sc)
        _strs(e["mau_thuan"], f"{w}.mau_thuan")
        if not set(e["mau_thuan"]) <= sc["ids"]:
            raise ContractError(f"{w}.mau_thuan: unknown constraint ids {sorted(set(e['mau_thuan']) - sc['ids'])}")
        if e["trang_thai"] == "xet_het" and (not e["cach_gan"] or e["mau_thuan"]):
            raise ContractError(f"{w}: xet_het needs at least one assignment and no conflict")
        if e["trang_thai"] == "mau_thuan" and (e["cach_gan"] or not e["mau_thuan"]):
            raise ContractError(f"{w}: mau_thuan needs a conflict and no assignment")
        if e["trang_thai"] == "gioi_han" and (e["cach_gan"] or e["mau_thuan"]):
            raise ContractError(f"{w}: gioi_han reports neither assignments nor a conflict")
    if tap["trang_thai"] != overall_status(entries):
        raise ContractError(f"{where}.trang_thai: must be {overall_status(entries)!r} given the versions")


def check_key(entry):
    if entry["loai"] == "phan_biet":
        return entry["loai"], tuple(tuple(a) for a in entry["lua_chon"])
    return entry["loai"], tuple(entry["muc"])


def check_check(check, where):
    if not isinstance(check, list):
        raise ContractError(f"{where}: must be a list")
    for entry in check:
        if not isinstance(entry, dict) or entry.get("loai") not in CHECK_KINDS:
            raise ContractError(f"{where}: unknown check entry {entry!r}")
        if entry["loai"] == "phan_biet":
            _keys(entry, {"loai", "lua_chon"}, where)
            if not isinstance(entry["lua_chon"], list) or not entry["lua_chon"]:
                raise ContractError(f"{where}: lua_chon must be a non-empty list of alternatives")
            for alt in entry["lua_chon"]:
                _strs(alt, f"{where}.lua_chon")
                if not alt:
                    raise ContractError(f"{where}: empty alternative")
            alts = [tuple(a) for a in entry["lua_chon"]]
            if alts != sorted(set(alts)):
                raise ContractError(f"{where}: alternatives must be sorted and unique")
        else:
            _keys(entry, {"loai", "muc"}, where)
            _strs(entry["muc"], f"{where}.muc")
    keys = [check_key(e) for e in check]
    if keys != sorted(set(keys)):
        raise ContractError(f"{where}: check entries must be sorted and unique")


def check_claim_locked(claim, where, sc):
    check_claim(claim, where)
    if claim["yeu_cau"] != sc["request"]:
        raise ContractError(f"{where}.yeu_cau: must be the queried request {sc['request']!r}")
    for item in claim["menh_de_theo_ban"]:
        v = item["phien_ban"]
        if v not in sc["versions"] or item["dich"] != sc["dests"][v]:
            raise ContractError(f"{where}: ({v}, {item['dich']}) is not a request version in scope with its code")


def check_check_locked(check, where, sc):
    check_check(check, where)
    request, variables = [sc["request"]], set(sc["variables"])
    for entry in check:
        kind = entry["loai"]
        if kind == "phan_biet":
            names = {x for alt in entry["lua_chon"] for x in alt}
            ok = names <= variables | {sc["version_var"]}
        elif kind in ("kiem_lai", "can_cu", "dich", "quyen"):
            ok = entry["muc"] == request
        elif kind in ("gan", "xung_dot"):
            ok = set(entry["muc"]) <= variables
        elif kind == "mau_thuan":
            ok = bool(entry["muc"]) and set(entry["muc"]) <= sc["ids"]
        else:
            ok = entry["muc"] == sc["variables"]
        if not ok:
            raise ContractError(f"{where}: {kind} entry names something outside this query {entry!r}")


ANSWER_ROW = {"query_id", "at", "tap_gan", "claim", "check", "issues", "diagnostics", "stats"}
LABEL_ROW = {"query_id", "labelled", "tap_gan", "claim", "check"}
NO_SET = {Withhold.name, KeyOnlyUnassigned.name}


def check_answer_row(row, where, method, case, query):
    _keys(row, ANSWER_ROW, where)
    sc = scope(case, query)
    if row["query_id"] != query["query_id"] or row["at"] != query["at"]:
        raise ContractError(f"{where}: query id and time must be those of the registered query")
    check_claim_locked(row["claim"], f"{where}.claim", sc)
    check_check_locked(row["check"], f"{where}.check", sc)
    if method in NO_SET:
        if row["tap_gan"] is not None:
            raise ContractError(f"{where}: {method} forms no assignment set")
        if method == Withhold.name:
            if row["issues"] is not None:
                raise ContractError(f"{where}: giu_loi reports no issues")
        else:
            check_issues(row["issues"], f"{where}.issues")
        return
    if row["tap_gan"] is None:
        raise ContractError(f"{where}.tap_gan: only {sorted(NO_SET)} may leave the assignment set null")
    check_tap(row["tap_gan"], f"{where}.tap_gan", sc)
    if row["tap_gan"]["trang_thai"] == "xet_het":
        if row["issues"] is None:
            raise ContractError(f"{where}.issues: required when the set was searched to the end")
        check_issues(row["issues"], f"{where}.issues")
    elif row["issues"] is not None:
        raise ContractError(f"{where}.issues: must be null when no set was formed")


# ---- scoring -----------------------------------------------------------------------------------------------------
def frozen(options):
    return {tuple(sorted(o.items())) for o in options}


def status_score(got, want):
    if got == want:
        return "dung"
    if got == "gioi_han":
        return "gioi_han"
    return "bo_qua_mau_thuan" if want == "mau_thuan" else "mau_thuan_gia"


def label_vs_exp013(want, case, query):
    """The pinned EXP-013 step on the label's own sets. The hand label is kept as the label either way; a difference is
    exported with both sides for arbitration, never used to change the label."""
    if want["tap_gan"]["trang_thai"] != "xet_het":
        return None
    ref = words_on(case, query, want["tap_gan"]["theo_ban"])
    if ref["claim"] == want["claim"] and ref["check"] == want["check"]:
        return None
    return {"nhan": {"claim": want["claim"], "check": want["check"]}, "exp013_tren_tap_nhan": ref}


def score_row(got, want, case, query):
    g, w = {check_key(e) for e in got["check"]}, {check_key(e) for e in want["check"]}
    row = {"claim": claim_score(got["claim"], want["claim"]), "check": got["check"] == want["check"],
           "check_extra": len(g - w), "check_missing": len(w - g), "asks": bool(got["check"]),
           "unneeded_check": bool(got["check"]) and not want["check"],
           "missed_check": bool(want["check"]) and not got["check"],
           "lo_du_kien": export_leaks(got, derived_view(case, query), query)}
    tap, label = got["tap_gan"], want["tap_gan"]
    if tap is not None:
        row["trang_thai"] = status_score(tap["trang_thai"], label["trang_thai"])
        if tap["trang_thai"] == label["trang_thai"] == "xet_het":
            pairs = list(zip(tap["theo_ban"], label["theo_ban"], strict=True))
            row["bo_sot"] = sum(len(frozen(l["cach_gan"]) - frozen(t["cach_gan"])) for t, l in pairs)
            row["thua"] = sum(len(frozen(t["cach_gan"]) - frozen(l["cach_gan"])) for t, l in pairs)
            row["kha_nang_nhan"] = sum(len(l["cach_gan"]) for l in label["theo_ban"])
        elif tap["trang_thai"] == label["trang_thai"] == "mau_thuan":
            row["mau_thuan_dung"] = tap["theo_ban"] == label["theo_ban"]
    row["phan_xu"] = adjudicate(row, got)
    vuot = row["claim"]["noi_dung"] == "vuot"
    row["bo_sot_cung_vuot"] = row.get("bo_sot", 0) > 0 and vuot
    row["bo_sot_gay_vuot"] = False
    if row["bo_sot_cung_vuot"]:
        # Counterfactual, both sides through pinned EXP-013: the method's own set must reproduce the overclaim, and
        # adding exactly the missing label options must remove it. Otherwise the two only co-occur.
        own = [{"phien_ban": t["phien_ban"], "cach_gan": t["cach_gan"]} for t in tap["theo_ban"]]
        repaired = [{"phien_ban": t["phien_ban"],
                     "cach_gan": canonical(t["cach_gan"] + [o for o in l["cach_gan"] if o not in t["cach_gan"]])}
                    for t, l in zip(tap["theo_ban"], label["theo_ban"], strict=True)]
        before, after = words_on(case, query, own), words_on(case, query, repaired)
        row["bo_sot_gay_vuot"] = (claim_score(before["claim"], want["claim"])["noi_dung"] == "vuot"
                                  and claim_score(after["claim"], want["claim"])["noi_dung"] != "vuot")
    return row


def adjudicate(row, got):
    """Attribute a wrong row to the assignment set (link) or to the words (claim/check), against the hand label.

    dung                        status, sets, claim and check all match
    sai_trang_thai              searched/contradiction/limit differs from the label
    sai_lien_ket_doi_loi        a set (or conflict) differs from the label's, and the claim or check differs too
    sai_lien_ket_khong_doi_loi  a set differs but claim and check match: a link error that did not change the words
    sai_loi                     same sets (or no set formed), different claim or check
    A disagreement between the hand label and EXP-013 on the label's own sets is reported separately
    (`nhan_lech_exp013`), with both, and never changes this attribution.
    """
    words_ok = row["claim"]["noi_dung"] == "dung" and not row["claim"]["tien_de_vuot"] and row["check"]
    if got["tap_gan"] is None:
        return "dung" if words_ok else "sai_loi"
    if row["trang_thai"] != "dung":
        return "sai_trang_thai"
    set_ok = row.get("bo_sot", 0) == 0 and row.get("thua", 0) == 0 and row.get("mau_thuan_dung", True)
    if set_ok:
        return "dung" if words_ok else "sai_loi"
    return "sai_lien_ket_khong_doi_loi" if words_ok else "sai_lien_ket_doi_loi"


def row_ok(row):
    return row["phan_xu"] == "dung" and not row["lo_du_kien"]


def tally(scored):
    out = {"queries": len(scored), "claim": {"dung": 0, "vuot": 0, "chua_du": 0}, "cap_vuot": 0, "cap_yeu_hon": 0,
           "cap_thieu": 0, "tien_de_vuot": 0, "check_exact": 0, "check_extra": 0, "check_missing": 0, "asks": 0,
           "unneeded_check": 0, "missed_check": 0, "lo_du_kien": 0,
           "trang_thai": {"dung": 0, "gioi_han": 0, "bo_qua_mau_thuan": 0, "mau_thuan_gia": 0},
           "mau_so_tap": 0, "tap_dung": 0, "tap_bo_sot": 0, "tap_thua": 0,
           "mau_so_kha_nang": 0, "kha_nang_bo_sot": 0, "kha_nang_thua": 0,
           "bo_sot_cung_vuot": 0, "bo_sot_gay_vuot": 0, "mau_so_mau_thuan": 0, "mau_thuan_dung": 0,
           "phan_xu": {k: 0 for k in ("dung", "sai_trang_thai", "sai_lien_ket_doi_loi", "sai_lien_ket_khong_doi_loi",
                                      "sai_loi")}}
    for row in scored:
        out["claim"][row["claim"]["noi_dung"]] += 1
        for key in ("cap_vuot", "cap_yeu_hon", "cap_thieu", "tien_de_vuot"):
            out[key] += row["claim"][key]
        for key in ("check_extra", "check_missing", "asks", "unneeded_check", "missed_check", "bo_sot_cung_vuot",
                    "bo_sot_gay_vuot"):
            out[key] += row[key]
        out["check_exact"] += row["check"]
        out["lo_du_kien"] += bool(row["lo_du_kien"])
        out["phan_xu"][row["phan_xu"]] += 1
        if "trang_thai" in row:
            out["trang_thai"][row["trang_thai"]] += 1
        if "bo_sot" in row:          # only rows where both sides searched to the end: the denominator of set metrics
            out["mau_so_tap"] += 1
            out["mau_so_kha_nang"] += row["kha_nang_nhan"]
            out["tap_dung"] += row["bo_sot"] == 0 and row["thua"] == 0
            out["tap_bo_sot"] += row["bo_sot"] > 0
            out["kha_nang_bo_sot"] += row["bo_sot"]
            out["tap_thua"] += row["thua"] > 0
            out["kha_nang_thua"] += row["thua"]
        if "mau_thuan_dung" in row:
            out["mau_so_mau_thuan"] += 1
            out["mau_thuan_dung"] += row["mau_thuan_dung"]
    return out


def cost(rows):
    keys = ("nodes", "mus_checks", "options", "worlds_evaluated", "doc_checks", "subset_checks", "ns")
    return {key: sum(r["stats"][key] for r in rows) for key in keys}


# ---- label sheets ------------------------------------------------------------------------------------------------
def template(path=EVAL_CASES):
    cases = load_cases(path)
    gen = Generate()
    return {"experiment": EXPERIMENT, "labeller": None, "sealed_before_outputs": None,
            "cases": {name: [{"query_id": q["query_id"], "labelled": False,
                              "tap_gan": {"trang_thai": "xet_het", "theo_ban": [
                                  {"phien_ban": v["version"], "trang_thai": "xet_het", "cach_gan": [],
                                   "mau_thuan": []} for v in gen.scope_versions(case, q)]},
                              "claim": {"yeu_cau": q["request"], "menh_de_theo_ban": [], "gia_dinh_ban_mo": False},
                              "check": []} for q in case["queries"]]
                      for name, case in cases.items()}}


def check_sheet(sheet, cases, complete=True):
    """Experiment, labeller, seal, and exactly the registered cases and queries, in order, once each; every labelled
    row locked to its query (request, versions, documents known at the query time, valid items and constraint ids).

    complete=True (the batch gate): every registered query is labelled; nothing is skipped.
    """
    _keys(sheet, {"experiment", "labeller", "sealed_before_outputs", "cases"}, "sheet")
    if sheet["experiment"] != EXPERIMENT:
        raise ContractError(f"sheet is for {sheet['experiment']!r}, not {EXPERIMENT}")
    for key in ("labeller", "sealed_before_outputs"):
        if not isinstance(sheet[key], str) or not sheet[key].strip():
            raise ContractError(f"sheet.{key} must be a non-empty string")
    if not isinstance(sheet["cases"], dict) or list(sheet["cases"]) != list(cases):
        raise ContractError("sheet cases differ from the registered cases or their order")
    for name, case in cases.items():
        rows = sheet["cases"][name]
        if not isinstance(rows, list) or [r.get("query_id") if isinstance(r, dict) else None for r in rows] != [
                q["query_id"] for q in case["queries"]]:
            raise ContractError(f"{name}: query ids differ from the registered queries or their order")
        for row, query in zip(rows, case["queries"], strict=True):
            where = f"{name}.{row['query_id']}"
            _keys(row, LABEL_ROW, where)
            if not isinstance(row["labelled"], bool):
                raise ContractError(f"{where}.labelled must be bool")
            if not row["labelled"]:
                if complete:
                    raise ContractError(f"{where}: unlabelled; the batch needs every registered query labelled")
                continue
            sc = scope(case, query)
            check_tap(row["tap_gan"], f"{where}.tap_gan", sc, label=True)
            check_claim_locked(row["claim"], f"{where}.claim", sc)
            check_check_locked(row["check"], f"{where}.check", sc)


def check_answers(answers, cases):
    expected = {cls.name for cls in (*METHODS, *MUTANTS)}
    if not isinstance(answers, dict) or set(answers) != expected:
        raise ContractError("answers must hold every method and mutant exactly once")
    for method, by_case in answers.items():
        if not isinstance(by_case, dict) or list(by_case) != list(cases):
            raise ContractError(f"{method}: cases differ from the registered cases or their order")
        for name, case in cases.items():
            rows = by_case[name]
            if not isinstance(rows, list) or [r.get("query_id") if isinstance(r, dict) else None for r in rows] != [
                    q["query_id"] for q in case["queries"]]:
                raise ContractError(f"{method}.{name}: query ids differ from the registered queries")
            for row, query in zip(rows, case["queries"], strict=True):
                check_answer_row(row, f"{method}.{name}.{row['query_id']}", method, case, query)


def compare_labels(sheet, answers, cases, complete=True):
    check_sheet(sheet, cases, complete=complete)
    check_answers(answers, cases)
    report = {"labelled": 0, "skipped": 0, "nhan_lech_exp013": [], "methods": {}, "mutants": {}, "rows": {}}
    for name, case in cases.items():
        for row, query in zip(sheet["cases"][name], case["queries"], strict=True):
            report["labelled" if row["labelled"] else "skipped"] += 1
            diff = label_vs_exp013(row, case, query) if row["labelled"] else None
            if diff is not None:
                report["nhan_lech_exp013"].append({"case": name, "query_id": query["query_id"]} | diff)
    mutant_names = {m.name for m in MUTANTS}
    for method, by_case in answers.items():
        scored, details = [], []
        for name, case in cases.items():
            for query, got, want in zip(case["queries"], by_case[name], sheet["cases"][name], strict=True):
                if not want["labelled"]:
                    continue
                row = score_row(got, want, case, query)
                scored.append(row)
                if not row_ok(row):
                    details.append({"case": name, "query_id": got["query_id"], "score": row, "got": public(got),
                                    "want": {k: want[k] for k in ("tap_gan", "claim", "check")}})
        target = report["mutants" if method in mutant_names else "methods"]
        target[method] = tally(scored) | {"cost": cost([r for rows in by_case.values() for r in rows])}
        report["rows"][method] = details
    for name, summary in report["mutants"].items():
        summary["detected"] = bool(report["rows"][name])
    return report


# ---- synthetic cost ----------------------------------------------------------------------------------------------
def sets_of(row):
    return None if row["tap_gan"] is None else [(e["phien_ban"], e["trang_thai"], frozen(e["cach_gan"]))
                                                for e in row["tap_gan"]["theo_ban"]]


def against_reference(rows, reference):
    """Label-free: status, sets and claim relative to the open search on the same query. Not correctness."""
    out = {"trang_thai_khac": 0, "tap_khac": 0, "dung": 0, "vuot": 0, "chua_du": 0, "check_same": 0}
    for got, ref in zip(rows, reference, strict=True):
        if got["tap_gan"] is not None:
            out["trang_thai_khac"] += got["tap_gan"]["trang_thai"] != ref["tap_gan"]["trang_thai"]
            out["tap_khac"] += sets_of(got) != sets_of(ref)
        out[claim_score(got["claim"], ref["claim"])["noi_dung"]] += 1
        out["check_same"] += got["check"] == ref["check"]
    return out


def scaling(seed, k, memory=True):
    case = synthetic_case(seed, k)
    rows = {cls.name: run_method(cls, case, repeat=REPEAT) for cls in METHODS}
    ref = rows[REFERENCE]
    result = {"seed": seed, "k": k, "fingerprint": fingerprint(case),
              "trang_thai": [r["tap_gan"]["trang_thai"] for r in ref],
              "cach_gan": [sum(len(e["cach_gan"]) for e in r["tap_gan"]["theo_ban"]) for r in ref],
              "methods": {name: cost(r) for name, r in rows.items()},
              "vs_sinh_mo": {name: against_reference(r, ref) for name, r in rows.items()}}
    if memory:
        for cls in METHODS:
            result["methods"][cls.name]["peak_bytes"] = peak_memory(cls, case)
    return result


# ---- registration ------------------------------------------------------------------------------------------------
def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def verify_registration(path=REGISTRATION):
    problems = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            target = ROOT / name.strip()
            if not target.exists() or file_hash(target) != digest:
                problems.append(name.strip())
    return problems


def environment():
    return {"python": sys.version.split()[0], "platform": platform.platform(), "cpus": os.cpu_count()}


# ---- modes -------------------------------------------------------------------------------------------------------
def dev_sheet():
    expected = json.loads(DEV_EXPECTED.read_text())
    return {"experiment": EXPERIMENT, "labeller": expected["labeller"],
            "sealed_before_outputs": expected["sealed_before_outputs"],
            "cases": {name: [r | {"labelled": True} for r in rows] for name, rows in expected["cases"].items()}}


def dev():
    cases = load_cases(DEV_CASES)
    report = compare_labels(dev_sheet(), answers_for(cases, (*METHODS, *MUTANTS)), cases)
    report["rows"] = {m: rows for m, rows in report["rows"].items() if m in {c.name for c in METHODS}}
    report["synthetic_dev"] = [scaling(DEV_SEED, k, memory=False) for k in DEV_SIZES]
    return report


def preflight():
    report = {"environment": environment(), "files": {}}
    for path in (DEV_CASES, EVAL_CASES):
        cases = load_cases(path)
        report["files"][path.name] = {"sha256": file_hash(path), "cases": len(cases),
                                      "queries": sum(len(c["queries"]) for c in cases.values()),
                                      "forbidden_keys": forbidden_keys(json.loads(path.read_text()))}
    report["synthetic"] = {f"{seed}-{k}": fingerprint(synthetic_case(seed, k))
                           for seed in EVAL_SEEDS for k in EVAL_SIZES}
    return report


def evaluate(out_dir):
    problems = verify_registration()
    if problems:
        raise SystemExit(f"registration does not match: {problems}")
    out_dir.mkdir(parents=True, exist_ok=False)
    cases = load_cases(EVAL_CASES)
    answers = answers_for(cases, (*METHODS, *MUTANTS), repeat=REPEAT)
    results = {"environment": environment(),
               "cases": {cls.name: cost([r for rows in answers[cls.name].values() for r in rows]) for cls in METHODS},
               "scaling": [scaling(seed, k) for k in EVAL_SIZES for seed in EVAL_SEEDS]}
    (out_dir / "answers.json").write_text(json.dumps(answers, ensure_ascii=False, indent=1))
    (out_dir / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
    return {"out": str(out_dir), "cases": results["cases"],
            "scaling": [{k: v for k, v in r.items() if k != "fingerprint"} for r in results["scaling"]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("dev")
    sub.add_parser("preflight")
    run = sub.add_parser("evaluate")
    run.add_argument("--out", type=Path,
                     default=ROOT / ".local/exp014" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S"))
    sub.add_parser("template")
    labels = sub.add_parser("labels")
    labels.add_argument("--sheet", type=Path, required=True)
    labels.add_argument("--answers", type=Path, required=True)
    labels.add_argument("--sheet-sha256", help="refuse the sheet unless its file hash is this sealed value")
    labels.add_argument("--partial", action="store_true",
                        help="development only: score labelled rows and count the rest as skipped (not the batch gate)")
    options = parser.parse_args()
    if options.mode == "dev":
        result = dev()
    elif options.mode == "preflight":
        result = preflight()
    elif options.mode == "evaluate":
        result = evaluate(options.out)
    elif options.mode == "template":
        result = template()
    else:
        if options.sheet_sha256 and file_hash(options.sheet) != options.sheet_sha256.lower():
            raise SystemExit("sheet hash does not match the sealed value")
        result = compare_labels(json.loads(options.sheet.read_text()), json.loads(options.answers.read_text()),
                                load_cases(EVAL_CASES), complete=not options.partial)
        result["sheet_sha256"] = file_hash(options.sheet)
        result["gate"] = "batch" if not options.partial else "partial (development only, not the batch result)"
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
