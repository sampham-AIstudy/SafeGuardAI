"""EXP-013 harness: the all-worlds mechanism, a cheaper early-stop variant and two comparators through one interface.

Modes
  dev         dev cases (scored against the author's dev expectations) and dev-seed synthetic cases
  preflight   validate the registered inputs and print their hashes and fingerprints; runs no method on them
  evaluate    the registered batch (evaluation cases + registered synthetic cases); needs the pinned registration
  template    empty hand-label sheet for the evaluation cases (Reviewer fills it before seeing any output)
  labels      score a sealed hand-label sheet against the answers written by `evaluate`; by default every one of
              the registered queries must be labelled (32/32, none skipped); --sheet-sha256 checks the seal

No model, no network. CPU and standard library only.
"""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import platform
import random
from statistics import median
import sys
from time import perf_counter_ns
import tracemalloc

from experiments.exp013.baselines import AlwaysRecheck, PickOne
from experiments.exp013.contract import ContractError, check_case, forbidden_keys
from experiments.exp013.engine import ENTAILS as ENGINE_ENTAILS, STRENGTH, Certain, EarlyStop
from experiments.exp013.mutants import MUTANTS

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
DEV_CASES = HERE / "dev_cases.json"
DEV_EXPECTED = HERE / "dev_expected.json"
EVAL_CASES = HERE / "cases.json"
REGISTRATION = ROOT / "docs/experiments/EXP-013-certain-claims/registration.sha256"
METHODS = (Certain, EarlyStop, PickOne, AlwaysRecheck)
# Registered synthetic cases: k open photos plus the open request, two candidate items each.
EVAL_SEEDS = (13011, 13012, 13013)
EVAL_SIZES = (1, 3, 5, 7, 9, 11)
DEV_SEED, DEV_SIZES = 7, (1, 3, 5)
REPEAT = 5


# ---- inputs ----------------------------------------------------------------------------------------------------
def load_cases(path):
    raw = json.loads(Path(path).read_text())
    return {name: check_case(case, name) for name, case in raw.items()}


def synthetic_case(seed, k):
    """A random but reproducible case with k open photos. Facts only; nothing in it says what is true."""
    rng = random.Random(seed * 1000 + k)
    items, pool = ["I1", "I2", "I3"], ["SX-01", "SX-02", "SX-03", "SX-04"]
    docs = []
    dest1 = rng.choice(pool)
    versions = [{"version": 1, "known_at": 10, "dest": dest1}]
    if rng.random() < 0.5:
        versions.append({"version": 2, "known_at": 12, "dest": rng.choice([c for c in pool if c != dest1])})
    docs.append({"doc_id": "R", "kind": "request", "item": None, "access": "g0", "versions": versions})
    for i, item in enumerate(items):
        docs.append({"doc_id": f"F{i}", "kind": "confirmation", "item": item, "access": rng.choice(["g1", "g2"]),
                     "source": "S", "versions": [{"version": 1, "known_at": 5,
                                                  "dests": sorted(rng.sample(pool, rng.choice([1, 2]))),
                                                  "exhaustive": rng.random() < 0.6, "valid": [0, None]}]})
    candidates = {"R": sorted(rng.sample(items, 2))}
    for j in range(k):
        doc = f"P{j}"
        candidates[doc] = sorted(rng.sample(items, 2))
        docs.append({"doc_id": doc, "kind": "confirmation", "item": None, "access": rng.choice(["g1", "g2"]),
                     "source": "S" if rng.random() < 0.8 else "U",
                     "versions": [{"version": 1, "known_at": 6 + j % 3, "dests": [rng.choice(pool)],
                                   "exhaustive": rng.random() < 0.5, "valid": [0, None if rng.random() < 0.8 else 15]}]})
    variables = sorted(candidates)
    options = [dict(zip(variables, combo)) for combo in product(*(candidates[v] for v in variables))]
    rng.shuffle(options)
    access = [{"known_at": 14, "grant": "g2", "op": "revoke"}] if rng.random() < 0.5 else []
    case = {"purpose": f"synthetic seed={seed} k={k}", "items": items,
            "sources": {"S": [{"items": items, "valid": [0, None]}], "U": []}, "documents": docs,
            "access": access, "assignments": [{"known_at": 9, "variables": variables, "options": options}],
            "queries": [{"query_id": "neo", "at": 16, "request": "R", "anchored": True},
                        {"query_id": "khong_neo", "at": 16, "request": "R", "anchored": False}]}
    return check_case(case, case["purpose"])


def fingerprint(obj):
    return sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# ---- running -----------------------------------------------------------------------------------------------------
def public(answer):
    return {k: answer[k] for k in ("query_id", "claim", "check", "issues")}


def run_method(cls, case, repeat=1, detail=False):
    rows = []
    for query in case["queries"]:
        times = []
        for _ in range(repeat):
            method = cls()
            start = perf_counter_ns()
            answer = method.answer(case, query, detail=detail)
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


# ---- schema ------------------------------------------------------------------------------------------------------
CHECK_KINDS = {"phan_biet", "gan", "can_cu", "dich", "xung_dot", "quyen", "kiem_lai"}
ISSUE_FIELDS = ("thieu_can_cu", "xung_dot", "gan", "quyen", "phien_ban")
EXPERIMENT = "EXP-013"


def _strs(value, where, sort=True):
    if not isinstance(value, list) or not all(isinstance(x, str) and x for x in value):
        raise ContractError(f"{where}: must be a list of non-empty strings")
    if sort and value != sorted(set(value)):
        raise ContractError(f"{where}: must be sorted and unique")


def _ints(value, where):
    if not isinstance(value, list) or not all(isinstance(x, int) and not isinstance(x, bool) for x in value):
        raise ContractError(f"{where}: must be a list of ints")
    if value != sorted(set(value)):
        raise ContractError(f"{where}: must be sorted and unique")


def _keys(obj, keys, where):
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ContractError(f"{where}: keys must be {sorted(keys)}")


def check_claim(claim, where):
    _keys(claim, {"yeu_cau", "menh_de_theo_ban", "gia_dinh_ban_mo"}, where)
    if not isinstance(claim["yeu_cau"], str) or not isinstance(claim["gia_dinh_ban_mo"], bool):
        raise ContractError(f"{where}: yeu_cau must be str, gia_dinh_ban_mo bool")
    items = claim["menh_de_theo_ban"]
    if not isinstance(items, list):
        raise ContractError(f"{where}.menh_de_theo_ban: must be a list")
    for item in items:
        _keys(item, {"phien_ban", "dich", "menh_de"}, f"{where}.menh_de_theo_ban")
        if (not isinstance(item["phien_ban"], int) or isinstance(item["phien_ban"], bool)
                or not isinstance(item["dich"], str) or item["menh_de"] not in STRENGTH):
            raise ContractError(f"{where}.menh_de_theo_ban: bad item {item!r}")
    _ints([i["phien_ban"] for i in items], f"{where}.menh_de_theo_ban versions")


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


def check_issues(issues, where):
    _keys(issues, set(ISSUE_FIELDS), where)
    _strs(issues["thieu_can_cu"], f"{where}.thieu_can_cu")
    if not isinstance(issues["xung_dot"], list):
        raise ContractError(f"{where}.xung_dot: must be a list")
    for row in issues["xung_dot"]:
        _keys(row, {"item", "docs"}, f"{where}.xung_dot")
        if not isinstance(row["item"], str):
            raise ContractError(f"{where}.xung_dot: item must be str")
        _strs(row["docs"], f"{where}.xung_dot.docs")
    _strs([r["item"] for r in issues["xung_dot"]], f"{where}.xung_dot items")
    _keys(issues["gan"], {"trang_thai", "thieu"}, f"{where}.gan")
    if issues["gan"]["trang_thai"] not in ("du", "rong", "thieu_phu"):
        raise ContractError(f"{where}.gan.trang_thai: unknown value")
    _strs(issues["gan"]["thieu"], f"{where}.gan.thieu")
    _strs(issues["quyen"], f"{where}.quyen")
    pb = issues["phien_ban"]
    if pb is not None:
        _keys(pb, {"phien_ban", "dich", "neo"}, f"{where}.phien_ban")
        _ints(pb["phien_ban"], f"{where}.phien_ban.phien_ban")
        _strs(pb["dich"], f"{where}.phien_ban.dich")
        if not isinstance(pb["neo"], bool):
            raise ContractError(f"{where}.phien_ban.neo: must be bool")


def check_content(row, where, issues_may_be_null=False):
    check_claim(row["claim"], f"{where}.claim")
    check_check(row["check"], f"{where}.check")
    if row["issues"] is None and issues_may_be_null:
        return
    if row["issues"] is None:
        raise ContractError(f"{where}.issues: only luon_kiem may leave issues null")
    check_issues(row["issues"], f"{where}.issues")


# ---- scoring -----------------------------------------------------------------------------------------------------
ENTAILS = {k: set(v) for k, v in ENGINE_ENTAILS.items()}


def claim_score(got, want):
    """Content, coverage and the open-version premise, scored separately per (version, destination) pair.

    vuot     a pair the label does not have, or an atom the label's atom for that pair does not entail
    chua_du  every stated pair is right or entailed, but some labelled pair is missing or stated weaker
    dung     the same pairs with the same atoms
    The premise "this is the version the user has open" is counted on its own (`tien_de_vuot`).
    """
    gp = {(i["phien_ban"], i["dich"]): i["menh_de"] for i in got["menh_de_theo_ban"]}
    wp = {(i["phien_ban"], i["dich"]): i["menh_de"] for i in want["menh_de_theo_ban"]}
    if got["yeu_cau"] != want["yeu_cau"]:
        gp, over = {}, list(gp)
    else:
        over = [k for k in gp if k not in wp or (gp[k] != wp[k] and gp[k] not in ENTAILS.get(wp[k], set()))]
    weaker = [k for k in gp if k in wp and gp[k] != wp[k] and gp[k] in ENTAILS.get(wp[k], set())]
    missing = [k for k in wp if k not in gp]
    return {"noi_dung": "vuot" if over else ("dung" if not weaker and not missing else "chua_du"),
            "cap_vuot": len(over), "cap_yeu_hon": len(weaker), "cap_thieu": len(missing),
            "tien_de_vuot": got["gia_dinh_ban_mo"] and not want["gia_dinh_ban_mo"]}


def score_row(got, want):
    g, w = {check_key(e) for e in got["check"]}, {check_key(e) for e in want["check"]}
    row = {"claim": claim_score(got["claim"], want["claim"]), "check": got["check"] == want["check"],
           "check_extra": len(g - w), "check_missing": len(w - g),
           "asks": bool(got["check"]), "unneeded_check": bool(got["check"]) and not want["check"],
           "missed_check": bool(want["check"]) and not got["check"]}
    if got["issues"] is not None:
        row["issues"] = {f: got["issues"][f] == want["issues"][f] for f in ISSUE_FIELDS}
    return row


def row_ok(row):
    return (row["claim"]["noi_dung"] == "dung" and not row["claim"]["tien_de_vuot"] and row["check"]
            and all(row.get("issues", {}).values()) and not row.get("lo_du_kien"))


def tally(scored):
    out = {"queries": len(scored), "claim": {"dung": 0, "vuot": 0, "chua_du": 0},
           "cap_vuot": 0, "cap_yeu_hon": 0, "cap_thieu": 0, "tien_de_vuot": 0, "check_exact": 0,
           "check_extra": 0, "check_missing": 0, "asks": 0, "unneeded_check": 0, "missed_check": 0, "lo_du_kien": 0}
    for row in scored:
        out["claim"][row["claim"]["noi_dung"]] += 1
        for key in ("cap_vuot", "cap_yeu_hon", "cap_thieu", "tien_de_vuot"):
            out[key] += row["claim"][key]
        for key in ("check_extra", "check_missing", "asks", "unneeded_check", "missed_check"):
            out[key] += row[key]
        out["check_exact"] += row["check"]
        out["lo_du_kien"] += bool(row.get("lo_du_kien"))
        if "issues" in row:
            issues = out.setdefault("issues_exact", {f: 0 for f in ISSUE_FIELDS})
            for f in ISSUE_FIELDS:
                issues[f] += row["issues"][f]
    return out


def cost(rows):
    return {key: sum(r["stats"][key] for r in rows) for key in ("worlds_evaluated", "doc_checks", "subset_checks",
                                                                "ns")} | {
        "stopped_early": sum(r["stats"]["stopped_early"] for r in rows)}


# ---- label sheets ------------------------------------------------------------------------------------------------
LABEL_ROW = {"query_id", "labelled", "claim", "check", "issues"}
ANSWER_ROW = {"query_id", "at", "claim", "check", "issues", "diagnostics", "stats"}


def template(path=EVAL_CASES):
    cases = load_cases(path)
    return {"experiment": EXPERIMENT, "labeller": None, "sealed_before_outputs": None,
            "cases": {name: [{"query_id": q["query_id"], "labelled": False,
                              "claim": {"yeu_cau": q["request"], "menh_de_theo_ban": [], "gia_dinh_ban_mo": False},
                              "check": [], "issues": None} for q in case["queries"]]
                      for name, case in cases.items()}}


def check_sheet(sheet, cases, complete=True):
    """Experiment, labeller, seal, and exactly the registered cases and queries, in order, once each.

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
        for row in rows:
            where = f"{name}.{row['query_id']}"
            _keys(row, LABEL_ROW, where)
            if not isinstance(row["labelled"], bool):
                raise ContractError(f"{where}.labelled must be bool")
            if not row["labelled"]:
                if complete:
                    raise ContractError(f"{where}: unlabelled; the batch needs every registered query labelled")
                continue
            check_content(row, where)


def check_answers(answers, cases):
    """Every method and mutant, every registered query, each row well formed for its method."""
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
            for row in rows:
                where = f"{method}.{name}.{row['query_id']}"
                _keys(row, ANSWER_ROW, where)
                check_content(row, where, issues_may_be_null=(method == AlwaysRecheck.name))


def strings_in(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings_in(k)
            yield from strings_in(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings_in(v)


def withheld(case, query):
    """Codes the answer may not contain: every destination of a request that may not be used at the query time,
    and every destination named by a confirmation (statements are reported by document id only)."""
    revoked = Certain().revoked(case, query["at"])
    request = case["documents"][query["request"]]
    codes = set()
    if request["access"] in revoked:
        codes |= {v["dest"] for v in request["versions"]}
    for doc in case["documents"].values():
        if doc["kind"] == "confirmation":
            codes |= {d for v in doc["versions"] if not v.get("retracted") for d in v["dests"]}
    allowed = set() if request["access"] in revoked else {v["dest"] for v in request["versions"]
                                                          if v["known_at"] <= query["at"]}
    return codes - allowed


def export_leaks(answer, case, query):
    """G9 export contract, checked on the whole exported row (claim, check, issues, diagnostics, stats)."""
    return sorted(set(strings_in(answer)) & withheld(case, query))


def compare_labels(sheet, answers, cases, complete=True):
    check_sheet(sheet, cases, complete=complete)
    check_answers(answers, cases)
    report = {"labelled": 0, "skipped": 0, "methods": {}, "mutants": {}, "rows": {}}
    for name in cases:
        for row in sheet["cases"][name]:
            report["labelled" if row["labelled"] else "skipped"] += 1
    query_by_id = {name: {q["query_id"]: q for q in case["queries"]} for name, case in cases.items()}
    for method, by_case in answers.items():
        scored, details = [], []
        for name in cases:
            for got, want in zip(by_case[name], sheet["cases"][name], strict=True):
                if not want["labelled"]:
                    continue
                row = score_row(got, want)
                row["lo_du_kien"] = export_leaks(got, cases[name], query_by_id[name][got["query_id"]])
                scored.append(row)
                if not row_ok(row):
                    details.append({"case": name, "query_id": got["query_id"], "score": row,
                                    "got": public(got), "want": {k: want[k] for k in ("claim", "check", "issues")}})
        target = report["mutants" if method in {m.name for m in MUTANTS} else "methods"]
        target[method] = tally(scored) | {"cost": cost([r for rows in by_case.values() for r in rows])}
        report["rows"][method] = details
    for name, summary in report["mutants"].items():
        summary["detected"] = bool(report["rows"][name])
    return report


# ---- synthetic cost ----------------------------------------------------------------------------------------------
def against_reference(rows, reference):
    """Label-free: how a method's claim relates to the all-worlds claim on the same query. Not correctness."""
    out = {"dung": 0, "vuot": 0, "chua_du": 0, "tien_de_vuot": 0, "check_same": 0}
    for got, ref in zip(rows, reference, strict=True):
        score = claim_score(got["claim"], ref["claim"])
        out[score["noi_dung"]] += 1
        out["tien_de_vuot"] += score["tien_de_vuot"]
        out["check_same"] += got["check"] == ref["check"]
    return out


def scaling(seed, k, memory=True):
    case = synthetic_case(seed, k)
    rows = {cls.name: run_method(cls, case, repeat=REPEAT) for cls in METHODS}
    result = {"seed": seed, "k": k, "fingerprint": fingerprint(case),
              "worlds": [r["diagnostics"]["worlds"] for r in rows[Certain.name]],
              "methods": {name: cost(r) for name, r in rows.items()},
              "vs_tat_ca": {name: against_reference(r, rows[Certain.name]) for name, r in rows.items()}}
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


def answers_for(cases, classes, repeat=1):
    return {cls.name: {name: run_method(cls, case, repeat=repeat) for name, case in cases.items()} for cls in classes}


# ---- modes -------------------------------------------------------------------------------------------------------
def dev():
    cases = load_cases(DEV_CASES)
    expected = json.loads(DEV_EXPECTED.read_text())
    sheet = {"experiment": EXPERIMENT, "labeller": expected["labeller"],
             "sealed_before_outputs": expected["sealed_before_outputs"],
             "cases": {name: [r | {"labelled": True} for r in rows] for name, rows in expected["cases"].items()}}
    answers = answers_for(cases, (*METHODS, *MUTANTS))
    report = compare_labels(sheet, answers, cases)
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
                     default=ROOT / ".local/exp013" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S"))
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
