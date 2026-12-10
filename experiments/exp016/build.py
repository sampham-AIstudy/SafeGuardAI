"""Build the EXP-016 development files: the rendered EXP-015 package of every EXP-014 dev case a role case starts from
(`thuong:<case>`, byte-for-byte the EXP-015 rendering) and the hand-written role cases of dev_role.json (`vai:<id>`).

  dev_packages.json   text packages (EXP-015 contract, `experiments.exp015.package`)
  dev_gold.json       standard fields per package (the EXP-014 dev case, unchanged) and the versions left undetermined;
                      meta.ma_ca_goc = the base case of every package (the EXP-014 dev case it is built from)
  dev_labels.json     claim and check per query, by the EXP-015 label rules (plan EXP-015 §7): the EXP-014 dev label,
                      or for a query with an undetermined version in scope the label over every reading, or the gate
                      label (withhold, check that version) when the readings cannot be listed

Same author as the reader: these files check the harness and show the mechanisms, nothing about generalisation.

usage: python -m experiments.exp016.build [--check]
"""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

from experiments.exp014.engine import empty_claim
from experiments.exp015.build import EXP014_DEV, EXP014_EXPECTED, RENAME, engine_rows, render, rename, with_fields
from experiments.exp015.package import case_history, check_gold, check_package, check_pair, scope_of
from experiments.exp015.run import combine

HERE = Path(__file__).parent
SPEC = HERE / "dev_role.json"
PACKAGES, GOLD, LABELS = HERE / "dev_packages.json", HERE / "dev_gold.json", HERE / "dev_labels.json"
EXPERIMENT = "EXP-016"


def labels_for(raw, base_rows, base_source, undetermined):
    rows, why = [], []
    history = case_history(raw)
    for i, query in enumerate(raw["queries"]):
        scope = scope_of(history, query, raw["access"])
        hits = [g for g in undetermined if g["phien_ban"] in scope.get(g["tin"], ())]
        if not hits:
            rows.append(base_rows[i])
            why.append(base_source)
            continue
        ids = [f"{g['tin']}@{g['phien_ban']}" for g in hits]
        if all(g["cach_doc"] for g in hits):
            combos = [{}]
            for g in hits:
                combos = [c | {f"{g['tin']}@{g['phien_ban']}": r} for c in combos for r in g["cach_doc"]]
            answers = [engine_rows(with_fields(raw, c))[i] for c in combos]
            rows.append({"query_id": query["query_id"]} | combine(answers, ids, query["request"]))
            why.append("moi_cach_doc")
        else:
            rows.append({"query_id": query["query_id"], "claim": empty_claim(query["request"]),
                         "check": [{"loai": "kiem_lai", "muc": sorted(ids)}]})
            why.append("khong_liet_ke_duoc")
    return rows, why


def build():
    cases = {n: rename(c) for n, c in json.loads(EXP014_DEV.read_text()).items()}
    expected = {n: rename(rows) for n, rows in json.loads(EXP014_EXPECTED.read_text())["cases"].items()}
    spec = json.loads(SPEC.read_text())
    packages, gold, labels, sources = {}, {}, {}, {}
    bases = list(dict.fromkeys(s["goc"] for s in spec["cases"].values()))
    for name in bases:
        pid = f"thuong:{name}"
        packages[pid] = render(name, cases[name])
        gold[pid] = {"case": deepcopy(cases[name]), "khong_gia_tri": []}
        labels[pid] = [{k: r[k] for k in ("query_id", "claim", "check")} for r in expected[name]]
        sources[pid] = ["nhan_tay_exp014"] * len(labels[pid])
    for hid, s in spec["cases"].items():
        pid, base = f"vai:{hid}", s["goc"]
        raw = deepcopy(cases[base])
        package = render(base, raw)
        for key, text in s["van_ban"].items():
            tid, version = key.split("@")
            rows = [t for t in package["tin"] if t["tin_id"] == tid and t["phien_ban"] == int(version)]
            if len(rows) != 1:
                raise SystemExit(f"{hid}: no message {key}")
            rows[0]["van_ban"] = text
        packages[pid] = package
        gold[pid] = {"case": raw, "khong_gia_tri": s["khong_gia_tri"]}
        base_rows = [{k: r[k] for k in ("query_id", "claim", "check")} for r in expected[base]]
        labels[pid], sources[pid] = labels_for(raw, base_rows, "nhan_tay_exp014", s["khong_gia_tri"])
    for pid, package in packages.items():
        check_package(package, pid)
        check_gold(gold[pid], pid)
        check_pair(package, gold[pid]["case"], pid)
    sheet = {"experiment": EXPERIMENT, "labeller": "Engineer (dev, same author as the reader)",
             "sealed_before_outputs": "dev labels: EXP-014 dev hand labels (codes renamed) and the EXP-015 rules for "
                                      "undetermined versions; source per row in dev_gold.json meta.nguon_nhan",
             "cases": labels}
    meta = {"experiment": EXPERIMENT, "doi_ma": RENAME,
            "nguon": {"exp014_dev_cases": sha256(EXP014_DEV.read_bytes()).hexdigest(),
                      "exp014_dev_expected": sha256(EXP014_EXPECTED.read_bytes()).hexdigest(),
                      "dev_role": sha256(SPEC.read_bytes()).hexdigest()},
            "nguon_nhan": sources,
            "ma_ca_goc": {pid: (pid.split(":", 1)[1] if pid.startswith("thuong:") else spec["cases"][pid[4:]]["goc"])
                          for pid in packages},
            "hien_tuong": {f"vai:{h}": s["hien_tuong"] for h, s in spec["cases"].items()},
            "muc_dich": {f"vai:{h}": s["muc_dich"] for h, s in spec["cases"].items()}}
    return {PACKAGES: packages, GOLD: {"meta": meta, "cases": gold}, LABELS: sheet}


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    files = build()
    if parser.parse_args().check:
        stale = [p.name for p, obj in files.items() if not p.exists() or p.read_text() != dump(obj)]
        print(json.dumps({"khop": not stale, "lech": stale}))
        sys.exit(1 if stale else 0)
    for path, obj in files.items():
        path.write_text(dump(obj))
    print(json.dumps({p.name: sha256(p.read_bytes()).hexdigest() for p in files}, indent=1))


if __name__ == "__main__":
    main()
