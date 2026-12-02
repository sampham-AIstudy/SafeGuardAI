"""TypeSafe System One HTTP transport for already-authorized projections."""

from __future__ import annotations

import asyncio
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
import math
import re
import struct
from sys import float_info
from threading import Lock
from time import monotonic
from typing import TYPE_CHECKING, Protocol
from uuid import uuid4
import zlib

from safeguard.decisions import (
    Answer, AssetRef, Box, BoxAnswer, BoxCoordinates, Choice, ChoiceAnswer, DecisionBatch,
    DecisionResult, DecisionStatus, Noul, NoulAnswer, ProjectedAsset, Question, Score,
    ScoreAnswer, Usage,
)
from safeguard.detection.model_contract import encoded
from safeguard.ingress.limits import InputLimits

if TYPE_CHECKING:
    import httpx

JEV_MODEL = "jev-1.14.0"
ENDPOINT = "https://api.typesafe.ai/v1/systemone"
# Local profile. These byte bounds are independent of provider token accounting.
_TEXT_BYTES = 128 * 1024
_BODY_BYTES = 8 * 1024 * 1024
_IMAGE_BYTES = 8 * 1024 * 1024
_REPLY = InputLimits(128 * 1024, 128 * 1024, 32, 16_384, 16_384, 16_384)
_ID = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9_.:-]{0,127}")
# Provider probabilities and derived scores can be rounded independently.
_TOLERANCE = 1e-7
_ROUNDING = 0.005


class WireAccounting(Protocol):
    """Atomically reserve the full attempt before dispatch. None denies permission.

    The durable ledger must retain its full reservation for unresolved attempts,
    including process death, settlement failure and unknown input usage.
    """

    def reserve(self, request_sha256: str, request_bytes: int) -> str | None: ...
    def settle(self, attempt_id: str, result: DecisionResult) -> None: ...


class _Refusal(ValueError):
    def __init__(self, status: DecisionStatus):
        self.status = status


def _text(value: object) -> str:
    if type(value) is not str or len(value) > _TEXT_BYTES or not value.strip():
        raise ValueError("invalid_text")
    return value


def _id(value: str) -> str:
    if type(value) is not str or not _ID.fullmatch(value):
        raise ValueError("invalid_identifier")
    return value


def _question(q: Question) -> dict:
    if type(q) not in (Choice, Score, Noul, Box):
        raise ValueError("invalid_question")
    question = {"type": type(q).__name__.lower(), "instructions": _text(q.instructions)}
    if type(q) is Choice:
        if type(q.criteria) is not dict or not 1 <= len(q.criteria) <= 255:
            raise ValueError("invalid_choices")
        question["criteria"] = {_id(k): _text(v) for k, v in q.criteria.items()}
    elif type(q) is Score:
        if type(q.criteria) not in (tuple, list) or not 2 <= len(q.criteria) <= 10:
            raise ValueError("invalid_rubric")
        question["criteria"] = [_text(v) for v in q.criteria]
    return question


def _png(asset: ProjectedAsset) -> bytes:
    """Encode only pixels and their dimensions, with one filter-0 row per scanline."""
    def chunk(name, data):
        return (struct.pack(">I", len(data)) + name + data
                + struct.pack(">I", zlib.crc32(name + data)))

    stride = asset.width * 3
    scanlines = b"".join(b"\0" + asset.rgb[i:i + stride]
                         for i in range(0, len(asset.rgb), stride))
    header = struct.pack(">IIBBBBB", asset.width, asset.height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(scanlines, level=1)) + chunk(b"IEND", b""))


def _prepare(batch: DecisionBatch, allow_images: bool) -> tuple[bytes, dict, bool]:
    if (type(batch) is not DecisionBatch or type(batch.questions) is not dict
            or type(batch.assets) is not tuple or not batch.questions
            or type(batch.state) not in (str, dict, list, AssetRef)):
        raise ValueError("invalid_batch")
    if len(batch.questions) > 32 or len(batch.assets) > 4:
        raise _Refusal("limit_exceeded")
    vision = bool(batch.assets) or any(type(q) is Box for q in batch.questions.values())
    if vision and not allow_images:
        raise _Refusal("images_denied")
    if vision and not batch.assets:
        raise ValueError("missing_image")

    aliases = {}
    assets = {}
    total_pixels_bytes = 0
    for asset in batch.assets:
        if type(asset) is not ProjectedAsset or _id(asset.key) in aliases:
            raise ValueError("invalid_asset")
        if (type(asset.rgb) is not bytes or type(asset.width) is not int or type(asset.height) is not int
                or not 280 <= asset.width <= 1568 or not 280 <= asset.height <= 1568
                or len(asset.rgb) != 3 * asset.width * asset.height):
            raise ValueError("invalid_pixels")
        total_pixels_bytes += len(asset.rgb)
        if total_pixels_bytes > _IMAGE_BYTES:
            raise _Refusal("limit_exceeded")
        wire_id = uuid4().hex
        if wire_id in aliases.values():
            raise ValueError("image_alias_collision")
        aliases[asset.key] = wire_id
        assets[asset.key] = asset

    # Snapshot question criteria and state before any blocking call. Subsequent
    # answer validation uses the exact question dictionary serialized here.
    questions = {}
    remaining = _TEXT_BYTES
    for key, q in batch.questions.items():
        key = _id(key)
        question = _question(q)
        for label in (question["instructions"], *question.get("criteria", ())):
            if len(label) > remaining:
                raise _Refusal("limit_exceeded")
        criteria = question.get("criteria")
        if isinstance(criteria, dict) and sum(map(len, criteria.values())) > remaining:
            raise _Refusal("limit_exceeded")
        question_wire = encoded({key: question})
        remaining -= len(question_wire)
        if remaining < 0:
            raise _Refusal("limit_exceeded")
        if any(alias.encode() in question_wire for alias in aliases.values()):
            raise ValueError("image_alias_collision")
        questions[key] = question

    references = set()
    expanded_pixels_bytes = 0
    nodes = 0

    def project(value, depth=0):
        nonlocal remaining, expanded_pixels_bytes, nodes
        nodes += 1
        if nodes > 8192 or depth > 32:
            raise _Refusal("limit_exceeded")
        kind = type(value)
        if kind is AssetRef:
            key = _id(value.key)
            if key not in assets:
                raise ValueError("unknown_image")
            references.add(key)
            expanded_pixels_bytes += len(assets[key].rgb)
            if expanded_pixels_bytes > _IMAGE_BYTES:
                raise _Refusal("limit_exceeded")
            return aliases[key]
        if kind is str:
            if len(value) > remaining:
                raise _Refusal("limit_exceeded")
            remaining -= len(value.encode("utf-8"))
            if remaining < 0:
                raise _Refusal("limit_exceeded")
            if any(alias in value for alias in aliases.values()):
                raise ValueError("image_alias_collision")
        elif kind is dict:
            if len(value) * 2 + nodes > 8192:
                raise _Refusal("limit_exceeded")
            if any(type(k) is not str for k in value):
                raise ValueError("nonstring_key")
            return {project(k, depth + 1): project(v, depth + 1) for k, v in value.items()}
        elif kind is list:
            return [project(v, depth + 1) for v in value]
        elif kind is float:
            if not math.isfinite(value):
                raise ValueError("invalid_number")
        elif kind is int:
            if value.bit_length() > 256:
                raise ValueError("invalid_number")
        elif kind is not bool and value is not None:
            raise ValueError("invalid_state")
        return value

    payload = {"model": JEV_MODEL, "questions": questions, "state": project(batch.state)}
    if len(encoded(payload)) > _TEXT_BYTES:
        raise _Refusal("limit_exceeded")
    if references != assets.keys():
        raise ValueError("unused_asset")
    if assets:
        payload["assets"] = {aliases[k]: {"type": "image", "format": "png",
                                         "data_base64": b64encode(_png(v)).decode("ascii")}
                             for k, v in assets.items()}
    body = encoded(payload)
    if len(body) > _BODY_BYTES:
        raise _Refusal("limit_exceeded")
    return body, questions, vision


def _number(value, high=1) -> float:
    if type(value) not in (int, float) or not 0 <= value <= high:
        raise ValueError("invalid_number")
    return float(value)


def _distribution(value, expected) -> dict[str, float]:
    if type(value) is not dict or value.keys() != expected.keys():
        raise ValueError("invalid_distribution")
    probabilities = {k: _number(v) for k, v in value.items()}
    lower, upper = zip(*(_probability_interval(p) for p in probabilities.values()))
    if not math.fsum(lower) - _TOLERANCE <= 1 <= math.fsum(upper) + _TOLERANCE:
        raise ValueError("invalid_distribution_sum")
    return probabilities


def _display_radius(value: float) -> float:
    # Live replies can round the probabilities and derived metrics separately.
    # Keep quoted higher-precision probabilities fixed.
    return _ROUNDING if abs(value - round(value, 2)) <= _TOLERANCE else 0


def _probability_interval(value: float) -> tuple[float, float]:
    radius = _display_radius(value)
    return max(0, value - radius), min(1, value + radius)


def _weighted_range(probabilities, weights) -> tuple[float, float]:
    lower, upper = zip(*(_probability_interval(p) for p in probabilities))
    remaining = max(0, 1 - math.fsum(lower))

    def bound(order):
        mass = remaining
        result = math.fsum(p * w for p, w in zip(lower, weights))
        for i in order:
            added = min(mass, upper[i] - lower[i])
            result += added * weights[i]
            mass -= added
        return result

    order = sorted(range(len(weights)), key=weights.__getitem__)
    return bound(order), bound(reversed(order))


def _matches_metric(value, lower, upper) -> bool:
    radius = _display_radius(value)
    return lower - radius - _TOLERANCE <= value <= upper + radius + _TOLERANCE


def _answer(q: dict, answer: dict) -> Answer:
    if type(answer) is not dict or answer["type"] != q["type"]:
        raise ValueError("wrong_answer_type")
    if q["type"] == "noul":
        return NoulAnswer(_number(answer["noul"]))
    confidence = answer["confidence"]
    if q["type"] == "box":
        edges = answer["box"]
        if type(edges) is not dict:
            raise ValueError("invalid_box")
        box = BoxCoordinates(*(_number(edges[k]) for k in ("top", "bottom", "left", "right")))
        if box.top >= box.bottom or box.left >= box.right:
            raise ValueError("empty_box")
        return BoxAnswer(box, None if confidence is None else _number(confidence))
    confidence = _number(confidence)
    if q["type"] == "choice":
        choice = answer["choice"]
        probs = _distribution(answer["probabilities"], q["criteria"])
        if type(choice) is not str or choice not in probs or probs[choice] != max(probs.values()):
            raise ValueError("invalid_selection")
        if len(probs) > 1:
            baseline = 1 / len(probs)
            lower, upper = _weighted_range(tuple(probs.values()), tuple(int(k == choice) for k in probs))
            if not _matches_metric(confidence, max(0.0, (lower - baseline) / (1 - baseline)),
                                   (upper - baseline) / (1 - baseline)):
                raise ValueError("wrong_choice_confidence")
        return ChoiceAnswer(choice, confidence, probs)
    legend = {str(i): level for i, level in enumerate(q["criteria"])}
    if answer["legend"] != legend:
        raise ValueError("wrong_rubric")
    probs = _distribution(answer["probabilities"], legend)
    score = _number(answer["score"], len(legend) - 1)
    levels = [probs[str(i)] for i in range(len(probs))]
    if not _matches_metric(score, *_weighted_range(levels, range(len(levels)))):
        raise ValueError("wrong_score")
    # Confidence measures distance from a modal level relative to a uniform
    # rubric. Equal modal probabilities may admit several tie resolutions.
    maximum = max(levels)
    midpoint = (len(levels) - 1) / 2
    uniform_spread = math.fsum(abs(i - midpoint) for i in range(len(levels))) / len(levels)
    for mode, p in enumerate(levels):
        if p == maximum:
            lower, upper = _weighted_range(levels, tuple(abs(i - mode) for i in range(len(levels))))
            if _matches_metric(confidence, max(0.0, 1 - upper / uniform_spread),
                               max(0.0, 1 - lower / uniform_spread)):
                return ScoreAnswer(score, confidence, legend, probs)
    raise ValueError("wrong_score_confidence")


def _usage(reply) -> Usage:
    usage = reply.get("usage", {})
    if type(usage) is not dict:
        raise ValueError("invalid_usage")
    counts = []
    for k in ("input_tokens", "output_tokens"):
        value = usage.get(k)
        if value is not None and (type(value) is not int or not 0 <= value < 2**63):
            raise ValueError("invalid_usage")
        counts.append(value)
    return Usage(*counts)


def _decode(raw, questions, result):
    try:
        reply = _REPLY.decode(raw)
        _REPLY.inspect(reply)
        if type(reply) is not dict:
            raise ValueError("invalid_response")
        result = replace(result, usage=_usage(reply))
        model = reply["model"]
        if type(model) is not str or not _ID.fullmatch(model):
            raise ValueError("invalid_model")
        result = replace(result, returned_model=model)
        if model != JEV_MODEL:
            return replace(result, status="model_mismatch")
        answers = reply["answers"]
        if type(answers) is not dict or answers.keys() != questions.keys():
            raise ValueError("wrong_question_ids")
        return replace(result, status="ok", answers={k: _answer(q, answers[k]) for k, q in questions.items()})
    except (KeyError, TypeError, ValueError):
        return replace(result, status="malformed_response")


class JevTransport:
    """Reusable synchronous port backed by one deadline-cancellable HTTPX client.

    Composition owns the lifetime (use a with block, or call close after all
    worker calls have joined). Only the injected test transport can change I/O.
    """

    external_recipient = "typesafe"

    def __init__(self, *, api_key: str, transport: httpx.AsyncBaseTransport | None = None,
                 allow_images: bool = False, accounting: WireAccounting | None = None):
        import httpx

        if type(api_key) is not str or not re.fullmatch(r"[!-~]{1,512}", api_key):
            raise ValueError("invalid_api_key")
        if type(allow_images) is not bool:
            raise ValueError("invalid_image_policy")
        self._images = allow_images
        self._accounting = accounting
        self._client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {api_key}", "Accept-Encoding": "identity",
                     "Content-Type": "application/json", "Accept": "application/json"},
            follow_redirects=False, trust_env=False, transport=transport,
        )
        self._slot = Lock()
        self._worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="jev-http")
        self._runner = asyncio.Runner()
        self._closed = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def close(self):
        with self._slot:
            if self._closed:
                return
            self._closed = True
            try:
                self._worker.submit(self._close_http).result()
            finally:
                self._worker.shutdown()

    def _close_http(self):
        try:
            self._runner.run(self._client.aclose())
        finally:
            self._runner.close()

    def evaluate(self, batch: DecisionBatch, *, timeout: float) -> DecisionResult:
        return self._evaluate_batch(batch, timeout, permit=None)

    def evaluate_for_scope(self, batch, *, timeout, permit):
        if not callable(permit):
            raise ValueError("invalid_dispatch_permit")
        return self._evaluate_batch(batch, timeout, permit)

    def _evaluate_batch(self, batch, timeout, permit):
        result = DecisionResult("invalid_request", provider="typesafe", requested_model=JEV_MODEL)
        # This profile permits one wire attempt at a time. Reject contention
        # before allocating or reserving; composition can reschedule the job.
        if not self._slot.acquire(blocking=False):
            return replace(result, status="overloaded")
        try:
            if self._closed:
                return replace(result, status="closed")
            return self._evaluate(batch, timeout, result, permit)
        finally:
            self._slot.release()

    def _evaluate(self, batch, timeout, result, permit):
        if type(timeout) not in (int, float) or not -float_info.max <= timeout <= float_info.max:
            return result
        deadline = monotonic() + timeout
        if timeout <= 0:
            return replace(result, status="timeout")
        try:
            body, questions, vision = _prepare(batch, self._images)
        except _Refusal as exc:
            return replace(result, status=exc.status)
        except (TypeError, ValueError):
            return result
        result = replace(result, request_sha256=sha256(body).hexdigest())
        if monotonic() >= deadline:
            return replace(result, status="timeout")
        attempt_id = None
        if self._accounting is not None:
            try:
                attempt_id = self._accounting.reserve(result.request_sha256, len(body))
            except Exception:
                return replace(result, status="accounting_error")
            if attempt_id is None:
                return replace(result, status="budget_denied")
            if type(attempt_id) is not str or not attempt_id:
                return replace(result, status="accounting_error")
        request = self._request(body, questions, vision, deadline, result, permit)
        result = self._worker.submit(self._runner.run, request).result()
        if attempt_id is not None:
            try:
                self._accounting.settle(attempt_id, result)
            except Exception:
                return replace(result, status="accounting_error", answers={})
        return result

    async def _request(self, body, questions, vision, deadline, result, permit):
        import httpx

        remaining = deadline - monotonic()
        if remaining <= 0:
            return replace(result, status="timeout")
        if permit is not None:
            try:
                authorized = permit(result.request_sha256) is True
            except Exception:
                authorized = False
            if not authorized:
                return replace(result, status="egress_denied")
            remaining = deadline - monotonic()
            if remaining <= 0:
                return replace(result, status="timeout")
        headers = {"TypeSafe-Danger-Zone-Images": "true"} if vision else {}
        result = replace(result, attempted=True)
        try:
            async with asyncio.timeout(remaining):
                async with self._client.stream("POST", ENDPOINT, content=body, headers=headers,
                                               timeout=remaining) as response:
                    status = response.status_code
                    result = replace(result, http_status=status)
                    if status != 200:
                        failure = {401: "authentication_error", 403: "authentication_error",
                                   402: "billing_error", 408: "timeout", 413: "limit_exceeded",
                                   429: "rate_limited", 504: "timeout", 529: "overloaded"}
                        return replace(result, status=failure.get(
                            status, "unavailable" if status >= 500 else "request_rejected"))
                    encoding = response.headers.get("content-encoding", "identity").lower()
                    media = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
                    if encoding != "identity" or media != "application/json":
                        return replace(result, status="malformed_response")
                    raw = bytearray()
                    async for chunk in response.aiter_bytes():
                        if len(chunk) > _REPLY.max_bytes - len(raw):
                            return replace(result, status="malformed_response")
                        raw.extend(chunk)
                    result = _decode(bytes(raw), questions, result)
        except (TimeoutError, httpx.TimeoutException):
            return replace(result, status="timeout", answers={})
        except httpx.HTTPError:
            return replace(result, status="unavailable", answers={})
        if monotonic() >= deadline:
            return replace(result, status="timeout", answers={})
        return result
