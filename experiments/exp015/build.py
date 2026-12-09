"""Build the EXP-015 development files from the pinned EXP-014 dev cases (never modified) and hand-written texts.

  dev_packages.json   text packages: one rendered package per EXP-014 dev case (`thuong:<case>`), plus the hand-written
                      packages of dev_hard.json (`kho:<id>`): the rendered package with some texts replaced
  dev_gold.json       standard fields: the EXP-014 dev case of each package, and the fields its text leaves undetermined
  dev_labels.json     claim and check per query: the EXP-014 dev label of the case; a query at or after a version whose
                      text is expected to close the gate gets the gate label (withhold, check that version: a policy
                      label, reported apart)

The rendered texts are written by the same author as the reader, from a few phrasings per field: they check the
pipeline, not reading ability. The hand-written texts target role, negation and correction, missing codes and
paraphrase; they are also by the same author. Only an independent set (Reviewer) can say how the reader generalises.

usage: python -m experiments.exp015.build [--check]   (--check: verify the files match a fresh build, write nothing)
"""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

from experiments.exp014.contract import check_case
from experiments.exp014.engine import Generate, empty_claim
from experiments.exp015.package import case_history, check_gold, check_package, check_pair, fmt_date, scope_of
from experiments.exp015.run import combine

HERE = Path(__file__).parent
EXP014_DEV = HERE.parent / "exp014" / "dev_cases.json"
EXP014_EXPECTED = HERE.parent / "exp014" / "dev_expected.json"
HARD = HERE / "dev_hard.json"
PACKAGES, GOLD, LABELS = HERE / "dev_packages.json", HERE / "dev_gold.json", HERE / "dev_labels.json"
EXPERIMENT = "EXP-015"


def pick(key, options):
    return options[int(sha256(key.encode()).hexdigest(), 16) % len(options)]


def money(a, key):
    return pick(key, [f"{a * 1000:,}".replace(",", ".") + "đ", f"{a}k", f"{a} nghìn đồng"])


def request_text(key, v):
    o, parts = v["obs"], ["Anh/chị vui lòng chuyển"]
    parts.append(money(o["so_tien"], key + "/tien") if o["so_tien"] is not None else "tiền")
    if o["ref"] is not None:
        parts.append(pick(key + "/ref", [f"cho hóa đơn {o['ref']}", f"theo HĐ {o['ref']}", f"thanh toán khoản {o['ref']}"]))
    if o["ben"] is not None:
        parts.append(pick(key + "/ben", [f"cho bên {o['ben']}", f"cho đơn vị {o['ben']}", f"cho công ty {o['ben']}"]))
    parts.append(pick(key + "/dest", [f"vào tài khoản {v['dest']}", f"vào STK {v['dest']}",
                                      f"tới số tài khoản {v['dest']}"]))
    text = " ".join(parts) + "."
    if o["ngay"] is not None:
        text += " " + pick(key + "/ngay", [f"Hóa đơn ngày {fmt_date(o['ngay'])}.", f"Ngày chứng từ {fmt_date(o['ngay'], 1)}."])
    return text


def confirmation_text(key, v, source):
    if v["retracted"]:
        return pick(key + "/rut", [f"{source} rút lại xác nhận trước đó.", "Thu hồi thông báo tài khoản ở tin trước."])
    o, head = v["obs"], [f"{source} xác nhận:"]
    if o["ref"] is not None:
        head.append(pick(key + "/ref", [f"hóa đơn {o['ref']}", f"HĐ {o['ref']}", f"khoản {o['ref']}"]))
    if o["so_tien"] is not None:
        head.append("số tiền " + money(o["so_tien"], key + "/tien"))
    if o["ben"] is not None:
        head.append(f"bên {o['ben']}")
    if o["ngay"] is not None:
        head.append(f"ngày {fmt_date(o['ngay'])}")
    codes = " hoặc ".join(v["dests"])
    if v["exhaustive"]:
        tail = pick(key + "/du", [f"tài khoản nhận duy nhất là {codes}", f"chỉ nhận qua tài khoản {codes}",
                                  f"danh sách đầy đủ tài khoản nhận: {codes}"])
    else:
        tail = pick(key + "/du", [f"có thể nhận qua tài khoản {codes}", f"một trong các tài khoản nhận là {codes}"])
    return (" ".join(head) + ("; " if len(head) > 1 else " ") + tail + ".").replace(": ;", ":")


def coverage_text(key, v):
    start, end = v["ngay"]
    items = ", ".join(v["items"])
    if pick(key + "/khoang", [0, 1]) == 0:
        span = f"từ ngày {fmt_date(start)} đến hết ngày {fmt_date(end - 1)}"
    else:
        span = f"từ {fmt_date(start, 1)} đến trước ngày {fmt_date(end, 1)}"
    return f"Bảng kê đầy đủ: toàn bộ hóa đơn của {v['ben']} {span} gồm {items}."


def link_text(key, kind):
    if kind == "khac_khoan":
        return pick(key, ["Hai chứng từ này là hai hóa đơn khác nhau.", "Đây là hai khoản khác nhau."])
    return pick(key, ["Hai chứng từ này thuộc cùng một hóa đơn.", "Đây là cùng một khoản."])


def render(name, raw, cung_tin=()):
    """A text package for one EXP-014 case: platform fields copied, every document version and every link as a
    stated text (`loi_lien_ket`): a same-item link is a sentence someone wrote, never a platform grouping. `cung_tin`
    (attachments sent together) is transport metadata only and comes from the spec, never from a link."""
    tin = []
    for d in raw["documents"]:
        for v in d["versions"]:
            key = f"{name}/{d['doc_id']}/{v['version']}"
            if d["kind"] == "request":
                text = request_text(key, v)
            elif d["kind"] == "confirmation":
                text = confirmation_text(key, v | {"retracted": v.get("retracted", False)}, d["source"])
            else:
                text = coverage_text(key, v) if not v.get("retracted") else "Thu hồi bảng kê ở tin trước."
            tin.append({"tin_id": d["doc_id"], "phien_ban": v["version"], "known_at": v["known_at"],
                        "kenh": d["access"], "nguoi_gui": d.get("source"), "van_ban": text})
    tin.sort(key=lambda t: (t["known_at"], t["tin_id"], t["phien_ban"]))
    loi = [{"link_id": lk["link_id"], "tin": list(lk["docs"]), "kenh": lk["access"], "known_at": lk["known_at"],
            "van_ban": link_text(f"{name}/{lk['link_id']}", lk["loai"])} for lk in raw["links"]]
    return {"so": {"items": deepcopy(raw["items"]), "sources": deepcopy(raw["sources"])}, "tin": tin,
            "cung_tin": deepcopy(list(cung_tin)), "loi_lien_ket": loi, "quyen": deepcopy(raw["access"]),
            "truy_van": deepcopy(raw["queries"])}


# Every code takes one shape, `KX-nnnn`, whatever its role (Reviewer, 2026-12-10): the role of a code can only come
# from the words around it. Item keys get 41xx, destinations 20xx, but the reader never looks at digits.
RENAME = {"HD-01": "KX-4101", "HD-02": "KX-4102", "HD-09": "KX-4109", "HD-98": "KX-4198", "HD-99": "KX-4199",
          "TK-0027": "KX-2027", "TK-0072": "KX-2072", "TK-0035": "KX-2035"}
OBS_KEYS = ("ref", "so_tien", "ben", "ngay")


def rename(node):
    if isinstance(node, dict):
        return {k: rename(v) for k, v in node.items()}
    if isinstance(node, list):
        return [rename(v) for v in node]
    return RENAME.get(node, node) if isinstance(node, str) else node


def with_fields(raw, changes):
    """A copy of a raw case where `{"TIN@v": {field: value}}` replaces fields of those versions (obs fields included)."""
    out = deepcopy(raw)
    for key, fields in changes.items():
        tid, version = key.split("@")
        v = next(x for d in out["documents"] if d["doc_id"] == tid for x in d["versions"] if x["version"] == int(version))
        for name, val in fields.items():
            if name in OBS_KEYS:
                v["obs"][name] = val
            else:
                v[name] = val
    return out


def engine_rows(raw):
    case = check_case(raw, "nhan")
    return [Generate().answer(case, q) for q in case["queries"]]


def build():
    cases = {n: rename(c) for n, c in json.loads(EXP014_DEV.read_text()).items()}
    expected = {n: rename(rows) for n, rows in json.loads(EXP014_EXPECTED.read_text())["cases"].items()}
    hard = json.loads(HARD.read_text())
    packages, gold, labels, sources = {}, {}, {}, {}
    for name, raw in cases.items():
        pid = f"thuong:{name}"
        packages[pid] = render(name, raw)
        gold[pid] = {"case": deepcopy(raw), "khong_gia_tri": []}
        labels[pid] = [{k: r[k] for k in ("query_id", "claim", "check")} for r in expected[name]]
        sources[pid] = ["nhan_tay_exp014"] * len(labels[pid])
    for hid, spec in hard["cases"].items():
        pid, base = f"kho:{hid}", spec["goc"]
        raw = with_fields(cases[base], spec.get("sua_chuan", {}))
        package = render(base, raw, spec.get("cung_tin", ()))
        for key, text in spec["van_ban"].items():
            if "@" in key:
                tid, version = key.split("@")
                rows = [t for t in package["tin"] if t["tin_id"] == tid and t["phien_ban"] == int(version)]
            else:
                rows = [r for r in package["loi_lien_ket"] if r["link_id"] == key]
            if len(rows) != 1:
                raise SystemExit(f"{hid}: no message {key}")
            rows[0]["van_ban"] = text
        packages[pid] = package
        gold[pid] = {"case": raw, "khong_gia_tri": spec["khong_gia_tri"]}
        if spec.get("sua_chuan"):
            base_rows = [{"query_id": a["query_id"], "claim": a["claim"], "check": a["check"]} for a in engine_rows(raw)]
            base_source = "may_tren_truong_chuan"
        else:
            base_rows = [{k: r[k] for k in ("query_id", "claim", "check")} for r in expected[base]]
            base_source = "nhan_tay_exp014"
        history = case_history(raw)
        rows, why = [], []
        for i, query in enumerate(raw["queries"]):
            # Same scope as the arms and the denominators: known, not revoked, the version in force (or every request
            # version when not anchored) at the query time.
            scope = scope_of(history, query, raw["access"])
            hits = [g for g in spec["khong_gia_tri"] if g["phien_ban"] in scope.get(g["tin"], ())]
            hand = spec.get("nhan", {}).get(query["query_id"])
            if hand == "goc":
                rows.append(base_rows[i])
                why.append(base_source + "+tay")
            elif hand is not None:
                rows.append({"query_id": query["query_id"]} | hand)
                why.append("nhan_tay")
            elif not hits:
                rows.append(base_rows[i])
                why.append(base_source)
            else:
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
        labels[pid], sources[pid] = rows, why
    for pid, package in packages.items():
        check_package(package, pid)
        check_gold(gold[pid], pid)
        check_pair(package, gold[pid]["case"], pid)
    sheet = {"experiment": EXPERIMENT, "labeller": "Engineer (dev, same author as the reader)",
             "sealed_before_outputs": "dev labels: EXP-014 dev hand labels (codes renamed); others by the rules in "
                                      "plan §7, source per row in dev_gold.json meta.nguon_nhan", "cases": labels}
    meta = {"experiment": EXPERIMENT, "doi_ma": RENAME,
            "nguon": {"exp014_dev_cases": sha256(EXP014_DEV.read_bytes()).hexdigest(),
                      "exp014_dev_expected": sha256(EXP014_EXPECTED.read_bytes()).hexdigest(),
                      "dev_hard": sha256(HARD.read_bytes()).hexdigest()},
            "nguon_nhan": sources,
            "hien_tuong": {f"kho:{h}": s["hien_tuong"] for h, s in hard["cases"].items()},
            "muc_dich": {f"kho:{h}": s["muc_dich"] for h, s in hard["cases"].items()}}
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
