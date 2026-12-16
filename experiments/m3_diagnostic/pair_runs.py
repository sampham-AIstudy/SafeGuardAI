"""Join two real M3 traces for blind reading, keeping the configuration and errors of each source apart."""
import argparse
import json
import os
from pathlib import Path

from .runner import PACKAGE, file_digest, load_package, plan, read_jsonl
from .score import blind_export


def pair(live, local, output, seed):
    os.umask(0o077)
    calls = {c["key"]: c for c in plan(load_package(PACKAGE))}
    sources, rows = [], {}
    for folder, allowed in ((live, {"omni", "clef"}), (local, {"qwen3_4b", "qwen3_vl_4b"})):
        manifest = folder / "manifest.json"
        meta = json.loads(manifest.read_text())
        if meta["simulated"] is not False:
            raise ValueError("A simulated run is included.")
        shared = {k: meta[k] for k in ("package", "protocol_sha256", "generation", "prompts")}
        if sources and shared != sources[0]["shared"]:
            raise ValueError("Package, protocol or shared configuration differ.")
        trace = folder / "trace.jsonl"
        sources.append({"folder": str(folder), "shared": shared, "manifest_sha256": file_digest(manifest),
                        "trace_sha256": file_digest(trace)})
        for r in read_jsonl(trace):
            k = r["key"]
            if k in rows or r["backend"] not in allowed or any(
                    r[i] != calls[k][i] for i in ("backend", "family", "method", "cases", "step")):
                raise ValueError(f"Duplicate or wrong arm {k}")
            # Keep raw outputs in the separate traces. Do not put partial generations into the annotation package.
            rows[k] = {name: value for name, value in r.items() if name != "raw"}
    if rows.keys() != calls.keys():
        raise ValueError(f"Missing {len(calls.keys() - rows.keys())} requests.")
    output.mkdir(exist_ok=False)
    ordered = [rows[k] for k in calls]
    (output / "trace.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ordered))
    (output / "sources.local.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2))
    return blind_export(ordered, output, seed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("live", "local", "output"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--seed", type=int, default=3)
    args = parser.parse_args()
    print(pair(args.live, args.local, args.output, args.seed))
