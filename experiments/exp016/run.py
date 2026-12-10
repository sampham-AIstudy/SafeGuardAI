"""EXP-016 harness: is knowing the kind of each message enough to recover what the EXP-015 reader loses?

Arms (same packages, same query snapshots, same EXP-014 engine, all from EXP-015 unchanged):
  truong_chuan   standard fields (EXP-015 arm, imported)
  doc_van_ban    the frozen EXP-015 reader (EXP-015 arm, imported; registration of EXP-015 checked before a batch)
  vai_chu_giai   the same reader told only the kind of each message (`role.RoleGiven`, kinds from `roles_of`); acts at
                 step 4 of the reader only (see role.py)
  giu_loi        always withhold (floor)

Scoring: the EXP-015 scorer `score` (checked in D18 on 3e2b65f), called once with the reader in its reader slot and once
with the role arm in that slot, so both reader arms get the same outcome rules, output gate and attribution
(single-document replacement, uncapped readings) from saved units. Then a paired report per query (`pair_report`):
transitions reader -> role arm, recovered lost answers, new overclaims, changed checks, the errors left, split
determined / undetermined, with the number of independent standard cases behind each count, a mechanism per row
(opened gate with right fields, opened gate with wrong fields, another gate still closed, role already read right),
paraphrase groups, and the queries where the role label is not applicable.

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
from experiments.exp015.package import case_snapshot, snapshot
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
MECHANISMS = ("vai_da_dung", "mo_cong_truong_dung", "mo_cong_truong_sai", "cong_khac_con_dong", "thieu_chan_doan")


# ---- arms ------------------------------------------------------------------------------------------------------------
def run_arm(arm, package, gold_entry):
    """One arm on one package. The role arm learns only `roles_of(gold_entry["case"])`; every other arm is EXP-015's."""
    if arm != ROLE:
        return r15.run_arm(arm, package, gold_entry)
    reader = RoleGiven(roles_of(gold_entry["case"]))
    rows, docs, builts = [], {}, {}
    for query in package["truy_van"]:
        snap, scope = snapshot(package, query)
        reading = r15.read_snapshot(reader, snap)
        row, built = r15.answer_query(snap, scope, reading, reader.drops)
        rows.append(row)
        docs[query["query_id"]] = reading
        builts[query["query_id"]] = built
    return {"rows": rows, "doc": docs, "dung": builts}


def kinds_in_scope(reading, gold_entry, query):
    """Per message version in the query's scope: the kind the frozen reader reads itself and the standard kind."""
    gold_snap, scope = case_snapshot(gold_entry["case"], query)
    kinds = {d["doc_id"]: d["kind"] for d in gold_snap["documents"]}
    out = []
    for v in reading["tin"]:
        if v["phien_ban"] not in scope.get(v["tin_id"], ()):
            continue
        own = v.get("loai_tin_doc") or v["loai_tin"]
        out.append({"tin": v["tin_id"], "phien_ban": v["phien_ban"], "chuan": kinds.get(v["tin_id"]),
                    "doc": own["gia_tri"] if own["trang_thai"] == "doc_duoc" else own["trang_thai"],
                    "cap": v["loai_tin"]["gia_tri"] if "loai_tin_doc" in v else None})
    return out


def diagnose(arm, package, gold_entry, out):
    """Per query of a reader arm: the EXP-015 intervention record (reading differences against the standard fields,
    single-document replacements, uncapped run when capped), plus the gates and the kinds read. Uses standard fields,
    never labels; computed inside the batch deadline like EXP-015 interventions."""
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
                       "vai": kinds_in_scope(reading, gold_entry, query),
                       "dong": {"giu_o_cong": row.get("cong") is not None, "nhanh_doc": "nhanh_doc" in row,
                                "het_ngan_sach": "het_ngan_sach" in row}}
    return result


# ---- what the role label may not be used for ------------------------------------------------------------------------
def role_not_applicable(package, gold_entry, query):
    """Versions in the query's scope whose kind the text leaves undetermined on purpose (sorted `tin@phien_ban`)."""
    scope = snapshot(package, query)[1]
    return sorted(f"{g['tin']}@{g['phien_ban']}" for g in gold_entry["khong_gia_tri"]
                  if g["truong"] == "kind" and g["phien_ban"] in scope.get(g["tin"], ()))


def case_key(gold_entry):
    """One independent unit per standard case: packages that only reword the same case count once."""
    return sha256(json.dumps(gold_entry["case"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


# ---- paired report ----------------------------------------------------------------------------------------------------
def row_outcome(row, want, query, sq):
    if row is None:
        return "thieu"
    if r15.output_problem(row, query, sq):
        return "khong_hop_le"
    try:
        return r15.outcome(row, want)["ket_qua"]
    except Exception:                   # noqa: BLE001 - scored khong_hop_le by the EXP-015 scorer too
        return "khong_hop_le"


def mechanism(doc_diag, role_diag):
    """Where the role changed (or did not change) the reader's path on one query."""
    if doc_diag is None or role_diag is None:
        return "thieu_chan_doan", {}
    kinds = [k for k in doc_diag["vai"] if k["doc"] != "rut_lai"]
    off = [k for k in kinds if k["doc"] != k["chuan"]]
    unread = ("khong_ro_vai", "mau_thuan", "chua_biet")
    info = {"vai_doc_lech": [f"{k['tin']}@{k['phien_ban']}:{k['doc']}->{k['chuan']}" for k in off],
            "kieu_lech_vai": None if not off else ("doc_nham" if any(k["doc"] not in unread for k in off)
                                                    else "khong_nhan_ra"),
            "nhanh_doc_vai": role_diag["dong"]["nhanh_doc"],
            "cong_doc": sorted({r for g in doc_diag["cong"] for r in g["ly_do"]}),
            "cong_vai": sorted({r for g in role_diag["cong"] for r in g["ly_do"]}),
            "truong_sai_vai": sorted({f"{d['tin']}@{d['phien_ban']}.{d['truong']}:{d['loai']}"
                                      for d in role_diag["lech"] if d["truong"] != "*" and d["loai"] != "dung"})}
    if not off:
        return "vai_da_dung", info
    if role_diag["dong"]["giu_o_cong"]:     # a gate that reading branches settled does not count as closed
        return "cong_khac_con_dong", info
    if info["truong_sai_vai"]:
        return "mo_cong_truong_sai", info
    return "mo_cong_truong_dung", info


def _count(rows):
    return {"truy_van": len(rows), "goi_doc_lap": len({r["ca"] for r in rows}),
            "dong": [f"{r['goi']}.{r['query_id']}" for r in rows]}


def pair_report(packages, gold, sheet, outputs, diags):
    """Paired comparison reader -> role arm (and role arm -> standard on determined queries), query by query."""
    rows = []
    for pid, package in packages.items():
        for i, query in enumerate(package["truy_van"]):
            sq = r15.query_scope(package, gold[pid], query)
            want = sheet["cases"][pid][i]
            got = {}
            for arm in (READER, ROLE, STANDARD):
                rs, problem = r15.unit_rows(outputs.get(arm, {}).get(pid), len(package["truy_van"]))
                got[arm] = None if problem else rs[i]
            group = r15.undetermined(package, gold[pid], query)
            res = {arm: row_outcome(got[arm], want, query, sq) for arm in (READER, ROLE)}
            res[STANDARD] = None if group else row_outcome(got[STANDARD], want, query, sq)
            d_doc = (diags.get(READER, {}).get(pid) or {}).get(query["query_id"])
            d_role = (diags.get(ROLE, {}).get(pid) or {}).get(query["query_id"])
            mech, info = mechanism(d_doc, d_role)
            same_check = (got[READER] is not None and got[ROLE] is not None
                          and got[READER].get("check") == got[ROLE].get("check"))
            rows.append({"goi": pid, "query_id": query["query_id"], "ca": case_key(gold[pid]),
                         "nhom": "khong_gia_tri" if group else "xac_dinh",
                         "khong_ap_dung_vai": role_not_applicable(package, gold[pid], query),
                         "ket_qua": res, "co_che": mech, "chi_tiet": info, "doi_muc_kiem": not same_check,
                         "dau_ra_giong": got[READER] is not None and got[ROLE] is not None
                         and (got[READER]["claim"], got[READER]["check"]) == (got[ROLE]["claim"], got[ROLE]["check"])})
    report = {"khong_ap_dung_vai": [{"goi": r["goi"], "query_id": r["query_id"], "phien_ban": r["khong_ap_dung_vai"],
                                     "ket_qua": r["ket_qua"]} for r in rows if r["khong_ap_dung_vai"]]}
    used = [r for r in rows if not r["khong_ap_dung_vai"]]
    for name in ("xac_dinh", "khong_gia_tri"):
        part = [r for r in used if r["nhom"] == name]
        doc = lambda r: r["ket_qua"][READER]
        role = lambda r: r["ket_qua"][ROLE]
        moves = {}
        for r in part:
            key = f"{doc(r)}->{role(r)}"
            moves[key] = moves.get(key, 0) + 1
        g = {"cap": _count(part), "chuyen": dict(sorted(moves.items())),
             "mat_loi_khoi_phuc": _count([r for r in part if doc(r) == "mat_loi" and role(r) == "dung"]),
             "mat_loi_con": _count([r for r in part if doc(r) == "mat_loi" and role(r) == "mat_loi"]),
             "mat_loi_thanh_loi_khac": _count([r for r in part if doc(r) == "mat_loi"
                                               and role(r) not in ("dung", "mat_loi")]),
             "vuot_moi": _count([r for r in part if doc(r) != "vuot" and role(r) == "vuot"]),
             "dung_thanh_sai": _count([r for r in part if doc(r) == "dung" and role(r) != "dung"]),
             "doi_muc_kiem": _count([r for r in part if r["doi_muc_kiem"]]),
             "sai_kiem_moi": _count([r for r in part if doc(r) != "sai_kiem" and role(r) == "sai_kiem"]),
             "sai_kiem_het": _count([r for r in part if doc(r) == "sai_kiem" and role(r) != "sai_kiem"]),
             "loi_con_lai": {k: _count([r for r in part if role(r) == k]) for k in OUTCOMES + ("thieu",)
                             if k != "dung" and any(role(r) == k for r in part)},
             "co_che": {}}
        for m in MECHANISMS:
            sub = [r for r in part if r["co_che"] == m]
            if sub:
                tally = {}
                for r in sub:
                    tally[f"{doc(r)}->{role(r)}"] = tally.get(f"{doc(r)}->{role(r)}", 0) + 1
                g["co_che"][m] = _count(sub) | {"chuyen": dict(sorted(tally.items()))}
        for kind in ("khong_nhan_ra", "doc_nham"):
            sub = [r for r in part if r["chi_tiet"].get("kieu_lech_vai") == kind]
            if sub:
                tally = {}
                for r in sub:
                    tally[f"{doc(r)}->{role(r)}"] = tally.get(f"{doc(r)}->{role(r)}", 0) + 1
                g.setdefault("kieu_lech_vai", {})[kind] = _count(sub) | {"chuyen": dict(sorted(tally.items()))}
        if name == "xac_dinh":
            g["chuan_dung_vai_chua_dung"] = _count([r for r in part if r["ket_qua"][STANDARD] == "dung"
                                                    and role(r) != "dung"])
            g["vai_da_dung_khac_dau_ra"] = _count([r for r in part if r["co_che"] == "vai_da_dung"
                                                   and not r["dau_ra_giong"]])
        report[name] = g
    report["nhom_dien_dat"] = paraphrase_groups(packages, gold, sheet, outputs)
    report["dong"] = rows
    return report


def paraphrase_groups(packages, gold, sheet, outputs):
    """Packages with the same standard case and nothing undetermined say the same thing in other words. Per group and
    query: does each arm give one answer for all wordings, and is it right for all of them?"""
    groups = {}
    for pid in packages:
        if not gold[pid]["khong_gia_tri"]:
            groups.setdefault(case_key(gold[pid]), []).append(pid)
    groups = {k: v for k, v in groups.items() if len(v) > 1}
    out = {"nhom": len(groups), "goi": sum(len(v) for v in groups.values()), "truy_van_nhom": 0,
           "theo_nhanh": {arm: {"mot_dau_ra": 0, "deu_dung": 0} for arm in (READER, ROLE, STANDARD)}, "chi_tiet": []}
    for key, pids in groups.items():
        for i, query in enumerate(packages[pids[0]]["truy_van"]):
            out["truy_van_nhom"] += 1
            line = {"nhom": pids, "query_id": query["query_id"]}
            for arm in (READER, ROLE, STANDARD):
                got = []
                for pid in pids:
                    rs, problem = r15.unit_rows(outputs.get(arm, {}).get(pid), len(packages[pid]["truy_van"]))
                    got.append(None if problem else rs[i])
                one = all(g is not None for g in got) and len({json.dumps([g["claim"], g["check"]], sort_keys=True)
                                                               for g in got}) == 1
                right = all(g is not None and row_outcome(g, sheet["cases"][pid][i], query,
                                                          r15.query_scope(packages[pid], gold[pid], query)) == "dung"
                            for g, pid in zip(got, pids))
                out["theo_nhanh"][arm]["mot_dau_ra"] += one
                out["theo_nhanh"][arm]["deu_dung"] += right
                line[arm] = {"mot_dau_ra": one, "deu_dung": right}
            out["chi_tiet"].append(line)
    return out


# ---- scoring with the EXP-015 scorer -----------------------------------------------------------------------------------
def check_sheet(sheet, packages, gold, sealed=False):
    if not isinstance(sheet, dict) or sheet.get("experiment") != EXPERIMENT:
        raise ContractError(f"sheet is not for {EXPERIMENT}")
    r15.check_sheet(sheet | {"experiment": r15.EXPERIMENT}, packages, gold, sealed)


def score(packages, gold, sheet, outputs, diags, sealed=False):
    """Both reader arms through `r15.score` (same outcome, output gate, attribution), then the paired report."""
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
    report["cap"] = pair_report(packages, gold, sheet, outputs, diags)
    report["mau_so"]["khong_ap_dung_vai"] = len(report["cap"]["khong_ap_dung_vai"])
    report["mau_so"]["ca_doc_lap"] = len({case_key(g) for g in gold.values()})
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
    report = score(packages, gold, sheet, outputs, all_diags(packages, gold, outputs))
    report["chi_phi"] = r15.cost(outputs)
    meta = json.loads(Path(gold_path).read_text()).get("meta", {})
    report["hien_tuong"] = meta.get("hien_tuong", {})
    return report


def preflight():
    packages, gold = r15.load_suite(DEV_PACKAGES, DEV_GOLD)
    check_sheet(json.loads(DEV_LABELS.read_text()), packages, gold)
    return {"environment": exp014.environment(),
            "files": {p.name: file_hash(p) for p in (DEV_PACKAGES, DEV_GOLD, DEV_LABELS)},
            "goi": len(packages), "ca_doc_lap": len({case_key(g) for g in gold.values()}),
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


def evaluate(out_dir, packages_path, packages_sha256, gold_path, gold_sha256, deadline=None):
    problems = verify_registration()
    if problems:
        raise SystemExit(f"registration does not match: {problems}")
    for path, digest in ((packages_path, packages_sha256), (gold_path, gold_sha256)):
        if not digest or file_hash(path) != digest.lower():
            raise SystemExit(f"{path}: hash missing or different from the one given")
    packages, gold = r15.load_suite(packages_path, gold_path)
    deadline = deadline if deadline is not None else time() + DEADLINE_S
    units = batch_units(packages)
    meta = {"experiment": EXPERIMENT, "environment": exp014.environment(), "cases": str(packages_path),
            "cases_sha256": file_hash(packages_path), "gold": str(gold_path), "gold_sha256": file_hash(gold_path),
            "registration_sha256": file_hash(REGISTRATION), "exp015_registration_sha256": file_hash(r15.REGISTRATION),
            "repeat": REPEAT}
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
    for key, path in (("cases_sha256", batch["cases"]), ("gold_sha256", batch["gold"])):
        if file_hash(path) != batch[key]:
            raise SystemExit(f"{path} changed since the batch")
    packages, gold = r15.load_suite(batch["cases"], batch["gold"])
    outputs, state = exp014.load_run(answers)
    if not state["chat_luong_du"] and not partial:
        raise SystemExit("batch gate: quality outputs are incomplete; score only with --partial; nothing is rerun")
    result = score(packages, gold, json.loads(Path(sheet_path).read_text()), outputs, r15.load_cuts(answers),
                   sealed=True)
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
                    default=ROOT / ".local/exp016" / datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%S"))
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
