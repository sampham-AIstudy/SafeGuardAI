"""Công cụ chạy: phát một luồng hư cấu qua một hệ và nền tảng mô phỏng, ghi vết và phép đo. Không đọc nhãn.

    PYTHONPATH=. python3 -m experiments.integrated.run --stream LUONG.json --he v1 --out THU_MUC [--pace-ms 0]

Ghi vào THU_MUC (phải chưa tồn tại hoặc rỗng):
- `vet.jsonl`: một dòng cho mỗi lượt xử lý (sự kiện nền tảng giao, kể cả bản trùng, bản bị giấu, bản cấp lại, và
  lượt hẹn giờ): ứng viên, quyết định theo người nhận, lệnh gửi nền tảng, sự kiện gốc và số lần gửi, kết quả nền
  tảng, lúc hiện, thời gian, CPU, RSS, độ dài tiền tố, hàng đợi, lỗi. Không chứa nội dung tin hệ không được đọc.
- `nen_tang.jsonl`: nhật ký lệnh nền tảng nhận (chấp nhận/từ chối, lý do, số sự kiện đã giao trước lệnh, tick
  hiển thị, đồng hồ lúc nhận và lúc áp lên màn hình).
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


def _origin(release: int, tick: int, event_id: str | None) -> dict:
    return {"su_kien": event_id, "gio_giao": tick, "ns": release, "lan": 0}


def execute(stream: dict, system_name: str, pace_ms: float = 0.0, trace_memory: bool = False):
    """Chạy trong tiến trình hiện tại; trả (vết, nền tảng). Không nhận nhãn.

    Hệ nhận dãy `Platform.feed` (đã chiếu trường và quyền). Mỗi lệnh gửi nền tảng được nối về sự kiện gốc: sự
    kiện vừa giao, hoặc với lượt hẹn giờ thử lại thì sự kiện gốc của lần gửi bị từ chối tạm thời trước đó.
    """
    system = make(system_name)
    plat = Platform(stream)
    by_tick: dict[int, list[dict]] = {}
    for tick, event in plat.feed:
        by_tick.setdefault(tick, []).append(event)
    end = stream["ket_thuc"]
    rows, sends = [], []
    wake_at: set[int] = set()
    retry: dict[tuple, dict] = {}   # (hội thoại, người nhận) -> gốc của lệnh đang chờ thử lại
    start_ns = time.perf_counter_ns()
    if trace_memory:
        tracemalloc.start()
    for tick in range(end):
        group = by_tick.get(tick, [])
        if not group and tick not in wake_at and not plat.due(tick):
            continue
        scheduled = start_ns + int(tick * pace_ms * 1e6)
        if pace_ms > 0:
            delay = scheduled - time.perf_counter_ns()
            if delay > 0:
                time.sleep(delay / 1e9)
            release = scheduled
        else:
            release = time.perf_counter_ns()
        plat.advance(tick)
        work = [("su_kien", e) for e in group] + ([("hen_gio", None)] if tick in wake_at else [])
        wake_at.discard(tick)
        for index, (kind, event) in enumerate(work):
            begin = time.perf_counter_ns()
            cpu = time.thread_time_ns()
            if trace_memory:
                tracemalloc.reset_peak()
            error = None
            if kind == "su_kien":
                plat.handed += 1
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
                    key = (command["hoi_thoai"], command["nguoi_nhan"])
                    origin = (_origin(release, tick, event["id"]) if kind == "su_kien"
                              else retry.get(key) or _origin(release, tick, None))
                    origin["lan"] += 1
                    try:
                        response = plat.command(command, tick)
                        state = system.feedback(command, want, response, tick)
                        entry = plat.log[-1]
                    except Exception as exc:  # lỗi gửi cũng là vết
                        response = {"chap_nhan": False, "ly_do": "loi_gui"}
                        state = {"trang_thai": "loi", "ly_do": f"{type(exc).__name__}: {exc}"}
                        entry = None
                    if state.get("trang_thai") == "se_thu_lai":
                        retry[key] = origin
                    else:
                        retry.pop(key, None)
                    record = {"lenh": command, "nen_tang": response, "he_ghi": state,
                              "goc": {"su_kien": origin["su_kien"], "gio_giao": origin["gio_giao"],
                                      "lan_gui": origin["lan"]},
                              "so": None if entry is None else entry["so"],
                              "giao_den_nen_tang_ms": None if entry is None
                              else round((entry["dong_ho_ns"] - origin["ns"]) / 1e6, 4)}
                    sent.append(record)
                    sends.append((record, origin["ns"]))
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
    for record, origin_ns in sends:   # lúc thay đổi thực sự áp lên màn hình
        entry = plat.log[record["so"]] if record["so"] is not None else None
        if entry is None or not entry["chap_nhan"]:
            record["hien_thi"] = {"trang_thai": "khong_nhan"}
        elif entry["ap_dung_ns"] is None:
            record["hien_thi"] = {"trang_thai": "chua_hien_truoc_ket_thuc", "hien_tu": entry["hien_tu"]}
        else:
            record["hien_thi"] = {"trang_thai": "da_hien", "hien_tu": entry["hien_tu"],
                                  "tick_giao_den_hien": entry["hien_tu"] - record["goc"]["gio_giao"]}
            record["giao_den_hien_ms"] = round((entry["ap_dung_ns"] - origin_ns) / 1e6, 4)
    return rows, plat


def summarize(rows: list, plat: Platform, stream: dict, wall_ns: int, cpu_ns: int, rss_start: int) -> dict:
    measures = [r["do"] for r in rows if "do" in r]
    sends = [dict(s, lenh_gio=r["gio_giao"]) for r in rows for s in r.get("gui", [])]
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
        "giao_den_hien_ms": percentiles([s["giao_den_hien_ms"] for s in accepted if "giao_den_hien_ms" in s]),
        "tick_giao_den_nhan": percentiles([s["lenh_gio"] - s["goc"]["gio_giao"] for s in accepted]),
        "tick_giao_den_hien": percentiles([s["hien_thi"]["tick_giao_den_hien"] for s in accepted
                                           if s["hien_thi"]["trang_thai"] == "da_hien"]),
        "hien_thi": {"da_hien": sum(s["hien_thi"]["trang_thai"] == "da_hien" for s in sends),
                     "nhan_nhung_chua_hien_truoc_ket_thuc": sum(
                         s["hien_thi"]["trang_thai"] == "chua_hien_truoc_ket_thuc" for s in sends),
                     "khong_nhan": sum(s["hien_thi"]["trang_thai"] == "khong_nhan" for s in sends),
                     "nhan_sau_thu_lai": sum(s["nen_tang"]["chap_nhan"] and s["goc"]["lan_gui"] > 1 for s in sends),
                     "bi_tu_choi_han": sum(s["he_ghi"].get("trang_thai") == "bi_tu_choi" for s in sends),
                     "cho_thu_lai": sum(s["he_ghi"].get("trang_thai") == "se_thu_lai" for s in sends)},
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
