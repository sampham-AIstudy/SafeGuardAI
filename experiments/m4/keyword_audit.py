"""D50 post-hoc keyword control. Reads only the six JSON files and the probe lock, never model output."""
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(".local/m4")
NEG = re.compile(r"\b(?:not|cannot|exception)\b", re.I)


def audit():
    lock = json.loads((ROOT / "dere-lock/lock.json").read_text())
    totals = defaultdict(Counter)
    cells = defaultdict(Counter)
    for tier, selected in lock["probe"]["selection"].items():
        data = (ROOT / "dere-input/upstream/datasets" / (tier + ".json")).read_bytes()
        if hashlib.sha256(data).hexdigest() != lock["files"][tier]["sha256"]:
            raise ValueError(tier)
        for sample in json.loads(data)["samples"]:
            groups = ["all"]
            if sample["id"] in {int(g.split(":")[1]) for g in selected}:
                groups.append("probe")
            for conv in sample["conversations"]:
                prev = guess = None
                for i, turn in enumerate(conv["turns"]):
                    task = turn.get("task_type")
                    if task == "initial_answer":
                        prev, guess, first = turn["ground_truth"], "yes", True
                        for group in groups:
                            totals[group]["initial"] += 1
                    if task != "update_answer":
                        continue
                    if prev is None or conv["turns"][i-1]["role"] != "user":
                        raise ValueError((tier, sample["id"], i))
                    update = conv["turns"][i-1]["content"].split("Question:", 1)[0]
                    pred = "no" if NEG.search(update) else "yes"
                    gold = turn["ground_truth"]
                    kind = "keep" if gold == prev else "change"
                    for group in groups:
                        c = totals[group]
                        c[kind] += 1
                        c[kind + "_both"] += int(guess == prev and pred == gold)
                        c[kind + "_latest"] += int(pred == gold)
                        if first and not tier.startswith("tree"):
                            c["first_non_tree"] += 1
                            c["first_non_tree_both"] += int(guess == prev and pred == gold)
                        if not first:
                            cells[group, tier, prev, pred][kind] += 1
                    prev, guess, first = gold, pred, False
    for group, c in totals.items():
        matched = [v for k, v in cells.items() if k[0] == group and len(v) == 2]
        c["mixed_cells"] = len(matched)
        c["balanced_per_side"] = sum(min(v.values()) for v in matched)
        c["balanced_accuracy"] = sum(c[k+"_both"]/c[k] for k in ("change", "keep"))/2
    return dict(totals)


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
