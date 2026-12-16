"""Check chat templates, image processing and input token counts locally with the exact prompt builder of the
Modal container.

Both engines share the prompt from render(); vLLM expands image placeholders itself, so token counts may
differ slightly.

Needs only the config, tokenizer and processor files of the three pinned revisions; no weights or GPU.
The prior assessment uses a large value to test the context cap at the second step (fixture text, unchanged).
"""

import argparse
import json
from pathlib import Path

from experiments.m3_diagnostic.modal_app import encode
from experiments.m3_diagnostic.runner import (
    MAX_CONTEXT, MAX_GENERATION, MODELS, PACKAGE, build_messages, load_package, plan,
)


LONG_PRIOR_TEXT = {"assessment": "Nhận định trước dài để thử trần ngữ cảnh. " * 6, "state": "insufficient",
                   "support": ["O01", "O03", "O04", "O05", "O06"], "counter": ["O02"]}
LONG_PRIOR_IMAGE = {"assessment": "Nhận định trước dài để thử trần ngữ cảnh. " * 6,
                    "state": {"X": "+", "Y": "?", "Z": "-"}, "support": ["I1"], "counter": []}


def config_dir(root, name):
    path = Path(root) / name
    if not (path / "config.json").is_file():
        raise SystemExit(f"Missing config {name} at {path}.")
    return path


def check(root, package):
    from transformers import AutoProcessor, AutoTokenizer, Qwen3OmniMoeProcessor

    loaders = {
        "omni": (Qwen3OmniMoeProcessor.from_pretrained(config_dir(root, "omni")), "omni"),
        "qwen3_4b": (AutoTokenizer.from_pretrained(config_dir(root, "qwen3_4b")), "text"),
        "qwen3_vl_4b": (AutoProcessor.from_pretrained(config_dir(root, "qwen3_vl_4b")), "vision"),
    }
    report, failures = [], []
    for call in plan(package):
        if call["backend"] == "clef":
            continue
        prior = None
        if call.get("prior_from"):
            prior = LONG_PRIOR_TEXT if call["family"] == "text" else LONG_PRIOR_IMAGE
        sources = call["sources"] or call["candidates"][:1]
        messages = build_messages(call["family"], call["method"], call["axes"], call["question"], sources,
                                  package["images"], prior)
        processor, kind = loaders[call["backend"]]
        text, inputs = encode(kind, processor, messages)
        tokens = inputs["input_ids"].shape[-1]
        grid = inputs.get("image_grid_thw")
        image_tokens = [int(row.prod()) // 4 for row in grid] if grid is not None else []
        images = sum(source["kind"] == "image" for source in sources)
        item = {"key": call["key"], "prompt_tokens": tokens, "image_tokens": image_tokens,
                "fits": tokens + MAX_GENERATION <= MAX_CONTEXT,
                "ends_with_assistant": text.rstrip().endswith("<|im_start|>assistant"),
                "image_markers": text.count("<|vision_start|>")}
        if not item["fits"] or item["image_markers"] != images or len(image_tokens) != images:
            failures.append(item)
        if MODELS[call["backend"]]["thinking"] and "<think>\n\n</think>" in text:
            failures.append({**item, "error": "The chat template turns thinking off."})
        report.append(item)
    return report, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configs", type=Path, help="Directory with omni/, qwen3_4b/, qwen3_vl_4b/ holding config files only")
    parser.add_argument("--package", type=Path, default=PACKAGE)
    args = parser.parse_args()
    report, failures = check(args.configs, load_package(args.package))
    by_backend = {}
    for item in report:
        backend = item["key"].split("|", 1)[0]
        entry = by_backend.setdefault(backend, {"requests": 0, "max_prompt_tokens": 0, "image_tokens": set()})
        entry["requests"] += 1
        entry["max_prompt_tokens"] = max(entry["max_prompt_tokens"], item["prompt_tokens"])
        entry["image_tokens"].update(item["image_tokens"])
    for entry in by_backend.values():
        entry["image_tokens"] = sorted(entry["image_tokens"])
    print(json.dumps({"backends": by_backend, "limit_prompt_tokens": MAX_CONTEXT - MAX_GENERATION,
                      "failures": failures}, ensure_ascii=False, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
