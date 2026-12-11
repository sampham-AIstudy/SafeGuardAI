"""Công cụ chạy: phát một luồng hư cấu qua một hệ và nền tảng mô phỏng, ghi vết và phép đo. Không đọc nhãn.

    PYTHONPATH=. python3 -m experiments.integrated.run --stream LUONG.json --he v1 --out THU_MUC [--pace-ms 0]

Ghi vào THU_MUC (phải chưa tồn tại hoặc rỗng):
- `vet.jsonl`: một dòng cho mỗi lượt xử lý (sự kiện giao, kể cả bản trùng, và lượt hẹn giờ): ứng viên, quyết định
  theo người nhận, lệnh gửi nền tảng, kết quả nền tảng, thời gian, CPU, RSS, độ dài tiền tố, hàng đợi, lỗi.
- `nen_tang.jsonl`: nhật ký lệnh nền tảng nhận (chấp nhận/từ chối, lý do, tick hiển thị).
- `man_hinh.json`: lịch sử thẻ thực sự hiển thị theo hội thoại và người nhận.
- `do_dac.json`: tổng hợp hiệu năng và mẫu số.
- `manifest.json`: băm luồng, commit mã, môi trường, tham số.
"""

import argparse
import json
import os
from pathlib import Path
import platform as host
import resource
import subprocess
import sys
import time
import tracemalloc

from experiments.integrated.baselines import Keyword, Silent
from experiments.integrated.v1 import V1
from simulator import feed
from simulator.platform import Platform

SYSTEMS = {"v1": V1, "im_lang": Silent, "tu_khoa": Keyword}


def make(name: str):
    if name not in SYSTEMS:
        raise ValueError(f"hệ không có: {name}; chọn trong {sorted(SYSTEMS)}")
    return SYSTEMS[name]()


def _rss_kb() -> int:
    """Đỉnh RSS của chính tiến trình (VmHWM, KB). `ru_maxrss` trên Linux giữ đỉnh của tiến trình cha qua
    fork/exec nên chỉ dùng khi không có /proc."""
    try:
        with open("/proc/self/status", encoding="ascii") as handle:
            for line in handle:
                if line.startswith("VmHWM:"):
                    return int(line.split()[1])
    except OSError:
        pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def _git() -> dict:
    try:
        rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL).strip()
        dirty = subprocess.check_output(["git", "status", "--porcelain", "--", "experiments/integrated", "simulator"],
                                        text=True, stderr=subprocess.DEVNULL).strip()
        return {"commit": rev, "ma_chua_commit": bool(dirty)}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "ma_chua_commit": None}


def percentiles(values: list) -> dict | None:
    if not values:
        return None
    ordered = sorted(values)

    def pick(q):
        return ordered[min(len(ordered) - 1, max(0, round(q * (len(ordered) - 1))))]
    return {"n": len(ordered), "p50": pick(0.5), "p95": pick(0.95), "max": ordered[-1],
            "tong": sum(ordered), "tb": round(sum(ordered) / len(ordered), 3)}


def execute(stream: dict, system_name: str, pace_ms: float = 0.0, trace_memory: bool = False):
    """Chạy trong tiến trình hiện tại; trả (vết, nền tảng). Không nhận nhãn."""
    system = make(system_name)
    plat = Platform(stream)
    by_tick: dict[int, list[dict]] = {}
    for tick, event in feed.deliveries(stream):
        by_tick.setdefault(tick, []).append(event)
    end = stream["ket_thuc"]
    rows = []
    wake_at: set[int] = set()
    start_ns = time.perf_counter_ns()
    if trace_memory:
        tracemalloc.start()
    for tick in range(end):
        group = by_tick.get(tick, [])
        if not group and tick not in wake_at:
            continue
        scheduled = start_ns + int(tick * pace_ms * 1e6)
        if pace_ms > 0:
            delay = scheduled - time.perf_counter_ns()
            if delay > 0:
                time.sleep(delay / 1e9)
            release = scheduled
        else:
            release = time.perf_counter_ns()
        work = [("su_kien", e) for e in group] + ([("hen_gio", None)] if tick in wake_at else [])
        wake_at.discard(tick)
        for index, (kind, event) in enumerate(work):
            begin = time.perf_counter_ns()
            cpu = time.thread_time_ns()
            if trace_memory:
                tracemalloc.reset_peak()
            error = None
            try:
                outputs = [system.handle(event, tick)] if kind == "su_kien" else system.wake(tick)
            except Exception as exc:  # vết phải giữ cả lỗi
                error = f"{type(exc).__name__}: {exc}"
                outputs = []
            decided = time.perf_counter_ns()
            item_rows = []
            if error is not None:
                item_rows.append({"he": system_name, "su_kien": event["id"] if event else None, "loai": kind,
                                  "hoi_thoai": event["hoi_thoai"] if event else None, "gio_giao": tick,
                                  "loi": error, "quyet_dinh": []})
            for output in outputs:
                sent = []
                for command, want in output.commands:
                    try:
                        response = plat.command(command, tick)
                        state = system.feedback(command, want, response)
                    except Exception as exc:  # lỗi gửi cũng là vết
                        response = {"chap_nhan": False, "ly_do": "loi_gui"}
                        state = {"trang_thai": "loi", "ly_do": f"{type(exc).__name__}: {exc}"}
                    shown_ns = plat.log[-1]["dong_ho_ns"] if response.get("ly_do") != "loi_gui" else None
                    sent.append({"lenh": command, "nen_tang": response, "he_ghi": state,
                                 "giao_den_nen_tang_ms": None if shown_ns is None else round((shown_ns - release) / 1e6, 4)})
                row = dict(output.trace)
                row["gui"] = sent
                item_rows.append(row)
            if system.wakes:
                wake_at.add(tick + 1)
            finished = time.perf_counter_ns()
            measure = {"cho_ms": round((begin - release) / 1e6, 4), "quyet_dinh_ms": round((decided - begin) / 1e6, 4),
                       "giao_den_quyet_dinh_ms": round((decided - release) / 1e6, 4),
                       "xu_ly_ms": round((finished - begin) / 1e6, 4),
                       "cpu_ms": round((time.thread_time_ns() - cpu) / 1e6, 4),
                       "rss_dinh_kb": _rss_kb(), "hang_doi_con": len(work) - index - 1}
            if trace_memory:
                measure["py_heap_dinh_kb"] = round(tracemalloc.get_traced_memory()[1] / 1024, 1)
            for row in item_rows:
                row["do"] = measure
            rows.extend(item_rows)
    if trace_memory:
        tracemalloc.stop()
    return rows, plat


def summarize(rows: list, plat: Platform, stream: dict, wall_ns: int, cpu_ns: int, rss_start: int) -> dict:
    measures = [r["do"] for r in rows if "do" in r]
    sends = [s for r in rows for s in r.get("gui", [])]
    accepted = [s for s in sends if s["nen_tang"]["chap_nhan"]]
    rejected = {}
    for s in sends:
        if not s["nen_tang"]["chap_nhan"]:
            rejected[s["nen_tang"]["ly_do"]] = rejected.get(s["nen_tang"]["ly_do"], 0) + 1
    actions = {}
    for s in accepted:
        actions[s["lenh"]["hanh_dong"]] = actions.get(s["lenh"]["hanh_dong"], 0) + 1
    convs = {e["hoi_thoai"] for e in stream["su_kien"]}
    return {
        "mau_so": {"hoi_thoai": len(convs), "su_kien_trong_tep": len(stream["su_kien"]),
                   "su_kien_khac_id": len({e["id"] for e in stream["su_kien"]}),
                   "luot_xu_ly": len(rows), "luot_su_kien": sum(r["loai"] != "hen_gio" for r in rows),
                   "luot_hen_gio": sum(r["loai"] == "hen_gio" for r in rows),
                   "ban_trung": sum(bool(r.get("trung")) for r in rows),
                   "loi": sum(bool(r.get("loi")) for r in rows),
                   "het_ngan_sach": sum(bool(r.get("tien_to", {}).get("het_ngan_sach")) for r in rows),
                   "lenh_gui": len(sends), "lenh_chap_nhan": len(accepted), "lenh_theo_hanh_dong": actions,
                   "lenh_bi_tu_choi": rejected, "tick_mo_phong": stream["ket_thuc"]},
        "thoi_gian_ms": {key: percentiles([m[key] for m in measures])
                         for key in ("cho_ms", "quyet_dinh_ms", "giao_den_quyet_dinh_ms", "xu_ly_ms", "cpu_ms")},
        "giao_den_nen_tang_ms": percentiles([s["giao_den_nen_tang_ms"] for s in accepted
                                             if s["giao_den_nen_tang_ms"] is not None]),
        "hang_doi_con": percentiles([m["hang_doi_con"] for m in measures]),
        "tien_to_tin": percentiles([r["tien_to"]["tin"] for r in rows if "tien_to" in r]),
        "tien_to_ky_tu": percentiles([r["tien_to"]["ky_tu"] for r in rows if "tien_to" in r]),
        "toan_bo": {"dong_ho_ms": round(wall_ns / 1e6, 3), "cpu_tien_trinh_ms": round(cpu_ns / 1e6, 3),
                    "rss_dau_kb": rss_start, "rss_dinh_kb": _rss_kb(),
                    "py_heap_dinh_kb": max((m["py_heap_dinh_kb"] for m in measures if "py_heap_dinh_kb" in m),
                                           default=None)},
    }


def screens(plat: Platform) -> dict:
    result = {}
    for (conv, recipient), history in plat.history.items():
        result.setdefault(conv, {})[recipient] = [
            {"hien_tu": tick, "the": None if card is None else {
                "noi_dung": card.noi_dung, "muc_kiem": list(card.muc_kiem), "can_cu": list(card.can_cu),
                "phien_ban": card.phien_ban}} for tick, card in history]
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stream", required=True)
    parser.add_argument("--he", required=True, choices=sorted(SYSTEMS))
    parser.add_argument("--out", required=True)
    parser.add_argument("--pace-ms", type=float, default=0.0, help="mili giây đồng hồ cho mỗi tick; 0 = nhanh nhất")
    parser.add_argument("--tracemalloc", action="store_true", help="đo thêm đỉnh heap Python mỗi lượt (chậm hơn)")
    args = parser.parse_args(argv)
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        parser.error(f"{out} đã có dữ liệu; chọn thư mục mới")
    rss_start = _rss_kb()
    stream = feed.load(args.stream)
    wall, cpu = time.perf_counter_ns(), time.process_time_ns()
    rows, plat = execute(stream, args.he, args.pace_ms, args.tracemalloc)
    wall, cpu = time.perf_counter_ns() - wall, time.process_time_ns() - cpu
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "vet.jsonl", "w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    with open(out / "nen_tang.jsonl", "w", encoding="utf-8") as handle:
        for row in plat.log:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    (out / "man_hinh.json").write_text(json.dumps(screens(plat), ensure_ascii=False, indent=1, sort_keys=True),
                                       encoding="utf-8")
    summary = summarize(rows, plat, stream, wall, cpu, rss_start)
    (out / "do_dac.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    manifest = {"he": args.he, "luong": os.path.abspath(args.stream), "luong_sha256": feed.sha256_file(args.stream),
                "pace_ms": args.pace_ms, "tracemalloc": args.tracemalloc, **_git(),
                "moi_truong": {"python": sys.version.split()[0], "he_dieu_hanh": host.platform(),
                               "cpu_logic": os.cpu_count(), "may": host.machine()},
                "nhan_duoc_doc": False}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True),
                                       encoding="utf-8")
    m = summary["mau_so"]
    print(f"{args.he}: {m['luot_xu_ly']} lượt, {m['lenh_chap_nhan']}/{m['lenh_gui']} lệnh được nhận, "
          f"{m['loi']} lỗi, {summary['toan_bo']['dong_ho_ms']} ms, RSS đỉnh {summary['toan_bo']['rss_dinh_kb']} KB -> {out}")


if __name__ == "__main__":
    main()
