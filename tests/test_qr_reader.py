"""Exercise QR source binding with an authored image and an offline decoder stand-in."""

from binascii import crc_hqx
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

from safeguard.demo import demo_limits
from safeguard.detection.tools.evidence import ReaderInput, ReaderRejection
from safeguard.detection.tools.qr import QrReader, _scan
from safeguard.detection.tools.qr_payload import interpret_qr_payload
from safeguard.partner.rooms import DemoRooms
from test_agent_controller import SETTINGS, ScriptedClient, calls, envelope
from test_native_media import toy_media
from test_partner import ACCESS, CONVERSATION, event
from test_warning import assessment


PNG = toy_media()[0][2]


def _field(tag, value):
    return f"{tag}{len(value):02d}{value}"


def _transfer(*, service="QRIBFTTA", identifier="001-LAB", amount="120000.", extra="", id_fields=None):
    beneficiary = id_fields if id_fields is not None else _field("00", "000000") + _field("01", identifier)
    template = _field("00", "A000000727") + _field("01", beneficiary) + _field("02", service)
    payload = ("000201010212" + _field("38", template) + "5303704"
               + ("" if amount is None else _field("54", amount)) + "5802VN" + extra + "6304")
    return payload + f"{crc_hqx(payload.encode('utf-8'), 0xFFFF):04X}"


class QrPayloadTests(unittest.TestCase):
    def test_transfer_fields_preserve_leading_zero_and_report_absent_amount(self):
        text = _transfer(extra=_field("64", _field("01", "Lớp thử")))
        self.assertEqual(interpret_qr_payload(text), {
            "kind": "vietqr_transfer", "status": "parsed", "recipient_kind": "account", "bank_bin": "000000",
            "recipient_identifier": "001-LAB", "currency": "VND", "amount": "120000"})
        card = interpret_qr_payload(_transfer(service="QRIBFTTC", identifier="000OFFLINE", amount=None))
        self.assertEqual((card["recipient_kind"], card["amount"]), ("card", None))

    def test_transfer_does_not_issue_fields_for_bad_crc_or_ambiguous_tlv(self):
        good = _transfer()
        altered = good[:-1] + ("0" if good[-1] != "0" else "1")
        self.assertEqual(interpret_qr_payload(altered), {"kind": "vietqr_transfer", "status": "checksum_mismatch"})
        for bad in (_transfer(extra=_field("54", "400000")), _transfer(service="QRPUSH"), good[:-2]):
            self.assertIsNone(interpret_qr_payload(bad))
        for bad in (_transfer(amount="0"), _transfer(amount="50 000"),
                    _transfer(id_fields="0006000000011001"), _transfer(identifier="A" * 20),
                    _transfer(identifier="khác"), _transfer(identifier="\U0001F512")):
            self.assertEqual(interpret_qr_payload(bad), {"kind": "vietqr_transfer", "status": "invalid_fields"})

    def test_napas_published_dynamic_transfer_sample(self):
        # NAPAS QR Switching v1.5.2 section 6.3.3, kept local for a checksum cross-check.
        published = ("00020101021238570010A0000007270127000697040301130011012345678"
                     "0208QRIBFTTA530370454061800005802VN62340107NPS68690819thanh toan don hang63042E2E")
        result = interpret_qr_payload(published)
        self.assertEqual((result["status"], result["bank_bin"], result["amount"]), ("parsed", "970403", "180000"))

    def test_http_authority_identifies_destination_and_abstains_on_ambiguous_forms(self):
        self.assertEqual(interpret_qr_payload("HTTPS://notice.example@PAYEE.example:443/tai-khoan"), {
            "kind": "web_url", "scheme": "https", "host": "payee.example", "has_userinfo": True, "port": 443})
        self.assertEqual(interpret_qr_payload("http://[2001:db8::1]/")['host'], "2001:db8::1")
        for bad in ("https://notice.example\\@payee.example/x", "https://n%2Eexample/", "https://0x7f000001/",
                    "https://route\t.example/", "https://.example/", "https://notice.example:99999/",
                    "ftp://example.test/", "https://mạng.example/"):
            self.assertIsNone(interpret_qr_payload(bad), bad)


class QrReaderTests(unittest.TestCase):
    def test_reader_validates_actual_format_and_size_before_decoder(self):
        with patch("safeguard.detection.tools.qr._scan") as decode:
            with self.assertRaisesRegex(ReaderRejection, "^unsupported_image_format$"):
                QrReader()(ReaderInput("file", b"ordinary text", "receipt.png", None))
            with self.assertRaisesRegex(ReaderRejection, "^input_byte_limit$"):
                QrReader(max_input_bytes=len(PNG) - 1)(ReaderInput("file", PNG, None, None))
            decode.assert_not_called()

    def test_reader_preserves_text_and_binary_payloads_and_reports_empty(self):
        reader = QrReader()
        original = ReaderInput("file", PNG, "declared.txt", "text/plain")
        with patch("safeguard.detection.tools.qr._scan", return_value=(b"workshop", b"\xff")) as scan:
            segments = reader(original).segments
            scan.assert_called_once_with(PNG, reader.max_pixels, reader.max_codes)
        self.assertEqual([json.loads(item.text) for item in segments],
                         [{"encoding": "utf-8", "payload": "workshop"}, {"encoding": "base64", "payload": "/w=="}])
        with patch("safeguard.detection.tools.qr._scan", return_value=()):
            self.assertEqual(reader(original).segments, ())

    def test_interpretation_keeps_raw_text_and_uses_distinct_reader_identity(self):
        payload = _transfer()
        original = ReaderInput("image", PNG, "invoice.png", None)
        enhanced, raw = QrReader(), QrReader(interpret_payloads=False)
        with patch("safeguard.detection.tools.qr._scan", return_value=(payload.encode("utf-8"),)):
            rich, baseline = (json.loads(reader(original).segments[0].text) for reader in (enhanced, raw))
        self.assertEqual(rich.pop("interpretation"), interpret_qr_payload(payload))
        self.assertEqual(rich, baseline)
        self.assertNotEqual(enhanced.spec, raw.spec)

    def test_backend_checks_pixels_before_pixel_decode(self):
        opened = MagicMock()
        image = opened.__enter__.return_value
        image.size = (8, 8)
        pil = SimpleNamespace(Image=SimpleNamespace(open=lambda data, formats: opened,
                              DecompressionBombError=type("DecompressionBombError", (Exception,), {})))
        zxing = SimpleNamespace(BarcodeFormat=SimpleNamespace(QRCode="qr"), read_barcodes=MagicMock())
        with patch.dict("sys.modules", {"PIL": pil, "zxingcpp": zxing}):
            with self.assertRaisesRegex(ReaderRejection, "^image_pixel_limit$"):
                _scan(PNG, 63, 4)
        image.convert.assert_not_called()
        zxing.read_barcodes.assert_not_called()

    def test_missing_optional_dependency_is_reported_as_unavailable(self):
        with patch.dict("sys.modules", {"zxingcpp": None}):
            with self.assertRaisesRegex(ReaderRejection, "^decoder_unavailable$"):
                QrReader()(ReaderInput("file", PNG, None, None))


class QrToolTests(unittest.IsolatedAsyncioTestCase):
    async def test_demo_reads_earlier_attachment_with_bound_provenance(self):
        reference = {"observation_number": 1, "part_index": 1}

        def finish(binding, request):
            self.assertIn(b"workshop-qr", binding.trace_json)
            self.assertIn(b"source_ref", binding.trace_json)
            self.assertEqual(binding.media, ())
            return envelope(request, assessment("no_scam_evidence", 2))

        client = ScriptedClient([assessment("no_scam_evidence", 1),
                                 calls(("read-older-qr", "read-qr", reference)), finish])
        with TemporaryDirectory() as directory:
            room = DemoRooms(root=Path(directory), context=ACCESS, limits=demo_limits(),
                             client=client, settings=SETTINGS, text_file_bytes=8192, qr_reader=QrReader())
            await room.submit(ACCESS, CONVERSATION, event(1, data=PNG, filename="attachment.bin"))
            with patch("safeguard.detection.tools.qr._scan", return_value=(b"workshop-qr",)) as scan:
                reply = await room.submit(ACCESS, CONVERSATION, event(2))
            scan.assert_called_once_with(PNG, room.qr_reader.max_pixels, room.qr_reader.max_codes)
            self.assertEqual(reply.warning.reason, "no_scam_evidence")
