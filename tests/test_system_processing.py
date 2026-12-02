"""Exercise the registered readers with authored byte fixtures."""

from binascii import crc_hqx
from importlib.util import find_spec
from io import BytesIO
import json
from math import nan
import struct
import sys
import unittest
from unittest.mock import patch
import wave

from safeguard.processing import (
    ProcessingArtifact, ProcessingCandidate, ProcessingInput, ProcessingLocation, ProcessingResult,
    ProcessingSegment, Processor, default_processors,
)
from test_pdf_reader import _document


def _box(name, payload):
    return struct.pack(">I4s", len(payload) + 8, name) + payload


def _mp4_fixture():
    ftyp = _box(b"ftyp", b"isom\x00\x00\x00\x01mp42")
    mvhd = _box(b"mvhd", bytes(12) + struct.pack(">II", 1000, 1250) + bytes(80))
    handlers = (_box(b"hdlr", bytes(8) + kind + bytes(12)) for kind in (b"vide", b"soun"))
    tracks = b"".join(_box(b"trak", _box(b"mdia", handler)) for handler in handlers)
    return ftyp + _box(b"moov", mvhd + tracks) + _box(b"mdat", b"")


def _wav_fixture():
    out = BytesIO()
    with wave.open(out, "wb") as stream:
        stream.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
        stream.writeframes(bytes(320))
    return out.getvalue()


def _scanned_pdf():
    drawing = b"q 60 0 0 80 0 0 cm /Scan Do Q"
    objects = (
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 60 80] /Contents 4 0 R "
        b"/Resources << /XObject << /Scan 5 0 R >> >> >>",
        f"<< /Length {len(drawing)} >>\nstream\n".encode() + drawing + b"\nendstream",
        b"<< /Type /XObject /Subtype /Image /Width 1 /Height 1 /ColorSpace /DeviceGray "
        b"/BitsPerComponent 8 /Length 1 >>\nstream\n\x00\nendstream",
    )
    output = bytearray(b"%PDF-1.4\n")
    offsets = []
    for index, obj in enumerate(objects, 1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(output)
    output.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets:
        output.extend(f"{offset:010d} 00000 n \n".encode())
    output.extend(f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(output)


def _vietqr():
    def tlv(tag, value):
        return f"{tag}{len(value):02d}{value}"

    recipient = tlv("00", "000000") + tlv("01", "001-LAB")
    account = tlv("00", "A000000727") + tlv("01", recipient) + tlv("02", "QRIBFTTA")
    payload = "000201010212" + tlv("38", account) + "530370454061200005802VN6304"
    return payload + f"{crc_hqx(payload.encode(), 0xFFFF):04X}"


def _qr_png(payload):
    from PIL import Image
    import zxingcpp

    qr = zxingcpp.create_barcode(payload, zxingcpp.BarcodeFormat.QRCode)
    output = BytesIO()
    with Image.fromarray(zxingcpp.write_barcode_to_image(qr, scale=3)) as image:
        image.save(output, format="PNG")
    return output.getvalue()


class ProcessingRegistryTests(unittest.TestCase):
    def test_text_spans_preserve_original_tokens_and_amount_ambiguity(self):
        text = "Mã giao dịch: 001-TEST\r\n120.000 VNĐ, 5,50 USD"
        source = ProcessingInput("text", text.encode())
        registry = default_processors()
        self.assertEqual([item.processor_id for item in registry.eligible(source)], ["text"])
        result = registry.execute("text", source)
        self.assertEqual(result.status, "ok")
        raw, reference, vnd, usd = result.segments
        self.assertEqual(raw.value, text)
        self.assertEqual(reference.value["reference"], "001-TEST")
        self.assertEqual((vnd.value["raw_currency"], vnd.value["normalized_amount"]), ("VNĐ", "120000"))
        self.assertEqual((usd.value["status"], usd.value["normalized_amount"]), ("ambiguous", None))
        self.assertEqual([text[item.location.start:item.location.end] for item in (reference, vnd, usd)],
                         ["Mã giao dịch: 001-TEST", "120.000 VNĐ", "5,50 USD"])

    def test_known_json_csv_schema_and_plain_fallback(self):
        registry = default_processors()
        cases = (
            (b'{"reference":"001","amount":"24.99","currency":"USD"}', "json", "24.99"),
            (b'reference,amount,currency\r\n001,"21.000",VND\r\n', "csv", "21000"),
        )
        for source, channel, amount in cases:
            with self.subTest(channel=channel):
                result = registry.execute("text", ProcessingInput("file", source))
                record = result.segments[1]
                self.assertEqual(record.kind, "payment_fields")
                self.assertEqual((record.value["channel"], record.value["reference"], record.value["normalized_amount"]),
                                 (channel, "001", amount))
                self.assertEqual(result.segments[0].value, source.decode())
        for source in (b'{"amount":"1","amount":"2","currency":"VND","reference":"001"}',
                       b'other,header\nplain,fields\n'):
            result = registry.execute("text", ProcessingInput("file", source))
            self.assertEqual(tuple(item.kind for item in result.segments), ("text",))

    def test_strict_bytes_and_operation_deny_paths(self):
        registry = default_processors()
        for content, status, code in ((bytes([255]), "unsupported", "unsupported_encoding"),
                                      (b"a\0", "unsupported", "nul_content"),
                                      (b"x" * (32 * 1024 + 1), "limited", "input_byte_limit"),
                                      (b"x" * (16 * 1024 + 1), "limited", "text_limit")):
            with self.subTest(code=code):
                result = registry.execute("text", ProcessingInput("file", content))
                self.assertEqual((result.status, result.code), (status, code))
        self.assertEqual(registry.eligible(ProcessingInput("file", b"PK\x03\x04fake")), ())
        self.assertEqual(registry.coverage_gaps(ProcessingInput("video", b"unknown"))[0].code, "unsupported_format")
        with self.assertRaisesRegex(ValueError, "invalid_processing_input"):
            ProcessingInput("file", "/path/to/original")

    def test_url_authority_uses_strict_parser_without_retaining_sensitive_userinfo(self):
        source = ProcessingInput("text", b"Link: HTTPS://name:secret@XN--XYZ.example.:443/a?b=c "
                                        b"or https://a%2eexample/b")
        registry = default_processors()
        result = registry.execute("url", source)
        self.assertEqual((result.status, result.code), ("partial", "some_urls_unsupported"))
        url = result.segments[0]
        self.assertEqual(url.value, {"kind": "web_url", "scheme": "https", "host": "xn--xyz.example.", "port": 443,
            "has_userinfo": True, "host_kind": "dns_name", "has_trailing_dot": True, "has_punycode_label": True})
        self.assertNotIn("secret", json.dumps(url.value))
        self.assertEqual(source.data[url.location.start:url.location.end], b"HTTPS://name:secret@XN--XYZ.example.:443/a?b=c")
        for link in (b"http://0x7f000001/", b"https://host.example\\@other.example", "https://mạng.example".encode()):
            self.assertEqual(registry.execute("url", ProcessingInput("url", link)).code, "unsupported_url_syntax")
        result = registry.execute("url", ProcessingInput("url", b"http://[2001:db8::1]/"))
        self.assertEqual(result.segments[0].value["host_kind"], "ipv6")

    def test_native_work_fails_closed_and_kinds_are_rechecked(self):
        registry = default_processors()
        photo = ProcessingInput("file", b"\x89PNG\r\n\x1a\nheader")
        with patch("safeguard.processing.normalize_image") as normalize, patch("safeguard.processing._QR_READER") as qr:
            self.assertEqual(registry.eligible(photo), ())
            self.assertEqual(registry.execute("image-normalize", photo).code, "decoder_isolation_unverified")
            self.assertEqual(registry.execute("qr", photo).code, "decoder_isolation_unverified")
            normalize.assert_not_called()
            qr.assert_not_called()
        with patch("safeguard.processing._PDF_READER") as reader, patch("safeguard.processing.render_pdf_page") as preview:
            pdf = ProcessingInput("file", _document("Authored"))
            self.assertEqual(registry.execute("pdf-text", pdf).code, "decoder_isolation_unverified")
            self.assertEqual(registry.execute("pdf-page-render", pdf).code, "decoder_isolation_unverified")
            reader.assert_not_called()
            preview.assert_not_called()
        self.assertEqual(registry.execute("wav-metadata", photo).code, "processor_source_mismatch")
        self.assertIn(("image-ocr", "processor_unconfigured"),
                      [(item.processor_id, item.code) for item in registry.coverage_gaps(photo)])

    def test_optional_registration_and_result_validation(self):
        seen = []
        def extract(source):
            seen.append(source)
            return ProcessingResult("ok", "fixture_ocr", (
                ProcessingSegment("ocr_text", "TEST-001", ProcessingLocation("image_region", region=(0, 0, 1, 1))),
            ))
        extra = Processor(ProcessingCandidate("image-ocr", "1", "a" * 64, "bounded_decode"), frozenset({"image"}),
                          300, extract, frozenset({"image"}), requires_trusted_fixtures=False)
        source = ProcessingInput("image", b"\x89PNG\r\n\x1a\nfixture")
        self.assertEqual(default_processors(additional=(extra,)).execute("image-ocr", source).code,
                         "decoder_isolation_unverified")
        self.assertEqual(seen, [])
        registry = default_processors(trusted_fixtures=True, additional=(extra,))
        self.assertIn(extra.candidate, registry.eligible(source))
        self.assertNotIn("image-ocr", {item.processor_id for item in registry.coverage_gaps(source)})
        self.assertEqual(registry.execute("image-ocr", source).segments[0].value, "TEST-001")
        self.assertEqual(seen, [source])

        for bad in (ProcessingResult("ok", "test", (ProcessingSegment("invalid", nan),)),
                    ProcessingResult("ok", "test", artifacts=(ProcessingArtifact(1, 1, b"x", ProcessingLocation()),))):
            candidate = ProcessingCandidate("bad-fixture", "1", "b" * 64, "low")
            invalid = Processor(candidate, frozenset({"text"}), 32, lambda request: bad)
            invalid_registry = default_processors(trusted_fixtures=True, additional=(invalid,))
            self.assertEqual(invalid_registry.execute("bad-fixture", ProcessingInput("text", b"test")).code,
                             "invalid_processor_output")

    def test_wav_pcm_metadata_and_transcript_gap(self):
        registry = default_processors()
        data = _wav_fixture()
        source = ProcessingInput("audio", data)
        self.assertEqual([item.processor_id for item in registry.eligible(source)], ["wav-metadata"])
        result = registry.execute("wav-metadata", source)
        self.assertEqual((result.status, result.code), ("partial", "pcm_metadata_only"))
        self.assertEqual(result.segments[0].value, {"sample_format": "pcm_integer", "channels": 1,
            "sample_rate_hz": 8000, "sample_bits": 16, "sample_frames": 160, "duration_ms": 20})
        self.assertEqual(registry.coverage_gaps(source)[0].processor_id, "voice-transcript")
        self.assertEqual(registry.execute("wav-metadata", ProcessingInput("audio", data[:-1])).code, "wav_unreadable")

    def test_mp4_metadata_and_bounded_box_validation(self):
        registry = default_processors()
        data = _mp4_fixture()
        source = ProcessingInput("video", data)
        self.assertEqual([item.processor_id for item in registry.eligible(source)], ["mp4-metadata"])
        result = registry.execute("mp4-metadata", source)
        self.assertEqual((result.status, result.code), ("partial", "container_metadata_only"))
        self.assertEqual(result.segments[0].value["declared_track_kinds"], ["video", "audio"])
        self.assertEqual(result.segments[0].value["declared_duration_ms"], 1250)
        self.assertEqual({item.processor_id for item in registry.coverage_gaps(source)}, {"video-frames", "video-transcript"})
        for suffix, code in ((struct.pack(">I4s", 900, b"free"), "mp4_unreadable"),
                             (_box(b"free", b"") * 256, "mp4_box_limit")):
            broken = registry.execute("mp4-metadata", ProcessingInput("file", data + suffix))
            self.assertEqual(broken.code, code)


class TrustedFixtureProcessingTests(unittest.TestCase):
    def setUp(self):
        self.registry = default_processors(trusted_fixtures=True)

    @unittest.skipUnless(find_spec("PIL") and find_spec("zxingcpp"), "optional Pillow/ZXing backend")
    def test_real_qr_decode_preserves_valid_vietqr_fields_and_invalid_checksum(self):
        text = _vietqr()
        invalid = text[:-1] + ("F" if text[-1] != "F" else "0")
        for payload, status in ((text, "parsed"), (invalid, "checksum_mismatch")):
            with self.subTest(status=status):
                result = self.registry.execute("qr", ProcessingInput("image", _qr_png(payload)))
                self.assertEqual(result.status, "ok")
                self.assertEqual(result.segments[0].value["payload"], payload)
                interpreted = result.segments[0].value["interpretation"]
                self.assertEqual(interpreted["status"], status)
                if status == "parsed":
                    self.assertEqual((interpreted["recipient_identifier"], interpreted["amount"]), ("001-LAB", "120000"))
                else:
                    self.assertNotIn("recipient_identifier", interpreted)

    @unittest.skipUnless(find_spec("PIL"), "optional Pillow backend")
    def test_normalized_rgb_applies_exif_and_mattes_transparent_pixels(self):
        from PIL import Image

        photo, transparent = BytesIO(), BytesIO()
        with Image.new("RGB", (4, 2), "blue") as image:
            exif = image.getexif()
            exif[274] = 6
            image.save(photo, format="JPEG", exif=exif)
        with Image.new("RGBA", (1025, 1), (255, 0, 0, 0)) as image:
            image.save(transparent, format="PNG")
        image = self.registry.execute("image-normalize", ProcessingInput("image", photo.getvalue()))
        self.assertEqual(image.status, "ok")
        artifact = image.artifacts[0]
        self.assertEqual((artifact.width, artifact.height, len(artifact.rgb)), (2, 4, 24))
        self.assertEqual(artifact.location.region, (0, 0, 4, 2))
        self.assertEqual(image.segments[0].value["orientation"], 6)
        image = self.registry.execute("image-normalize", ProcessingInput("file", transparent.getvalue()))
        artifact = image.artifacts[0]
        self.assertEqual((artifact.width, artifact.height), (1024, 1))
        self.assertEqual(artifact.rgb, b"\xff" * 3072)

    @unittest.skipUnless(sys.platform == "linux" and find_spec("pypdfium2") and find_spec("PIL"),
                         "optional Linux PDFium and Pillow backends")
    def test_text_layer_page_spans_and_actual_scan_raster(self):
        document = ProcessingInput("file", _document("First", None, "Page three"))
        text = self.registry.execute("pdf-text", document)
        self.assertEqual((text.status, text.code), ("partial", "pdf_text_layer_only"))
        self.assertEqual([(item.location.page, item.location.end, item.value) for item in text.segments],
                         [(1, 5, "First"), (3, 10, "Page three")])
        receipt = ProcessingInput("file", _document("First", "Amount 120.000 VND"))
        amount = self.registry.execute("pdf-text", receipt).segments[2]
        self.assertEqual((amount.kind, amount.location.page, amount.location.start, amount.location.end,
                          amount.value["normalized_amount"]), ("amount", 2, 7, 18, "120000"))
        scan = ProcessingInput("file", _scanned_pdf())
        self.assertEqual(self.registry.execute("pdf-text", scan).code, "pdf_text_layer_empty")
        image = self.registry.execute("pdf-page-render", scan)
        self.assertEqual(image.code, "pdf_page_rendered")
        artifact = image.artifacts[0]
        self.assertEqual((artifact.location.page, artifact.width, artifact.height), (1, 120, 160))
        self.assertEqual(artifact.rgb, bytes(3 * 120 * 160))
        selected = self.registry.execute("pdf-page-render", ProcessingInput("file", document.data, page=3))
        self.assertEqual(selected.artifacts[0].location.page, 3)
        self.assertEqual(selected.segments[0].value["page_count"], 3)
        missing = self.registry.execute("pdf-page-render", ProcessingInput("file", document.data, page=4))
        self.assertEqual(missing.code, "page_out_of_range")


if __name__ == "__main__":
    unittest.main()
