"""Đếm đường gọi và so nguồn thực giao, không dùng hành động làm nhãn đúng."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys


def audit(folder):
    manifest = json.loads((folder / "manifest.json").read_text())
    rows = list(map(json.loads, (folder / "trace.jsonl").read_text().splitlines()))
    events = ("co_bang", "co_yeu_cau", "mat_quyen_anh", "co_lai_quyen_anh")
    expected = list(product(("clef", "control"), ("A-A", "A-B", "B-A", "B-B"), events))
    if [(r["mode"], r["case"], r["event"]) for r in rows] != expected[:len(rows)]:
        raise ValueError("Sai thứ tự hoặc trùng lượt")
    sources, counts, totals = {}, Counter(), Counter()
    for r in rows:
        key = (r["case"], r["event"])
        counts[r["mode"], r["action"]] += 1
        for step in r["trace"]:
            stage = step["stage"]
            if stage == "relation":
                if r["mode"] != "clef":
                    raise ValueError("Đối chứng đã dùng Clef")
                totals["clef"] += 1
                totals["clef_tokens"] += step["usage"]["input_tokens"]
            if stage not in ("s2", "s2_invalid"):
                continue
            ids = step["input_sources"]
            if r["event"] == "mat_quyen_anh" and any(i.endswith("/f1") for i in ids):
                raise ValueError("Ảnh đã thu quyền vẫn được gửi")
            if r["mode"] == "control" and key in sources:
                totals["pairs"] += 1
                totals["same_sources"] += int(sources[key] == ids)
            sources[key] = ids
            totals[stage] += 1
            for field in ("input_tokens", "output_tokens", "generation_ms", "load_ms"):
                totals[field] += step["usage"].get(field, 0)
    return {"simulated": manifest["simulated"], "rows": len(rows),
            "actions": {"/".join(k): v for k, v in counts.items()}, "usage": dict(totals)}


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2))
