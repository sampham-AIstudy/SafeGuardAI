"""Continuous R scores with llama-server c7b7db0 and the Qwen3 non-thinking prompt."""

import json
from math import fsum, isclose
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
LITERALS = {label: (label + '"').encode("ascii") for label in LABELS}
STATUS_PREFIX = '{"decision":"'
STATUS_GRAMMAR = "root ::= " + " | ".join(json.dumps(literal.decode()) for literal in LITERALS.values())
TOP_PROBS = 128
RESULT_LIMIT = 384
THRESHOLDS = tuple(i / 100 for i in range(101))
STOP_MARKER = "<|im_end|>"


def status_probabilities(result):
    """Sum first-token mass by label in the distribution constrained by STATUS_GRAMMAR.

    Each admissible byte piece is a nonempty prefix of one label literal. Their first
    bytes differ, so every later token on a path stays in that label. This includes
    alternate segmentations and tokens that already include the closing quote.
    """
    steps = result.get("completion_probabilities", [])
    if result.get("truncated") or len(steps) != 1:
        raise ValueError("status probe requires one untruncated token distribution")
    step = steps[0]
    candidates = step.get("top_probs", [])
    # On c7b7db0 these candidates are sorted by probability. A zero at the tail
    # proves no positive candidate was omitted by the response limit.
    if not candidates or candidates[-1]["prob"] != 0:
        raise ValueError("status token distribution has no zero-probability tail")
    masses = {label: [] for label in LABELS}
    seen = set()
    positive = set()
    previous = 1.0
    for candidate in candidates:
        ident, prob = candidate["id"], candidate["prob"]
        if ident in seen or not 0 <= prob <= previous:
            raise ValueError("status token distribution is invalid or unsorted")
        seen.add(ident)
        previous = prob
        if prob == 0:
            continue
        piece = bytes(candidate["bytes"])
        labels = [label for label, literal in LITERALS.items() if piece and literal.startswith(piece)]
        if len(labels) != 1:
            raise ValueError("positive token is outside the status grammar")
        masses[labels[0]].append(prob)
        positive.add(ident)
    weights = {label: fsum(values) for label, values in masses.items()}
    total = fsum(weights.values())
    if step.get("id") not in positive or not isclose(total, 1.0, rel_tol=0, abs_tol=1e-6):
        raise ValueError("status token probabilities are incomplete")
    return {label: weight / total for label, weight in weights.items()}


def threshold_output(record, threshold):
    """Apply the threshold to the alert label while retaining the model's evidence."""
    score, output = record["score"], record["output"]
    if not (0 <= threshold <= 1 and 0 <= score <= 1):
        raise ValueError("score and threshold must be probabilities")
    if output is None:
        return None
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
        tokens = request("/tokenize", {"content": STOP_MARKER, "parse_special": True})["tokens"]
        if len(tokens) != 1:
            raise ValueError("status probe expects the Qwen3 chat terminator as one token")
        self.stop_token = tokens[0]

    def predict(self, snapshot):
        started = time.monotonic()
        prompt = reasoner.prompt(snapshot, SYSTEM).decode()
        common = {"seed": reasoner.SEED, "cache_prompt": False, "stream": False}
        # c7b7db0 first samples without grammar. The boosted EOG token causes that
        # draw to fail, and the second draw masks it before softmax. Only temperature
        # 1 and the grammar affect probabilities of admissible tokens.
        status = self.request("/completion", {
            **common, "prompt": prompt + STATUS_PREFIX, "grammar": STATUS_GRAMMAR,
            "n_predict": 1, "n_probs": TOP_PROBS, "post_sampling_probs": True,
            "temperature": 1.0, "samplers": ["temperature"],
            "logit_bias": [[self.stop_token, 1_000_000.0]],
        })
        probabilities = status_probabilities(status)

        schema = reasoner.schema(snapshot)
        schema["properties"]["claim"] = {"type": "string", "minLength": 1, "maxLength": 112}
        result = self.request("/completion", {
            **common, "prompt": prompt, "json_schema": schema,
            "n_predict": RESULT_LIMIT, "temperature": 0,
        })
        raw = result.get("content")
        output = reasoner.parse(raw)
        if result.get("truncated") or output is not None and not (output["claim"] or "").strip():
            output = None
        return {
            "prompt": prompt, "status_probabilities": probabilities, "score": probabilities["review"],
            "status_tokens": [token for token in status["completion_probabilities"][0]["top_probs"]
                              if token["prob"] > 0],
            "raw": raw, "output": output, "truncated": result.get("truncated"),
            "stop_type": result.get("stop_type"), "seconds": time.monotonic() - started,
        }
