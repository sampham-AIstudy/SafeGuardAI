"""CPU-only commands for the D49 SGD dev evaluation."""

import argparse
import json
from pathlib import Path

from .audit import load_transitions, report
from .data import (ROOT, SHARDS, fetch, frozen_sample, load_schema, model_input, pointer_key,
                   read_locked, sample_cases, sample_pointers, select_sample)
from .score import Scores, score_case


def write_json(value):
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key in the prediction file: {key}")
        result[key] = value
    return result


def score_predictions(predictions, selected, schema):
    if not isinstance(predictions, dict):
        raise ValueError("The prediction file must be a JSON object keyed by case id")
    if unknown := predictions.keys() - selected.keys():
        raise ValueError(f"Case ids outside the dev sample: {sorted(unknown)}")

    totals = Scores()
    groups = {}
    results = {}
    for key, (group, case) in selected.items():
        score = score_case(case, predictions.get(key, {}), schema[case.service])
        totals.add(score)
        if group not in groups:
            groups[group] = Scores()
        groups[group].add(score)
        results[key] = {"stratum": group, **score}
    return {"totals": totals.as_dict(),
            "by_stratum": {name: counts.as_dict() for name, counts in groups.items()},
            "cases": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help=".local directory holding the locked dev copy")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch", help="Download and check every locked dev file")
    commands.add_parser("select", help="Print the catalog by source id, without dialogue or answers")
    commands.add_parser("audit", help="Print counts and scores of the control that knows the initial state")
    input_parser = commands.add_parser("input", help="Print the allowed input of one step in the sample")
    input_parser.add_argument("case")
    input_parser.add_argument("phase", choices=("before", "after"))
    score_parser = commands.add_parser("score", help="Score paired predictions on the whole locked sample")
    score_parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    root = args.root / "source"

    if args.command == "fetch":
        fetch(root)
        return

    schema = load_schema(root)
    if args.command == "input":
        pointers = {pointer_key(pointer): pointer for _, pointer in sample_pointers(frozen_sample())}
        pointer = pointers.get(args.case)
        if pointer is None or pointer["shard"] not in SHARDS:
            parser.error("Case id outside the dev sample")
        dialogue = next(row for row in read_locked(root, pointer["shard"])
                        if row["dialogue_id"] == pointer["dialogue_id"])
        write_json(model_input(dialogue, pointer[f"{args.phase}_turn"], schema[pointer["service"]]))
        return

    counts, cases = load_transitions(root, schema)
    if args.command == "select":
        write_json(select_sample(cases))
        return

    selected = sample_cases(cases)
    if args.command == "audit":
        write_json(report(counts, cases, selected, schema))
    else:
        predictions = json.loads(args.predictions.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        write_json(score_predictions(predictions, selected, schema))


if __name__ == "__main__":
    main()
