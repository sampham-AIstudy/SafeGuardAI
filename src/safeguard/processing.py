"""Typed, byte-only processing for sources already resolved by the evidence broker."""

from collections.abc import Callable, Iterable
import csv
from dataclasses import dataclass, field
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
from io import StringIO
from ipaddress import ip_address
import json
import re
import sys
from time import monotonic
from typing import Literal, Protocol

from safeguard._processing_media import (
    MediaProcessingError, mp4_metadata, normalize_image, render_pdf_page, wav_metadata,
)
from safeguard.detection.tools.evidence import ReaderInput, ReaderRejection
from safeguard.detection.tools.pdf import PdfTextReader
from safeguard.detection.tools.qr import QrReader
from safeguard.detection.tools.qr_payload import interpret_qr_payload
from safeguard.detection.tools.readers import Utf8TextReader


type SourceKind = Literal["text", "url", "file", "image", "audio", "video"]
type ProcessingStatus = Literal["ok", "partial", "empty", "unavailable", "unsupported", "limited", "failed"]
type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]

_MAX_INPUT_BYTES = 4 * 1024 * 1024
_MAX_OUTPUT_BYTES = 96 * 1024
_MAX_TEXT_BYTES = 32 * 1024
_MAX_TEXT_CHARS = 16 * 1024
_MAX_URL_BYTES = 2048
_MAX_OBSERVATIONS = 32
_MAX_ARTIFACT_BYTES = 4 * 1024 * 1024
_MAX_IMAGE_PIXELS = 4 * 1024 * 1024
_MAX_IMAGE_SIDE = 1024
_KINDS = frozenset({"text", "url", "file", "image", "audio", "video"})
_STATUSES = frozenset({"ok", "partial", "empty", "unavailable", "unsupported", "limited", "failed"})
_TOKEN = re.compile(r"[a-z0-9][a-z0-9_.-]{0,63}")
_TEXT_READER = Utf8TextReader(_MAX_TEXT_BYTES, _MAX_TEXT_CHARS)
_PDF_READER = PdfTextReader()
_QR_READER = QrReader()
_LINK = re.compile(r"(?<![\w+.-])https?://[^\s<>\"\x00-\x1f]*", re.IGNORECASE)
_REFERENCE = re.compile(
    r"(?<!\w)(?:reference|ref[.]?|mã\s+(?:tham\s+chiếu|giao\s+dịch))"
    r"[ \t]*[:#][ \t]*(?P<id>[A-Za-z0-9][A-Za-z0-9._/-]{0,63})(?![\w./-])",
    re.IGNORECASE,
)
_AMOUNT = re.compile(r"(?<![\w.,+-])(?P<amount>[0-9][0-9.,]{0,19})[ \t\u00a0]*(?P<currency>VND|VNĐ|USD|đồng|₫)(?!\w)",
                     re.IGNORECASE)
_PAYMENT_KEYS = ("reference", "amount", "currency")


@dataclass(frozen=True, slots=True)
class ProcessingInput:
    kind: SourceKind
    data: bytes = field(repr=False)
    page: int | None = None

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in _KINDS or type(self.data) is not bytes:
            raise ValueError("invalid_processing_input")
        if self.page is not None and (self.kind != "file" or type(self.page) is not int or self.page < 1):
            raise ValueError("invalid_processing_page")


@dataclass(frozen=True, slots=True)
class ProcessingLocation:
    kind: Literal["whole_asset", "text_range", "page", "image_region", "time_range_ms"] = "whole_asset"
    page: int | None = None
    start: int | None = None
    end: int | None = None
    region: tuple[int, int, int, int] | None = None

    def __post_init__(self):
        has_range = (type(self.start) is int and type(self.end) is int and 0 <= self.start < self.end)
        no_range = self.start is None and self.end is None
        match self.kind:
            case "whole_asset":
                valid = self.page is None and no_range and self.region is None
            case "text_range" | "time_range_ms":
                valid = self.page is None and has_range and self.region is None
            case "page":
                valid = (type(self.page) is int and self.page > 0 and (has_range or no_range)
                         and self.region is None)
            case "image_region":
                valid = (self.page is None and no_range and type(self.region) is tuple and len(self.region) == 4
                         and all(type(value) is int for value in self.region)
                         and 0 <= self.region[0] < self.region[2] and 0 <= self.region[1] < self.region[3])
            case _:
                valid = False
        if not valid:
            raise ValueError("invalid_processing_location")


@dataclass(frozen=True, slots=True)
class ProcessingSegment:
    kind: str
    value: JsonValue = field(repr=False)
    location: ProcessingLocation = field(default_factory=ProcessingLocation)


@dataclass(frozen=True, slots=True)
class ProcessingArtifact:
    width: int
    height: int
    rgb: bytes = field(repr=False)
    location: ProcessingLocation


@dataclass(frozen=True, slots=True)
class ProcessingCandidate:
    processor_id: str
    version: str
    configuration_digest: str
    cost: Literal["low", "bounded_decode"]
    advisory: bool = False
    purpose: str = ""

    def __post_init__(self):
        if (any(type(value) is not str or not _TOKEN.fullmatch(value) for value in (self.processor_id, self.version))
                or type(self.configuration_digest) is not str
                or not re.fullmatch(r"[a-f0-9]{64}", self.configuration_digest)
                or self.cost not in ("low", "bounded_decode") or type(self.advisory) is not bool
                or type(self.purpose) is not str or len(self.purpose) > 240
                or (self.purpose and not self.purpose.isprintable())):
            raise ValueError("invalid_processing_candidate")


@dataclass(frozen=True, slots=True)
class ProcessingResult:
    status: ProcessingStatus
    code: str
    segments: tuple[ProcessingSegment, ...] = ()
    artifacts: tuple[ProcessingArtifact, ...] = ()
    processor_id: str | None = None


@dataclass(frozen=True, slots=True)
class Processor:
    """Startup registration. A plugin is trusted application code."""

    candidate: ProcessingCandidate
    kinds: frozenset[SourceKind]
    max_input_bytes: int
    extract: Callable[[ProcessingInput], ProcessingResult] = field(repr=False)
    formats: frozenset[str] = frozenset()
    requires_trusted_fixtures: bool = True
    available: bool = True
    supports_page: bool = False
    max_page: int | None = None

    def __post_init__(self):
        if (type(self.candidate) is not ProcessingCandidate or type(self.kinds) is not frozenset
                or not self.kinds or not self.kinds <= _KINDS
                or type(self.max_input_bytes) is not int or not 1 <= self.max_input_bytes <= _MAX_INPUT_BYTES
                or not callable(self.extract) or type(self.formats) is not frozenset
                or any(type(mime) is not str for mime in self.formats)
                or any(type(flag) is not bool for flag in
                       (self.requires_trusted_fixtures, self.available, self.supports_page))
                or (self.max_page is not None
                    and (not self.supports_page or type(self.max_page) is not int or self.max_page < 1))):
            raise ValueError("invalid_processor")


class DecoderRunner(Protocol):
    """A separately composed executor for registered native decoders."""

    def supports(self, processor_id: str) -> bool: ...

    def execute(self, candidate: ProcessingCandidate, source: ProcessingInput,
                *, timeout: float | None = None) -> ProcessingResult: ...


def _format(source: ProcessingInput) -> str:
    # The acceptors confirm format independently where it affects extraction.
    if source.kind in ("text", "url"):
        return source.kind
    data = source.data
    if data.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")):
        return "image"
    if data.startswith(b"%PDF-"):
        return "pdf"
    if data.startswith(b"RIFF") and data[8:12] == b"WAVE":
        return "wav"
    if data.startswith(b"OggS"):
        return "ogg"
    if data[4:8] == b"ftyp":
        return "mp4"
    if data.startswith((b"PK\x03\x04", b"\xd0\xcf\x11\xe0", b"\x1f\x8b")):
        return "archive"
    return "unknown"


def _bounded_output(result: ProcessingResult, source: ProcessingInput) -> bool:
    if (type(result) is not ProcessingResult or type(result.status) is not str or result.status not in _STATUSES
            or type(result.code) is not str or not _TOKEN.fullmatch(result.code)
            or type(result.segments) is not tuple or len(result.segments) > _MAX_OBSERVATIONS
            or type(result.artifacts) is not tuple or len(result.artifacts) > 1
            or (result.status == "ok" and not (result.segments or result.artifacts))
            or (result.status not in ("ok", "partial") and (result.segments or result.artifacts))):
        return False
    size, source_chars = 0, None
    for segment in result.segments:
        if (type(segment) is not ProcessingSegment or type(segment.kind) is not str
                or not _TOKEN.fullmatch(segment.kind) or type(segment.location) is not ProcessingLocation):
            return False
        if segment.location.kind == "text_range":
            if source_chars is None:
                source_chars = len(source.data.decode("utf-8"))
            if segment.location.end > source_chars:
                return False
        if source.page is not None and segment.location.page != source.page:
            return False
        size += len(json.dumps(segment.value, ensure_ascii=False, allow_nan=False).encode("utf-8"))
        if size > _MAX_OUTPUT_BYTES:
            return False
    return all(type(artifact) is ProcessingArtifact and type(artifact.location) is ProcessingLocation
               and type(artifact.width) is int and type(artifact.height) is int
               and 0 < artifact.width <= _MAX_IMAGE_SIDE and 0 < artifact.height <= _MAX_IMAGE_SIDE
               and type(artifact.rgb) is bytes and len(artifact.rgb) == 3 * artifact.width * artifact.height
               and (source.page is None or artifact.location.page == source.page)
               and len(artifact.rgb) <= _MAX_ARTIFACT_BYTES for artifact in result.artifacts)


class ProcessorRegistry:
    """Return eligible recipes and recheck their bounds at dispatch."""

    def __init__(self, processors: Iterable[Processor], *, trusted_fixtures: bool = False,
                 decoder: DecoderRunner | None = None):
        if type(trusted_fixtures) is not bool or (trusted_fixtures and decoder is not None):
            raise ValueError("invalid_processing_profile")
        self._trusted_fixtures = trusted_fixtures
        self._decoder = decoder
        self._processors: dict[str, Processor] = {}
        for processor in processors:
            if type(processor) is not Processor or processor.candidate.processor_id in self._processors:
                raise ValueError("invalid_processor_registration")
            self._processors[processor.candidate.processor_id] = processor

    @staticmethod
    def _native(processor: Processor) -> bool:
        return processor.requires_trusted_fixtures or processor.candidate.cost == "bounded_decode"

    def _rejection(self, processor: Processor, source: ProcessingInput, source_format: str) -> ProcessingResult | None:
        identifier = processor.candidate.processor_id
        if source.kind not in processor.kinds or (processor.formats and source_format not in processor.formats):
            return ProcessingResult("unsupported", "processor_source_mismatch", processor_id=identifier)
        if source.page is not None and not processor.supports_page:
            return ProcessingResult("unsupported", "page_parameter_unsupported", processor_id=identifier)
        if source.page is not None and processor.max_page is not None and source.page > processor.max_page:
            return ProcessingResult("unsupported", "page_out_of_range", processor_id=identifier)
        if (len(source.data) > processor.max_input_bytes
                or (identifier == "url" and source.kind == "url" and len(source.data) > _MAX_URL_BYTES)):
            return ProcessingResult("limited", "input_byte_limit", processor_id=identifier)
        if (self._native(processor) and not self._trusted_fixtures
                and (self._decoder is None or not self._decoder.supports(identifier))):
            return ProcessingResult("unavailable", "decoder_isolation_unverified", processor_id=identifier)
        if not processor.available:
            return ProcessingResult("unavailable", "decoder_unavailable", processor_id=identifier)
        if identifier == "url" and source.kind != "url" and not re.search(rb"https?://", source.data, re.IGNORECASE):
            return ProcessingResult("unsupported", "no_explicit_url", processor_id=identifier)
        return None

    def eligible(self, source: ProcessingInput) -> tuple[ProcessingCandidate, ...]:
        if type(source) is not ProcessingInput:
            raise ValueError("invalid_processing_input")
        source_format = _format(source)
        return tuple(processor.candidate for processor in self._processors.values()
                     if self._rejection(processor, source, source_format) is None)

    def coverage_gaps(self, source: ProcessingInput) -> tuple[ProcessingResult, ...]:
        if type(source) is not ProcessingInput:
            raise ValueError("invalid_processing_input")
        source_format = _format(source)
        gaps = []
        for processor in self._processors.values():
            rejection = self._rejection(processor, source, source_format)
            if rejection is not None and rejection.status in ("unavailable", "limited"):
                gaps.append(rejection)
        kinds, optional = {
            "image": ({"file", "image"}, ("image-ocr",)),
            "pdf": ({"file"}, ("pdf-ocr",)),
            "wav": ({"file", "audio"}, ("voice-transcript",)),
            "ogg": ({"file", "audio"}, ("voice-audio", "voice-transcript")),
            "mp4": ({"file", "video"}, ("video-frames", "video-transcript")),
        }.get(source_format, (set(), ()))
        if source.kind in kinds:
            occupied = {gap.processor_id for gap in gaps} | {item.processor_id for item in self.eligible(source)}
            gaps.extend(ProcessingResult("unavailable", "processor_unconfigured", processor_id=identifier)
                        for identifier in optional if identifier not in occupied)
        if not gaps and not self.eligible(source):
            gaps.append(ProcessingResult("unsupported", "unsupported_format"))
        return tuple(gaps)

    def execute(self, processor_id: str, source: ProcessingInput, *, deadline=None) -> ProcessingResult:
        if type(source) is not ProcessingInput or type(processor_id) is not str:
            raise ValueError("invalid_processing_request")
        processor = self._processors.get(processor_id)
        if processor is None:
            return ProcessingResult("unavailable", "processor_unconfigured",
                                    processor_id=processor_id if _TOKEN.fullmatch(processor_id) else None)
        if (rejection := self._rejection(processor, source, _format(source))) is not None:
            return rejection
        remaining = None if deadline is None else deadline - monotonic()
        if remaining is not None and remaining <= 0:
            return ProcessingResult("limited", "processing_deadline", processor_id=processor_id)
        try:
            if self._native(processor) and not self._trusted_fixtures:
                assert self._decoder is not None
                result = self._decoder.execute(processor.candidate, source, timeout=remaining)
            else:
                result = processor.extract(source)
        except MediaProcessingError as error:
            return ProcessingResult(error.status, error.code, processor_id=processor_id)
        except ReaderRejection as error:
            code = error.code
            if code == "decoder_unavailable":
                status = "unavailable"
            elif code.endswith(("_limit", "_timeout")):
                status = "limited"
            elif code.startswith("unsupported_") or code in ("document_encrypted", "nul_content"):
                status = "unsupported"
            else:
                status = "failed"
            return ProcessingResult(status, code, processor_id=processor_id)
        except Exception:
            return ProcessingResult("failed", "processor_failed", processor_id=processor_id)
        try:
            valid = _bounded_output(result, source)
        except (TypeError, ValueError, RecursionError):
            valid = False
        if not valid:
            return ProcessingResult("failed", "invalid_processor_output", processor_id=processor_id)
        return ProcessingResult(result.status, result.code, result.segments, result.artifacts, processor_id)


def _recipe(identifier, algorithm, config, *, cost="low", advisory=False, purpose=""):
    data = json.dumps(config, sort_keys=True, separators=(",", ":")).encode()
    return ProcessingCandidate(identifier, algorithm, sha256(data).hexdigest(), cost, advisory, purpose)


def _package(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def _read_text(source):
    segments = _TEXT_READER(ReaderInput("file", source.data, None, None)).segments
    return segments[0].text if segments else ""


def _amount(amount, currency):
    raw_currency = currency
    currency = "VND" if currency.casefold() in ("vnd", "vnđ", "đồng", "₫") else "USD"
    value = None
    if re.fullmatch(r"[0-9]{1,15}", amount):
        value = amount.lstrip("0") or "0"
    elif currency == "VND" and re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{3}){1,4}", amount):
        value = amount.replace(".", "").lstrip("0") or "0"
    elif currency == "USD" and re.fullmatch(r"[0-9]{1,12}\.[0-9]{2}", amount):
        whole, fraction = amount.split(".")
        value = f'{whole.lstrip("0") or "0"}.{fraction}'
    return {"raw_amount": amount, "raw_currency": raw_currency, "currency": currency, "normalized_amount": value,
            "status": "ambiguous" if value is None else "parsed"}


def _payment_record(values, *, channel, record):
    if (set(values) != set(_PAYMENT_KEYS) or any(type(value) is not str for value in values.values())
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,63}", values["reference"])
            or not re.fullmatch(r"[0-9][0-9.,]{0,19}", values["amount"])
            or not re.fullmatch(r"VND|VNĐ|USD|đồng|₫", values["currency"], re.IGNORECASE)):
        return None
    return ProcessingSegment("payment_fields", {"channel": channel, "record": record,
        "reference": values["reference"], **_amount(values["amount"], values["currency"])})


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate_key")
    return result


def _structured_text(text):
    if text.lstrip().startswith("{"):
        try:
            values = json.loads(text, object_pairs_hook=_unique_object)
        except (ValueError, RecursionError):
            return (), False
        record = _payment_record(values, channel="json", record=1)
        return ((record,), True) if record else ((), False)
    if text.startswith(",".join(_PAYMENT_KEYS)) and text[len(",".join(_PAYMENT_KEYS)):].startswith(("\n", "\r")):
        records = []
        try:
            rows = csv.reader(StringIO(text, newline=""), strict=True)
            next(rows)
            for number, row in enumerate(rows, 1):
                if len(row) != len(_PAYMENT_KEYS):
                    return (), False
                parsed = _payment_record(dict(zip(_PAYMENT_KEYS, row)), channel="csv", record=number)
                if parsed is None:
                    return (), False
                if len(records) == _MAX_OBSERVATIONS - 1:
                    return tuple(records), False
                records.append(parsed)
        except csv.Error:
            return (), False
        return tuple(records), bool(records)
    return (), False


def _text_fields(text, *, page=None):
    for pattern, kind in ((_REFERENCE, "reference"), (_AMOUNT, "amount")):
        for match in pattern.finditer(text):
            value = {"reference": match["id"]} if kind == "reference" else _amount(match["amount"], match["currency"])
            location = ProcessingLocation("page" if page is not None else "text_range",
                                          page=page, start=match.start(), end=match.end())
            yield ProcessingSegment(kind, value, location)


def _text_processor(source):
    text = _read_text(source)
    if not text:
        return ProcessingResult("empty", "no_text")
    output = [ProcessingSegment("text", text, ProcessingLocation("text_range", start=0, end=len(text)))]
    records, schema_matched = _structured_text(text)
    if records:
        return ProcessingResult("ok" if schema_matched else "partial",
                                "text_extracted" if schema_matched else "observation_limit", (*output, *records))
    if text.lstrip().startswith(("{", "[")):
        return ProcessingResult("ok", "text_extracted", tuple(output))
    for segment in _text_fields(text):
        if len(output) == _MAX_OBSERVATIONS:
            return ProcessingResult("partial", "observation_limit", tuple(output))
        output.append(segment)
    return ProcessingResult("ok", "text_extracted", tuple(output))


def _url_processor(source):
    text = _read_text(source)
    ranges = ((0, len(text)),) if source.kind == "url" else ((match.start(), match.end()) for match in _LINK.finditer(text))
    found = []
    omissions = False
    for start, end in ranges:
        if len(found) == _MAX_OBSERVATIONS:
            return ProcessingResult("partial", "observation_limit", tuple(found))
        token = text[start:end]
        parsed = interpret_qr_payload(token) if len(token) <= _MAX_URL_BYTES else None
        if parsed is None or parsed["kind"] != "web_url":
            omissions = True
            continue
        host = parsed["host"]
        try:
            host_kind = f"ipv{ip_address(host).version}"
        except ValueError:
            host_kind = "dns_name"
        value = {**parsed, "host_kind": host_kind, "has_trailing_dot": host.endswith("."),
                 "has_punycode_label": any(label.startswith("xn--") for label in host.split("."))}
        found.append(ProcessingSegment("url_authority", value, ProcessingLocation("text_range", start=start, end=end)))
    if not found:
        return ProcessingResult("unsupported" if omissions else "empty",
                                "unsupported_url_syntax" if omissions else "no_explicit_url")
    return ProcessingResult("partial" if omissions else "ok",
                            "some_urls_unsupported" if omissions else "url_authority_extracted", tuple(found))


def _qr_processor(source):
    result = _QR_READER(ReaderInput(source.kind, source.data, None, None))
    segments = tuple(ProcessingSegment("qr_payload", json.loads(segment.text)) for segment in result.segments)
    return ProcessingResult("ok" if segments else "empty", "qr_decoded" if segments else "no_qr_payload", segments)


def _pdf_processor(source):
    result = _PDF_READER(ReaderInput("file", source.data, None, None))
    if not result.segments:
        return ProcessingResult("empty", "pdf_text_layer_empty")
    segments = [ProcessingSegment("pdf_text", segment.text, ProcessingLocation(
        "page", page=segment.location.page, start=0, end=len(segment.text))) for segment in result.segments]
    for segment in result.segments:
        for observation in _text_fields(segment.text, page=segment.location.page):
            if len(segments) == _MAX_OBSERVATIONS:
                return ProcessingResult("partial", "pdf_text_observation_limit", tuple(segments))
            segments.append(observation)
    return ProcessingResult("partial", "pdf_text_layer_only", tuple(segments))


def _image_processor(source):
    info, data = normalize_image(source.data, _MAX_IMAGE_PIXELS, _MAX_IMAGE_SIDE)
    location = ProcessingLocation("image_region", region=(0, 0, info["source_width"], info["source_height"]))
    return ProcessingResult("ok", "normalized_image", (ProcessingSegment("image_geometry", info, location),),
                            (ProcessingArtifact(info["width"], info["height"], data, location),))


def _pdf_preview_processor(source):
    page_number = source.page or 1
    info, data = render_pdf_page(source.data, page_number, _PDF_READER.max_pages, _MAX_IMAGE_SIDE,
                                 _PDF_READER.timeout_seconds)
    location = ProcessingLocation("page", page=page_number)
    return ProcessingResult("partial", "pdf_page_rendered", (ProcessingSegment("pdf_page_geometry", info, location),),
                            (ProcessingArtifact(info["width"], info["height"], data, location),))


def _wav_processor(source):
    return ProcessingResult("partial", "pcm_metadata_only", (ProcessingSegment("wav_metadata", wav_metadata(source.data)),))


def _mp4_processor(source):
    return ProcessingResult("partial", "container_metadata_only",
                            (ProcessingSegment("mp4_metadata", mp4_metadata(source.data)),))


def default_processors(*, trusted_fixtures: bool = False, additional: Iterable[Processor] = (),
                       decoder: DecoderRunner | None = None) -> ProcessorRegistry:
    """Compose local defaults. Native decoding stays gated to authored fixtures."""
    pillow, zxing, pdfium = (_package(name) for name in ("Pillow", "zxing-cpp", "pypdfium2"))
    qr_ready, pdf_ready = pillow is not None and zxing is not None, sys.platform == "linux" and pdfium is not None
    files = frozenset({"file"})
    pictures = frozenset({"file", "image"})
    text_inputs = frozenset({"text", "file"})
    processors = (
        Processor(_recipe("text", "1.0", {"reader": _TEXT_READER.spec.configuration_sha256,
                                         "max_observations": _MAX_OBSERVATIONS},
                          purpose="Read UTF-8 text and extract explicit payment fields."),
                  text_inputs, _MAX_TEXT_BYTES, _text_processor, frozenset({"text", "unknown"}), False),
        Processor(_recipe("url", "1.0", {"source_limit": _MAX_TEXT_BYTES, "url_limit": _MAX_URL_BYTES,
                                        "max_observations": _MAX_OBSERVATIONS},
                          purpose="Inspect a URL's literal authority and structure without opening it."),
                  text_inputs | {"url"}, _MAX_TEXT_BYTES, _url_processor, frozenset({"url", "text", "unknown"}), False),
        Processor(_recipe("qr", _QR_READER.spec.version, {"reader": _QR_READER.spec.configuration_sha256,
                          "pillow": pillow, "zxing_cpp": zxing}, cost="bounded_decode",
                          purpose="Decode a machine-readable QR symbol. Use when a QR code or its payload matters."),
                  pictures, _QR_READER.max_input_bytes, _qr_processor, frozenset({"image"}), available=qr_ready),
        Processor(_recipe("pdf-text", _PDF_READER.spec.version, {"reader": _PDF_READER.spec.configuration_sha256,
                          "field_recipe": "1.0", "max_observations": _MAX_OBSERVATIONS},
                          cost="bounded_decode", purpose="Read the digital text layer of a PDF."),
                  files, _PDF_READER.max_input_bytes, _pdf_processor,
                  frozenset({"pdf"}), available=pdf_ready),
        Processor(_recipe("image-normalize", "1.0", {"pillow": pillow, "max_pixels": _MAX_IMAGE_PIXELS,
                          "max_side": _MAX_IMAGE_SIDE}, cost="bounded_decode",
                          purpose="See the visual contents of a screenshot or photo, including visible instructions."),
                  pictures, _MAX_INPUT_BYTES,
                  _image_processor, frozenset({"image"}), available=pillow is not None),
        Processor(_recipe("pdf-page-render", "1.0", {"pdfium": pdfium, "pillow": pillow, "max_side": _MAX_IMAGE_SIDE,
                          "reader": _PDF_READER.spec.configuration_sha256}, cost="bounded_decode",
                          purpose="See one rendered PDF page, including graphics and scans."),
                  files, _PDF_READER.max_input_bytes, _pdf_preview_processor, frozenset({"pdf"}),
                  available=pdf_ready and pillow is not None, supports_page=True, max_page=_PDF_READER.max_pages),
        Processor(_recipe("wav-metadata", "1.0", {"input_limit": _MAX_INPUT_BYTES, "format": "bounded PCM RIFF"}),
                  files | {"audio"}, _MAX_INPUT_BYTES, _wav_processor, frozenset({"wav"}), False),
        Processor(_recipe("mp4-metadata", "1.0", {"input_limit": _MAX_INPUT_BYTES, "format": "bounded ISO BMFF"}),
                  files | {"video"}, _MAX_INPUT_BYTES, _mp4_processor, frozenset({"mp4"}), False),
    )
    return ProcessorRegistry((*processors, *additional), trusted_fixtures=trusted_fixtures, decoder=decoder)


def media_recipes() -> tuple[Processor, ...]:
    """Compose optional Pixi media recipes."""
    from safeguard.processing_av import av_processors
    from safeguard.processing_ocr import ocr_processors

    return (*ocr_processors(), *av_processors())


def fixture_media_processors(*, speech_model=None, speech_language: str = "en") -> ProcessorRegistry:
    """Enable local native execution for authored inputs."""
    recipes = media_recipes()
    if speech_model is not None:
        from safeguard.processing_speech import speech_processors

        recipes += speech_processors(speech_model, language=speech_language)
    return default_processors(trusted_fixtures=True, additional=recipes)
