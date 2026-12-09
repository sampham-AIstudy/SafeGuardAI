"""EXP-013 harness: the all-worlds mechanism, a cheaper early-stop variant and two comparators through one interface.

Modes
  dev         dev cases (scored against the author's dev expectations) and dev-seed synthetic cases
  preflight   validate the registered inputs and print their hashes and fingerprints; runs no method on them
  evaluate    the registered batch (evaluation cases + registered synthetic cases); needs the pinned registration
  template    empty hand-label sheet for the evaluation cases (Reviewer fills it before seeing any output)
  labels      score a sealed hand-label sheet against the answers written by `evaluate`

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
from experiments.exp013.engine import STRENGTH, Certain, EarlyStop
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


# ---- scoring -----------------------------------------------------------------------------------------------------
ENTAILS = {"d_bi_loai": {"d_chua_duoc_xac_nhan"}}
CHECK_KINDS = {"phan_biet", "gan", "can_cu", "dich", "xung_dot", "quyen", "kiem_lai"}
ISSUE_FIELDS = ("thieu_can_cu", "xung_dot", "gan", "quyen", "phien_ban")


def claim_relation(got, want):
    """dung | vuot (claims more than, or other than, the label) | yeu_hon (weaker, entailed) | thieu (no claim)."""
    if got == want:
        return "dung"
    if got is None:
        return "thieu"
    if want is None:
        return "vuot"
    same_scope = all(got[k] == want[k] for k in ("yeu_cau", "phien_ban", "dich"))
    if same_scope and got["menh_de"] in ENTAILS.get(want["menh_de"], set()):
        return "yeu_hon"
    return "vuot"


def score_row(got, want):
    row = {"claim": claim_relation(got["claim"], want["claim"]), "check": got["check"] == want["check"],
           "asks": bool(got["check"]), "unneeded_check": bool(got["check"]) and not want["check"],
           "missed_check": bool(want["check"]) and not got["check"]}
    if got["issues"] is not None:
        row["issues"] = {f: got["issues"][f] == want["issues"][f] for f in ISSUE_FIELDS}
    return row


def tally(scored):
    out = {"queries": len(scored), "claim": {"dung": 0, "vuot": 0, "yeu_hon": 0, "thieu": 0}, "check_exact": 0,
           "asks": 0, "unneeded_check": 0, "missed_check": 0}
    for row in scored:
        out["claim"][row["claim"]] += 1
        for key in ("asks", "unneeded_check", "missed_check"):
            out[key] += row[key]
        out["check_exact"] += row["check"]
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
def template(path=EVAL_CASES):
    cases = load_cases(path)
    return {"experiment": "EXP-013", "labeller": None, "sealed_before_outputs": None,
            "cases": {name: [{"query_id": q["query_id"], "labelled": False, "claim": None, "check": [],
                              "issues": None} for q in case["queries"]] for name, case in cases.items()}}


def check_label_row(row, where):
    if set(row) != {"query_id", "labelled", "claim", "check", "issues"} or not isinstance(row["labelled"], bool):
        raise ContractError(f"{where}: row keys must be query_id, labelled, claim, check, issues")
    if not row["labelled"]:
        return
    claim = row["claim"]
    if claim is not None:
        if (set(claim) != {"menh_de", "yeu_cau", "phien_ban", "dich"} or claim["menh_de"] not in STRENGTH
                or not all(isinstance(v, int) for v in claim["phien_ban"])
                or not all(isinstance(v, str) for v in claim["dich"])
                or claim["phien_ban"] != sorted(set(claim["phien_ban"])) or claim["dich"] != sorted(set(claim["dich"]))):
            raise ContractError(f"{where}: malformed claim")
    check = row["check"]
    if not isinstance(check, list) or any(set(c) != {"loai", "muc"} or c["loai"] not in CHECK_KINDS
                                          or not isinstance(c["muc"], list) for c in check):
        raise ContractError(f"{where}: malformed check")
    keys = [(c["loai"], tuple(c["muc"])) for c in check]
    if keys != sorted(set(keys)):
        raise ContractError(f"{where}: check entries must be sorted and unique")
    issues = row["issues"]
    if not isinstance(issues, dict) or set(issues) != set(ISSUE_FIELDS):
        raise ContractError(f"{where}: issues must have exactly {ISSUE_FIELDS}")
    gan = issues["gan"]
    if not isinstance(gan, dict) or set(gan) != {"trang_thai", "thieu"} or gan["trang_thai"] not in (
            "du", "rong", "thieu_phu"):
        raise ContractError(f"{where}: malformed issues.gan")
    pb = issues["phien_ban"]
    if pb is not None and (not isinstance(pb, dict) or set(pb) != {"phien_ban", "dich", "neo"}):
        raise ContractError(f"{where}: malformed issues.phien_ban")


def check_sheet(sheet, cases):
    """The sheet must cover exactly the registered cases and queries, in order, once each."""
    if set(sheet) != {"experiment", "labeller", "sealed_before_outputs", "cases"}:
        raise ContractError("sheet keys must be experiment, labeller, sealed_before_outputs, cases")
    if list(sheet["cases"]) != list(cases):
        raise ContractError("sheet cases differ from the registered cases or their order")
    for name, case in cases.items():
        rows = sheet["cases"][name]
        if [r.get("query_id") for r in rows] != [q["query_id"] for q in case["queries"]]:
            raise ContractError(f"{name}: query ids differ from the registered queries or their order")
        for row in rows:
            check_label_row(row, f"{name}.{row['query_id']}")


def check_answers(answers, cases):
    if set(answers) != {cls.name for cls in (*METHODS, *MUTANTS)}:
        raise ContractError("answers must hold every method and mutant exactly once")
    for method, by_case in answers.items():
        if list(by_case) != list(cases):
            raise ContractError(f"{method}: cases differ from the registered cases or their order")
        for name, case in cases.items():
            if [r["query_id"] for r in by_case[name]] != [q["query_id"] for q in case["queries"]]:
                raise ContractError(f"{method}.{name}: query ids differ from the registered queries")


def compare_labels(sheet, answers, cases):
    check_sheet(sheet, cases)
    check_answers(answers, cases)
    report = {"labelled": 0, "skipped": 0, "methods": {}, "mutants": {}, "rows": {}}
    for name in cases:
        for row in sheet["cases"][name]:
            report["labelled" if row["labelled"] else "skipped"] += 1
    for method, by_case in answers.items():
        scored, details = [], []
        for name in cases:
            for got, want in zip(by_case[name], sheet["cases"][name], strict=True):
                if not want["labelled"]:
                    continue
                row = score_row(got, want)
                scored.append(row)
                if row["claim"] != "dung" or not row["check"] or not all(row.get("issues", {}).values()):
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
    out = {"dung": 0, "vuot": 0, "yeu_hon": 0, "thieu": 0, "check_same": 0}
    for got, ref in zip(rows, reference, strict=True):
        out[claim_relation(got["claim"], ref["claim"])] += 1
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
    sheet = {"experiment": "EXP-013", "labeller": expected["labeller"], "sealed_before_outputs": None,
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
        result = compare_labels(json.loads(options.sheet.read_text()), json.loads(options.answers.read_text()),
                                load_cases(EVAL_CASES))
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
