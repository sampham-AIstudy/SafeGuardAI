"""Run EXP-002 locally on a committed split. Development is the default."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import resource
import socket
from statistics import median
import subprocess
import sys
from time import perf_counter

from experiments.exp002 import embedding, retrieval, scoring
from experiments.exp002.evidence import identity, snapshot, typed_key
from experiments.exp002.fixture_access import read_dev, read_test
from experiments.exp002.verify import verify


REPO = Path(__file__).resolve().parents[2]
MODEL = REPO / ".local/exp002-probe/model"
FIXTURE_FILES = ("cases.jsonl", "labels.jsonl")
PRIMARY_K = 5
CELLS = ("present/high", "present/low", "missing/high", "missing/low")
ROUTE = "route"
BRANCHES = (*scoring.BRANCHES, ROUTE)


def parameter_digest():
    """Bind the frozen files for this prototype, including every parameter and rule."""
    digest = sha256()
    for path in sorted(Path(__file__).parent.glob("*.py")):
        if not path.name.startswith("test_"):
            digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def require_offline():
    if any(name != "lo" for _, name in socket.if_nameindex()):
        raise ValueError("run in an isolated network namespace (see EXP-002 README)")


def ms_since(start):
    return 1000 * (perf_counter() - start)


def evaluate_case(case, branch, encoder):
    started = perf_counter()
    query = case["query"]
    text = query["text"]
    observed = snapshot(query, case["passages"], case["changes"])
    eligible = sorted(observed)
    key = typed_key(text) if branch != "vector" else None
    typed = branch in {"typed", "hybrid"} or (branch == ROUTE and key is not None)
    dense = branch in {"vector", "hybrid"} or (branch == ROUTE and key is None)

    passages = {item: observed[item].text for item in eligible}
    exact = {}
    if typed and key is not None:
        exact = {item: 1 for item, text_value in passages.items() if typed_key(text_value) == key}
    lexical_index = retrieval.BM25(passages) if typed else None
    vectors = encoder.encode(list(passages.values()), query=False) if dense and eligible else None
    build_ms = ms_since(started)
    index_bytes = int(vectors.nbytes) if vectors is not None else 0

    started = perf_counter()
    ranks = []
    if typed:
        ranks.append(retrieval.typed_order(text, lexical_index, eligible, exact))
    if dense:
        similarities = {} if vectors is None else dict(zip(
            eligible, vectors @ encoder.encode([text], query=True)[0],
        ))
        ranks.append(retrieval.vector_order(eligible, similarities))
    ranking = retrieval.fuse(*ranks) if len(ranks) > 1 else ranks[0]
    rank_ms = ms_since(started)
    evaluated = {}
    for limit in scoring.KS:
        top = ranking[:limit]
        started = perf_counter()
        claims = verify(text, [observed[item] for item in top])
        evaluated[str(limit)] = {
            "ranked": top, "accepted": list(claims.items()), "verify_ms": ms_since(started),
        }
    return {
        "case_id": case["case_id"], "eligible": eligible, "typed_key": key, "exact": list(exact),
        "build_ms": build_ms, "rank_ms": rank_ms, "vector_bytes": index_bytes,
        "scored": len(eligible) * (int(typed) + int(dense)), "scores": evaluated,
    }


def worker(branch):
    require_offline()
    cases = json.load(sys.stdin)
    started = perf_counter()
    encoder = embedding.Encoder(MODEL) if branch != "typed" else None
    init_ms = ms_since(started)
    rows = [evaluate_case(case, branch, encoder) for case in cases]
    return {"rows": rows, "setup_ms": init_ms, "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "truncated": encoder.truncated if encoder else 0}


def execute_branches(cases):
    serialized = json.dumps(cases, ensure_ascii=False)
    reports = {}
    for branch in BRANCHES:
        started = perf_counter()
        process = subprocess.run(
            [sys.executable, "-B", "-m", "experiments.exp002.run", "--worker", branch],
            cwd=REPO, text=True, encoding="utf-8", input=serialized, capture_output=True, check=True,
        )
        reports[branch] = {**json.loads(process.stdout), "worker_wall_ms": ms_since(started)}
    return reports


def map_cases(rows):
    result = {item["case_id"]: item for item in rows}
    if not rows or len(rows) != len(result):
        raise ValueError("empty split or duplicate case ID")
    return result


def assess(trace, label, limit, branch):
    observed = {tuple(item) for item in trace["eligible"]}
    gold = {identity(item) for item in label["gold"]}
    if label["status"] not in {"answerable", "no_answer"} or bool(gold) != (label["status"] == "answerable"):
        raise ValueError("inconsistent answerability label")
    if not gold.issubset(observed):
        raise ValueError(f"fixture gold is outside the observed snapshot: {label['case_id']}")
    row = trace["scores"][str(limit)]
    ranked = [tuple(item) for item in row["ranked"]]
    accepted = {tuple(item): value for item, value in row["accepted"]}
    if len(ranked) != min(limit, len(observed)) or len(set(ranked)) != len(ranked) or not set(accepted).issubset(ranked):
        raise ValueError("invalid candidate budget or accepted evidence")
    values = {item["value"].casefold() for item in label["gold"]}
    key = trace["typed_key"]
    keyed = label["key_status"] == "present"
    extraction_error = branch in {"typed", "hybrid", ROUTE} and (
        bool(key) != keyed
        or bool(key and (key[2] != label["business_scope"].casefold()
                         or (values and (key[3] not in values or not gold.intersection(map(tuple, trace["exact"]))))))
    )
    decoys = {identity(item) for item in label["confusable"].values()}
    mismatched = {item for item, value in accepted.items() if values and value not in values}
    return scoring.score_query(
        ranked, accepted, gold=gold, observable_gold=gold,
        wrong_entity=decoys | mismatched, stale_known={identity(item) for item in label["stale_known"]},
        hard_pairs=[(decoy, correct) for decoy in sorted(decoys & observed) for correct in sorted(gold)],
        extraction_error=extraction_error, unobservable=label["no_answer_reason"] == "not_yet_observed",
    )


def run_report(revision, stage, cases, labels, workers):
    if cases.keys() != labels.keys():
        raise ValueError("case IDs must match the reference labels")
    trace = {branch: map_cases(result["rows"]) for branch, result in workers.items()}
    for case_id in cases:
        if any(trace[branch][case_id]["eligible"] != trace["typed"][case_id]["eligible"] for branch in BRANCHES):
            raise ValueError(f"candidate pool differs across branches: {case_id}")
    cells = {case_id: f'{row["key_status"]}/{row["lexical_overlap"]}' for case_id, row in labels.items()}
    if not all(cell in CELLS for cell in cells.values()):
        raise ValueError("unknown 2x2 cell")
    groups = {"all": sorted(cases)}
    groups.update({cell: [case for case in groups["all"] if cells[case] == cell] for cell in CELLS})
    grouped = {}
    scored_at_k = {}
    for limit in scoring.KS:
        per_case = {case: {branch: assess(trace[branch][case], labels[case], limit, branch)
                          for branch in BRANCHES} for case in cases}
        scored_at_k[limit] = per_case
        grouped[limit] = {}
        for group, ids in groups.items():
            grouped[limit][group] = {}
            for branch in BRANCHES:
                runs = [trace[branch][case] for case in ids]
                durations = sorted(row["build_ms"] + row["rank_ms"] + row["scores"][str(limit)]["verify_ms"]
                                   for row in runs)
                grouped[limit][group][branch] = {
                    **scoring.summarize([per_case[case][branch] for case in ids]),
                    "cost": {"case_ms_p50": median(durations) if durations else None,
                             "case_ms_p95": scoring.percentile(durations, 0.95) if durations else None,
                             "max_vector_bytes": max((row["vector_bytes"] for row in runs), default=0),
                             "rank_evaluations": sum(row["scored"] for row in runs)},
                }

    def paired(ids, metric, comparisons):
        points = [(labels[case]["family_id"], {name: [row] for name, row in scored_at_k[PRIMARY_K][case].items()})
                  for case in ids]
        return scoring.paired_bootstrap(points, metric, comparisons)

    primary = [case for case in groups["all"] if cells[case] != "present/high"]
    return {
        "split": stage, "revision": revision, "parameter_digest": parameter_digest(),
        "case_count": len(cases), "families": len({row["family_id"] for row in labels.values()}),
        "groups": grouped,
        "verifier_development_diagnostic": verifier_check(cases, labels) if stage == "dev" else None,
        "paired_at_k5": {
            "primary_vs_single": paired(primary, "recall", ("typed", "vector")),
            "primary_vs_single_or_route": paired(primary, "recall", ("typed", "vector", ROUTE)),
            "exact_high_overlap": paired(groups["present/high"], "recall", ("typed",)),
            "wrong_merge": paired(groups["all"], "wrong_merge", ("typed",)),
            "hard_decoy_ahead": paired(groups["all"], "hard_decoy_ahead", ("typed",)),
        },
        "worker_costs": {branch: {key: value for key, value in run.items() if key != "rows"}
                         for branch, run in workers.items()},
    }


def verifier_check(cases, labels):
    """Probe the verifier on the same small budget, independent of any retriever."""
    passed = 0
    for case_id, case in cases.items():
        label = labels[case_id]
        observed = snapshot(case["query"], case["passages"], case["changes"])
        gold = {identity(row) for row in label["gold"]}
        desired = sorted(gold) + [identity(row) for row in label["confusable"].values()
                                  if identity(row) in observed and identity(row) not in gold]
        decisions = verify(case["query"]["text"], [observed[item] for item in desired[:PRIMARY_K]])
        passed += bool(decisions) == bool(gold) and set(decisions).issubset(gold)
    return {"correct_or_abstained": passed, "cases": len(cases)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("dev", "test"), default="dev")
    parser.add_argument("--reviewed-plan", help="commit of the plan accepted by Reviewer, for the test run")
    parser.add_argument("--worker", choices=BRANCHES, help=argparse.SUPPRESS)
    parser.add_argument("--print-parameter-digest", action="store_true")
    args = parser.parse_args()
    if args.print_parameter_digest:
        print(parameter_digest())
        return
    try:
        require_offline()
        if args.worker:
            output = worker(args.worker)
        else:
            if args.stage == "dev":
                revision, data = read_dev(REPO, FIXTURE_FILES)
            else:
                revision, data = read_test(REPO, FIXTURE_FILES, reviewed_plan=args.reviewed_plan,
                                           freeze_marker=f"SHA-256 tham số: `{parameter_digest()}`")
            cases, labels = (map_cases(data[name]) for name in FIXTURE_FILES)
            workers = execute_branches(list(cases.values()))
            output = run_report(revision, args.stage, cases, labels, workers)
        print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=2))
    except subprocess.CalledProcessError as error:
        parser.exit(2, f"EXP-002 worker: {error.stderr}\n")
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f"EXP-002: {error}\n")


if __name__ == "__main__":
    main()
