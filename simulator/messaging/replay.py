"""Phát lại một luồng `lab-messaging/1`, `/2` hoặc `/3` độc lập với Lab: dựng nền tảng, kiểm byte tệp, chiếu sang V1, chạy Simulator.

    PYTHONPATH=. python3 -m simulator.messaging.replay LUONG.json [--he v1] [--out THU_MUC]

In tóm tắt JSON: sự thật nền tảng (tin, phiên bản, quyền, băm tệp), luồng V1 đã chiếu và kết quả Simulator
(`experiments.integrated.run.execute`, mã đã đăng ký, không sửa). Với `lab-messaging/2`, tóm tắt nền tảng có
thêm quan hệ trả lời và biên nhận đã ghi; với `lab-messaging/3`, thêm các hội thoại, hội thoại của từng tin và quan hệ
chuyển tiếp. Với `--out`, ghi thêm `luong_v1.json`,
`vet.jsonl` và `tom_tat.json`.
"""

import argparse
import json
from pathlib import Path
import sys

from simulator import feed
from simulator.messaging import protocol
from simulator.messaging.project import project_all


def load(path) -> dict:
    with open(path, encoding="utf-8") as handle:
        stream = json.load(handle)
    problems = protocol.validate(stream)
    if problems:
        raise ValueError("luồng nền tảng không hợp lệ:\n- " + "\n- ".join(problems[:20]))
    return stream


def v1_stream(stream: dict) -> tuple[dict, object, object]:
    """Luồng `safeguard-stream/1` của V1 chiếu từ luồng nền tảng; trả (luồng, trạng thái, phép chiếu)."""
    events, state, projection = project_all(stream["su_kien"])
    projected = {"schema": feed.SCHEMA, "hu_cau": True, "ket_thuc": stream["ket_thuc"],
                 "nen_tang": stream.get("nen_tang", {"tre_hien_thi": 0}), "su_kien": events}
    return projected, state, projection


def run(stream: dict, system: str = "v1") -> dict:
    """Phát lại đầy đủ; trả kết quả tất định (không có đồng hồ thực)."""
    from simulator.lab.engine import simulate   # nhập muộn: tránh vòng nhập khi Lab dùng mô-đun này
    problems = protocol.validate(stream)
    data, asset_problems = protocol.decode_assets(stream)
    projected, state, projection = v1_stream(stream)
    problems += [f"luồng V1: {p}" for p in feed.validate(projected)]
    needed = state.assets()
    missing = sorted(k for k in needed if k not in data)
    sim = simulate(projected, system) if not problems else None
    return {"loi": problems + asset_problems, "nen_tang": state.summary(), "luong_v1": projected,
            "tep": {"tong": len(needed), "thieu": missing,
                    "bam": {k: protocol.sha256(data[k]) for k in sorted(needed) if k in data}},
            "anh_xa": {"ban": {f"{t}@{b}": v for (t, b), v in sorted(projection.version_map.items())},
                       "su_kien": projection.produced},
            "mo_phong": sim}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stream")
    parser.add_argument("--he", default="v1")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    stream = load(args.stream)
    result = run(stream, args.he)
    sim = result.pop("mo_phong")
    summary = {"he": args.he, "loi": result["loi"], "tep": result["tep"], "anh_xa": result["anh_xa"],
               "so_tin": len(result["nen_tang"]["tin"]), "su_kien_v1": len(result["luong_v1"]["su_kien"]),
               "luot_xu_ly": len(sim["vet"]) if sim else None,
               "lenh": [s["lenh"] for s in sim["lenh"]] if sim else None,
               "man_hinh": sim["man_hinh"] if sim else None}
    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=False)
        (out / "luong_v1.json").write_text(json.dumps(result["luong_v1"], ensure_ascii=False, indent=1), encoding="utf-8")
        with open(out / "vet.jsonl", "w", encoding="utf-8") as handle:
            for row in sim["vet"] if sim else []:
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
        (out / "tom_tat.json").write_text(json.dumps({**summary, "nen_tang": result["nen_tang"]}, ensure_ascii=False,
                                                     indent=1), encoding="utf-8")
    json.dump(summary, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 1 if result["loi"] or result["tep"]["thieu"] else 0


if __name__ == "__main__":
    sys.exit(main())
