"""Score image readings or fixed image/text pairs without a claim or retrieval prompt."""

import argparse
from collections import Counter
import json
from pathlib import Path

from .score import index, load


def match_image(expected, prediction):
    measured = prediction.get("answer")
    if (not isinstance(measured, dict) or type(measured.get("advisory")) is not int
            or type(measured.get("wind")) is not int or not isinstance(measured.get("unit"), str)):
        return "invalid", {}
    measured = dict(measured, unit=measured["unit"].casefold().strip())
    fields = {key: expected[key] == measured[key] for key in expected}
    return ("correct" if all(fields.values()) else "wrong"), fields


def match_pair(expected, prediction):
    same, order = prediction.get("same_issuance"), prediction.get("order")
    valid_orders = ("same", "image_before_text", "image_after_text")
    if type(same) is not bool or order not in valid_orders or same != (order == "same"):
        return "invalid", {}
    fields = {"same_issuance": same == expected["same_issuance"], "order": order == expected["order"]}
    return ("correct" if all(fields.values()) else "wrong"), fields


def evaluate(kind, reference, predictions):
    columns = ("case_id", "source_id") if kind == "image" else ("case_id", "image_id", "text_id")

    def key(row):
        return tuple(row[column] for column in columns)

    gold, bad_gold = index(reference, key)
    observed, bad_rows = index(predictions, key)
    if not gold or bad_gold or any(len(group) != 1 for group in gold.values()):
        raise ValueError("Reference IDs must be complete and unique")
    results = []
    for row_id, (expected,) in gold.items():
        group = observed.get(row_id, [])
        fields = {}
        if len(group) != 1:
            outcome = "duplicate" if group else "missing"
        elif group[0].get("state") in ("error", "abstained"):
            outcome = group[0]["state"]
        elif kind == "image":
            outcome, fields = match_image(expected["expected"], group[0])
        else:
            outcome, fields = match_pair(expected, group[0])
        results.append(dict(zip(columns, row_id, strict=True), outcome=outcome, fields=fields))
    return dict(rows=results, total=len(results), outcomes=Counter(row["outcome"] for row in results),
                correct_fields=Counter(field for row in results for field, right in row["fields"].items() if right),
                invalid_rows=bad_rows, unexpected_rows=sorted(observed.keys() - gold.keys()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("image", "link"))
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    reference, bad_reference = load(args.reference)
    predictions, bad_predictions = load(args.predictions)
    if bad_reference:
        raise ValueError(f"Damaged reference: {bad_reference}")
    report = evaluate(args.kind, reference, predictions)
    report["invalid_prediction_lines"] = bad_predictions
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)
        file.write("\n")


if __name__ == "__main__":
    main()
