"""Check platform exports outside Lab. Rebuild state, verify bytes and project to the V1 stream
format. Old Cores are retired (#8914): this tool no longer runs any Core.

    PYTHONPATH=. python3 -m simulator.messaging.replay LUONG.json [--out THU_MUC]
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
        raise ValueError("invalid platform stream:\n- " + "\n- ".join(problems[:20]))
    return stream


def v1_stream(stream: dict) -> tuple[dict, object, object]:
    """Return the projected safeguard-stream/1, platform state and projection."""
    events, state, projection = project_all(stream["su_kien"])
    projected = {"schema": feed.SCHEMA, "hu_cau": True, "ket_thuc": stream["ket_thuc"],
                 "nen_tang": stream.get("nen_tang", {"tre_hien_thi": 0}), "su_kien": events}
    return projected, state, projection


def run(stream: dict, system: str | None = None) -> dict:
    """Return deterministic export checks without wall-clock data. No Core runs."""
    if system is not None:
        raise ValueError(f"core_cu_da_tat: không chạy lại Core cũ ({system})")
    problems = protocol.validate(stream)
    data, asset_problems = protocol.decode_assets(stream)
    projected, state, projection = v1_stream(stream)
    problems += [f"V1 stream: {p}" for p in feed.validate(projected)]
    needed = state.assets()
    missing = sorted(k for k in needed if k not in data)
    sim = None
    return {"loi": problems + asset_problems, "nen_tang": state.summary(), "luong_v1": projected,
            "tep": {"tong": len(needed), "thieu": missing,
                    "bam": {k: protocol.sha256(data[k]) for k in sorted(needed) if k in data}},
            "anh_xa": {"ban": {f"{t}@{b}": v for (t, b), v in sorted(projection.version_map.items())},
                       "su_kien": projection.produced},
            "mo_phong": sim}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stream")
    parser.add_argument("--he", default=None, help="đã tắt: Core cũ không chạy lại")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    if args.he is not None:
        parser.error("core_cu_da_tat: --he đã tắt, công cụ chỉ kiểm luồng và tệp")
    stream = load(args.stream)
    result = run(stream)
    sim = result.pop("mo_phong")
    summary = {"he": None, "loi": result["loi"], "tep": result["tep"], "anh_xa": result["anh_xa"],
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
