"""Exercise local OCR with independently authored images and scanned pages."""

from base64 import b64encode
from contextlib import closing
from io import BytesIO
from importlib.util import find_spec
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from safeguard._processing_media import MediaProcessingError
from safeguard.decisions import ChoiceAnswer
from safeguard.engine.agent import AgentLimits
from safeguard.processing import ProcessingInput, default_processors
from safeguard.processing_ocr import (
    _CPU_SECONDS, _MAX_INPUT_BYTES, _MEMORY_BYTES, _TSV_BYTES, _TSV_HEADER, _lines, _read_image, _run, _source_region,
    ocr_processors,
)
from safeguard.service.fixture import FixtureDecisions
from safeguard.service.http import IntegrationRouter
from safeguard.service.runtime import open_service
from safeguard.storage.conversations import SQLiteConversationStore
from test_pdf_reader import _document
from test_system_service import _AUTH, _KEY, _PRINCIPAL, _request, _route


ENGLISH = ("Receipt review", "Reference: QA-070019", "Amount: 120.50 USD")
VIETNAMESE = ("Biên nhận thử nghiệm", "Mã giao dịch: VN-008021", "Số tiền: 1.205.040 VND")
DIGITAL = "Amount: 41.75 USD"
CANVAS = (700, 260)
_PNG = b"\x89PNG\r\n\x1a\n"


def fixture_font():
    font = Path(sys.prefix) / "fonts" / "DejaVuSans.ttf"
    return font if font.is_file() else None


def drawn_fixture(lines, *, size=36, foreground="black"):
    from PIL import Image, ImageDraw, ImageFont

    image = Image.new("RGB", CANVAS, "white")
    if lines:
        font = ImageFont.truetype(str(fixture_font()), size)
        draw = ImageDraw.Draw(image)
        for index, line in enumerate(lines):
            draw.text((38, 32 + 65 * index), line, font=font, fill=foreground)
    return image


def image_fixture(lines, *, format="PNG", size=36, foreground="black", **options):
    output = BytesIO()
    with drawn_fixture(lines, size=size, foreground=foreground) as image:
        image.save(output, format=format, **options)
    return output.getvalue()


def scanned_fixture(second=VIETNAMESE):
    output = BytesIO()
    with drawn_fixture(ENGLISH) as one, drawn_fixture(second) as two:
        one.save(output, format="PDF", save_all=True, append_images=[two], resolution=144,
                 creationDate=None, modDate=None)
    return output.getvalue()


class OcrRegistrationTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "linux", "Linux resource-controlled OCR backend")
    @patch("safeguard.processing_ocr._package", return_value="fixture-version")
    def test_uses_explicit_trusted_root_and_fingerprints_local_model_files(self, _package):
        with TemporaryDirectory() as folder:
            prefix = Path(folder) / "prefix"
            binary = prefix / "bin" / "tesseract"
            binary.parent.mkdir(parents=True)
            binary.write_bytes(b"executable identity")
            binary.chmod(0o700)
            data = prefix / "share" / "tessdata"
            data.mkdir(parents=True)
            (data / "eng.traineddata").write_bytes(b"english identity")
            (data / "vie.traineddata").write_bytes(b"vietnamese identity")

            with patch.object(sys, "prefix", folder), patch.dict(os.environ, {
                "PATH": str(binary.parent), "TESSDATA_PREFIX": str(data),
            }):
                self.assertFalse(ocr_processors()[0].available)
            image, pdf = ocr_processors(prefix=prefix)
            self.assertTrue(image.available)
            self.assertNotEqual(image.candidate.configuration_digest, pdf.candidate.configuration_digest)
            (data / "vie.traineddata").write_bytes(b"updated vietnamese data")
            self.assertNotEqual(ocr_processors(prefix=prefix)[0].candidate.configuration_digest,
                                image.candidate.configuration_digest)
            elsewhere = Path(folder) / "external-model"
            elsewhere.write_bytes(b"out of scope")
            (data / "vie.traineddata").unlink()
            (data / "vie.traineddata").symlink_to(elsewhere)
            self.assertFalse(ocr_processors(prefix=prefix)[0].available)

    def test_processor_is_gated_and_reports_unavailable_without_installation(self):
        source = ProcessingInput("image", _PNG + b"synthetic")
        with TemporaryDirectory() as folder:
            processors = ocr_processors(prefix=Path(folder))
        with patch("safeguard.processing_ocr._run") as backend:
            self.assertEqual(default_processors(additional=processors).execute("image-ocr", source).code,
                             "decoder_isolation_unverified")
            fixture_registry = default_processors(trusted_fixtures=True, additional=processors)
            self.assertEqual(fixture_registry.execute("image-ocr", source).code, "decoder_unavailable")
            backend.assert_not_called()

    def test_rejects_unbounded_and_inconsistent_tsv_geometry(self):
        page = _TSV_HEADER + b"\n1\t1\t0\t0\t0\t0\t0\t0\t800\t400\t-1\t\n"
        word = b"5\t1\t1\t1\t1\t1\t100\t20\t44\t20\t90\t01.200,005\n"
        self.assertEqual(list(_lines(page + word)), [("01.200,005", (100, 20, 144, 40))])
        for wrong in (page.replace(b"800", b"700"), page + word.replace(b"100", b"900"),
                      page + word.replace(b"5\t1", b"5\t2"), b"not TSV"):
            with self.subTest(wrong=wrong), self.assertRaisesRegex(MediaProcessingError, "^invalid_ocr_tsv$"):
                list(_lines(wrong, (800, 400)))


@unittest.skipUnless(sys.platform == "linux", "Linux resource-controlled OCR backend")
class OcrResourceTests(unittest.TestCase):
    def run_child(self, code, data=b""):
        return _run(sys.executable, ("-I", "-B", "-S", "-c", code), data)

    def test_real_child_enforces_limits_and_has_narrow_environment(self):
        program = """
import os
import resource
import sys
for limit in (resource.RLIMIT_CPU, resource.RLIMIT_AS, resource.RLIMIT_FSIZE, resource.RLIMIT_CORE):
    print(*resource.getrlimit(limit))
print(sorted(os.environ.items()))
print(sys.stdin.buffer.read().hex())
try:
    bytearray(resource.getrlimit(resource.RLIMIT_AS)[1] + 1)
except MemoryError:
    print('allocation denied')
"""
        data = b"local sample\x00"
        response = self.run_child(program, data).decode("utf-8").splitlines()
        self.assertEqual(response, [f"{_CPU_SECONDS[0]} {_CPU_SECONDS[1]}", f"{_MEMORY_BYTES} {_MEMORY_BYTES}",
                                    f"{_TSV_BYTES} {_TSV_BYTES}", "0 0",
                                    "[('LC_ALL', 'C'), ('OMP_THREAD_LIMIT', '1')]", data.hex(), "allocation denied"])

    def test_wall_cpu_stdin_and_stdout_caps_discard_incomplete_evidence(self):
        with self.assertRaisesRegex(MediaProcessingError, "^input_byte_limit$"):
            self.run_child("raise AssertionError", b"x" * (_MAX_INPUT_BYTES + 1))
        with patch("safeguard.processing_ocr._WALL_SECONDS", 0.25), \
                self.assertRaisesRegex(MediaProcessingError, "^ocr_timeout$"):
            self.run_child("import time; time.sleep(60)")
        with patch("safeguard.processing_ocr._CPU_SECONDS", (1, 2)), \
                self.assertRaisesRegex(MediaProcessingError, "^ocr_cpu_limit$"):
            self.run_child("while True: pass")
        with self.assertRaisesRegex(MediaProcessingError, "^ocr_output_limit$"):
            self.run_child("import os, signal; signal.signal(signal.SIGXFSZ, signal.SIG_DFL); "
                           f"os.write(1, b'x' * {_TSV_BYTES + 1}); os.write(1, b'x')")

    @unittest.skipUnless(find_spec("PIL"), "optional Pillow backend")
    def test_image_pixels_and_exif_are_decoded_in_worker_with_source_region_mapping(self):
        from PIL import Image

        output = BytesIO()
        with Image.new("RGB", (80, 40), "white") as image:
            exif = image.getexif()
            exif[274] = 6
            image.save(output, format="JPEG", exif=exif)
        info, rgb = _read_image(output.getvalue())
        self.assertEqual((info["width"], info["height"], rgb), (40, 80, b"\xff" * (40 * 80 * 3)))
        self.assertEqual(_source_region(info, (5, 10, 15, 50)), (10, 25, 50, 35))
        with self.assertRaisesRegex(MediaProcessingError, "^image_unreadable$"):
            _read_image(_PNG + b"damaged")


class OcrFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.processors = ocr_processors()
        if not cls.processors[0].available:
            raise unittest.SkipTest("Optional Pixi Tesseract and trained data")
        if fixture_font() is None:
            raise unittest.SkipTest("Optional Pixi DejaVu Sans fixture font")
        cls.registry = default_processors(trusted_fixtures=True, additional=cls.processors)

    def test_bilingual_image_ocr_preserves_text_and_distinct_region_coordinates(self):
        for kind, format, expected in (("image", "PNG", ENGLISH), ("file", "JPEG", VIETNAMESE)):
            with self.subTest(format=format):
                result = self.registry.execute("image-ocr", ProcessingInput(kind, image_fixture(expected, format=format)))
                self.assertEqual((result.status, result.code), ("ok", "ocr_extracted"))
                self.assertEqual(tuple(segment.value for segment in result.segments), expected)
                for index, segment in enumerate(result.segments):
                    self.assertEqual((segment.kind, segment.location.kind), ("ocr_text", "image_region"))
                    left, top, right, bottom = segment.location.region
                    self.assertTrue(0 <= left < right <= CANVAS[0])
                    self.assertTrue(32 + 65 * index <= top < bottom < 95 + 65 * index)

    def test_scanned_pdf_uses_selected_raster_and_digital_pdf_uses_its_text_layer(self):
        if not self.processors[1].available:
            self.skipTest("Optional Pixi PDFium and Pillow rasterizer")
        scan = scanned_fixture()
        self.assertEqual(self.registry.execute("pdf-text", ProcessingInput("file", scan)).code, "pdf_text_layer_empty")
        for page, expected in ((1, ENGLISH), (2, VIETNAMESE)):
            selected = self.registry.execute("pdf-ocr", ProcessingInput("file", scan, page=page))
            self.assertEqual((selected.status, selected.code), ("ok", "ocr_extracted"))
            self.assertEqual(tuple(segment.value for segment in selected.segments), expected)
            page_text = "\n".join(expected)
            for segment in selected.segments:
                location = segment.location
                self.assertEqual((location.kind, location.page), ("page", page))
                self.assertEqual(page_text[location.start:location.end], segment.value)
        self.assertEqual(self.registry.execute("pdf-ocr", ProcessingInput("file", scan, page=3)).code,
                         "page_out_of_range")
        digital = self.registry.execute("pdf-text", ProcessingInput("file", _document(DIGITAL)))
        self.assertEqual((digital.code, digital.segments[0].value), ("pdf_text_layer_only", DIGITAL))

    def test_blank_images_and_corrupt_inputs_do_not_create_evidence(self):
        blank = self.registry.execute("image-ocr", ProcessingInput("image", image_fixture(())))
        bad = self.registry.execute("image-ocr", ProcessingInput("image", _PNG + b"damaged"))
        self.assertEqual((blank.status, blank.code, blank.segments), ("empty", "ocr_no_text", ()))
        self.assertEqual((bad.status, bad.code, bad.segments), ("failed", "image_unreadable", ()))

    def test_service_selects_and_rereads_exact_scan_page_after_restart(self):
        if not self.processors[1].available:
            self.skipTest("Optional Pixi PDFium and Pillow rasterizer")
        test = self
        requests = []
        read_calls = []
        execute = self.registry.execute

        def trace_read(processor, source, **options):
            read_calls.append((processor, source.page))
            return execute(processor, source, **options)

        class PageDecisions(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                requests.append((batch, tuple(read_calls)))
                result = super().evaluate(batch, timeout=timeout)

                def choose(question, selected):
                    options = batch.questions[question].criteria
                    result.answers[question] = ChoiceAnswer(
                        selected, 1, {option: float(option == selected) for option in options}
                    )

                if "route" not in batch.questions:
                    return result
                choose("route", "none")
                if len(requests) == 1:
                    target, = (row for row in batch.state["available_processing"]
                               if row.get("kind") == "file")
                    readers = target["processors"]
                    test.assertEqual({target["pages"][key] for key in readers if readers[key] == "pdf-ocr"}, {1, 2})
                    page_two, = (key for key, page in target["pages"].items()
                                 if page == 2 and readers[key] == "pdf-ocr")
                    reader_question = f"processor-{target['candidate']}"
                    test.assertIn("Page 2", batch.questions[reader_question].criteria[page_two])
                    choose("route", target["candidate"])
                    choose(reader_question, page_two)
                return result

        selected_text = "fixture payment request HD-7302"
        scan = scanned_fixture((selected_text, *VIETNAMESE[1:]))
        document = _request("scan", parts=[
            {"id": "body", "kind": "text", "text": "Xem trang 2."},
            {"id": "receipt", "kind": "file", "label": "Quoted label page 9",
             "data_base64": b64encode(scan).decode()},
        ])
        with TemporaryDirectory() as folder, patch.object(self.registry, "execute", side_effect=trace_read):
            path = Path(folder) / "conversations.sqlite"
            with closing(SQLiteConversationStore(path)) as store, open_service(
                store, PageDecisions(), workers=0, cursor_key=_KEY, processors=self.registry,
                limits=AgentLimits(max_processors=1, process_current_attachments=False),
            ) as runtime:
                router = IntegrationRouter(runtime.service, lambda auth: _PRINCIPAL if auth == _AUTH else None)
                status, receipt = _route(router, "POST", "events", document)
                self.assertEqual(status, 202)
                job = runtime.worker.process_one()
                self.assertIsNotNone(job)
                assessment = store.job_status(job.scope, job.id).assessment
                claim, = assessment.claims
                ref, = claim.refs
                self.assertEqual((ref.message_id, ref.revision, ref.part_id), ("scan", 1, "receipt"))
                self.assertTrue(ref.locator.startswith("pdf-ocr:page:2:"))
                self.assertEqual({entry.value for entry in assessment.evidence}, {selected_text, *VIETNAMESE[1:]})
                self.assertEqual(read_calls, [("pdf-ocr", 2)])
                self.assertEqual(requests[1][1], (("pdf-ocr", 2),))
                self.assertEqual(router.dispatch("GET", receipt["status_path"], _AUTH)[0], 200)
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], ["created"])
                self.assertEqual(_route(router, "POST", "events", _request("ack", "I see."))[0], 202)
                self.assertIsNotNone(runtime.worker.process_one())

            requests_before_restart = len(requests)
            read_calls.clear()
            with closing(SQLiteConversationStore(path)) as store, open_service(
                store, PageDecisions(), workers=0, cursor_key=_KEY, processors=self.registry,
                limits=AgentLimits(max_processors=1, process_current_attachments=False),
            ) as runtime:
                router = IntegrationRouter(runtime.service, lambda auth: _PRINCIPAL if auth == _AUTH else None)
                correction = _request("fix", "fixture correction confirmed for HD-7302", actor="moderator")
                self.assertEqual(_route(router, "POST", "events", correction)[0], 202)
                job = runtime.worker.process_one()
                self.assertIsNotNone(job)
                assessment = store.job_status(job.scope, job.id).assessment
                self.assertIn(ref, {entry.ref for entry in assessment.evidence})
                self.assertEqual({entry.value for entry in assessment.evidence}, {selected_text, *VIETNAMESE[1:]})
                self.assertTrue(all(item.ref.locator.startswith("pdf-ocr:page:2:") for item in assessment.evidence))
                first_after_restart, prior_reads = requests[requests_before_restart]
                self.assertIn("prior-0", first_after_restart.state)
                self.assertEqual(prior_reads, (("pdf-ocr", 2),))
                self.assertEqual(read_calls, [("pdf-ocr", 2)])
                _, feed = _route(router, "GET", "warning-events")
                self.assertEqual([change["action"] for change in feed["changes"]], ["created", "retracted"])

        self.assertNotIn(selected_text, repr(requests[0][0].state["evidence"]))
        self.assertFalse(any(ENGLISH[1] in repr(batch.state["evidence"]) for batch, _ in requests))

    def test_selected_nonexistent_page_keeps_assessment_inconclusive(self):
        if not self.processors[1].available:
            self.skipTest("Optional Pixi PDFium and Pillow rasterizer")

        class PageThree(FixtureDecisions):
            def evaluate(self, batch, *, timeout):
                result = super().evaluate(batch, timeout=timeout)
                for row in batch.state.get("available_processing", ()):
                    for candidate, page in row.get("pages", {}).items():
                        if page == 3 and row["processors"][candidate] == "pdf-ocr":
                            for question, choice in (("route", row["candidate"]),
                                                     (f"processor-{row['candidate']}", candidate)):
                                result.answers[question] = ChoiceAnswer(choice, 1, {
                                    option: float(option == choice) for option in batch.questions[question].criteria
                                })
                return result

        with TemporaryDirectory() as folder, closing(SQLiteConversationStore(Path(folder) / "state")) as store:
            with open_service(store, PageThree(), workers=0, cursor_key=_KEY, processors=self.registry,
                              limits=AgentLimits(max_processors=1)) as runtime:
                router = IntegrationRouter(runtime.service, lambda auth: _PRINCIPAL if auth == _AUTH else None)
                event = _request("short-scan", parts=[
                    {"id": "body", "kind": "text", "text": "See page 3 for the receipt."},
                    {"id": "receipt", "kind": "file", "data_base64": b64encode(scanned_fixture()).decode()},
                ])
                self.assertEqual(_route(router, "POST", "events", event)[0], 202)
                job = runtime.worker.process_one()
                assessment = store.job_status(job.scope, job.id).assessment
                self.assertEqual((assessment.status, assessment.code), ("inconclusive", "unresolved_evidence"))
                self.assertIn("pdf-ocr:unsupported:page_out_of_range", assessment.coverage)
                self.assertEqual(assessment.evidence, ())
                self.assertEqual(_route(router, "GET", "warning-events")[1]["changes"], ())


if __name__ == "__main__":
    unittest.main()
