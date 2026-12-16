"""Check the local control trace against the M3 plan and export the figures for the Lead."""

import argparse
from collections import Counter
import json
from pathlib import Path

from experiments.m3_diagnostic import runner, score
from experiments.m3_diagnostic.local_controls import CONTROLS


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(run, package):
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    require(not manifest["simulated"], "A real inference trace is required.")
    require(manifest["package"]["manifest_sha256"] == package["manifest_sha256"], "Wrong locked package.")
    require(manifest["protocol_sha256"] == runner.file_digest(runner.PROTOCOL), "Wrong protocol version.")
    require(manifest["generation"] == {"do_sample": False, "max_new_tokens": 2048, "max_context": 8192},
            "Wrong generation settings.")
    rows = runner.read_jsonl(run / "trace.jsonl")
    calls = {c["key"]: c for c in runner.plan(package) if c["backend"] in CONTROLS}
    require([r["key"] for r in rows] == list(calls), "Requests missing, duplicated or out of order.")
    verified, totals = {}, {}
    for row in rows:
        key = row["key"]
        call = calls[key]
        model = manifest["models"][call["backend"]]
        require((row["model"], row["revision"]) == (model["id"], model["revision"]), f"Wrong model revision at {key}")
        fields = ("backend", "family", "method", "cases", "step")
        require(all(row[f] == call[f] for f in fields), f"Wrong arm at {key}")
        prior = None
        if "prior_from" in call:
            previous = verified[call["prior_from"]]
            if previous["status"] != "skipped":
                expected_answer = previous.get("answer") if previous["status"] == "ok" else None
                prior = runner.prior_of(expected_answer)
                require(row.get("prior") == prior and row["prior_status"] == previous["status"],
                        f"Wrong carried prior at {key}")
        if row.get("request") is not None:
            sources = call["sources"]
            expected = runner.sanitize(runner.build_messages(
                call["family"], call["method"], call["axes"], call["question"], sources, package["images"], prior))
            require(row["request"] == expected and row["source_ids"] == [source["id"] for source in sources],
                    f"Wrong sources or prompt at {key}")
            require(row["request_sha256"] == runner.digest(runner.canonical(expected).encode()),
                    f"Wrong prompt hash at {key}")
        else:
            require(row["status"] == "skipped", f"Sent request without content at {key}")
        usage = row.get("usage", {})
        if "input_tokens" in usage or "output_tokens" in usage:
            require(usage["input_tokens"] + 2048 <= 8192 and 0 <= usage["output_tokens"] <= 2048,
                    f"Wrong token limit at {key}")
        if row["status"] == "ok":
            expected = runner.check_answer(runner.final_json(row["raw"]), call["family"], call["axes"])
            require(row["answer"] == expected, f"Parsed JSON differs from the raw output at {key}")
        verified[key] = row

    for name in CONTROLS:
        mine = [row for row in rows if row["backend"] == name]
        totals[name] = {
            "rows": len(mine), "attempted": sum("sent_at" in row for row in mine),
            "status": Counter(row["status"] for row in mine),
            "early": Counter(row["status"] for row in mine if row["step"] == 1),
            "late": Counter(row["status"] for row in mine if row["step"] == 2),
            "unknown_source_ids": sum(bool(row.get("unknown_ids")) for row in mine),
            "empty_prior_after_error": sum(row.get("prior_status") not in (None, "ok") for row in mine),
            "max_input_tokens": max(row.get("usage", {}).get("input_tokens", 0) for row in mine),
            "max_output_tokens": max(row.get("usage", {}).get("output_tokens", 0) for row in mine),
        }
    return {"control_totals": totals, "logical_requests_match": len(rows), "scope": "pre_card",
            "trace_sha256": runner.file_digest(run / "trace.jsonl"),
            "manifest_sha256": runner.file_digest(run / "manifest.json"),
            "verify_code_sha256": runner.file_digest(__file__),
            "score_code_sha256": runner.file_digest(score.__file__)}, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--package", type=Path, default=runner.PACKAGE)
    args = parser.parse_args()
    audit, rows = verify(args.run, runner.load_package(args.package))
    package_manifest = json.loads((args.package / "manifest.local.json").read_text(encoding="utf-8"))
    answer_digest = runner.file_digest(args.package / runner.LABEL_FILE)
    require(answer_digest == package_manifest["files"][runner.LABEL_FILE], "Wrong answer key hash before scoring.")
    audit["answer_key_sha256"] = answer_digest
    audit["blind_rows"] = score.blind_export(rows, args.run, seed=3)
    mechanical = score.score(args.run, args.package)
    for name, value in (("compliance.local.json", audit), ("scores.local.json", mechanical)):
        with (args.run / name).open("x", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2)
    print(json.dumps(audit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
