"""Extract a bounded PDF text layer in a dedicated local process."""

from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryFile

if __name__ != "__main__":
    from safeguard.detection.media import MediaError, recognize_media
    from safeguard.detection.model_contract import encoded
    from safeguard.detection.tools.evidence import (
        EvidenceLocation, EvidenceSegment, ReaderInput, ReaderOutput, ReaderRejection, ReaderSpec,
    )


_ADDRESS_SPACE_BYTES = 256 * 1024 * 1024
_CPU_SECONDS = 3


def _pages(data, max_pages, max_chars):
    try:
        from pypdfium2 import PdfDocument, PdfiumError, raw
    except (ImportError, OSError):
        return "decoder_unavailable", []
    try:
        with PdfDocument(data) as document:
            if raw.FPDF_GetSecurityHandlerRevision(document.raw) != -1:
                return "document_encrypted", []
            if not raw.FPDF_DocumentHasValidCrossReferenceTable(document.raw):
                return "document_unreadable", []
            page_count = len(document)
            if page_count < 1:
                return "document_unreadable", []
            if page_count > max_pages:
                return "document_page_limit", []
            pages = []
            for index in range(page_count):
                with closing(document[index]) as page, closing(page.get_textpage()) as text_page:
                    text = text_page.get_text_bounded(errors="strict").replace("\r\n", "\n")
                if not text.strip():
                    continue
                max_chars -= len(text)
                if max_chars < 0:
                    return "text_limit", []
                pages.append((index + 1, text))
            return None, pages
    except PdfiumError as error:
        code = "document_encrypted" if error.err_code == raw.FPDF_ERR_PASSWORD else "document_unreadable"
        return code, []
    except MemoryError:
        return "document_resource_limit", []
    except UnicodeError:
        return "document_unreadable", []


def _child(max_input, max_pages, max_chars, max_output):
    import resource

    resource.setrlimit(resource.RLIMIT_AS, (_ADDRESS_SPACE_BYTES, _ADDRESS_SPACE_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (_CPU_SECONDS, _CPU_SECONDS + 1))
    resource.setrlimit(resource.RLIMIT_FSIZE, (max_output, max_output))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    data = sys.stdin.buffer.read(max_input + 1)
    result = ("input_byte_limit", []) if len(data) > max_input else _pages(data, max_pages, max_chars)
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


@dataclass(frozen=True, slots=True)
class PdfTextReader:
    """Read embedded page text, leaving scanned pages empty and originals untouched."""

    max_input_bytes: int = 256 * 1024
    max_pages: int = 8
    max_text_chars: int = 8192
    timeout_seconds: float = 2.0

    def __post_init__(self):
        if (any(type(value) is not int or value < 1
                for value in (self.max_input_bytes, self.max_pages, self.max_text_chars))
                or type(self.timeout_seconds) not in (int, float) or not 0 < self.timeout_seconds <= 10):
            raise ValueError("invalid_pdf_reader_limits")

    @property
    def spec(self):
        try:
            backend_version = version("pypdfium2")
        except PackageNotFoundError:
            backend_version = None
        config = dict(backend="pypdfium2", backend_version=backend_version, max_input_bytes=self.max_input_bytes,
            max_pages=self.max_pages, max_text_chars=self.max_text_chars, timeout_seconds=self.timeout_seconds,
            worker_address_space_bytes=_ADDRESS_SPACE_BYTES, worker_cpu_seconds=_CPU_SECONDS)
        return ReaderSpec("pdf-text", "1.0", sha256(encoded(config)).hexdigest(),
                          frozenset(("file",)), frozenset(("page",)))

    def __call__(self, request):
        if type(request) is not ReaderInput or type(request.data) is not bytes:
            raise ValueError("invalid_pdf_input")
        if request.kind != "file":
            raise ReaderRejection("unsupported_kind")
        if len(request.data) > self.max_input_bytes:
            raise ReaderRejection("input_byte_limit")
        try:
            mime = recognize_media(request.data)
        except MediaError:
            raise ReaderRejection("unsupported_document_format") from None
        if mime != "application/pdf":
            raise ReaderRejection("unsupported_document_format")
        if sys.platform != "linux":
            raise ReaderRejection("decoder_unavailable")

        # JSON escapes ASCII controls with up to six bytes per character.
        max_output = 6 * self.max_text_chars + 24 * self.max_pages + 128
        command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), str(self.max_input_bytes),
                   str(self.max_pages), str(self.max_text_chars), str(max_output)]
        try:
            with TemporaryFile() as output:
                completed = subprocess.run(command, input=request.data, stdout=output, stderr=subprocess.DEVNULL,
                                           timeout=self.timeout_seconds, env={}, check=False)
                output.seek(0)
                wire = output.read(max_output + 1)
        except subprocess.TimeoutExpired:
            raise ReaderRejection("document_timeout") from None
        except OSError:
            raise ReaderRejection("decoder_unavailable") from None
        if completed.returncode in (-signal.SIGXCPU, -signal.SIGXFSZ) or len(wire) > max_output:
            raise ReaderRejection("document_resource_limit")
        if completed.returncode:
            raise ReaderRejection("document_unreadable")
        try:
            code, pages = json.loads(wire)
            if code is None:
                return ReaderOutput(tuple(EvidenceSegment(text, EvidenceLocation("page", page=number))
                                          for number, text in pages))
            rejection = ReaderRejection(code)
        except (TypeError, ValueError):
            raise ReaderRejection("document_unreadable") from None
        raise rejection


if __name__ == "__main__":
    _child(*map(int, sys.argv[1:]))
