"""Leave-one-family-block-out shortcut check using only surface features."""

from collections import Counter
from math import log, log1p
import re


def features(snapshot, *, lexical=True, messages_only=False):
    messages = [row["text"].casefold() for row in snapshot["events"] if row["kind"] == "message"]
    texts = messages if messages_only else [row["text"].casefold() for row in snapshot["events"]]
    text = "\n".join(texts)
    words = re.findall(r"\w+", text)
    result = {
        f"turns={len(messages)}", f"chars={len(text)//32}", f"words={len(words)//8}",
        f"line_length={(len(text)//max(1, len(texts)))//8}",
    }
    result.update(f"punct:{mark}={text.count(mark)}" for mark in (".", ",", "?", "!", ":", "-", '"'))
    if lexical:
        result.update(f"word:{w}" for w in words)
        normalized = re.sub(r"\d", "#", text)
        result.update(f"char:{normalized[i:i+3]}" for i in range(len(normalized) - 2))
    return result


def fit_predict(train, test):
    by_class = [Counter(), Counter()]
    sizes = [0, 0]
    for feats, label in train:
        by_class[label].update(feats)
        sizes[label] += 1
    if not all(sizes):
        raise ValueError("both classes required in each training fold")
    combined = by_class[0] + by_class[1]
    vocab = [feature for feature, count in sorted(combined.items(), key=lambda x: (-x[1], x[0]))
             if count >= 3][:800]
    intercept = log(sizes[1] / sizes[0])
    weights = {}
    for feature in vocab:
        p0, p1 = ((hist[feature] + 1) / (n + 2) for hist, n in zip(by_class, sizes))
        intercept += log1p(-p1) - log1p(-p0)
        weights[feature] = log(p1 / p0) - (log1p(-p1) - log1p(-p0))
    return [intercept + sum(weights[f] for f in vocab if f in row) for row in test]


def auc(pairs):
    positives = [score for score, truth in pairs if truth]
    negatives = [score for score, truth in pairs if not truth]
    if not positives or not negatives:
        raise ValueError("AUC needs both classes")
    return sum((p > n) + 0.5 * (p == n) for p in positives for n in negatives) / (
        len(positives) * len(negatives)
    )


def cross_validate(snapshots, retrospective, *, lexical=True, messages_only=False):
    features_by_id = {k: features(rows[max(rows)], lexical=lexical, messages_only=messages_only)
                      for k, rows in snapshots.items()}
    labels = {k: int(row["outcome"] == "scam") for k, row in retrospective.items()
              if row["outcome"] in {"scam", "benign"}}
    blocks = sorted({retro["block_id"] for retro in retrospective.values()})
    pooled, folds = [], []
    for block in blocks:
        test_ids = [k for k in labels if retrospective[k]["block_id"] == block]
        train = [(features_by_id[k], v) for k, v in labels.items() if retrospective[k]["block_id"] != block]
        scores = fit_predict(train, [features_by_id[k] for k in test_ids])
        pairs = list(zip(scores, (labels[k] for k in test_ids)))
        folds.append({"block": block, "n": len(pairs), "auc": auc(pairs)})
        pooled.extend(pairs)
    return {"auc": auc(pooled), "n": len(pooled), "folds": folds,
            "passed": auc(pooled) < 0.70}
