"""Local media implementations. Native operations are only registered for trusted fixtures."""

from contextlib import closing
from io import BytesIO
import json
import math
from pathlib import Path
import signal
import struct
import subprocess
import sys
from tempfile import TemporaryFile


class MediaProcessingError(ValueError):
    def __init__(self, status, code):
        self.status, self.code = status, code
        super().__init__(code)


def normalize_image(data, max_pixels, max_side):
    try:
        from PIL import Image, ImageOps
    except (ImportError, OSError):
        raise MediaProcessingError("unavailable", "decoder_unavailable") from None

    try:
        with Image.open(BytesIO(data), formats=("PNG", "JPEG")) as image:
            width, height = image.size
            if width * height > max_pixels:
                raise MediaProcessingError("limited", "image_pixel_limit")
            if getattr(image, "n_frames", 1) != 1:
                raise MediaProcessingError("unsupported", "animated_image")
            orientation = image.getexif().get(274, 1)
            if type(orientation) is not int or not 1 <= orientation <= 8:
                orientation = 1
            with ImageOps.exif_transpose(image) as oriented, oriented.convert("RGBA") as rgba:
                oriented_width, oriented_height = rgba.size
                rgba.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
                with Image.new("RGB", rgba.size, "white") as normalized, rgba.getchannel("A") as mask:
                    normalized.paste(rgba, mask=mask)
                    output_width, output_height = normalized.size
                    rgb = normalized.tobytes()
    except Image.DecompressionBombError:
        raise MediaProcessingError("limited", "image_pixel_limit") from None
    except (OSError, SyntaxError, ValueError) as error:
        if isinstance(error, MediaProcessingError):
            raise
        raise MediaProcessingError("failed", "image_unreadable") from None
    return {"source_width": width, "source_height": height, "orientation": orientation,
            "oriented_width": oriented_width, "oriented_height": oriented_height,
            "width": output_width, "height": output_height, "background": "white"}, rgb


def wav_metadata(data):
    """Read classic PCM RIFF dimensions without decoding or reading any reference."""
    if len(data) < 12 or struct.unpack_from("<I", data, 4)[0] + 8 != len(data):
        raise MediaProcessingError("failed", "wav_unreadable")
    offset, fmt, data_size = 12, None, None
    for _ in range(64):
        if offset == len(data):
            break
        if offset + 8 > len(data):
            raise MediaProcessingError("failed", "wav_unreadable")
        name, size = struct.unpack_from("<4sI", data, offset)
        start = offset + 8
        offset = start + size + size % 2
        if offset > len(data):
            raise MediaProcessingError("failed", "wav_unreadable")
        if name == b"fmt ":
            if fmt is not None or size < 16:
                raise MediaProcessingError("failed", "wav_unreadable")
            fmt = struct.unpack_from("<HHIIHH", data, start)
        elif name == b"data":
            if data_size is not None or fmt is None:
                raise MediaProcessingError("failed", "wav_unreadable")
            data_size = size
    if offset != len(data):
        raise MediaProcessingError("limited", "wav_chunk_limit")
    if fmt is None or data_size is None:
        raise MediaProcessingError("failed", "wav_unreadable")
    codec, channels, rate, byte_rate, align, bits = fmt
    if codec != 1:
        raise MediaProcessingError("unsupported", "wav_encoding_unsupported")
    if (not channels or not rate or bits not in (8, 16, 24, 32) or align != channels * (bits // 8)
            or byte_rate != rate * align or data_size % align):
        raise MediaProcessingError("failed", "wav_unreadable")
    frames = data_size // align
    return {"sample_format": "pcm_integer", "channels": channels, "sample_rate_hz": rate,
            "sample_bits": bits, "sample_frames": frames, "duration_ms": 1000 * frames // rate}


_MP4_BRANDS = frozenset({b"isom", b"iso2", b"mp41", b"mp42", b"avc1"})


def _boxes(data, start, end, budget):
    while start < end:
        budget[0] -= 1
        if budget[0] < 0:
            raise MediaProcessingError("limited", "mp4_box_limit")
        if end - start < 8:
            raise MediaProcessingError("failed", "mp4_unreadable")
        size, name = struct.unpack_from(">I4s", data, start)
        header = 8
        if size == 1:
            if end - start < 16:
                raise MediaProcessingError("failed", "mp4_unreadable")
            size = struct.unpack_from(">Q", data, start + 8)[0]
            header = 16
        elif size == 0:
            size = end - start
        header += 16 if name == b"uuid" else 0
        if not header <= size <= end - start:
            raise MediaProcessingError("failed", "mp4_unreadable")
        yield name, start + header, start + size
        start += size


def _one_box(boxes, name):
    matches = [(start, end) for box_name, start, end in boxes if box_name == name]
    if len(matches) > 1:
        raise MediaProcessingError("failed", "mp4_unreadable")
    return matches[0] if matches else None


def _movie_time(data, location, fragmented):
    if location is None:
        return {"timescale_hz": None, "declared_duration_ticks": None, "declared_duration_ms": None}
    start, end = location
    if end <= start:
        raise MediaProcessingError("failed", "mp4_unreadable")
    mode = data[start]
    if mode == 0 and end - start >= 100:
        timescale, duration = struct.unpack_from(">II", data, start + 12)
        unknown = (1 << 32) - 1
    elif mode == 1 and end - start >= 112:
        timescale, duration = struct.unpack_from(">IQ", data, start + 20)
        unknown = (1 << 64) - 1
    else:
        raise MediaProcessingError("failed", "mp4_unreadable")
    if not timescale:
        raise MediaProcessingError("failed", "mp4_unreadable")
    if duration == unknown or (fragmented and duration == 0):
        duration = None
    return {"timescale_hz": timescale, "declared_duration_ticks": duration,
            "declared_duration_ms": None if duration is None else 1000 * duration // timescale}


def _track_kind(data, start, end, budget):
    location = _one_box(tuple(_boxes(data, start, end, budget)), b"mdia")
    if location is None:
        return "unknown"
    handler = _one_box(tuple(_boxes(data, *location, budget)), b"hdlr")
    if handler is None:
        return "unknown"
    start, end = handler
    if end - start < 24 or data[start] != 0:
        raise MediaProcessingError("failed", "mp4_unreadable")
    return {b"vide": "video", b"soun": "audio", b"text": "text", b"subt": "text",
            b"sbtl": "text"}.get(data[start + 8:start + 12], "other")


def mp4_metadata(data):
    """Parse a small allowlisted set of ISO BMFF boxes without decoding samples."""
    budget = [256]
    boxes = tuple(_boxes(data, 0, len(data), budget))
    file_type = _one_box(boxes, b"ftyp")
    if file_type is None or boxes[0][0] != b"ftyp":
        raise MediaProcessingError("failed", "mp4_unreadable")
    start, end = file_type
    size = end - start
    if not 8 <= size <= 264 or size % 4:
        raise MediaProcessingError("failed", "mp4_unreadable")
    major = data[start:start + 4]
    brands = [major, *(data[offset:offset + 4] for offset in range(start + 8, end, 4))]
    recognized = sorted(set(brands) & _MP4_BRANDS)
    if not recognized:
        raise MediaProcessingError("unsupported", "mp4_brand_unsupported")

    movie = _one_box(boxes, b"moov")
    children = tuple(_boxes(data, *movie, budget)) if movie is not None else ()
    fragmented = any(name == b"moof" for name, _, _ in boxes) or any(name == b"mvex" for name, _, _ in children)
    tracks = [_track_kind(data, start, end, budget) for name, start, end in children if name == b"trak"]
    return {"recognized_brands": [brand.decode("ascii") for brand in recognized],
            "has_movie_box": movie is not None, "has_media_data_box": any(name == b"mdat" for name, _, _ in boxes),
            "fragmented": fragmented, "declared_track_kinds": tracks,
            **_movie_time(data, _one_box(children, b"mvhd"), fragmented)}


def _pdf_pixels(data, page_number, max_pages, max_side):
    try:
        from pypdfium2 import PdfDocument, PdfiumError, raw
    except (ImportError, OSError):
        raise MediaProcessingError("unavailable", "decoder_unavailable") from None
    try:
        with PdfDocument(data) as document:
            if raw.FPDF_GetSecurityHandlerRevision(document.raw) != -1:
                raise MediaProcessingError("unsupported", "document_encrypted")
            if not raw.FPDF_DocumentHasValidCrossReferenceTable(document.raw) or not len(document):
                raise MediaProcessingError("failed", "document_unreadable")
            if len(document) > max_pages:
                raise MediaProcessingError("limited", "document_page_limit")
            if page_number > len(document):
                raise MediaProcessingError("unsupported", "page_out_of_range")
            with closing(document[page_number - 1]) as page:
                width, height = page.get_size()
                if not all(math.isfinite(side) and 0 < side <= 100_000 for side in (width, height)):
                    raise MediaProcessingError("limited", "document_page_dimensions")
                scale = min(2, (max_side - 1) / max(width, height))
                with closing(page.render(scale=scale, fill_color=(255, 255, 255, 255))) as bitmap:
                    with bitmap.to_pil() as image, image.convert("RGB") as rgb:
                        pixel_width, pixel_height = rgb.size
                        if not 0 < max(pixel_width, pixel_height) <= max_side:
                            raise MediaProcessingError("limited", "document_page_dimensions")
                        pixels = rgb.tobytes()
                return {"page_count": len(document), "width_points": width, "height_points": height,
                        "scale_pixels_per_point": scale, "page_rotation_degrees": page.get_rotation(),
                        "width": pixel_width, "height": pixel_height}, pixels
    except PdfiumError as error:
        if error.err_code == raw.FPDF_ERR_PASSWORD:
            raise MediaProcessingError("unsupported", "document_encrypted") from None
        raise MediaProcessingError("failed", "document_unreadable") from None
    except MemoryError:
        raise MediaProcessingError("limited", "document_resource_limit") from None


def render_pdf_page(data, page_number, max_pages, max_side, timeout_seconds):
    """Render one fixture page in a resource-limited process."""
    if page_number > max_pages:
        raise MediaProcessingError("unsupported", "page_out_of_range")
    max_output = 3 * max_side * max_side + 1024
    command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()),
               str(len(data)), str(page_number), str(max_pages), str(max_side), str(max_output)]
    try:
        with TemporaryFile() as output:
            completed = subprocess.run(command, input=data, stdout=output, stderr=subprocess.DEVNULL,
                                       timeout=timeout_seconds, env={}, check=False)
            output.seek(0)
            response = output.read(max_output + 1)
    except subprocess.TimeoutExpired:
        raise MediaProcessingError("limited", "document_timeout") from None
    except OSError:
        raise MediaProcessingError("unavailable", "decoder_unavailable") from None
    if completed.returncode in (-signal.SIGXCPU, -signal.SIGXFSZ) or len(response) > max_output:
        raise MediaProcessingError("limited", "document_resource_limit")
    if completed.returncode:
        raise MediaProcessingError("failed", "document_unreadable")
    header, _, pixels = response.partition(b"\n")
    try:
        status, code, info = json.loads(header)
    except (ValueError, TypeError):
        raise MediaProcessingError("failed", "document_unreadable") from None
    if status != "ok":
        raise MediaProcessingError(status, code)
    return info, pixels


def _pdf_child(max_input, page_number, max_pages, max_side, max_output):
    import resource

    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_CPU, (3, 4))
    resource.setrlimit(resource.RLIMIT_FSIZE, (max_output, max_output))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    data = sys.stdin.buffer.read(max_input + 1)
    try:
        if len(data) > max_input:
            raise MediaProcessingError("limited", "input_byte_limit")
        info, pixels = _pdf_pixels(data, page_number, max_pages, max_side)
        result = ("ok", None, info)
    except MediaProcessingError as error:
        result, pixels = (error.status, error.code, None), b""
    sys.stdout.buffer.write(json.dumps(result, allow_nan=False).encode() + b"\n")
    sys.stdout.buffer.write(pixels)


if __name__ == "__main__":
    _pdf_child(*map(int, sys.argv[1:]))
