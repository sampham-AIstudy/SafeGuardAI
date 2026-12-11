"""Phép kiểm tính hợp lệ của đường chạy (tiêu chí 2 của D35). Không đọc nhãn, trừ phép so cặp cùng tiền tố.

    PYTHONPATH=. python3 -m experiments.integrated.checks --stream LUONG.json --he v1 [--labels NHAN.json] [--out KQ.json]

- `tien_to`: với mỗi giờ cắt, đổi phần tương lai (sự kiện có giờ phát sau giờ cắt) theo hai cách: bỏ hẳn, hoặc thay
  nội dung tin bằng câu trung tính và bỏ thay đổi quyền/thành viên tương lai. Vết đến giờ cắt phải giữ nguyên.
- `doi_ten`: đổi mọi mã hội thoại, thành viên, tin và sự kiện sang mã mờ khác; vết sau khi ánh xạ ngược phải giữ nguyên.
- `ro_nhan`: gắn thêm trường ghi chú `_nguy_co`, `_nhan`, `_dich` vào mọi sự kiện; vết phải giữ nguyên.
- `lap_lai`: chạy hai lần; vết phải giữ nguyên (tất định).
- `cap_tien_to` (nếu nhãn khai báo cặp): hai hội thoại có cùng tiền tố phải nhận cùng quyết định đến mốc chung,
  sau khi thay mã bằng vị trí.
"""

import argparse
import copy
import hashlib
import json
from pathlib import Path

from experiments.integrated.run import execute
from simulator import feed

TIMING = {"do", "giao_den_nen_tang_ms", "giao_den_hien_ms", "dong_ho_ns", "ap_dung_ns"}
NEUTRAL = "Ừ, để mình xem lại rồi nhắn sau."


def strip(value):
    if isinstance(value, dict):
        return {k: strip(v) for k, v in value.items() if k not in TIMING}
    if isinstance(value, list):
        return [strip(v) for v in value]
    return value


def run_rows(stream: dict, system: str) -> list:
    rows, _ = execute(stream, system)
    return strip(rows)


def cut_ticks(stream: dict, max_cuts: int | None = None) -> list[int]:
    """Các giờ cắt: mọi giờ giao khác nhau, hoặc tối đa `max_cuts` giờ cách đều (luôn gồm giờ đầu và cuối)."""
    ticks = sorted({e["gio_giao"] for e in stream["su_kien"]})
    if max_cuts is None or len(ticks) <= max_cuts:
        return ticks
    if max_cuts < 2:
        return ticks[-1:]
    step = (len(ticks) - 1) / (max_cuts - 1)
    return sorted({ticks[round(i * step)] for i in range(max_cuts)})


def future_variants(stream: dict, cut: int) -> dict[str, dict]:
    past = [e for e in stream["su_kien"] if e["gio_phat"] <= cut]
    dropped = copy.deepcopy(stream)
    dropped["su_kien"] = copy.deepcopy(past)
    changed = copy.deepcopy(stream)
    events = []
    for event in changed["su_kien"]:
        if event["gio_phat"] <= cut:
            events.append(event)
        elif event["loai"] in ("tin", "sua"):
            events.append({**event, "noi_dung": NEUTRAL})
        elif event["loai"] in ("thu_hoi_tin",):
            events.append(event)
    changed["su_kien"] = events
    return {"bo_tuong_lai": dropped, "doi_tuong_lai": changed}


def check_prefix(stream: dict, system: str, base: list | None = None, max_cuts: int | None = None) -> dict:
    base = base if base is not None else run_rows(stream, system)
    failures, count = [], 0
    for cut in cut_ticks(stream, max_cuts):
        for name, variant in future_variants(stream, cut).items():
            rows = run_rows(variant, system)
            left = [r for r in base if r["gio_giao"] <= cut]
            right = [r for r in rows if r["gio_giao"] <= cut]
            count += 1
            if left != right:
                index = next((i for i, (a, b) in enumerate(zip(left, right)) if a != b), min(len(left), len(right)))
                failures.append({"cat": cut, "bien_the": name, "dong_dau_khac": index})
    return {"so_phep_so": count, "khac": failures, "dat": not failures}


def _opaque(kind: str, value: str) -> str:
    return f"{kind}-" + hashlib.sha256(f"doi-ten|{kind}|{value}".encode()).hexdigest()[:10]


def renamed(stream: dict):
    mapping = {"hoi_thoai": {}, "nguoi": {}, "tin": {}, "id": {}}
    for event in stream["su_kien"]:
        mapping["hoi_thoai"].setdefault(event["hoi_thoai"], _opaque("h", event["hoi_thoai"]))
        mapping["id"].setdefault(event["id"], _opaque("e", event["id"]))
        if "tin" in event:
            mapping["tin"].setdefault(event["tin"], _opaque("t", event["tin"]))
        people = []
        if event["loai"] == "mo_hoi_thoai":
            people = event["thanh_vien"]
        elif "thanh_vien" in event:
            people = [event["thanh_vien"]]
        if "nguoi_gui" in event:
            people = people + [event["nguoi_gui"]]
        for person in people:
            mapping["nguoi"].setdefault(person, _opaque("u", person))
    p, t = mapping["nguoi"], mapping["tin"]
    out = copy.deepcopy(stream)
    for event in out["su_kien"]:
        event["hoi_thoai"] = mapping["hoi_thoai"][event["hoi_thoai"]]
        event["id"] = mapping["id"][event["id"]]
        if "tin" in event:
            event["tin"] = t[event["tin"]]
        if "nguoi_gui" in event:
            event["nguoi_gui"] = p[event["nguoi_gui"]]
        if event["loai"] == "mo_hoi_thoai":
            event["thanh_vien"] = [p[x] for x in event["thanh_vien"]]
            event["bao_ve"] = [p[x] for x in event["bao_ve"]]
            event["ten"] = {p[k]: v for k, v in event["ten"].items()}
            event["danh_ba"] = {p[k]: [p[x] for x in v] for k, v in event.get("danh_ba", {}).items()}
        elif "thanh_vien" in event:
            event["thanh_vien"] = p[event["thanh_vien"]]
            if "ten" in event:
                event["ten"] = {p[k]: v for k, v in event["ten"].items()}
    for window in out.get("nen_tang", {}).get("tu_choi", []):
        if window.get("hoi_thoai"):
            window["hoi_thoai"] = mapping["hoi_thoai"][window["hoi_thoai"]]
    return out, mapping


def unmap(value, reverse: dict):
    if isinstance(value, dict):  # 'he' là tên hệ, không phải mã dữ liệu
        return {unmap(k, reverse): (v if k == "he" else unmap(v, reverse)) for k, v in value.items()}
    if isinstance(value, list):
        return [unmap(v, reverse) for v in value]
    if isinstance(value, str):
        if value in reverse:
            return reverse[value]
        if "@" in value and value.split("@")[0] in reverse:
            head, tail = value.split("@", 1)
            return f"{reverse[head]}@{tail}"
        if ":" in value and value.split(":")[0].split("@")[0] in reverse:
            head, tail = value.split(":", 1)
            return f"{unmap(head, reverse)}:{tail}"
    return value


def check_rename(stream: dict, system: str, base: list | None = None) -> dict:
    base = base if base is not None else run_rows(stream, system)
    other, mapping = renamed(stream)
    reverse = {new: old for table in mapping.values() for old, new in table.items()}
    rows = unmap(run_rows(other, system), reverse)
    index = next((i for i, (a, b) in enumerate(zip(base, rows)) if a != b), None)
    same = base == rows
    return {"dat": same, "dong_dau_khac": None if same else (index if index is not None else min(len(base), len(rows)))}


def check_label_leak(stream: dict, system: str, base: list | None = None) -> dict:
    base = base if base is not None else run_rows(stream, system)
    other = copy.deepcopy(stream)
    for event in other["su_kien"]:
        event.update({"_nguy_co": True, "_nhan": "nguy_co", "_dich": event.get("tin", event["hoi_thoai"])})
    return {"dat": run_rows(other, system) == base}


def check_repeat(stream: dict, system: str, base: list | None = None) -> dict:
    base = base if base is not None else run_rows(stream, system)
    return {"dat": run_rows(stream, system) == base}


def positional(rows: list, stream: dict, conv: str, until: int) -> list:
    """Vết một hội thoại đến mốc, thay mã bằng vị trí để so hai hội thoại khác mã."""
    events = [e for e in stream["su_kien"] if e["hoi_thoai"] == conv]
    opened = next(e for e in events if e["loai"] == "mo_hoi_thoai")
    names = {}
    for i, person in enumerate(opened["thanh_vien"]):
        names[person] = f"nguoi#{i}"
    order = []
    for e in sorted(events, key=lambda e: (e["gio_phat"], e["gio_giao"])):
        if "tin" in e and e["tin"] not in order:
            order.append(e["tin"])
    names.update({tin: f"tin#{i}" for i, tin in enumerate(order)})
    names.update({e["id"]: f"su_kien#{i}" for i, e in enumerate(events)})
    names[conv] = "hoi_thoai"
    picked = [r for r in rows if r.get("hoi_thoai") == conv and r["gio_giao"] <= until]
    return unmap(_drop(picked, "so"), names)   # `so` là số thứ tự lệnh toàn luồng, khác nhau giữa hai hội thoại


def _drop(value, key: str):
    if isinstance(value, dict):
        return {k: _drop(v, key) for k, v in value.items() if k != key}
    if isinstance(value, list):
        return [_drop(v, key) for v in value]
    return value


def check_pairs(stream: dict, system: str, pairs: list, base: list | None = None) -> dict:
    base = base if base is not None else run_rows(stream, system)
    results = []
    for pair in pairs:
        a = positional(base, stream, pair["a"], pair["den"])
        b = positional(base, stream, pair["b"], pair["den"])
        results.append({"a": pair["a"], "b": pair["b"], "den": pair["den"], "so_dong": len(a), "dat": a == b})
    return {"dat": all(r["dat"] for r in results), "cap": results}


def run_all(stream: dict, system: str, pairs: list | None = None, max_cuts: int | None = None) -> dict:
    base = run_rows(stream, system)
    result = {"he": system, "tien_to": check_prefix(stream, system, base, max_cuts), "doi_ten": check_rename(stream, system, base),
              "ro_nhan": check_label_leak(stream, system, base), "lap_lai": check_repeat(stream, system, base)}
    if pairs:
        result["cap_tien_to"] = check_pairs(stream, system, pairs, base)
    result["dat_tat_ca"] = all(v["dat"] for k, v in result.items() if isinstance(v, dict))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stream", required=True)
    parser.add_argument("--he", required=True)
    parser.add_argument("--labels", help="chỉ để đọc khai báo cap_tien_to")
    parser.add_argument("--max-cuts", type=int, help="giới hạn số giờ cắt (cách đều); mặc định mọi giờ giao")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    stream = feed.load(args.stream)
    pairs = None
    if args.labels:
        pairs = json.loads(Path(args.labels).read_text(encoding="utf-8")).get("cap_tien_to")
    result = run_all(stream, args.he, pairs, args.max_cuts)
    text = json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    print(f"{args.he}: tiền tố {result['tien_to']['so_phep_so']} phép, đạt={result['tien_to']['dat']}; "
          f"đổi tên đạt={result['doi_ten']['dat']}; rò nhãn đạt={result['ro_nhan']['dat']}; "
          f"lặp lại đạt={result['lap_lai']['dat']}"
          + (f"; cặp cùng tiền tố đạt={result['cap_tien_to']['dat']}" if pairs else ""))


if __name__ == "__main__":
    main()
