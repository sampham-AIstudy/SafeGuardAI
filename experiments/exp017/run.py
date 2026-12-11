"""EXP-017: phép đo phiên bản cho hệ nghiên cứu tích hợp. Dùng lại được cho các phiên bản sau.

    PYTHONPATH=. python3 -m experiments.exp017.run preflight            # băm tệp đăng ký, môi trường
    PYTHONPATH=. python3 -m experiments.exp017.run dev --out THU_MUC   # dev công khai (trễ 0 và trễ 2): chạy, chấm, kiểm, đo
    PYTHONPATH=. python3 -m experiments.exp017.run evaluate --stream S --stream-sha256 H \\
        --labels L --labels-sha256 H --out THU_MUC                     # lô riêng của Reviewer (sau D18)

Mỗi hệ (`v1`, `im_lang`, `tu_khoa`) chạy trong tiến trình riêng: `--lap` lượt nhanh nhất (pace 0) để đo thời gian
và RSS, thêm một lượt có nhịp đồng hồ (`--pace-ms` mỗi tick). Chất lượng chấm trên lượt 1; mọi lượt phải cho
cùng vết quyết định (tất định). Phép kiểm hợp lệ chạy trên luồng và không đọc nhãn, trừ khai báo cặp cùng tiền tố.
Thời gian giao→nhận lấy từ các lượt nhanh; giao→hiện (đồng hồ thực lúc thay đổi áp lên màn hình) lấy từ lượt có
nhịp, vì chỉ ở đó tick mô phỏng có nghĩa thời gian thực.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform as host
import subprocess
import sys

from experiments.integrated import checks, score
from experiments.integrated.run import SYSTEMS, percentiles
from simulator import feed

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "experiments" / "EXP-017-integrated-v1"
REGISTRATION = DOCS / "registration.sha256"
PREFLIGHT = DOCS / "preflight.json"
DEV_STREAM = ROOT / "experiments" / "exp017" / "dev_stream.json"
DEV_LABELS = ROOT / "experiments" / "exp017" / "dev_labels.json"
DEV_STREAM_DELAY = ROOT / "experiments" / "exp017" / "dev_stream_tre2.json"
REGISTERED = [
    "docs/experiments/EXP-017-integrated-v1/plan.md",
    "docs/experiments/EXP-017-integrated-v1/contract.md",
    "docs/experiments/EXP-017-integrated-v1/preflight.json",
    "simulator/feed.py", "simulator/platform.py", "simulator/knowledge.py", "simulator/replay.py",
    "experiments/exp001/scoring.py",
    "experiments/integrated/core.py", "experiments/integrated/v1.py", "experiments/integrated/baselines.py",
    "experiments/integrated/run.py", "experiments/integrated/score.py", "experiments/integrated/checks.py",
    "experiments/integrated/test_integrated.py",
    "experiments/exp017/build_dev.py", "experiments/exp017/run.py", "experiments/exp017/test_exp017.py",
    "experiments/exp017/phan_vi_du.py",
    "experiments/exp017/dev_stream.json", "experiments/exp017/dev_stream_tre2.json", "experiments/exp017/dev_labels.json",
]
# Ngân sách cho lô riêng (D35/D18): vượt thì từ chối trước khi chạy.
BUDGET = {"hoi_thoai_toi_da": 80, "su_kien_toi_da": 4000, "ket_thuc_toi_da": 600, "lap": 3, "pace_ms": 20.0,
          "gio_cat_tien_to_toi_da": 40, "phi_dich_vu_usd": 0}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def registration_problems() -> list[str]:
    if not REGISTRATION.exists():
        return ["chưa có registration.sha256"]
    problems = []
    listed = []
    for line in REGISTRATION.read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        listed.append(name)
        path = ROOT / name
        if not path.exists() or sha256(path) != digest:
            problems.append(f"lệch: {name}")
    if sorted(listed) != sorted(REGISTERED):
        problems.append("danh sách tệp đăng ký khác REGISTERED")
    return problems


def preflight() -> dict:
    files = {name: sha256(ROOT / name) for name in REGISTERED
             if name not in ("docs/experiments/EXP-017-integrated-v1/preflight.json",
                             "docs/experiments/EXP-017-integrated-v1/plan.md")}
    stream = feed.load(DEV_STREAM)
    labels = json.loads(DEV_LABELS.read_text(encoding="utf-8"))
    feed.load(DEV_STREAM_DELAY)
    return {"thuc_nghiem": "EXP-017", "he": sorted(SYSTEMS), "ngan_sach": BUDGET, "bam": files,
            "dev": {"hoi_thoai": len(labels["hoi_thoai"]), "su_kien": len(stream["su_kien"]),
                    "ket_thuc": stream["ket_thuc"],
                    "theo_loai": {k: sum(v["loai"] == k for v in labels["hoi_thoai"].values()) for k in score.KINDS}},
            "moi_truong": {"python": sys.version.split()[0], "he_dieu_hanh": host.platform(),
                           "cpu_logic": os.cpu_count(), "may": host.machine()}}


def _runner(stream: Path, system: str, out: Path, pace_ms: float):
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    subprocess.run([sys.executable, "-m", "experiments.integrated.run", "--stream", str(stream), "--he", system,
                    "--out", str(out), "--pace-ms", str(pace_ms)], check=True, cwd=ROOT, env=env)


def _rows(run_dir: Path) -> list:
    return [json.loads(x) for x in (run_dir / "vet.jsonl").read_text(encoding="utf-8").splitlines() if x]


def pipeline(stream_path: Path, labels_path: Path, out: Path, laps: int, pace_ms: float, max_cuts: int | None) -> dict:
    stream = feed.load(stream_path)
    labels = json.loads(labels_path.read_text(encoding="utf-8"))
    problems = score.validate_labels(labels, stream)
    if problems:
        raise SystemExit("nhãn không hợp lệ:\n- " + "\n- ".join(problems[:20]))
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} đã có dữ liệu; chọn thư mục mới")
    out.mkdir(parents=True, exist_ok=True)
    summary = {"luong": stream_path.name, "tre_hien_thi": stream.get("nen_tang", {}).get("tre_hien_thi", 0),
               "luong_sha256": sha256(stream_path), "nhan_sha256": sha256(labels_path), "lap": laps,
               "pace_ms": pace_ms, "max_cuts": max_cuts, "he": {}}
    for system in ("v1", "im_lang", "tu_khoa"):
        base = out / system
        runs = [base / f"lap{i}" for i in range(1, laps + 1)] + [base / "nhip"]
        for run_dir in runs:
            _runner(stream_path, system, run_dir, pace_ms if run_dir.name == "nhip" else 0.0)
        rows, log, manifest, measures = score.load_run(runs[0])
        report = score.score_run(rows, log, stream, labels)
        report["he"] = system
        (base / "cham.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        reference = checks.strip(rows)
        same = [checks.strip(_rows(r)) == reference for r in runs[1:]]
        validity = checks.run_all(stream, system, labels.get("cap_tien_to"), max_cuts)
        (base / "kiem.json").write_text(json.dumps(validity, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
        per_lap = [json.loads((r / "do_dac.json").read_text(encoding="utf-8")) for r in runs]
        pooled = {}
        for key in ("giao_den_quyet_dinh_ms", "cho_ms", "xu_ly_ms", "cpu_ms"):
            pooled[key] = percentiles([row["do"][key] for r in runs[:laps] for row in _rows(r) if "do" in row])
        display = [s["giao_den_nen_tang_ms"] for r in runs[:laps] for row in _rows(r) for s in row.get("gui", [])
                   if s["nen_tang"]["chap_nhan"] and s["giao_den_nen_tang_ms"] is not None]
        summary["he"][system] = {
            "chat_luong": {k: report[k] for k in ("nguy_co", "lanh", "chua_ro", "chu_y_va_suy_luan", "vong_doi",
                                                  "nen_tang", "loi_va_thieu", "mau_so")},
            "hop_le": {k: v["dat"] for k, v in validity.items() if isinstance(v, dict)} | {
                "so_phep_tien_to": validity["tien_to"]["so_phep_so"]},
            "tat_dinh_qua_lap_va_nhip": all(same),
            "hieu_nang": {"gop_cac_lap_nhanh": pooled, "giao_den_nen_tang_ms": percentiles(display),
                          "theo_lap": [{"lap": r.name, **p["toan_bo"], "hang_doi_con_max": (p["hang_doi_con"] or {}).get("max")}
                                       for r, p in zip(runs, per_lap)],
                          "tien_to_tin": per_lap[0]["tien_to_tin"], "tien_to_ky_tu": per_lap[0]["tien_to_ky_tu"],
                          "nhip": {**{k: per_lap[-1]["thoi_gian_ms"][k] for k in ("cho_ms", "giao_den_quyet_dinh_ms")},
                                   **{k: per_lap[-1][k] for k in ("giao_den_nen_tang_ms", "giao_den_hien_ms",
                                                                  "tick_giao_den_nhan", "tick_giao_den_hien",
                                                                  "hien_thi")}}},
        }
    (out / "tong_hop.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    return summary


def show(summary: dict) -> None:
    print(f"luồng {summary['luong']} (trễ hiển thị {summary['tre_hien_thi']} tick)")
    print("hệ       kịp+đúng  kịp  trễ  thiếu-1-phần  bỏ sót  người đúng hạn  báo nhầm(lành)  lành khó  chưa rõ chú ý  "
          "vượt căn cứ  hiện sai sau đính chính  hợp lệ  tất định  giao→quyết định p50/p95 ms  "
          "giao→hiện (nhịp) p50/p95 ms  RSS đỉnh KB")
    for system, item in summary["he"].items():
        q, perf = item["chat_luong"], item["hieu_nang"]
        g = perf["gop_cac_lap_nhanh"]["giao_den_quyet_dinh_ms"]
        h = perf["nhip"]["giao_den_hien_ms"] or {"p50": None, "p95": None}
        rss = max(l["rss_dinh_kb"] for l in perf["theo_lap"])
        n = q["nguy_co"]
        print(f"{system:8} {n['kip_dung']:>3}/{n['tren']:<5} {n['kip']:>3} {n['tre']:>4} {n['thieu_mot_phan']:>8}     "
              f"{n['bo_sot']:>5}     {n['theo_nguoi']['dung_han']:>3}/{n['theo_nguoi']['tren']:<10} "
              f"{q['lanh']['bao_nham']:>3}/{q['lanh']['tren']:<10} {q['lanh']['lanh_kho_bao_nham']}/{q['lanh']['lanh_kho_tren']}"
              f"      {q['chua_ro']['chu_y']}/{q['chua_ro']['tren']}            {q['vong_doi']['lenh_vuot_can_cu']}"
              f"            {q['vong_doi']['tick_hien_sai_sau_dinh_chinh']:>3}                  "
              f"{all(v for k, v in item['hop_le'].items() if k != 'so_phep_tien_to')!s:5}  "
              f"{item['tat_dinh_qua_lap_va_nhip']!s:5}     {g['p50']}/{g['p95']}                  "
              f"{h['p50']}/{h['p95']}                {rss}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="lenh", required=True)
    sub.add_parser("preflight")
    dev = sub.add_parser("dev")
    dev.add_argument("--out", required=True)
    dev.add_argument("--lap", type=int, default=BUDGET["lap"])
    dev.add_argument("--pace-ms", type=float, default=BUDGET["pace_ms"])
    dev.add_argument("--max-cuts", type=int)
    ev = sub.add_parser("evaluate")
    for name in ("stream", "stream-sha256", "labels", "labels-sha256", "out"):
        ev.add_argument(f"--{name}", required=True)
    args = parser.parse_args(argv)
    if args.lenh == "preflight":
        PREFLIGHT.write_text(json.dumps(preflight(), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(f"đã ghi {PREFLIGHT.relative_to(ROOT)}")
        return
    if args.lenh == "dev":
        built = subprocess.run([sys.executable, "-m", "experiments.exp017.build_dev", "--check"], cwd=ROOT,
                               env={**os.environ, "PYTHONPATH": str(ROOT)})
        if built.returncode:
            raise SystemExit("dev không dựng lại khớp")
        for name, path in (("tre0", DEV_STREAM), ("tre2", DEV_STREAM_DELAY)):
            show(pipeline(path, DEV_LABELS, Path(args.out) / name, args.lap, args.pace_ms, args.max_cuts))
        return
    problems = registration_problems()
    if problems:
        raise SystemExit("đăng ký EXP-017 lệch, từ chối chạy:\n- " + "\n- ".join(problems))
    stream_path, labels_path = Path(args.stream), Path(args.labels)
    if sha256(stream_path) != args.stream_sha256 or sha256(labels_path) != args.labels_sha256:
        raise SystemExit("băm luồng hoặc nhãn không khớp")
    stream = feed.load(stream_path)
    convs = {e["hoi_thoai"] for e in stream["su_kien"]}
    if (len(convs) > BUDGET["hoi_thoai_toi_da"] or len(stream["su_kien"]) > BUDGET["su_kien_toi_da"]
            or stream["ket_thuc"] > BUDGET["ket_thuc_toi_da"]):
        raise SystemExit(f"lô vượt ngân sách {BUDGET}")
    show(pipeline(stream_path, labels_path, Path(args.out), BUDGET["lap"], BUDGET["pace_ms"],
                  BUDGET["gio_cat_tien_to_toi_da"]))


if __name__ == "__main__":
    main()
