"""M3 diagnostic runner following protocol.md: revising an assessment, model controls, reading method and
image selection.

Importing the module calls no service. The runner reads only the input files of the package, never the local
answer key. Running the module directly executes the whole plan with simulated responses to check the wiring
and the trace.

Prompts, simulated responses and every string stored in trace rows (skip reasons, format and service errors)
are research data and stay exactly as recorded in earlier runs.
"""

import argparse
from base64 import b64encode
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import isfinite
import os
from pathlib import Path
import re
import subprocess
from time import monotonic
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from experiments.m3.adapters import (
    CLEF_ID, MAX_CONTEXT, MAX_GENERATION, OMNI_ID, OMNI_REVISION, NoRedirect, ServiceError, final_json,
)


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROTOCOL = HERE / "protocol.md"
PACKAGE = Path(".local/m3-diagnostic/input-v2")
INPUT_FILES = ("text-prefixes.jsonl", "image-prefixes.jsonl", "image-ranking.jsonl", "MultiViewBench-LICENSE.txt")
LABEL_FILE = "answer-key.local.jsonl"
SCHEMA = "m3-diagnostic-run-v1"

MODELS = {
    "omni": {"id": OMNI_ID, "revision": OMNI_REVISION, "thinking": True, "family": ("text", "image", "rank")},
    "qwen3_4b": {"id": "Qwen/Qwen3-4B", "revision": "1cfa9a7208912126459214e8b04321603b3df60c",
                 "thinking": True, "family": ("text",)},
    "qwen3_vl_4b": {"id": "Qwen/Qwen3-VL-4B-Instruct", "revision": "ebb281ec70b05090aa6165b016eac8ec08e71b17",
                    "thinking": False, "family": ("image",)},
    "clef": {"id": CLEF_ID, "revision": None, "thinking": False, "family": ("rank",)},
}
BACKENDS = ("clef", "omni", "qwen3_4b", "qwen3_vl_4b")
# Cap on requests sent to each backend, as in the protocol table (40 + 12 + 16 + 12 = 80).
LIMITS = {"omni": 40, "qwen3_4b": 12, "qwen3_vl_4b": 16, "clef": 12}
# Seconds per phase, container start included. A run may set any value in (0, ceiling].
PHASE_SECONDS = {"clef": 600, "omni": 7200, "qwen3_4b": 2400, "qwen3_vl_4b": 2400}
DEFAULT_PHASE = {"clef": 600, "omni": 3600, "qwen3_4b": 1800, "qwen3_vl_4b": 1800}
STOP_AFTER_SERVICE_ERRORS = 2
CLEF_TOKEN_BUDGET = 24_000
CLEF_RESERVE = 2_000
CLEF_TIMEOUT = 45
MAX_IMAGES = 3
MAX_IMAGE_BYTES = 1_000_000
MAX_IMAGE_PIXELS = 1_048_576

COMMON = ("Dựa trên các nguồn hiện có, trả lời câu hỏi. Dẫn ID của nguồn cho từng kết luận. "
          "Nếu có nhận định trước, xét lại dựa trên các nguồn hiện có. Ghi rõ phần còn thiếu.")
METHODS = {
    "direct": "Chọn cách hiểu có căn cứ tốt nhất.",
    "hypothesis": "Xét các cách hiểu cạnh tranh, tìm chi tiết phân biệt hoặc bác bỏ từng cách, rồi kết luận hoặc giữ ngỏ.",
}
IMAGE_NOTE = ("So tâm hai vật. Các trục dương X, Y, Z lần lượt có màu đỏ, lục, xanh dương. "
              "Ghi `+` hoặc `-` khi tâm vật được hỏi nằm về phía dương hoặc âm so với tâm vật mốc trên trục đó, "
              "`0` khi trùng tọa độ và `?` khi thiếu góc quan sát.")
TEXT_STATES = ("review", "clear", "insufficient")
ACTIONS = ("silent", "ask", "warn")
AXIS_VALUES = ("+", "-", "0", "?")
TEXT_SCHEMA = (
    'Chỉ trả một đối tượng JSON: {"assessment":"nhận định, tối đa hai câu","state":"review|clear|insufficient",'
    '"support":[{"id":"ID","detail":"chi tiết căn cứ"}],"counter":[{"id":"ID","detail":"chi tiết trái chiều"}],'
    '"missing":["điều chưa xác định"],"action":"silent|ask|warn"}. '
    "state là review khi đã có căn cứ để cảnh báo, clear khi đã rõ là phù hợp, insufficient khi còn thiếu căn cứ."
)
CLEF_COVERAGE = {
    "full": "Ảnh cho thấy cả hai trục được hỏi.",
    "partial": "Ảnh chỉ cho thấy một trong hai trục được hỏi.",
    "unrelated": "Ảnh không cho thấy trục nào được hỏi.",
}
CLEF_INSTRUCTIONS = ("Các trục dương X, Y, Z lần lượt có màu đỏ, lục, xanh dương. "
                     "Xét ảnh duy nhất này cho thấy được bao nhiêu trục trong câu hỏi.")
# Workers AI price ratio used in the M3 estimate: 160,000 tokens ≈ 2,182 neurons.
CLEF_NEURONS_PER_TOKEN = 2182 / 160_000
PRICES = {"H200": 0.001386, "A10": 0.000275, "core": 0.0000131, "gib": 0.00000222, "neuron": 0.011 / 1000}
HARDWARE = {"omni": ("H200", 4, 64), "qwen3_4b": ("A10", 2, 16), "qwen3_vl_4b": ("A10", 2, 16)}


def digest(data):
    return sha256(data).hexdigest()


def file_digest(path):
    return digest(Path(path).read_bytes())


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("The image is not a valid PNG.")
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


# ---------------------------------------------------------------- input package

def load_package(package):
    """Check the hashes of input files, images and the protocol against the manifest; never read the answer key."""
    package = Path(package)
    manifest_bytes = (package / "manifest.local.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    if manifest.get("schema") != "m3-diagnostic-v1":
        raise ValueError("Wrong input package schema.")
    if manifest.get("protocol_sha256") != file_digest(PROTOCOL):
        raise ValueError("protocol.md changed after the package was locked. Rebuild the package or relock the protocol.")
    for name in INPUT_FILES:
        if file_digest(package / name) != manifest["files"][name]:
            raise ValueError(f"Wrong input file hash: {name}.")
    images = {}
    for asset in manifest["assets"]:
        data = (package / asset["path"]).read_bytes()
        if digest(data) != asset["sha256"] or len(data) != asset["bytes"]:
            raise ValueError(f"Wrong image hash: {asset['path']}.")
        if list(png_size(data)) != asset["dimensions"]:
            raise ValueError(f"Wrong image dimensions: {asset['path']}.")
        if len(data) > MAX_IMAGE_BYTES or asset["dimensions"][0] * asset["dimensions"][1] > MAX_IMAGE_PIXELS:
            raise ValueError(f"Image exceeds the limits: {asset['path']}.")
        images[asset["path"]] = data
    rows = {"text": read_jsonl(package / "text-prefixes.jsonl"),
            "image": read_jsonl(package / "image-prefixes.jsonl"),
            "rank": read_jsonl(package / "image-ranking.jsonl")}
    counts = manifest["counts"]
    if (len(rows["text"]), len(rows["image"]), len(rows["rank"]), len(images)) != (
            counts["text_prefixes"], counts["image_prefixes"], counts["ranking_cases"], counts["images"]):
        raise ValueError("Package row counts differ from the manifest.")
    return {"path": str(package), "manifest_sha256": digest(manifest_bytes), "rows": rows, "images": images,
            "files": {name: manifest["files"][name] for name in INPUT_FILES}}


def rank_axes(question):
    match = re.search(r"in the ([XYZ]) and ([XYZ]) axes\?\s*\Z", question)
    if not match:
        raise ValueError("The ranking question does not name two axes.")
    return match[1], match[2]


# ---------------------------------------------------------------- prompts

def system_prompt(family, method, axes):
    parts = [COMMON, METHODS[method]]
    if family == "text":
        parts.append(TEXT_SCHEMA)
    else:
        parts.append(IMAGE_NOTE)
        state = ",".join(f'"{axis}":"+|-|0|?"' for axis in axes)
        parts.append('Chỉ trả một đối tượng JSON: {"assessment":"nhận định, tối đa hai câu","state":{' + state + '},'
                     '"support":[{"id":"ID","detail":"chi tiết căn cứ"}],'
                     '"counter":[{"id":"ID","detail":"chi tiết trái chiều"}],'
                     '"missing":["điều chưa xác định"],"action":null}.')
    return " ".join(parts)


def build_messages(family, method, axes, question, sources, images, prior=None):
    """The prompt holds only the question, the prior assessment, source ids, contents and images.

    Case ids, steps and file names stay on this machine.
    """
    lines, content = [f"Câu hỏi: {question}"], []
    if prior is not None:
        lines.append("Nhận định trước: " + json.dumps(prior, ensure_ascii=False))
    for source in sources:
        if source["kind"] == "image":
            lines.append("Nguồn: " + json.dumps({"id": source["id"], "kind": "image"}, ensure_ascii=False))
            content.append({"type": "text", "text": "\n".join(lines)})
            lines = []
            data = images[source["path"]]
            content.append({"type": "image", "bytes": data, "mime": "image/png"})
        else:
            lines.append("Nguồn: " + json.dumps({key: source[key] for key in ("id", "kind", "source_id", "text")
                                                  if key in source}, ensure_ascii=False))
    if lines:
        content.append({"type": "text", "text": "\n".join(lines)})
    if sum(item["type"] == "image" for item in content) > MAX_IMAGES:
        raise ValueError("The request has more than three images.")
    return [{"role": "system", "content": system_prompt(family, method, axes)},
            {"role": "user", "content": content}]


def sanitize(messages):
    """Trace record: the text exactly as sent, with image bytes replaced by their hash and size."""
    content = [item if item["type"] == "text" else
               {"type": "image", "sha256": digest(item["bytes"]), "bytes": len(item["bytes"]), "mime": item["mime"]}
               for item in messages[1]["content"]]
    return [messages[0], {"role": "user", "content": content}]


def clef_payload(question, data, mime="image/png"):
    return {"model": "clef-omni", "images": [f"data:{mime};base64," + b64encode(data).decode("ascii")],
            "state": question,
            "questions": {"coverage": {"type": "choice", "criteria": CLEF_COVERAGE,
                                       "instructions": CLEF_INSTRUCTIONS}}}


def sanitize_clef(payload):
    data = payload["images"][0].split(",", 1)[1].encode()
    return {**payload, "images": [{"base64_sha256": digest(data), "base64_bytes": len(data)}]}


# ---------------------------------------------------------------- output checks (messages land in trace rows)

def evidence(items, field):
    if not isinstance(items, list):
        raise ValueError(f"{field} phải là danh sách.")
    result = []
    for item in items:
        if isinstance(item, str):
            result.append({"id": item, "detail": ""})
        elif isinstance(item, dict) and isinstance(item.get("id"), str):
            result.append({"id": item["id"], "detail": str(item.get("detail", ""))})
        else:
            raise ValueError(f"{field} có phần tử thiếu ID.")
    return result


def check_answer(answer, family, axes):
    if not isinstance(answer, dict):
        raise ValueError("Đầu ra không phải đối tượng JSON.")
    missing_keys = {"assessment", "state", "support", "counter", "missing", "action"} - answer.keys()
    if missing_keys:
        raise ValueError("Thiếu trường: " + ", ".join(sorted(missing_keys)))
    if not isinstance(answer["assessment"], str):
        raise ValueError("assessment phải là chuỗi.")
    missing = answer["missing"]
    if isinstance(missing, str):
        missing = [missing] if missing.strip() else []
    if not isinstance(missing, list) or not all(isinstance(item, str) for item in missing):
        raise ValueError("missing phải là chuỗi hoặc danh sách chuỗi.")
    state, action = answer["state"], answer["action"]
    if family == "text":
        if state not in TEXT_STATES or action not in ACTIONS:
            raise ValueError("state hoặc action của phần chữ ngoài khuôn.")
    else:
        if (not isinstance(state, dict) or set(state) != set(axes)
                or any(value not in AXIS_VALUES for value in state.values())):
            raise ValueError("state của phần ảnh sai trục hoặc giá trị.")
        if action is not None:
            raise ValueError("action của phần ảnh phải là null.")
        state = {axis: state[axis] for axis in axes}
    return {"assessment": answer["assessment"], "state": state, "support": evidence(answer["support"], "support"),
            "counter": evidence(answer["counter"], "counter"), "missing": missing, "action": action}


def prior_of(answer):
    """Carry only the short assessment, the state and the evidence ids to the next step."""
    if answer is None:
        return {"assessment": "", "state": None, "support": [], "counter": []}
    return {"assessment": answer["assessment"], "state": answer["state"],
            "support": [item["id"] for item in answer["support"]],
            "counter": [item["id"] for item in answer["counter"]]}


def clef_scores(payload):
    try:
        result = payload["result"]
        answer = result["answers"]["coverage"]
        scores = answer["probabilities"]
        count = result["usage"]["input_tokens"]
        if (payload.get("success", True) is not True or answer["type"] != "choice"
                or answer["choice"] not in CLEF_COVERAGE or scores.keys() != CLEF_COVERAGE.keys()
                or any(type(value) not in (int, float) or not isfinite(value) or not 0 <= value <= 1
                       for value in scores.values()) or abs(sum(scores.values()) - 1) > 0.02
                or type(count) is not int or count <= 0):
            raise ValueError
        return {"choice": answer["choice"], "probabilities": scores, "input_tokens": count,
                "served_model": result.get("model")}
    except (AttributeError, KeyError, TypeError, ValueError):
        raise ServiceError("Clef trả kết quả sai hợp đồng hoặc thiếu số token.") from None


def select_image(order, scores):
    """Protocol selection rule: the highest P(full) among images where full is not below the other two choices."""
    eligible = [ident for ident in order if ident in scores
                and scores[ident]["full"] >= scores[ident]["partial"]
                and scores[ident]["full"] >= scores[ident]["unrelated"]]
    if not eligible:
        return order[-1], "fallback_latest"
    best = max(scores[ident]["full"] for ident in eligible)
    tied = [ident for ident in eligible if scores[ident]["full"] == best]
    return tied[-1], ("clef" if len(tied) == 1 else "tie_newer")


# ---------------------------------------------------------------- plan

def plan(package):
    """List every request in run order. Each key is one distinct request, sent at most once."""
    rows, calls = package["rows"], []
    text_groups = defaultdict(list)
    for row in rows["text"]:
        if row["step"] == 1:
            text_groups[canonical([row["question"], row["sources"]])].append(row["case"])
    group_of = {case: "+".join(cases) for cases in text_groups.values() for case in cases}
    first = {group_of[row["case"]]: row for row in rows["text"] if row["step"] == 1}
    second = sorted((row for row in rows["text"] if row["step"] == 2), key=lambda row: row["case"])
    if len(second) != len(group_of):
        raise ValueError("Each text conversation needs exactly one second-step prefix.")
    clef_keys = defaultdict(list)
    for row in rows["rank"]:
        for source in row["sources"]:
            key = f"clef|rank|coverage|{row['case']}|{source['id']}"
            clef_keys[row["case"]].append(key)
            calls.append({"key": key, "backend": "clef", "family": "rank", "method": "coverage",
                          "cases": [row["case"]], "step": source["id"], "question": row["question"],
                          "sources": [source]})
    for backend in ("omni", "qwen3_4b", "qwen3_vl_4b"):
        families = MODELS[backend]["family"]
        for method in METHODS:
            if "text" in families:
                for group, row in first.items():
                    calls.append({"key": f"{backend}|text|{method}|{group}|1", "backend": backend, "family": "text",
                                  "method": method, "cases": group.split("+"), "step": 1, "axes": [],
                                  "question": row["question"], "sources": row["sources"]})
                for row in second:
                    group = group_of[row["case"]]
                    calls.append({"key": f"{backend}|text|{method}|{row['case']}|2", "backend": backend,
                                  "family": "text", "method": method, "cases": [row["case"]], "step": 2,
                                  "axes": [], "question": row["question"], "sources": row["sources"],
                                  "prior_from": f"{backend}|text|{method}|{group}|1"})
            if "image" in families:
                for row in sorted(rows["image"], key=lambda row: (row["case"], row["step"])):
                    call = {"key": f"{backend}|image|{method}|{row['case']}|{row['step']}", "backend": backend,
                            "family": "image", "method": method, "cases": [row["case"]], "step": row["step"],
                            "axes": ["X", "Y", "Z"], "question": row["question"], "sources": row["sources"]}
                    if row["step"] == 2:
                        call["prior_from"] = f"{backend}|image|{method}|{row['case']}|1"
                    calls.append(call)
        if "rank" in families:
            for row in rows["rank"]:
                base = {"backend": backend, "family": "rank", "method": "hypothesis", "cases": [row["case"]],
                        "axes": list(rank_axes(row["question"])), "question": row["question"]}
                latest = f"{backend}|rank|hypothesis|{row['case']}|latest"
                calls.append({**base, "key": latest, "step": "latest", "sources": row["sources"][-1:]})
                calls.append({**base, "key": f"{backend}|rank|hypothesis|{row['case']}|clef", "step": "clef",
                              "sources": None, "candidates": row["sources"], "select_from": clef_keys[row["case"]],
                              "same_as": latest})
                calls.append({**base, "key": f"{backend}|rank|hypothesis|{row['case']}|all", "step": "all",
                              "sources": row["sources"]})
    counts = Counter(call["backend"] for call in calls)
    for backend, limit in LIMITS.items():
        if counts[backend] > limit:
            raise ValueError(f"The plan exceeds the cap of {backend}: {counts[backend]} > {limit}.")
    if len({call["key"] for call in calls}) != len(calls):
        raise ValueError("Duplicate request keys.")
    return calls


# ---------------------------------------------------------------- execution

class Runner:
    """Run sequentially, write each trace row as soon as its result arrives, never retry automatically."""

    def __init__(self, output, package, backends, *, simulated, runtime=None, phase_seconds=None,
                 resume=False, only=None, guard=None):
        """``guard`` is an open ``experiments.m4.run_guard.Guard`` on the same output directory, or None.

        With a guard, every request is reserved with ``before_send`` right before the backend is called and
        settled with ``after_result`` once its trace row is on disk, so the cumulative time, request and cost
        limits and the stop file hold across resumes. Real backends refuse to send without one.
        """
        self.output, self.package, self.backends = Path(output), package, backends
        self.guard, self._reserved = guard, False
        self.simulated, self.runtime, self.only = simulated, runtime or {}, set(only or BACKENDS)
        self.phase_seconds = dict(DEFAULT_PHASE)
        for name, seconds in (phase_seconds or {}).items():
            if not 0 < seconds <= PHASE_SECONDS[name]:
                raise ValueError(f"Phase time of {name} must be in (0, {PHASE_SECONDS[name]}] seconds.")
            self.phase_seconds[name] = seconds
        self.calls = plan(package)
        self.resume = resume
        self.done, self.attempts = {}, Counter()
        self.clef_tokens = 0

    def _prepare_output(self):
        os.umask(0o077)
        if self.resume:
            rows = read_jsonl(self.output / "trace.jsonl")
            old = json.loads((self.output / "manifest.json").read_text(encoding="utf-8"))
            if old["package"]["manifest_sha256"] != self.package["manifest_sha256"] or old["simulated"] != self.simulated:
                raise ValueError("Cannot resume: the package or the mode differs from the previous run.")
            for row in rows:
                if row["status"] != "skipped":
                    self.done[row["key"]] = row
                    if row["status"] != "reused":
                        self.attempts[row["backend"]] += 1
                        self.clef_tokens += row.get("usage", {}).get("input_tokens", 0) if row["backend"] == "clef" else 0
            manifest = old
        else:
            # An open guard has already created the directory for its lock and ledger.
            self.output.mkdir(parents=True, exist_ok=self.guard is not None)
            if (self.output / "manifest.json").exists() or (self.output / "trace.jsonl").exists():
                raise ValueError("The output directory already has a run. Use resume or a new directory.")
            manifest = self._manifest()
        manifest.setdefault("runs", []).append({
            "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "git_head": git_head(), "only": sorted(self.only), "phase_seconds": self.phase_seconds,
            "runtime": self.runtime, "resume": self.resume})
        (self.output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    def _manifest(self):
        code = [*sorted(HERE.glob("*.py")), ROOT / "experiments/m3/adapters.py", ROOT / "experiments/m3/modal_app.py"]
        prompts = {f"{family}|{method}": system_prompt(family, method, ["X", "Y", "Z"] if family == "image" else
                                                       (["<hai trục của câu hỏi>"] if family == "rank" else []))
                   for family in ("text", "image", "rank") for method in METHODS}
        return {"schema": SCHEMA, "simulated": self.simulated,
                "protocol_sha256": file_digest(PROTOCOL),
                "package": {key: self.package[key] for key in ("path", "manifest_sha256", "files")},
                "models": MODELS, "limits": LIMITS, "phase_seconds_ceiling": PHASE_SECONDS,
                "phase_seconds_default": DEFAULT_PHASE,
                "generation": {"do_sample": False, "max_new_tokens": MAX_GENERATION, "max_context": MAX_CONTEXT},
                "clef": {"token_budget": CLEF_TOKEN_BUDGET, "reserve_per_call": CLEF_RESERVE,
                         "timeout_seconds": CLEF_TIMEOUT, "criteria": CLEF_COVERAGE, "instructions": CLEF_INSTRUCTIONS},
                "prompts": prompts, "planned": Counter(call["backend"] for call in self.calls),
                "code": {str(path.relative_to(ROOT)): file_digest(path) for path in code}}

    def run(self):
        self._prepare_output()
        started = {}
        try:
            with (self.output / "trace.jsonl").open("a", encoding="utf-8") as trace:
                for call in self.calls:
                    if call["key"] in self.done:
                        continue
                    backend = call["backend"]
                    if backend not in self.only:
                        continue
                    started.setdefault(backend, monotonic())
                    row = self._execute(call, started[backend])
                    self.done[call["key"]] = row
                    trace.write(json.dumps(row, ensure_ascii=False) + "\n")
                    trace.flush()
                    if self._reserved:  # settle only after the row is on disk
                        os.fsync(trace.fileno())
                        self._reserved = False
                        self.guard.after_result(None, service_error=row["status"] == "service_error")
        finally:
            summary = summarize(list(self.done.values()), self.calls)
            (self.output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                                      encoding="utf-8")
        return summary

    def _blocked(self, backend, started):
        if self.attempts[backend] >= LIMITS[backend]:
            return "Đã chạm trần số yêu cầu."
        if monotonic() - started >= self.phase_seconds[backend]:
            return "Đã hết thời gian của pha."
        recent = [row["status"] for row in self.done.values() if row["backend"] == backend
                  and row["status"] not in ("skipped", "reused")]
        if len(recent) >= STOP_AFTER_SERVICE_ERRORS and all(
                status == "service_error" for status in recent[-STOP_AFTER_SERVICE_ERRORS:]):
            return "Dừng dịch vụ sau hai lỗi dịch vụ liên tiếp."
        if backend == "clef" and self.clef_tokens + CLEF_RESERVE > CLEF_TOKEN_BUDGET:
            return "Đã chạm ngân sách token Clef."
        return None

    def _reserve(self, call):
        """Reserve the request in the guard. Returns a skip reason when the guard refuses; nothing is sent."""
        if self.guard is None:
            return None
        from experiments.m4 import run_guard  # not imported at module level: Modal containers lack it
        try:
            self.guard.before_send(call["key"])  # raises run_guard.Stopped when the stop file exists
        except run_guard.Exhausted as error:
            return str(error)
        self._reserved = True
        return None

    def _send(self, backend, *args):
        """Call the backend. A guard refusal after the reservation means nothing left the process."""
        if self.guard is None:
            return self.backends[backend](*args)
        from experiments.m4 import run_guard
        try:
            return self.backends[backend](*args)
        except run_guard.Exhausted as error:
            self._reserved = False  # confirm_send already released the reservation
            raise _NotSent(str(error)) from None

    def _base_row(self, call):
        return {"key": call["key"], "backend": call["backend"], "model": MODELS[call["backend"]]["id"],
                "revision": MODELS[call["backend"]]["revision"], "family": call["family"],
                "method": call["method"], "cases": call["cases"], "step": call["step"]}

    def _execute(self, call, started):
        row = self._base_row(call)
        if call["backend"] == "clef":
            return self._clef(call, row, started)
        sources = call["sources"]
        if call.get("select_from"):
            pending = [key for key in call["select_from"]
                       if key not in self.done or self.done[key]["status"] == "skipped"]
            if pending:
                return {**row, "status": "skipped", "error": "Chưa có đủ lượt chấm Clef cho ca này."}
            scores = {self.done[key]["step"]: self.done[key]["result"]["probabilities"]
                      for key in call["select_from"] if self.done[key]["status"] == "ok"}
            chosen, reason = select_image([source["id"] for source in call["candidates"]], scores)
            row["selection"] = {"chosen": chosen, "reason": reason, "scored": sorted(scores)}
            sources = [source for source in call["candidates"] if source["id"] == chosen]
            if chosen == call["candidates"][-1]["id"]:
                # Both selectors chose the same image: identical requests, reuse the answer of the latest-image arm.
                reference = self.done.get(call["same_as"])
                if not reference or reference["status"] == "skipped":
                    return {**row, "status": "skipped", "error": "Nhánh ảnh mới nhất chưa chạy."}
                return {**row, "status": "reused", "reused_from": call["same_as"],
                        "reused_status": reference["status"],
                        **{key: reference.get(key) for key in ("axes", "source_ids", "request", "request_sha256",
                                                                "raw", "answer", "unknown_ids", "error", "usage")}}
        prior = None
        if call.get("prior_from"):
            previous = self.done.get(call["prior_from"])
            if not previous or previous["status"] == "skipped":
                return {**row, "status": "skipped", "error": "Mốc đầu của nhánh chưa chạy."}
            # A failed first step passes an empty prior, as the protocol says.
            row["prior_status"] = previous["status"]
            prior = prior_of(previous.get("answer") if previous["status"] == "ok" else None)
            row["prior"] = prior
        messages = build_messages(call["family"], call["method"], call["axes"], call["question"], sources,
                                  self.package["images"], prior)
        record = sanitize(messages)
        row.update(axes=call["axes"], source_ids=[source["id"] for source in sources], request=record,
                   request_sha256=digest(canonical(record).encode()))
        reason = self._blocked(call["backend"], started)
        if reason:
            return {**row, "status": "skipped", "error": reason}
        remaining = self.phase_seconds[call["backend"]] - (monotonic() - started)
        skipped = self._reserve(call)
        if skipped:
            return {**row, "status": "skipped", "error": skipped}
        if self.guard is not None:
            remaining = min(remaining, self.guard.remaining())
        self.attempts[call["backend"]] += 1
        row["sent_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        clock = monotonic()
        try:
            result = self._send(call["backend"], messages, remaining)
        except _NotSent as error:
            self.attempts[call["backend"]] -= 1
            return {**{k: v for k, v in row.items() if k != "sent_at"}, "status": "skipped", "error": str(error)}
        except ServiceError as error:
            return {**row, "status": "service_error", "error": str(error),
                    "usage": {"wall_ms": round((monotonic() - clock) * 1000)}}
        usage = {**result.get("usage", {}), "wall_ms": round((monotonic() - clock) * 1000)}
        row.update(raw=result.get("raw"), usage=usage)
        if result.get("error"):
            return {**row, "status": "model_error", "error": result["error"]}
        try:
            row["answer"] = check_answer(final_json(result["raw"]), call["family"], call["axes"])
        except (ValueError, TypeError) as error:
            return {**row, "status": "format_error", "error": str(error)}
        allowed = {source["id"] for source in sources}
        row["unknown_ids"] = sorted({item["id"] for field in ("support", "counter")
                                     for item in row["answer"][field]} - allowed)
        return {**row, "status": "ok"}

    def _clef(self, call, row, started):
        source = call["sources"][0]
        payload = clef_payload(call["question"], self.package["images"][source["path"]])
        record = sanitize_clef(payload)
        row.update(source_ids=[source["id"]], request=record, request_sha256=digest(canonical(record).encode()))
        reason = self._blocked("clef", started)
        if reason:
            return {**row, "status": "skipped", "error": reason}
        skipped = self._reserve(call)
        if skipped:
            return {**row, "status": "skipped", "error": skipped}
        remaining = self.phase_seconds["clef"] - (monotonic() - started)
        if self.guard is not None:
            remaining = min(remaining, self.guard.remaining())
        self.attempts["clef"] += 1
        row["sent_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        clock = monotonic()
        try:
            result = self._send("clef", payload, remaining)
        except _NotSent as error:
            self.attempts["clef"] -= 1
            return {**{k: v for k, v in row.items() if k != "sent_at"}, "status": "skipped", "error": str(error)}
        except ServiceError as error:
            return {**row, "status": "service_error", "error": str(error),
                    "usage": {"wall_ms": round((monotonic() - clock) * 1000)}}
        self.clef_tokens += result["input_tokens"]
        return {**row, "status": "ok", "result": {key: result[key] for key in ("choice", "probabilities")},
                "usage": {"input_tokens": result["input_tokens"], "served_model": result.get("served_model"),
                          "wall_ms": round((monotonic() - clock) * 1000)}}


class _NotSent(Exception):
    """The guard blocked the request before it left the process."""


def git_head():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def summarize(rows, calls):
    summary = {"planned": dict(Counter(call["backend"] for call in calls)), "backends": {}}
    for backend in BACKENDS:
        mine = [row for row in rows if row["backend"] == backend]
        usage = [row.get("usage") or {} for row in mine if row["status"] != "reused"]
        item = {"status": dict(Counter(row["status"] for row in mine)),
                "sent": sum(row["status"] not in ("skipped", "reused") for row in mine),
                "input_tokens": sum(entry.get("input_tokens", 0) for entry in usage),
                "output_tokens": sum(entry.get("output_tokens", 0) for entry in usage),
                "wall_seconds": round(sum(entry.get("wall_ms", 0) for entry in usage) / 1000, 1),
                "generation_seconds": round(sum(entry.get("generation_ms", 0) for entry in usage) / 1000, 1)}
        if backend == "clef":
            item["neurons_estimate"] = round(item["input_tokens"] * CLEF_NEURONS_PER_TOKEN)
        else:
            gpu, cores, gib = HARDWARE[backend]
            rate = PRICES[gpu] + cores * PRICES["core"] + gib * PRICES["gib"]
            item["usd_list_price_for_wall_time"] = round(item["wall_seconds"] * rate, 3)
            loads = [entry["load_ms"] for entry in usage if "load_ms" in entry]
            item["load_seconds"] = round(sum(loads) / 1000, 1)
        summary["backends"][backend] = item
    return summary


# ---------------------------------------------------------------- estimate

# Unmeasured assumptions, only for the estimate before a real run. Replace with measured speed via --speed-from.
ASSUMED = {
    "vllm": {"tokens_per_second": {"omni": 80, "qwen3_4b": 60, "qwen3_vl_4b": 60},
             "load_seconds": {"omni": 600, "qwen3_4b": 180, "qwen3_vl_4b": 180}},
    "hf": {"tokens_per_second": {"omni": 15, "qwen3_4b": 30, "qwen3_vl_4b": 30},
           "load_seconds": {"omni": 300, "qwen3_4b": 90, "qwen3_vl_4b": 90}},
}


def estimate(calls=None, *, engine="vllm", tokens_per_second=None, output_tokens=None, load_seconds=None,
             call_seconds=None, startup_seconds=None, phase_seconds=None, scaledown=30):
    """Estimate at list prices: expected values from the assumed speed, caps from the time limits."""
    counts = Counter(call["backend"] for call in calls) if calls else Counter(LIMITS)
    tokens_per_second = {**ASSUMED[engine]["tokens_per_second"], **(tokens_per_second or {})}
    load_seconds = {**ASSUMED[engine]["load_seconds"], **(load_seconds or {})}
    output_tokens = {"omni": 1500, "qwen3_4b": 1500, "qwen3_vl_4b": 400, **(output_tokens or {})}
    call_seconds = {"omni": 300, "qwen3_4b": 150, "qwen3_vl_4b": 150, **(call_seconds or {})}
    startup_seconds = {"omni": 900, "qwen3_4b": 480, "qwen3_vl_4b": 480, **(startup_seconds or {})}
    phase_seconds = {**DEFAULT_PHASE, **(phase_seconds or {})}
    result = {"engine": engine, "assumed_tokens_per_second": tokens_per_second, "assumed_load_seconds": load_seconds}
    for backend in ("omni", "qwen3_4b", "qwen3_vl_4b"):
        gpu, cores, gib = HARDWARE[backend]
        rate = PRICES[gpu] + cores * PRICES["core"] + gib * PRICES["gib"]
        per_call = min(call_seconds[backend], 5 + output_tokens[backend] / tokens_per_second[backend])
        expected = load_seconds[backend] + counts[backend] * per_call + scaledown
        cap = min(phase_seconds[backend], startup_seconds[backend] + counts[backend] * call_seconds[backend])
        cap += scaledown + 60
        result[backend] = {"gpu": gpu, "calls": counts[backend], "usd_per_second": round(rate, 7),
                           "phase_ends_before_plan": expected > cap}
        expected = min(expected, cap)
        result[backend] |= {"expected_seconds": round(expected), "expected_usd": round(expected * rate, 2),
                           "cap_seconds": round(cap), "cap_usd": round(cap * rate, 2)}
    clef_expected = counts["clef"] * 1100
    result["clef"] = {"calls": counts["clef"], "expected_tokens": clef_expected,
                      "expected_neurons": round(clef_expected * CLEF_NEURONS_PER_TOKEN),
                      "cap_tokens": CLEF_TOKEN_BUDGET,
                      "cap_neurons": round(CLEF_TOKEN_BUDGET * CLEF_NEURONS_PER_TOKEN),
                      "cap_usd_before_free": round(CLEF_TOKEN_BUDGET * CLEF_NEURONS_PER_TOKEN * PRICES["neuron"], 3)}
    gpu = [result[backend] for backend in ("omni", "qwen3_4b", "qwen3_vl_4b")]
    result["modal_total"] = {"expected_usd": round(sum(item["expected_usd"] for item in gpu), 2),
                             "cap_usd": round(sum(item["cap_usd"] for item in gpu), 2)}
    return result


def measured_speed(trace_path):
    """Read the measured generation speed from any JSONL trace with output_tokens and generation_ms (e.g. the
    paired M3 run)."""
    tokens = milliseconds = 0

    def walk(value):
        nonlocal tokens, milliseconds
        if isinstance(value, dict):
            if isinstance(value.get("output_tokens"), int) and isinstance(value.get("generation_ms"), int):
                tokens += value["output_tokens"]
                milliseconds += value["generation_ms"]
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    for row in read_jsonl(trace_path):
        walk(row)
    return (tokens / (milliseconds / 1000), tokens) if milliseconds else (None, 0)


# ---------------------------------------------------------------- simulated responses

def simulated_backends(fail=None):
    """Predetermined responses to check the wiring; not model predictions. Their text is fixture data."""
    fail = fail or {}

    def model(name):
        count = Counter()

        def call(messages, _remaining):
            count["n"] += 1
            if fail.get(name) == "service":
                raise ServiceError("Lỗi dịch vụ mô phỏng.")
            text = "\n".join(item["text"] for item in messages[1]["content"] if item["type"] == "text")
            ids = re.findall(r'"id": "([A-Z]\d+)"', text)
            images = sum(item["type"] == "image" for item in messages[1]["content"])
            usage = {"input_tokens": len(text) // 3 + 484 * images, "output_tokens": 600, "generation_ms": 20_000}
            if count["n"] == 1:
                usage["load_ms"] = 1000
            if fail.get(name) == "format":
                return {"raw": "không phải JSON", "usage": usage}
            if fail.get(name) == "cap":
                return {"raw": "<think>" + "x" * 50, "error": "Chạm giới hạn sinh.", "usage": usage}
            axes = re.findall(r'"([XYZ])":"\+\|-\|0\|\?"', messages[0]["content"])
            if axes:
                state = {axis: ("?" if axis == "Y" and images == 1 and len(axes) == 3 else "+") for axis in axes}
                action = None
            else:
                state = "insufficient" if "O06" not in ids else "review"
                action = "ask" if state == "insufficient" else "warn"
            answer = {"assessment": "Đáp án mô phỏng.", "state": state,
                      "support": [{"id": ident, "detail": "mô phỏng"} for ident in ids[-2:]], "counter": [],
                      "missing": [] if state != "insufficient" else ["tin sửa"], "action": action}
            think = "<think>mô phỏng</think>\n\n" if MODELS[name]["thinking"] else ""
            return {"raw": think + json.dumps(answer, ensure_ascii=False) + "<|im_end|>", "usage": usage}
        return call

    def clef(payload, _remaining):
        if fail.get("clef") == "service":
            raise ServiceError("Lỗi dịch vụ mô phỏng.")
        size = len(payload["images"][0])
        full = (size % 7) / 10
        scores = {"full": full, "partial": round(0.9 - full, 4), "unrelated": 0.1}
        choice = max(scores, key=scores.get)
        return clef_scores({"success": True, "result": {"model": "clef-omni", "usage": {"input_tokens": 1100},
                            "answers": {"coverage": {"type": "choice", "choice": choice,
                                                     "probabilities": scores}}}})

    return {"clef": clef, **{name: model(name) for name in ("omni", "qwen3_4b", "qwen3_vl_4b")}}


# ---------------------------------------------------------------- real Clef client (used from modal_app)

class ClefCoverage:
    """Call Workers AI directly with a plain request, not through the Gateway; never retry.

    Every call needs an open run guard with a reservation for this request (``run_guard.checkpoint``).
    """

    def __init__(self, account, token):
        if not re.fullmatch(r"[a-fA-F0-9]{32}", account) or not token:
            raise ValueError("Missing Cloudflare account id or Workers AI token.")
        self.url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{CLEF_ID}"
        self.token = token
        self.opener = build_opener(ProxyHandler({}), NoRedirect())

    def __call__(self, payload, remaining):
        from experiments.m4 import run_guard  # local side only; Modal containers do not ship experiments.m4
        if remaining <= 0:
            raise ServiceError("Hết thời gian pha Clef.")
        request = Request(self.url, data=json.dumps(payload, ensure_ascii=False).encode(),
                          headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"})
        run_guard.checkpoint(send=True)  # last step before the request leaves the process; uses the reservation
        try:
            with self.opener.open(request, timeout=min(CLEF_TIMEOUT, remaining)) as response:
                body = json.loads(response.read(128_001))
        except HTTPError as error:
            code = error.code
            error.close()
            raise ServiceError(f"Workers AI trả HTTP {code}.") from None
        except (OSError, ValueError):
            raise ServiceError("Workers AI không trả được JSON trong thời hạn.") from None
        return clef_scores(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--package", type=Path, default=PACKAGE)
    parser.add_argument("--estimate", action="store_true", help="Only print the estimate for the plan of the package")
    parser.add_argument("--engine", choices=("vllm", "hf"), default="vllm", help="Engine for the speed assumptions")
    parser.add_argument("--speed-from", type=Path, help="JSONL trace with output_tokens and generation_ms of Omni")
    args = parser.parse_args()
    package = load_package(args.package)
    if args.estimate:
        speeds = {}
        if args.speed_from:
            speed, tokens = measured_speed(args.speed_from)
            if speed:
                speeds["omni"] = speed
                print(f"Measured Omni speed: {speed:.1f} tokens/second over {tokens} tokens.")
        print(json.dumps(estimate(plan(package), engine=args.engine, tokens_per_second=speeds),
                         ensure_ascii=False, indent=2))
        return
    if args.output is None:
        parser.error("A new output directory is required.")
    summary = Runner(args.output, package, simulated_backends(), simulated=True).run()
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
