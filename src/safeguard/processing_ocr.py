"""Local English and Vietnamese OCR for the trusted-fixture processing profile."""

from functools import partial
from hashlib import file_digest
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryFile

from safeguard import _processing_media
from safeguard._processing_media import MediaProcessingError, render_pdf_page
from safeguard.processing import (
    _MAX_IMAGE_PIXELS, _MAX_IMAGE_SIDE, _MAX_INPUT_BYTES, _MAX_OBSERVATIONS,
    _PDF_READER, _package, _recipe, ProcessingLocation, ProcessingResult, ProcessingSegment, Processor,
)


_LANGUAGES = ("eng", "vie")
_OCR_OPTIONS = ("-l", "+".join(_LANGUAGES), "--oem", "1", "--psm", "3", "--dpi", "150",
                "-c", "tessedit_create_tsv=1")
_PDF_OCR_OPTIONS = ("-l", "vie+eng", *_OCR_OPTIONS[2:])
_CHILD_ENV = {"LC_ALL": "C", "OMP_THREAD_LIMIT": "1"}
_CPU_SECONDS = (2, 3)
_MEMORY_BYTES = 384 * 1024 * 1024
_WALL_SECONDS = 4
_TSV_BYTES = 96 * 1024
_RASTER_BYTES = 3 * _MAX_IMAGE_PIXELS + 1024
_LINE_BYTES = 1024
_TSV_HEADER = b"level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext"
_LIMITED_EXEC = """
import os
import resource
import signal
import sys

cpu_soft, cpu_hard, memory, output = map(int, sys.argv[1:5])
resource.setrlimit(resource.RLIMIT_CPU, (cpu_soft, cpu_hard))
resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
resource.setrlimit(resource.RLIMIT_FSIZE, (output, output))
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
signal.signal(signal.SIGXFSZ, signal.SIG_DFL)
os.execv(sys.argv[5], sys.argv[5:])
"""
_IMAGE_RASTER = """
import json
import runpy
import sys

media = runpy.run_path(sys.argv[1])
max_input, max_pixels = map(int, sys.argv[2:])
data = sys.stdin.buffer.read(max_input + 1)
try:
    if len(data) > max_input:
        raise media['MediaProcessingError']('limited', 'input_byte_limit')
    info, pixels = media['normalize_image'](data, max_pixels, max_pixels)
    response = ('ok', None, info)
except media['MediaProcessingError'] as error:
    response, pixels = (error.status, error.code, None), b''
sys.stdout.buffer.write(json.dumps(response).encode('ascii') + b'\\n')
sys.stdout.buffer.write(pixels)
"""


def _installation(prefix):
    if sys.platform != "linux":
        return None
    try:
        root = Path(sys.prefix if prefix is None else prefix).resolve(strict=True)
        if prefix is None and not (root / "conda-meta").is_dir():
            return None
        executable, tessdata = root / "bin" / "tesseract", root / "share" / "tessdata"
        if not os.access(executable, os.X_OK):
            return None
        dependencies = {"tesseract": executable}
        dependencies.update({language: tessdata / f"{language}.traineddata" for language in _LANGUAGES})
        for library in ("libtesseract.so", "libleptonica.so", "liblept.so"):
            path = root / "lib" / library
            if path.exists():
                dependencies[library] = path
        digests = {}
        for name, path in dependencies.items():
            resolved = path.resolve(strict=True)
            if not resolved.is_relative_to(root) or not resolved.is_file():
                return None
            with resolved.open("rb") as stream:
                digests[name] = file_digest(stream, "sha256").hexdigest()
        return executable, tessdata, digests
    except (OSError, RuntimeError):
        return None


def _run(executable, arguments, data, *, max_input=None, max_output=None):
    max_input = _MAX_INPUT_BYTES if max_input is None else max_input
    max_output = _TSV_BYTES if max_output is None else max_output
    if len(data) > max_input:
        raise MediaProcessingError("limited", "input_byte_limit")
    command = [sys.executable, "-I", "-B", "-S", "-c", _LIMITED_EXEC,
               *(str(limit) for limit in (*_CPU_SECONDS, _MEMORY_BYTES, max_output)), str(executable), *arguments]
    try:
        with TemporaryFile() as output:
            completed = subprocess.run(command, input=data, stdout=output, stderr=subprocess.DEVNULL,
                                       timeout=_WALL_SECONDS, env=_CHILD_ENV, check=False)
            output.seek(0)
            response = output.read(max_output)
    except subprocess.TimeoutExpired:
        raise MediaProcessingError("limited", "ocr_timeout") from None
    except OSError:
        raise MediaProcessingError("unavailable", "decoder_unavailable") from None
    if completed.returncode == -signal.SIGXCPU:
        raise MediaProcessingError("limited", "ocr_cpu_limit")
    if completed.returncode == -signal.SIGXFSZ or len(response) == max_output:
        raise MediaProcessingError("limited", "ocr_output_limit")
    if completed.returncode:
        raise MediaProcessingError("failed", "ocr_failed")
    return response


def _read_image(data):
    args = ("-I", "-B", "-c", _IMAGE_RASTER, str(Path(_processing_media.__file__).resolve()),
            str(_MAX_INPUT_BYTES), str(_MAX_IMAGE_PIXELS))
    response = _run(sys.executable, args, data, max_output=_RASTER_BYTES)
    header, _, pixels = response.partition(b"\n")
    try:
        status, code, info = json.loads(header)
    except ValueError:
        raise MediaProcessingError("failed", "image_unreadable") from None
    if status != "ok":
        raise MediaProcessingError(status, code)
    return info, pixels


def _source_region(info, region):
    # Undo the EXIF transform on the bounding box in the decoded source pixel space.
    width, height = info["source_width"], info["source_height"]
    x, y, right, bottom = region
    match info["orientation"]:
        case 2:
            return width - right, y, width - x, bottom
        case 3:
            return width - right, height - bottom, width - x, height - y
        case 4:
            return x, height - bottom, right, height - y
        case 5:
            return y, x, bottom, right
        case 6:
            return y, height - right, bottom, height - x
        case 7:
            return width - bottom, height - right, width - y, height - x
        case 8:
            return width - bottom, x, width - y, right
        case _:
            return region


def _lines(tsv, expected_size=None):
    header, _, pages = tsv.partition(b"\n")
    if header != _TSV_HEADER:
        raise MediaProcessingError("failed", "invalid_ocr_tsv")
    geometry, lines = None, {}
    try:
        for row in pages.split(b"\n"):
            if not row:
                continue
            level, page, block, paragraph, line, _, left, top, width, height, _, text = row.split(b"\t", 11)
            if page != b"1":
                raise ValueError
            if level == b"1":
                if geometry is not None:
                    raise ValueError
                geometry = int(width), int(height)
                if min(geometry) <= 0 or (expected_size is not None and geometry != expected_size):
                    raise ValueError
                if geometry[0] * geometry[1] > _MAX_IMAGE_PIXELS:
                    raise MediaProcessingError("limited", "image_pixel_limit")
            elif level == b"5" and text:
                x, y, w, h = map(int, (left, top, width, height))
                word = text.decode("utf-8")
                if (geometry is None or not word.isprintable() or not 0 <= x < x + w <= geometry[0]
                        or not 0 <= y < y + h <= geometry[1]):
                    raise ValueError
                lines.setdefault((block, paragraph, line), []).append((word, (x, y, x + w, y + h)))
            elif level not in (b"2", b"3", b"4", b"5"):
                raise ValueError
        if geometry is None:
            raise ValueError
    except MediaProcessingError:
        raise
    except ValueError:
        raise MediaProcessingError("failed", "invalid_ocr_tsv") from None
    for words in lines.values():
        text = " ".join(word for word, _ in words)
        x, y, right, bottom = zip(*(region for _, region in words))
        yield text, (min(x), min(y), max(right), max(bottom))


def _extract(source, *, installation, pdf):
    if installation is None:
        return ProcessingResult("unavailable", "decoder_unavailable")
    executable, tessdata, _ = installation
    page = None
    if pdf:
        page = source.page or 1
        info, pixels = render_pdf_page(source.data, page, _PDF_READER.max_pages, _MAX_IMAGE_SIDE,
                                       _PDF_READER.timeout_seconds)
    else:
        info, pixels = _read_image(source.data)
    size = info["width"], info["height"]
    if not 0 < size[0] * size[1] <= _MAX_IMAGE_PIXELS or len(pixels) != 3 * size[0] * size[1]:
        raise MediaProcessingError("failed", "invalid_ocr_raster")
    # A generated PPM keeps filenames and image metadata out of Tesseract's input autodetection.
    data = f"P6\n{size[0]} {size[1]}\n255\n".encode("ascii") + pixels
    options = _PDF_OCR_OPTIONS if pdf else _OCR_OPTIONS
    response = _run(executable, ("stdin", "stdout", "--tessdata-dir", str(tessdata), *options), data,
                    max_input=_RASTER_BYTES)
    segments, offset = [], 0
    for text, region in _lines(response, size):
        if len(segments) == _MAX_OBSERVATIONS or len(text.encode("utf-8")) > _LINE_BYTES:
            return ProcessingResult("partial" if segments else "limited", "ocr_observation_limit", tuple(segments))
        if page is None:
            location = ProcessingLocation("image_region", region=_source_region(info, region))
        else:
            location = ProcessingLocation("page", page=page, start=offset, end=offset + len(text))
        segments.append(ProcessingSegment("ocr_text", text, location))
        offset += len(text) + 1
    return ProcessingResult("ok" if segments else "empty", "ocr_extracted" if segments else "ocr_no_text",
                            tuple(segments))


def ocr_processors(*, prefix: Path | None = None) -> tuple[Processor, Processor]:
    """Register optional local OCR from the active Conda prefix or a trusted application prefix."""
    installation = _installation(prefix)
    pillow, pdfium = _package("Pillow"), _package("pypdfium2")
    config = {"backend_sha256": installation[2] if installation else None, "options": _OCR_OPTIONS,
              "child_env": _CHILD_ENV, "cpu_seconds": _CPU_SECONDS, "address_space_bytes": _MEMORY_BYTES,
              "wall_seconds": _WALL_SECONDS, "tsv_bytes": _TSV_BYTES, "max_line_bytes": _LINE_BYTES,
              "max_observations": _MAX_OBSERVATIONS, "max_input_bytes": _MAX_INPUT_BYTES,
              "max_image_pixels": _MAX_IMAGE_PIXELS, "raster_bytes": _RASTER_BYTES, "pillow": pillow}
    image = _recipe("image-ocr", "1.0", {**config, "raster": "Pillow EXIF-transposed white RGB to PPM P6",
                    "regions": "source pixels"}, cost="bounded_decode",
                    purpose="Extract visible printed text from an English or Vietnamese screenshot.")
    pdf = _recipe("pdf-ocr", "1.1", {**config, "options": _PDF_OCR_OPTIONS, "raster": "PDFium page to PPM P6",
                  "pdfium": pdfium, "pdf_reader": _PDF_READER.spec.configuration_sha256,
                  "raster_max_side": _MAX_IMAGE_SIDE}, cost="bounded_decode",
                  purpose="Extract visible printed text from a rendered or scanned PDF page.")
    return (
        Processor(image, frozenset({"file", "image"}), _MAX_INPUT_BYTES,
                  partial(_extract, installation=installation, pdf=False), frozenset({"image"}),
                  available=installation is not None and pillow is not None),
        Processor(pdf, frozenset({"file"}), _PDF_READER.max_input_bytes,
                  partial(_extract, installation=installation, pdf=True), frozenset({"pdf"}),
                  available=installation is not None and pillow is not None and pdfium is not None,
                  supports_page=True, max_page=_PDF_READER.max_pages),
    )
