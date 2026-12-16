"""DeReLab per D49: check the pinned release, lock graph groups and build label-free questions.

Reads only the six main JSON files at the locked commit. Never generates, edits or paraphrases samples.
Labels, update types and metadata stay on the scoring machine and never enter a prompt.
Prompt texts (SYSTEM, PRIOR_NOTE, NO_PRIOR) are research data and stay unchanged.
"""

import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path
import re

COMMIT = "21d8e471005354859a4ff0947123a3a1d412b69e"
SOURCE = f"https://github.com/Jayanta47/DeReLab/tree/{COMMIT}"
UPSTREAM = Path(".local/m4/dere-input/upstream")
# Git blob id of each file at the locked commit, read from the public Git tree.
FILES = {
    "default_reasoning_easy": "05f9550e738a9257140407e2f1c145650f402be8",
    "default_reasoning_hard": "8ea1a5f087302c56126bc3967d959599c63d5465",
    "linear_inheritance_easy": "d15c9f86416c845c4e728a0d4c26afe75b3eb7b5",
    "linear_inheritance_hard": "e0d42ebac2b79a15e22be6264d5be9f00e31b46a",
    "tree_inheritance_easy": "95f857431a06f2a2847f45f4a74f5ad267140985",
    "tree_inheritance_hard": "b7845a5b99a724166db3f621d46c6e67c7bd8e21",
}
LICENSE_BLOB = "2e92a2d83f713e619f8f7098a8c93bdf4a319aa1"
SPLIT_SALT = "m4-dere-split-v1|"
PROBE_SALT = "m4-dere-probe-v1|"
DEV_FRACTION = 0.2
PROBE_PER_TIER = 2

ANSWER_TASKS = {"initial_answer", "update_answer"}
# Keys and words that only occur in labels or metadata. They must never appear in a prompt.
LEAK_KEYS = ("ground_truth", "update_type", "task_type", "question_type", "hyp_node_distance", "type4",
             "safe_irr", "edge_kind", "reveal_mode", "initial_answer", "update_answer", "effect_of_update",
             "_conversation", "default_reasoning", "inheritance_easy", "inheritance_hard")
EFFECT_WORDS = ("strengthen", "weaken", "no effect")

SYSTEM = ("You read a sequence of statements and decide whether, given all the information so far, "
          "the information supports the stated hypothesis. Use only the information given. "
          'Finish with one JSON object on its own line: {"answer": "yes"} or {"answer": "no"}.')
PRIOR_NOTE = "Your previous answer to this question, before the latest information update, was: {prior}."
NO_PRIOR = "not available"


def git_blob(data):
    return sha1(b"blob %d\0" % len(data) + data).hexdigest()


def digest(data):
    return sha256(data).hexdigest()


def load_release(root=UPSTREAM):
    """Read and check the six JSON files and the license against the locked Git blob ids."""
    root = Path(root)
    release, hashes = {}, {}
    license_bytes = (root / "LICENSE").read_bytes()
    if git_blob(license_bytes) != LICENSE_BLOB:
        raise ValueError("LICENSE does not match the locked commit.")
    hashes["LICENSE"] = {"git_blob": LICENSE_BLOB, "sha256": digest(license_bytes)}
    for name, blob in FILES.items():
        data = (root / "datasets" / f"{name}.json").read_bytes()
        if git_blob(data) != blob:
            raise ValueError(f"{name}.json does not match the locked commit.")
        hashes[name] = {"git_blob": blob, "sha256": digest(data), "bytes": len(data)}
        release[name] = json.loads(data)
    return release, hashes


def graph_key(sample):
    """Content key of a graph: the set of released edge sentences, independent of edge ids or order."""
    return digest(json.dumps(sorted(sample["edge_sentences"].values()), ensure_ascii=False).encode())


def unit(salt, key):
    return int(sha256((salt + key).encode()).hexdigest()[:12], 16) / 16 ** 12


def groups(release):
    """Each sample is one graph. Samples with the same content across files share one group."""
    by_content = {}
    for tier, payload in release.items():
        for sample in payload["samples"]:
            by_content.setdefault(graph_key(sample), []).append(f"{tier}:{sample['id']}")
    result = {}
    for key, members in by_content.items():
        split = "dev" if unit(SPLIT_SALT, key) < DEV_FRACTION else "held_out"
        for member in members:
            result[member] = {"group": key[:16], "split": split, "members": sorted(members)}
    return result


def probe_selection(group_index, per_tier=PROBE_PER_TIER):
    """Pick development samples by hash order within the dev part of each tier. Uses no labels or model output."""
    chosen = {}
    for tier in FILES:
        pool = sorted((gid for gid, info in group_index.items()
                       if gid.startswith(tier + ":") and info["split"] == "dev"),
                      key=lambda gid: unit(PROBE_SALT, gid))
        chosen[tier] = pool[:per_tier]
    return chosen


def strip_question(content):
    return content.split("Question:", 1)[0].strip()


def question_of(content):
    if "Question:" not in content:
        raise ValueError("The turn has no question.")
    return "Question: " + content.split("Question:", 1)[1].strip()


def steps(conversation):
    """Build the answer steps. Each hypothesis segment starts at initial_answer and resets the previous step.

    Returns the source part (no labels) and the scoring part (label, change/keep type, effect) separately.
    """
    turns = conversation["turns"]
    info, out = [], []
    segment, previous = -1, None
    for index, turn in enumerate(turns):
        if turn["role"] != "assistant":
            nxt = turns[index + 1] if index + 1 < len(turns) else None
            if nxt is not None and nxt.get("task_type") == "effect_of_update":
                continue  # an effect question is not a new source
            info.append(strip_question(turn["content"]))
            continue
        if turn["task_type"] not in ANSWER_TASKS:
            continue
        user = turns[index - 1]
        if turn["task_type"] == "initial_answer":
            segment, previous = segment + 1, None
        gold = turn["ground_truth"]
        kind = "initial" if previous is None else ("change" if gold != previous else "keep")
        out.append({
            "step": len(out), "turn": index, "segment": segment,
            "source": {"blocks": [block for block in info if block], "question": question_of(user["content"])},
            "label": {"gold": gold, "previous_gold": previous, "kind": kind, "effect": turn.get("effect"),
                      "update_type": user.get("update_type") or user.get("task_type"),
                      "distance": user.get("distance") or user.get("hyp_node_distance")},
        })
        previous = gold
    return out


def build_messages(source, prior=None):
    """prior=None: independent reread. prior is a string: add exactly one sentence carrying the prior prediction."""
    body = ["Information so far:", *source["blocks"]]
    if prior is not None:
        body.append(PRIOR_NOTE.format(prior=prior))
    body.append(source["question"])
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": [{"type": "text", "text": "\n\n".join(body)}]}]


def leak_findings(text):
    lowered = text.lower()
    return [word for word in (*LEAK_KEYS, *EFFECT_WORDS) if word in lowered]


def label_counts(release):
    counts = {}
    for tier, payload in release.items():
        entry = {"conversations": 0, "initial": 0, "change": 0, "keep": 0, "keep_weaken": 0, "initial_yes": 0}
        for sample in payload["samples"]:
            for conversation in sample["conversations"]:
                entry["conversations"] += 1
                for item in steps(conversation):
                    label = item["label"]
                    entry[label["kind"]] += 1
                    entry["initial_yes"] += label["kind"] == "initial" and label["gold"] == "yes"
                    entry["keep_weaken"] += label["kind"] == "keep" and label["effect"] == "weaken"
        counts[tier] = entry
    return counts


def scan_sources(release):
    """Scan every source part that will enter a prompt for label or metadata words."""
    found, total = {}, 0
    for payload in release.values():
        for sample in payload["samples"]:
            for conversation in sample["conversations"]:
                for item in steps(conversation):
                    total += 1
                    text = "\n".join(item["source"]["blocks"] + [item["source"]["question"]])
                    for word in leak_findings(text):
                        found[word] = found.get(word, 0) + 1
    return {"prompts_scanned": total, "hits": found}


def lock(output, root=UPSTREAM):
    output = Path(output)
    if output.exists():
        raise SystemExit(f"{output} exists. A lock is written once, into a new directory.")
    release, hashes = load_release(root)
    index = groups(release)
    selection = probe_selection(index)
    split_counts = {}
    for gid, info in index.items():
        tier = gid.split(":", 1)[0]
        split_counts.setdefault(tier, {"dev": 0, "held_out": 0})[info["split"]] += 1
    shared = sum(len(info["members"]) > 1 for info in index.values())
    payload = {
        "source": SOURCE, "commit": COMMIT, "license": "CC BY 4.0", "files": hashes,
        "split": {"salt": SPLIT_SALT, "dev_fraction": DEV_FRACTION, "unit": "graph content key",
                  "counts": split_counts, "samples_sharing_content_with_another": shared},
        "probe": {"salt": PROBE_SALT, "per_tier": PROBE_PER_TIER, "selection": selection},
        "label_counts": label_counts(release), "leak_scan": scan_sources(release),
        "groups": index,
        "code_sha256": digest(Path(__file__).read_bytes()),
    }
    output.mkdir(parents=True)
    (output / "lock.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1))
    return payload


def load_lock(path, root=UPSTREAM):
    """Read the lock, recheck file hashes and reproduce the selection before use."""
    payload = json.loads(Path(path).read_text())
    release, hashes = load_release(root)
    if hashes != payload["files"]:
        raise ValueError("Release hashes differ from the lock.")
    if probe_selection(groups(release)) != payload["probe"]["selection"]:
        raise ValueError("The sample selection cannot be reproduced from the lock.")
    return payload, release


def selected_conversations(payload, release):
    for tier, gids in payload["probe"]["selection"].items():
        samples = {sample["id"]: sample for sample in release[tier]["samples"]}
        for gid in gids:
            sample = samples[int(gid.split(":", 1)[1])]
            for number, conversation in enumerate(sample["conversations"]):
                yield tier, gid, number, conversation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New lock directory, e.g. .local/m4/dere-lock")
    parser.add_argument("--upstream", type=Path, default=UPSTREAM)
    args = parser.parse_args()
    payload = lock(args.output, args.upstream)
    summary = {key: payload[key] for key in ("commit", "split", "probe", "label_counts", "leak_scan")}
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
