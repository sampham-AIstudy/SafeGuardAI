"""Command line for the evaluation suite. Run from the project root:

    python -m evaluation.suite <command> ...

See evaluation/suite/README.md.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from . import compare as compare_mod
from . import data, report, runner, sampling
from .contract import ContractError
from .registry import DATA_ROOT, Registry, context
from .runs import RUNS_ROOT, history, resolve


def _print(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True))


def _system_cmd(args) -> list[str]:
    cmd = list(args.cmd or [])
    if not cmd:
        raise ContractError("give the system command after --")
    return cmd


def cmd_list(reg, args):
    out = {"benchmarks": {}, "errors": reg.errors}
    for bid, b in sorted(reg.benchmarks.items()):
        out["benchmarks"][bid] = {"version": b.version, "files": len(b.files),
                                  "conditions": {c.id: {"split": c.split, "scorer": c.scorer,
                                                        "scorer_status": c.scorer_status,
                                                        "metrics": list(c.metrics)}
                                                 for c in b.conditions.values()}}
    _print(out)
    return 0


def cmd_verify(reg, args):
    ids = args.benchmarks or sorted(reg.benchmarks)
    cache = data.VerifyCache(args.data_root / "cache" / "verify.json")
    ok, out = True, {}
    for bid in ids:
        b = reg.get(bid)
        r = data.verify(b.files, args.data_root, full=args.full, cache=cache)
        ok &= r["ok"]
        out[bid] = {"ok": r["ok"], "lock_sha256": r["lock_sha256"],
                    "files": [{k: f.get(k) for k in ("path", "status", "method", "seconds")} for f in r["files"]]}
    _print({"ok": ok, "full": args.full, "benchmarks": out})
    return 0 if ok else 1


def cmd_population(reg, args):
    b = reg.get(args.benchmark)
    ids = b.population(context(b, args.data_root), args.condition)
    _print({"benchmark": b.id, "condition": args.condition, "population": len(ids),
            "population_sha256": sampling.ids_sha256(ids), "first": ids[:3]})
    return 0


def cmd_sample(reg, args):
    b = reg.get(args.benchmark)
    pop = b.population(context(b, args.data_root), args.condition)
    s = sampling.sample(pop, args.n, args.seed, benchmark=b.id, benchmark_version=b.version,
                        condition=args.condition)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "x") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    _print({k: v for k, v in s.items() if k != "item_ids"} | {"out": args.out})
    return 0


def _prepare(reg, args):
    return runner.prepare(reg, args.benchmark, args.condition, sample_file=args.sample, n=args.n, seed=args.seed,
                          deadline_ms=args.deadline_ms, pace=args.pace, interface=args.interface,
                          data_root=args.data_root, runs_root=args.runs_root, full_verify=args.full_verify,
                          note=args.note)


def cmd_prepare(reg, args):
    run = _prepare(reg, args)
    m = run.read_json("run.json")
    _print({"run": run.path.name, "dir": str(run.path), "inputs": str(run.path / "inputs" / "tasks.jsonl"),
            "n": m["sample"]["n"], "fingerprint": m["fingerprint"], "warnings": m["inputs"]["warnings"][:20]})
    return 0


def _execute(run, args):
    return runner.execute(run, _system_cmd(args), cwd=args.cwd, gpu=args.gpu, trace_upstream=args.trace_upstream,
                          allow_remote=args.allow_remote_trace, store_bodies=args.store_bodies)


def cmd_execute(reg, args):
    run = _execute(resolve(args.runs_root, args.run), args)
    _print({"run": run.path.name, **run.read_json("system.json")})
    return 0


def cmd_ingest(reg, args):
    run = runner.ingest(resolve(args.runs_root, args.run), args.predictions, system_name=args.system_name)
    _print({"run": run.path.name, **run.read_json("system.json")})
    return 0


def _score_summary(doc):
    return {k: doc[k] for k in ("benchmark", "condition", "n", "coverage", "metrics", "scorer", "scorer_status",
                                "measured", "reported_cost")}


def cmd_score(reg, args):
    doc = runner.score(reg, resolve(args.runs_root, args.run), data_root=args.data_root)
    _print(_score_summary(doc))
    return 0


def cmd_run(reg, args):
    run = _prepare(reg, args)
    _execute(run, args)
    doc = runner.score(reg, run, data_root=args.data_root)
    _print({"run": run.path.name, **_score_summary(doc)})
    return 0


def cmd_history(reg, args):
    rows = history(args.runs_root)
    for r in rows:  # runs prepared before the scorer lock stay listed but are never paired
        r.setdefault("scorer_identity", None)
    if args.benchmark:
        rows = [r for r in rows if r.get("benchmark") == args.benchmark]
    _print(rows[-args.limit:])
    return 0


def cmd_show(reg, args):
    run = resolve(args.runs_root, args.run)
    b = report.bundle(run)
    _print({"run": b["run"]["run_id"], "state": b["state"][-1] if b["state"] else None,
            "benchmark": b["run"]["benchmark"], "condition": b["run"]["condition"]["id"],
            "sample": b["run"]["sample"], "fingerprint": b["run"]["fingerprint"],
            "interface": b["run"].get("interface"), "code": b["run"]["code"],
            "score": _score_summary(b["score"]) if b["score"] else None})
    return 0


def cmd_compare(reg, args):
    a, b = resolve(args.runs_root, args.a), resolve(args.runs_root, args.b)
    out = compare_mod.compare(a, b, args.metric)
    if args.report_out:
        kind, files = report.render_comparison(a, b, out, args.report_out)
        out = {**out, "report": {"renderer": kind, "files": [str(f) for f in files]}}
    _print(out)
    return 0


def cmd_report(reg, args):
    runs = [resolve(args.runs_root, r) for r in args.runs]
    out = args.out or args.runs_root.parent / "reports" / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    kind, files = report.render(runs, Path(out))
    _print({"renderer": kind, "files": [str(f) for f in files]})
    return 0


def cmd_audit(reg, args):
    findings = report.audit(resolve(args.runs_root, args.run))
    _print(findings)
    return 1 if any(f["level"] == "error" for f in findings) else 0


def cmd_trace_proxy(reg, args):
    from .trace import TraceProxy
    p = TraceProxy(args.upstream, Path(args.log), port=args.port, allow_remote=args.allow_remote,
                   bodies_dir=Path(args.bodies) if args.bodies else None)
    print(f"trace proxy {p.url} -> {args.upstream}; log {args.log}", file=sys.stderr)
    p.start()
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        p.stop()
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="python -m evaluation.suite", description="Evaluation suite eval-suite/1")
    ap.add_argument("--data-root", type=Path, default=DATA_ROOT)
    ap.add_argument("--runs-root", type=Path, default=RUNS_ROOT)
    ap.add_argument("--benchmarks-package", default="evaluation.suite.benchmarks", help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="registered benchmarks and conditions").set_defaults(fn=cmd_list)

    p = sub.add_parser("verify", help="check locked data hashes")
    p.add_argument("benchmarks", nargs="*")
    p.add_argument("--full", action="store_true", help="rehash every file, ignore the stat cache")
    p.set_defaults(fn=cmd_verify)

    p = sub.add_parser("population", help="population size and hash of a condition")
    p.add_argument("benchmark")
    p.add_argument("--condition", required=True)
    p.set_defaults(fn=cmd_population)

    p = sub.add_parser("sample", help="write a reproducible sample file")
    p.add_argument("benchmark")
    p.add_argument("--condition", required=True)
    p.add_argument("--seed", required=True)
    p.add_argument("-n", type=int)
    p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_sample)

    def prep_args(p):
        p.add_argument("benchmark")
        p.add_argument("--condition", required=True)
        p.add_argument("--sample", type=Path)
        p.add_argument("--seed")
        p.add_argument("-n", type=int)
        p.add_argument("--deadline-ms", type=int, default=60000)
        p.add_argument("--interface", choices=("task", "events"), default="task")
        p.add_argument("--pace", default="sync", help="events only: sync or fixed:<ms per tick>")
        p.add_argument("--full-verify", action="store_true")
        p.add_argument("--note", default="")

    def exec_args(p):
        p.add_argument("--cwd", type=Path)
        p.add_argument("--gpu", action="store_true", help="sample device-wide GPU memory with nvidia-smi")
        p.add_argument("--trace-upstream", help="loopback OpenAI-compatible server to trace; system gets "
                                                "EVAL_MODEL_BASE_URL")
        p.add_argument("--allow-remote-trace", action="store_true", help=argparse.SUPPRESS)
        p.add_argument("--store-bodies", action="store_true")

    p = sub.add_parser("prepare", help="verify data, fix the sample and write answer-free inputs")
    prep_args(p)
    p.set_defaults(fn=cmd_prepare)

    p = sub.add_parser("execute", help="feed a prepared run to a live eval-io/1 system: execute RUN -- CMD...")
    p.add_argument("run")
    exec_args(p)
    p.set_defaults(fn=cmd_execute)

    p = sub.add_parser("ingest", help="read predictions produced from exported inputs")
    p.add_argument("run")
    p.add_argument("--predictions", type=Path, required=True)
    p.add_argument("--system-name", default="")
    p.set_defaults(fn=cmd_ingest)

    p = sub.add_parser("score", help="seal, load references and score")
    p.add_argument("run")
    p.set_defaults(fn=cmd_score)

    p = sub.add_parser("run", help="prepare, execute and score: run BENCH --condition C ... -- CMD...")
    prep_args(p)
    exec_args(p)
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("history", help="run index")
    p.add_argument("--benchmark")
    p.add_argument("--limit", type=int, default=50)
    p.set_defaults(fn=cmd_history)

    p = sub.add_parser("show", help="one run")
    p.add_argument("run")
    p.set_defaults(fn=cmd_show)

    p = sub.add_parser("compare", help="paired comparison under identical conditions")
    p.add_argument("a")
    p.add_argument("b")
    p.add_argument("--metric")
    p.add_argument("--report-out", type=Path, help="also render the comparison page into this directory")
    p.set_defaults(fn=cmd_compare)

    p = sub.add_parser("report", help="render runs with the Designer renderer or a minimal summary")
    p.add_argument("runs", nargs="+")
    p.add_argument("--out", type=Path)
    p.set_defaults(fn=cmd_report)

    p = sub.add_parser("audit", help="integrity checks plus the Reviewer audit")
    p.add_argument("run")
    p.set_defaults(fn=cmd_audit)

    p = sub.add_parser("trace-proxy", help="standalone model-boundary trace proxy")
    p.add_argument("--upstream", required=True)
    p.add_argument("--log", required=True)
    p.add_argument("--port", type=int, default=0)
    p.add_argument("--bodies")
    p.add_argument("--allow-remote", action="store_true", help=argparse.SUPPRESS)
    p.set_defaults(fn=cmd_trace_proxy)
    return ap


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = []
    if "--" in argv:  # everything after -- is the measured system's command line
        i = argv.index("--")
        argv, cmd = argv[:i], argv[i + 1:]
    args = build_parser().parse_args(argv)
    args.cmd = cmd
    reg = Registry(args.benchmarks_package)
    try:
        return args.fn(reg, args)
    except ContractError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
