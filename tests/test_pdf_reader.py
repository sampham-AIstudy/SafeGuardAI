"""Bounded page text extraction and honest outcomes from the actual PDF backend."""

from importlib.util import find_spec
import sys
import unittest

from safeguard.detection.tools.evidence import ReaderInput, ReaderRejection
from safeguard.detection.tools.pdf import PdfTextReader


def _document(*texts):
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    page_ids = []
    for text in texts:
        page, content = len(objects) + 1, len(objects) + 2
        page_ids.append(f"{page} 0 R")
        objects.append((f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 800] /Contents {content} 0 R "
                         "/Resources << /Font << /F1 3 0 R >> >> >>").encode("ascii"))
        commands = b"" if text is None else f"BT /F1 12 Tf 36 700 Td ({text}) Tj ET".encode("ascii")
        objects.append(b"<< /Length " + str(len(commands)).encode("ascii") + b" >>\nstream\n"
                       + commands + b"\nendstream")
    objects[1] = f"<< /Type /Pages /Kids [{' '.join(page_ids)}] /Count {len(page_ids)} >>".encode("ascii")
    output = bytearray(b"%PDF-1.4\n")
    offsets = []
    for index, contents in enumerate(objects, 1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode("ascii") + contents + b"\nendobj\n")
    xref = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))
    return bytes(output)


class PdfReaderTests(unittest.TestCase):
    def read(self, data, reader=None, *, kind="file"):
        return (reader or PdfTextReader())(ReaderInput(kind, data, "note.txt", "text/plain"))

    def test_media_and_input_limits_ignore_claimed_format(self):
        for data, reader, code in ((b"Declared type does not make me a PDF", PdfTextReader(),
                                    "unsupported_document_format"),
                                   (b"%PDF-1.4\n", PdfTextReader(max_input_bytes=5), "input_byte_limit")):
            with self.subTest(code=code), self.assertRaisesRegex(ReaderRejection, f"^{code}$"):
                self.read(data, reader)
        with self.assertRaisesRegex(ReaderRejection, "^unsupported_kind$"):
            self.read(_document("First"), kind="image")

    @unittest.skipUnless(sys.platform == "linux" and find_spec("pypdfium2"), "optional Linux PDFium backend")
    def test_page_numbers_and_empty_pages_stay_distinct(self):
        output = self.read(_document("Page one", None, "Page three"))
        self.assertEqual([(segment.location.kind, segment.location.page, segment.text) for segment in output.segments],
                         [("page", 1, "Page one"), ("page", 3, "Page three")])
        self.assertEqual(self.read(_document(None)).segments, ())

    @unittest.skipUnless(sys.platform == "linux" and find_spec("pypdfium2"), "optional Linux PDFium backend")
    def test_oversized_or_unreadable_document_rejects_without_partial_evidence(self):
        cases = ((PdfTextReader(max_pages=1), _document("One", "Two"), "document_page_limit"),
                 (PdfTextReader(max_text_chars=6), _document("One", "Another line"), "text_limit"),
                 (PdfTextReader(), b"%PDF-1.4\n%%EOF\n", "document_unreadable"),
                 (PdfTextReader(timeout_seconds=0.000001), _document("Slow worker"), "document_timeout"))
        for reader, data, code in cases:
            with self.subTest(code=code), self.assertRaisesRegex(ReaderRejection, f"^{code}$"):
                self.read(data, reader)
