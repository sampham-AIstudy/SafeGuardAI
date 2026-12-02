"""Decode QR payloads from bounded PNG and JPEG originals."""

from base64 import b64encode
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO

from safeguard.detection.media import MediaError, recognize_media
from safeguard.detection.model_contract import encoded
from safeguard.detection.tools.evidence import (
    EvidenceLocation, EvidenceSegment, ReaderInput, ReaderOutput, ReaderRejection, ReaderSpec,
)
from safeguard.detection.tools.qr_payload import interpret_qr_payload

_KINDS = frozenset(("image", "file"))


def _scan(data, max_pixels, max_codes):
    try:
        from PIL import Image
        from zxingcpp import BarcodeFormat, read_barcodes
    except ImportError:
        raise ReaderRejection("decoder_unavailable") from None

    try:
        with Image.open(BytesIO(data), formats=("PNG", "JPEG")) as image:
            width, height = image.size
            if width * height > max_pixels:
                raise ReaderRejection("image_pixel_limit")
            with image.convert("L") as gray:
                codes = read_barcodes(gray, formats=BarcodeFormat.QRCode)
    except Image.DecompressionBombError:
        raise ReaderRejection("image_pixel_limit") from None
    except (OSError, SyntaxError):
        raise ReaderRejection("image_unreadable") from None
    if len(codes) > max_codes:
        raise ReaderRejection("qr_count_limit")
    return tuple(code.bytes for code in codes)


@dataclass(frozen=True, slots=True)
class QrReader:
    max_input_bytes: int = 4 * 1024 * 1024
    max_pixels: int = 4 * 1024 * 1024
    max_codes: int = 4
    interpret_payloads: bool = True

    def __post_init__(self):
        if any(type(value) is not int or value < 1
               for value in (self.max_input_bytes, self.max_pixels, self.max_codes)) or type(self.interpret_payloads) is not bool:
            raise ValueError("invalid_qr_limits")

    @property
    def spec(self):
        config = {"backend": "pillow-zxingcpp", "max_input_bytes": self.max_input_bytes,
                  "max_pixels": self.max_pixels, "max_codes": self.max_codes}
        if self.interpret_payloads:
            config["payload_interpretation"] = "1.0"
        return ReaderSpec("qr", "1.1" if self.interpret_payloads else "1.0", sha256(encoded(config)).hexdigest(),
                          _KINDS, frozenset(("whole_asset",)))

    def __call__(self, request):
        if type(request) is not ReaderInput or type(request.data) is not bytes:
            raise ValueError("invalid_qr_input")
        if request.kind not in _KINDS:
            raise ReaderRejection("unsupported_kind")
        if len(request.data) > self.max_input_bytes:
            raise ReaderRejection("input_byte_limit")
        try:
            mime = recognize_media(request.data)
        except MediaError:
            raise ReaderRejection("unsupported_image_format") from None
        if mime not in ("image/png", "image/jpeg"):
            raise ReaderRejection("unsupported_image_format")

        segments = []
        for payload in _scan(request.data, self.max_pixels, self.max_codes):
            try:
                text = payload.decode("utf-8")
            except UnicodeDecodeError:
                observation = {"encoding": "base64", "payload": b64encode(payload).decode("ascii")}
            else:
                observation = {"encoding": "utf-8", "payload": text}
                if self.interpret_payloads and (interpretation := interpret_qr_payload(text)) is not None:
                    observation["interpretation"] = interpretation
            segments.append(EvidenceSegment(encoded(observation).decode("utf-8"),
                                            EvidenceLocation("whole_asset")))
        return ReaderOutput(tuple(segments))
