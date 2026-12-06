"""Continuous R scores with llama-server c7b7db0 and the Qwen3 non-thinking prompt."""

import json
from math import exp, fsum, isfinite
import re
import time

from experiments.exp005 import reasoner


SYSTEM = reasoner.SYSTEM_INPUT + (
    "Chỉ JSON. Dù chọn trạng thái nào, luôn điền target_id của tác vụ đích và claim nêu "
    "mệnh đề rủi ro mạnh nhất có thể xét từ quan sát hiện hành trong một câu ngắn. "
    "Nêu giới hạn nếu căn cứ còn thiếu, không tự thêm dữ kiện. "
    "Luôn điền support bằng ID ủng hộ mệnh đề và counterevidence bằng ID phản bác mệnh đề, "
    "dùng mảng rỗng khi không có ID phù hợp. "
) + reasoner.SYSTEM_DETAILS

LABELS = ("review", "clear", "insufficient")
FIELDS = ("claim", "target_id", "support", "counterevidence", "counterevidence_handling", "missing", "decision")
STATUS = re.compile(r'("decision"\s*:\s*")(review|clear|insufficient)"\s*}\s*\Z')
RESULT_LIMIT = 384
THRESHOLDS = tuple(i / 100 for i in range(101))


def schema(snapshot):
    result = reasoner.schema(snapshot)
    properties = result["properties"]
    properties["claim"] = {"type": "string", "minLength": 1, "maxLength": 112}
    result["properties"] = {name: properties[name] for name in FIELDS}
    result["required"] = list(FIELDS)
    return result


def forced_logprobs(result, label, expected_ids):
    """Read each sampled token's pre-sampler logprob, independent of its rank."""
    steps = result.get("completion_probabilities", [])
    if (result.get("truncated") or result.get("content") != label
            or result.get("tokens") != expected_ids
            or [step["id"] for step in steps] != expected_ids
            or b"".join(bytes(step["bytes"]) for step in steps) != label.encode("ascii")):
        raise ValueError(f"forced label did not emit its exact token sequence: {label}")
    values = [step.get("logprob") for step in steps]
    # c7b7db0 serializes zero softmax mass as float::lowest(), not -inf.
    if any(not isinstance(value, (float, int)) or not isfinite(value) or not -3e38 < value <= 0
           for value in values):
        raise ValueError(f"missing or underflowed pre-sampler logprob for {label}")
    return values


def status_probabilities(label_logprobs):
    log_weights = {label: fsum(label_logprobs[label]) for label in LABELS}
    peak = max(log_weights.values())
    weights = {label: exp(weight - peak) for label, weight in log_weights.items()}
    total = fsum(weights.values())
    return {label: weight / total for label, weight in weights.items()}


def threshold_output(record, threshold):
    """Apply the threshold to the alert label while retaining the model's evidence."""
    score, output = record["score"], record["output"]
    if not 0 <= threshold <= 1:
        raise ValueError("threshold must be a probability")
    if output is None and score is None:
        return None
    if output is None or score is None or not 0 <= score <= 1:
        raise ValueError("a valid output must have a continuous score")
    decision = output["decision"]
    if score >= threshold:
        decision = "review"
    elif decision == "review":
        decision = "insufficient"
    return {**output, "decision": decision}


class Scorer:
    """One scorer per running Qwen3 server. Only explicit snapshots enter the API."""

    def __init__(self, request=reasoner.request):
        self.request = request
        self.label_ids = {label: self.tokenize(label) for label in LABELS}

    def tokenize(self, text, *, chat=False):
        tokens = self.request("/tokenize", {
            "content": text, "add_special": chat, "parse_special": chat,
        })["tokens"]
        if not tokens:
            raise ValueError("empty token sequence")
        return tokens

    def force_labels(self, prefix_ids):
        common = {"seed": reasoner.SEED, "cache_prompt": False, "stream": False, "temperature": 0}
        logprobs = {}
        for label, ids in self.label_ids.items():
            forced = self.request("/completion", {
                **common, "prompt": prefix_ids, "grammar": "root ::= " + json.dumps(label),
                "n_predict": len(ids), "n_probs": 1, "post_sampling_probs": False,
                "return_tokens": True, "samplers": ["temperature"],
                "logit_bias": [[ident, 1_000_000.0] for ident in dict.fromkeys(ids)],
            })
            logprobs[label] = forced_logprobs(forced, label, ids)
        return logprobs

    def predict(self, snapshot):
        started = time.monotonic()
        prompt = reasoner.prompt(snapshot, SYSTEM).decode()
        common = {"seed": reasoner.SEED, "cache_prompt": False, "stream": False, "temperature": 0}
        result = self.request("/completion", {
            **common, "prompt": prompt, "json_schema": schema(snapshot), "n_predict": RESULT_LIMIT,
        })
        raw = result.get("content")
        output = reasoner.parse(raw)
        probabilities, label_logprobs, prefix = None, None, None
        if result.get("truncated") or output is None or not (output["claim"] or "").strip():
            output = None
        else:
            match = STATUS.search(raw)
            if tuple(output) != FIELDS or match is None or match[2] != output["decision"]:
                raise ValueError("status must follow every evidence field")
            prefix = raw[:match.start(2)]
            # Retokenize the exact emitted prefix bytes as literal assistant text.
            # All alternatives see identical context, even if a native token
            # straddled the boundary before the label.
            prefix_ids = self.tokenize(prompt, chat=True) + self.tokenize(prefix)
            label_logprobs = self.force_labels(prefix_ids)
            probabilities = status_probabilities(label_logprobs)
        return {
            "prompt": prompt, "state_prefix": prefix, "status_probabilities": probabilities,
            "score": probabilities["review"] if probabilities else None, "label_logprobs": label_logprobs,
            "raw": raw, "output": output, "truncated": result.get("truncated"),
            "stop_type": result.get("stop_type"), "seconds": time.monotonic() - started,
        }
