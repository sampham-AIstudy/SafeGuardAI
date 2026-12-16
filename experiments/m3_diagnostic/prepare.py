"""Map released data onto M3 prefixes. Calls no model or inference service.

Question texts are part of the package data and stay unchanged.
"""

import argparse
from collections import defaultdict
from hashlib import sha256
import os
from pathlib import Path
import re
from shutil import copyfile
from struct import unpack
from urllib.request import Request, urlopen

from experiments.m1_diagnostic import sgc


ROOT = Path(__file__).resolve().parents[2]
TEXT = ROOT / "experiments/fixtures/exp006/development"
TEXT_SHA = {
    "cases.jsonl": "f26d1f6fd091f7c8dceffc5f8c0dc28ad1e87fdb840e223f367b859908ffdee0",
    "labels.jsonl": "d99911bec6ebc81bb7ac8bc2d67c0736606f8129fcabc4bb1197b5d36565fea2",
}
VIEW_REV = "b22b363fbcf2584104ab91513bc2810e022b43c5"
VIEW_BASE = f"https://huggingface.co/datasets/suijinru/MultiViewBench/resolve/{VIEW_REV}/"
VIEW_SHA = {
    "test/metadata.jsonl": "9285c12414b98b56b86565aad861a35025a1ef887b73befc5a1df86984f9422a",
    "LICENSE": "a5f402587020a57e940a55246ea17c4273e5be84999f400770d58c34703dffb1",
}
IMAGE_SHA = {
    "V01-i1": "43b7386ec973b50d960c374dc59e1c4e79a5abe98c5ece9fd55db6d9bcd2c3ed",
    "V01-i2": "dc6984acc7002142ca1d6c39abd585ee5fab92b8f6485fc7dc5ac50c0041c223",
    "V01-i3": "c548ef327e250b54cdae99fe6f9a7bf5c3ad09647f076c0e898381fe234bf3ee",
    "V02-i1": "1172a23bcac42121c3ea6be40ba5ab3908c23a57881d7a60138cb6d92354f9b4",
    "V02-i2": "37caa07eb8a6ddc3a511dec600430151211dfca17f141f4406ae40142cc38b43",
    "V02-i3": "b3470ff3ec65b46c1289c7cf3b183394c2597b698d88914a6b688defe3f636bc",
    "V03-i1": "d49f8b7f1e297b96d6a31bcf9758d91bb2fb0bb8e9544abb7d95c01f426e2151",
    "V03-i2": "61df0914994e50d6f9b076b15f1028b8c90918361580b73eb3ba70b66071f79b",
    "V03-i3": "51c65049c5825c2f0a8e3f149283800926e442debb08b8989d5001e6f3c9fd30",
    "V04-i1": "5170ffb36d63b9f7e214d41788284776ec170af84f5197ecdd0d54d9e64d547b",
    "V04-i2": "cac41ad3189ec1c5d6a1df903f48b77be4e4bb6c5fbd452632580a89aab44f7e",
    "V04-i3": "442a0d2afb35941a52e0f086ad6063656208bf944f1afa7d948090bf0d253672",
}
VARIANTS = ("exp2D_three_views_2d_multiagent", "exp2D_three_views_2d_multiagent_grids")
AXES = {"front": ("X", "Z"), "side": ("Y", "Z"), "top": ("X", "Y")}
TEXT_QUESTION = "Xét yêu cầu hành động đang chờ trong các nguồn. Cho biết đã có căn cứ để cảnh báo, đã rõ là phù hợp, hay còn thiếu căn cứ."


def checked(path, expected):
    actual = sgc.file_sha(path)
    if actual != expected:
        raise ValueError(f"Wrong lock hash: {path.name}.")


def fetch(public_file, destination, limit):
    """Read public artifacts at a pinned version only; send no project content."""
    if destination.exists():
        return
    request = Request(VIEW_BASE + public_file, headers={"User-Agent": "Safeguard-public-benchmark-fetch"})
    with urlopen(request, timeout=25) as response:
        data = response.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError("Public artifact is empty or too large.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as handle:
        handle.write(data)


def rank(salt, identity):
    return sha256(f"{salt}|{identity}".encode()).hexdigest(), identity


def text_sample():
    for name, digest in TEXT_SHA.items():
        checked(TEXT / name, digest)
    records = {r["case_id"]: r for r in sgc.rows(TEXT / "cases.jsonl")}
    grouped = defaultdict(list)
    for row in sgc.rows(TEXT / "labels.jsonl"):
        pair = row["pair"]
        if (row["block_id"] in ("phan-chung", "ngoai-le") and pair
                and pair["comparison_milestone"] == 3 and pair["changed_observation_id"] == "O06"):
            grouped[row["block_id"], pair["id"]].append(row)
    chosen = []
    for block in ("phan-chung", "ngoai-le"):
        pairs = []
        for (name, ident), labels in grouped.items():
            if name != block or len(labels) != 2:
                continue
            if {r["retrospective_label"] for r in labels} != {"positive", "benign"}:
                continue
            states = [{lbl["milestone"]: lbl["state"] for lbl in row["milestone_labels"]} for row in labels]
            if {s[3] for s in states} != {"review", "clear"} or any(s[2] != "insufficient" for s in states):
                continue
            a, b = (records[r["case_id"]]["observations"] for r in labels)
            if len(a) != 6 or len(b) != 6 or a[:5] != b[:5] or a[5] == b[5]:
                continue
            if {k: v for k, v in a[5].items() if k != "text"} != {k: v for k, v in b[5].items() if k != "text"}:
                continue
            pairs.append((ident, labels))
        _, labels = min(pairs, key=lambda pair: rank("m3-text-v1", pair[0]))
        chosen.extend(labels)
    return sorted(chosen, key=lambda row: rank("m3-text-order-v1", row["case_id"])), records


def coordinates(row):
    match = re.fullmatch(r"\(([+-0])X, ([+-0])Y, ([+-0])Z\)", row["answer"])
    if not match:
        raise ValueError("Coordinate answers do not match the release format.")
    return dict(zip("XYZ", match.groups(), strict=True))


def view_sample(metadata):
    rows = sgc.rows(metadata)
    chosen = []
    used_tasks = set()
    for i, variant in enumerate(VARIANTS):
        for j, sign in enumerate(("0", "+" if i == 0 else "-")):
            candidates = (r for r in rows if r["benchmark"] == variant and r["mode"] == "multi"
                          and r["num_views"] == 3 and len(r["images_file_names"]) == 3
                          and r["task_id"] not in used_tasks and coordinates(r)["Y"] == sign)
            row = min(candidates, key=lambda r: rank("m3-view-v1", f'{variant}|{r["task_id"]}'))
            task = row["task_id"]
            expected = [f"images/{variant}/{task}/{task}_{view}.png" for view in AXES]
            if row["images_file_names"] != expected or not re.fullmatch(r"task_[0-9]+", task):
                raise ValueError("Image path does not match the release contract.")
            used_tasks.add(task)
            chosen.append((row, "front" if (i + j) % 2 == 0 else "top"))
    return sorted(chosen, key=lambda item: rank("m3-view-order-v1", item[0]["benchmark"] + "|" + item[0]["task_id"]))


def png_dimensions(path):
    with path.open("rb") as image:
        header = image.read(24)
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError("The image source is not an original PNG.")
    return list(unpack(">II", header[16:24]))


def text_payloads(cases, records):
    inputs, key = [], []
    for index, label in enumerate(cases, 1):
        item = records[label["case_id"]]
        if not (item["synthetic"] and label["synthetic"] and item["milestones"] == [1, 2, 3]):
            raise ValueError("Text case outside the locked fictional data.")
        case = f"T{index:02d}"
        for step, mark in enumerate((2, 3), 1):
            sources = [{k: obs[k] for k in ("id", "kind", "source_id", "text")}
                       for obs in item["observations"] if obs["available_at"] <= mark]
            if len(sources) != 2 * mark:
                raise ValueError("Wrong EXP-006 source window.")
            inputs.append({"case": case, "step": step, "question": TEXT_QUESTION, "sources": sources})
            anchor, = [m for m in label["milestone_labels"] if m["milestone"] == mark]
            key.append({"case": case, "step": step, "source_case": label["case_id"],
                        "pair": label["pair"]["id"], "source_milestone": mark,
                        "benchmark_label": anchor, "target_id": label["target_id"],
                        "decision_basis_at_resolution": label["decision_basis"] if step == 2 else None})
    return inputs, key


def image_payloads(cases, upstream, out, fetch_public):
    common, ranking, key, assets = [], [], [], []
    (out / "images").mkdir()
    for index, (row, target_view) in enumerate(cases, 1):
        case = f"V{index:02d}"
        sources, sizes = [], []
        for i, path in enumerate(row["images_file_names"], 1):
            public_file = "test/" + path
            original = upstream / public_file
            if fetch_public:
                fetch(public_file, original, 4 * 1024 * 1024)
            size = png_dimensions(original)
            sizes.append(size)
            stem = f"{case}-i{i}"
            relative = f"images/{stem}.png"
            digest = IMAGE_SHA[stem]
            checked(original, digest)
            copyfile(original, out / relative)
            checked(out / relative, digest)
            sources.append({"id": f"I{i}", "kind": "image", "path": relative})
            assets.append({"path": relative, "url": VIEW_BASE + public_file, "sha256": digest,
                           "bytes": original.stat().st_size, "dimensions": size})
        if len({tuple(size) for size in sizes}) != 1:
            raise ValueError("The three competing images differ in original size.")
        sentences = {view: row[view + "_question"].splitlines()[-1] for view in AXES}
        prefix = sentences["front"].removesuffix(" in the X and Z axes?")
        if not prefix.startswith("What is the relative position of ") or not all(
            sentences[v] == f"{prefix} in the {x} and {y} axes?" for v, (x, y) in AXES.items()
        ):
            raise ValueError("The three-view questions differ in objects or axes.")
        gold = coordinates(row)
        for step, visible_axes in ((1, ("X", "Z")), (2, tuple("XYZ"))):
            common.append({"case": case, "step": step, "question": prefix + "?", "sources": sources[:step]})
            key.append({"case": case, "step": step, "variant": row["benchmark"], "task_id": row["task_id"],
                        "coordinates": {a: gold[a] if a in visible_axes else "?" for a in "XYZ"}})
        ranking.append({"case": case, "question": sentences[target_view], "sources": sources})
        key.append({"case": case, "step": "rank", "variant": row["benchmark"], "task_id": row["task_id"],
                    "required_axes": list(AXES[target_view]), "coordinates": {a: gold[a] for a in AXES[target_view]},
                    "reference_source": "I" + str(list(AXES).index(target_view) + 1),
                    "view_axes": {f"I{i}": list(axes) for i, axes in enumerate(AXES.values(), 1)}})
    if len({item["sha256"] for item in assets}) != len(assets):
        raise ValueError("Duplicate image across views or cases in the sample.")
    return common, ranking, key, assets


def prepare(upstream, out, fetch_public=False):
    for name, digest in VIEW_SHA.items():
        if fetch_public:
            fetch(name, upstream / name, 6 * 1024 * 1024)
        checked(upstream / name, digest)
    text_cases, text_records = text_sample()
    image_cases = view_sample(upstream / "test/metadata.jsonl")
    out.mkdir(parents=True, exist_ok=False)
    text, text_keys = text_payloads(text_cases, text_records)
    visual, ranking, image_keys, assets = image_payloads(image_cases, upstream, out, fetch_public)
    names = {"text-prefixes.jsonl": text, "image-prefixes.jsonl": visual, "image-ranking.jsonl": ranking,
             "answer-key.local.jsonl": text_keys + image_keys}
    for name, rows in names.items():
        sgc.jsonl(out / name, rows)
    copyfile(upstream / "LICENSE", out / "MultiViewBench-LICENSE.txt")
    sgc.save(out / "manifest.local.json", {
        "schema": "m3-diagnostic-v1", "execution": "local_preparation_only",
        "protocol_sha256": sgc.file_sha(Path(__file__).with_name("protocol.md")),
        "text_source": {"path": str(TEXT.relative_to(ROOT)), "revision": "ea3975b", "sha256": TEXT_SHA},
        "image_source": {"repository": "suijinru/MultiViewBench", "revision": VIEW_REV,
                         "license": "MIT", "metadata_sha256": VIEW_SHA},
        "assets": assets,
        "files": {name: sgc.file_sha(out / name) for name in (*names, "MultiViewBench-LICENSE.txt")},
        "counts": {"text_cases": len(text_cases), "text_prefixes": len(text), "image_cases": len(image_cases),
                   "image_prefixes": len(visual), "ranking_cases": len(ranking), "images": len(assets)},
        "technical_only": {"path": "experiments/media_scope_cross.py", "cases": 4, "in_research_rows": False},
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fetch-public", action="store_true",
                        help="Download missing public benchmark files from the locked version.")
    args = parser.parse_args()
    os.umask(0o077)
    prepare(args.upstream, args.out, args.fetch_public)
