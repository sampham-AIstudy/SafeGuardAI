"""Isolated native processing and its fail-closed result boundary."""

from dataclasses import replace
from io import BytesIO
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import unittest
from unittest.mock import Mock, patch
from uuid import uuid4

from safeguard._processing_media import MediaProcessingError

from safeguard.processing import ProcessingInput, ProcessingResult, ProcessorRegistry, default_processors, media_recipes
from safeguard.processing_isolation import BubblewrapDecoder, isolated_media_processors, _unpack
from safeguard.service.__main__ import run


class IsolationContracts(unittest.TestCase):
    def test_native_recipe_requires_the_registered_runner(self):
        recipe = next(item for item in media_recipes() if item.candidate.processor_id == "image-ocr")
        render = Mock(side_effect=AssertionError("in-process decoding is not allowed"))
        recipe = replace(recipe, extract=render, available=True)
        source = ProcessingInput("image", b"\x89PNG\r\n\x1a\n")
        registry = ProcessorRegistry((recipe,))
        self.assertEqual(registry.execute("image-ocr", source).code, "decoder_isolation_unverified")
        decoder = Mock()
        decoder.supports.return_value = True
        decoder.execute.return_value = ProcessingResult("unavailable", "isolated_worker_failed")
        registry = ProcessorRegistry((recipe,), decoder=decoder)
        self.assertEqual(registry.execute("image-ocr", source).code, "isolated_worker_failed")
        decoder.execute.assert_called_once_with(recipe.candidate, source, timeout=None)
        decoder.reset_mock()
        expired = registry.execute("image-ocr", source, deadline=monotonic() - 1)
        self.assertEqual((expired.status, expired.code), ("limited", "processing_deadline"))
        decoder.execute.assert_not_called()
        render.assert_not_called()

    def test_worker_frame_rejects_register_identity_substitution_and_extra_pixels(self):
        metadata = {"configuration": "a" * 64, "status": "empty", "code": "no_text",
                    "segments": [], "artifact": None}
        def encode(value):
            header = json.dumps(value).encode()
            return len(header).to_bytes(4, "big") + header

        frame = encode(metadata)
        self.assertEqual(_unpack(frame, metadata["configuration"], "image-ocr"),
                         ProcessingResult("empty", "no_text"))
        location = {"kind": "image_region", "region": [0, 0, 1, 1], "page": None, "start": None, "end": None}
        unexpected = encode(metadata | {"segments": [{"kind": "image_geometry", "value": 1,
                                                     "location": location}]})
        oversized = encode(metadata | {"segments": [{"kind": "ocr_text", "value": [None] * 4096,
                                                     "location": location}]})
        for invalid_frame, digest in ((frame, "b" * 64), (frame + b"x", "a" * 64), (frame[:-1], "a" * 64),
                                      (unexpected, "a" * 64), (oversized, "a" * 64)):
            with self.assertRaises(ValueError):
                _unpack(invalid_frame, digest, "image-ocr")

    def test_cli_rejects_state_visible_inside_decoder_mounts(self):
        mounted = Path(sys.prefix).resolve()
        with self.assertRaisesRegex(ValueError, "^private_path_visible_to_decoder$"):
            run(mounted / "synthetic-state", 0, isolated_media=True)
        with TemporaryDirectory() as directory:
            state = Path(directory)
            (state / "conversation-db").symlink_to(mounted, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "^private_path_visible_to_decoder$"):
                run(state, 0, isolated_media=True)

    def test_missing_bubblewrap_keeps_pure_processing_available(self):
        with patch("safeguard.processing_isolation._BWRAP", Path("/no-such-bwrap")):
            decoder = BubblewrapDecoder()
            self.assertFalse(decoder.supports("image-ocr"))
            registry = default_processors(additional=media_recipes(), decoder=decoder)
            self.assertEqual(registry.execute("text", ProcessingInput("file", b"Reference: TEST123")).status, "ok")


@unittest.skipUnless(os.getenv("SAFEGUARD_TEST_ISOLATION") == "1", "requires enabled Linux namespaces and Pixi media")
class ActualIsolatedDecoder(unittest.TestCase):
    def test_image_ocr_and_rgb_round_trip_in_real_namespaces(self):
        from PIL import Image, ImageDraw, ImageFont

        image = Image.new("RGB", (800, 155), "white")
        font = ImageFont.truetype(Path(sys.prefix) / "fonts" / "DejaVuSans.ttf", 56)
        ImageDraw.Draw(image).text((28, 32), "CHECKOUT 71493", font=font, fill="black")
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        source = ProcessingInput("image", buffer.getvalue())
        registry = isolated_media_processors()
        ocr = registry.execute("image-ocr", source)
        self.assertEqual((ocr.status, ocr.code), ("ok", "ocr_extracted"))
        self.assertEqual([value.value for value in ocr.segments if value.kind == "ocr_text"], ["CHECKOUT 71493"])
        normalized = registry.execute("image-normalize", source)
        self.assertEqual((normalized.status, normalized.code), ("ok", "normalized_image"))
        artifact, = normalized.artifacts
        self.assertEqual(artifact.rgb, image.tobytes())

    def test_qr_pdf_and_audio_with_fixture_equivalence(self):
        from safeguard.processing import fixture_media_processors
        from test_system_ocr import scanned_fixture
        from test_system_processing import _qr_png, _vietqr, _wav_fixture

        pdf = scanned_fixture()
        sandbox = isolated_media_processors()
        direct = fixture_media_processors()
        for identifier, source in (
            ("qr", ProcessingInput("image", _qr_png(_vietqr()))),
            ("pdf-ocr", ProcessingInput("file", pdf, 2)),
            ("pdf-page-render", ProcessingInput("file", pdf, 2)),
            ("voice-audio", ProcessingInput("audio", _wav_fixture())),
        ):
            with self.subTest(processor=identifier):
                expected = direct.execute(identifier, source)
                self.assertIn(expected.status, ("partial", "ok"))
                self.assertEqual(sandbox.execute(identifier, source), expected)


@unittest.skipUnless(os.getenv("SAFEGUARD_TEST_MANAGED_MEDIA") == "1", "requires an authorized user systemd manager")
class ActualManagedDecoder(unittest.TestCase):
    def test_deadline_stops_the_owned_transient_unit(self):
        from safeguard.processing_cgroup import available, run_managed

        self.assertTrue(available())
        name = uuid4()
        helper = """
import json, os, subprocess, sys, time
from pathlib import Path
def birth(pid):
    fields = Path(f"/proc/{pid}/stat").read_text().rpartition(")")[2].split()
    return fields[19]
child = subprocess.Popen((sys.executable, "-I", "-B", "-S", "-c", "import time; time.sleep(30)"),
                         start_new_session=True)
Path(sys.argv[1]).write_text(json.dumps([[pid, birth(pid)] for pid in (os.getpid(), child.pid)]))
time.sleep(30)
"""
        with (TemporaryDirectory() as directory,
              patch("safeguard.processing_cgroup.uuid4", return_value=name)):
            ready = Path(directory) / "started"
            process = (sys.executable, "-I", "-B", "-S", "-c", helper, str(ready))
            before = monotonic()
            with self.assertRaises(MediaProcessingError) as refusal:
                run_managed(process, b"", 64, max_log=4096, timeout=1.5)
            self.assertIn(refusal.exception.code, ("av_timeout", "av_decode_failed"))
            self.assertLess(monotonic() - before, 5)
            members = json.loads(ready.read_text())
            self.assertEqual(len(members), 2)
            for pid, birth in members:
                try:
                    state = Path(f"/proc/{pid}/stat").read_text().rpartition(")")[2].split()
                except FileNotFoundError:
                    continue
                self.assertTrue(state[19] != birth or state[0] == "Z",
                                "owned service or descendant remains live after cleanup")


if __name__ == "__main__":
    unittest.main()
