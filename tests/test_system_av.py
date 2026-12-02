import os
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import signal
import struct
import sys
import unittest
from unittest.mock import patch
import wave

from safeguard._processing_media import MediaProcessingError
from safeguard.processing import ProcessingInput, ProcessingLocation, ProcessorRegistry
from safeguard.processing_av import _decode_audio, _find_ffmpeg, _run, av_processors


_RATE = 16_000
_SECOND = struct.pack("<8h", 0, 7071, 10000, 7071, 0, -7071, -10000, -7071) * (_RATE // 8)


def _wav(pcm: bytes, *, rate: int = _RATE, channels: int = 1) -> bytes:
    output = BytesIO()
    with wave.open(output, "wb") as audio:
        audio.setparams((channels, 2, rate, 0, "NONE", "not compressed"))
        audio.writeframes(pcm)
    return output.getvalue()


class AudioVideoBoundaryTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "linux", "Linux resource controls")
    def test_timeout_and_file_output_limits(self):
        quiet = (sys.executable, "-I", "-B", "-c")
        with (patch("safeguard.processing_av.os.killpg", wraps=os.killpg) as kill_group,
              self.assertRaisesRegex(MediaProcessingError, "^av_timeout$")):
            _run((*quiet, "import time; time.sleep(20)"), b"", 32, wall_seconds=0.2)
        kill_group.assert_called_once()
        pid, kill_signal = kill_group.call_args.args
        self.assertEqual(kill_signal, signal.SIGKILL)
        with self.assertRaises(ProcessLookupError):
            os.killpg(pid, 0)
        with self.assertRaisesRegex(MediaProcessingError, "^av_resource_limit$"):
            _run((*quiet, "import os; os.write(1, b'x' * 20000)"), b"", 32, max_log=64)
        with self.assertRaisesRegex(MediaProcessingError, "^av_resource_limit$"):
            _run((*quiet, "import os; os.write(2, b'x' * 1000)"), b"", 128, max_log=64)

    @unittest.skipUnless(sys.platform == "linux", "Linux resource controls")
    def test_child_observes_its_resource_limits_and_clean_environment(self):
        command = (sys.executable, "-I", "-B", "-c", """
import os, resource, sys
assert os.environ == {'LC_ALL': 'C'}
assert resource.getrlimit(resource.RLIMIT_AS) == (1 << 30, 1 << 30)
assert resource.getrlimit(resource.RLIMIT_CPU) == (3, 4)
assert resource.getrlimit(resource.RLIMIT_FSIZE) == (129, 129)
assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
assert sys.stdin.buffer.read() == b'fixture'
""")
        self.assertEqual(_run(command, b"fixture", 128, max_log=64), (b"", b""))

    def test_relative_executable_is_never_resolved_via_path(self):
        with patch.dict(os.environ, {"PATH": str(Path(sys.executable).parent)}):
            processors = av_processors(ffmpeg=Path("ffmpeg"))
        self.assertFalse(any(recipe.available for recipe in processors))
        source = ProcessingInput("audio", _wav(_SECOND))
        untrusted = ProcessorRegistry(processors)
        trusted = ProcessorRegistry(processors, trusted_fixtures=True)
        self.assertEqual(untrusted.execute("voice-audio", source).code, "decoder_isolation_unverified")
        self.assertEqual(trusted.execute("voice-audio", source).code, "decoder_unavailable")


class AudioVideoFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        configured = os.environ.get("SAFEGUARD_TEST_FFMPEG")
        explicit = Path(configured) if configured else None
        ffmpeg = _find_ffmpeg(explicit)
        if ffmpeg is None:
            if explicit is not None:
                raise AssertionError("configured FFmpeg executable is unavailable")
            raise unittest.SkipTest("optional Pixi FFmpeg backend")
        cls.ffmpeg = ffmpeg
        processors = av_processors(ffmpeg=explicit)
        assert all(recipe.available for recipe in processors), "installed FFmpeg failed its identity probe"
        cls.registry = ProcessorRegistry(processors, trusted_fixtures=True)
        cls.video = cls._mp4(include_audio=True)
        cls.silent_video = cls._mp4(include_audio=False)

    @classmethod
    def _mp4(cls, *, include_audio: bool, audio_offset: str = "0") -> bytes:
        command = (str(cls.ffmpeg), "-nostdin", "-hide_banner", "-loglevel", "error", "-copyts", "-filter_threads", "1",
                   "-f", "lavfi", "-i", "color=c=red:s=640x320:r=10:d=1,setpts=PTS+3")
        if include_audio:
            command += ("-itsoffset", audio_offset, "-f", "s16le", "-ar", str(_RATE), "-ac", "1", "-fd", "0", "-i", "fd:",
                        "-map", "0:v:0", "-map", "1:a:0", "-c:a", "alac")
        output, _ = _run((*command, "-c:v", "mpeg4", "-threads", "1", "-brand", "isom", "-f", "mp4",
                          "-fd", "1", "fd:"), _SECOND if include_audio else b"", 128 * 1024)
        assert output[4:8] == b"ftyp"
        assert output.find(b"mdat") < output.find(b"moov"), "fixture must require seeking"
        return output

    def test_mp4_samples_one_actual_rgb_frame_at_nonzero_presentation_time(self):
        source = ProcessingInput("video", self.video)
        result = self.registry.execute("video-frames", source)
        self.assertEqual((result.status, result.code), ("partial", "video_frame_sampled"))
        frame, = result.artifacts
        observation, = result.segments
        self.assertEqual(frame.location, ProcessingLocation("time_range_ms", start=300, end=301))
        self.assertEqual(observation.location, frame.location)
        self.assertEqual((frame.width, frame.height), (512, 256))
        self.assertEqual(len(frame.rgb), 512 * 256 * 3)
        self.assertEqual(frame.rgb, frame.rgb[:3] * (512 * 256))
        self.assertGreater(frame.rgb[0], 230)
        self.assertLess(max(frame.rgb[1:3]), 20)
        info = observation.value
        self.assertEqual(1000 * info["pts_ticks"] * info["time_base_numerator"],
                         300 * info["time_base_denominator"])
        self.assertEqual((info["location_coverage"], info["sampled_frame_count"]), ("timestamp_bin", 1))

    def test_scene_reader_can_select_a_later_frame(self):
        command = (
            str(self.ffmpeg), "-nostdin", "-hide_banner", "-loglevel", "error", "-filter_complex_threads", "1",
            "-f", "lavfi", "-i", "color=c=black:s=320x280:r=5:d=1",
            "-f", "lavfi", "-i", "color=c=white:s=320x280:r=5:d=1",
            "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]",
            "-c:v", "mpeg4", "-threads", "1", "-brand", "isom", "-f", "mp4", "-fd", "1", "fd:",
        )
        encoded, _ = _run(command, b"", 128 * 1024)
        source = ProcessingInput("video", encoded)
        first, = self.registry.execute("video-frames", source).artifacts
        changed = self.registry.execute("video-scene-frame", source)
        later, = changed.artifacts
        self.assertEqual((first.location.start, first.rgb[:3]), (0, b"\0\0\0"))
        self.assertEqual(changed.code, "video_frame_sampled")
        self.assertEqual((later.location.start, later.rgb[:3]), (1000, b"\xff\xff\xff"))
        self.assertEqual(self.registry.execute("video-scene-frame", ProcessingInput("video", self.video)).code,
                         "no_scene_change_in_window")

    def test_mp4_alac_and_wav_decode_the_same_exact_pcm(self):
        cases = (("video-audio", ProcessingInput("video", self.video)),
                 ("voice-audio", ProcessingInput("audio", _wav(_SECOND))))
        for identifier, source in cases:
            with self.subTest(identifier=identifier):
                result = self.registry.execute(identifier, source)
                self.assertEqual((result.status, result.code), ("partial", "audio_samples_decoded"))
                audio, = result.segments
                self.assertEqual(audio.location, ProcessingLocation("time_range_ms", start=0, end=1000))
                self.assertEqual(audio.value["sample_count"], _RATE)
                self.assertEqual(audio.value["pcm_sha256"], sha256(_SECOND).hexdigest())
                decoded = _decode_audio(source, self.ffmpeg, video=source.kind == "video")
                self.assertEqual(decoded.pcm, _SECOND)
                self.assertFalse(audio.value["sample_limit_reached"])

    def test_ogg_opus_decodes_a_voice_window_at_its_playback_origin(self):
        command = (
            str(self.ffmpeg), "-nostdin", "-loglevel", "error", "-f", "s16le", "-ar", str(_RATE),
            "-ac", "1", "-fd", "0", "-i", "fd:", "-c:a", "libopus", "-application", "voip",
            "-f", "ogg", "-fd", "1", "fd:",
        )
        encoded, _ = _run(command, _SECOND, 64 * 1024)
        source = ProcessingInput("audio", encoded)
        result = self.registry.execute("voice-audio", source)
        self.assertEqual((result.status, result.code), ("partial", "audio_samples_decoded"))
        audio, = result.segments
        self.assertEqual(audio.location, ProcessingLocation("time_range_ms", start=0, end=1000))
        self.assertEqual(audio.value["sample_count"], _RATE)
        self.assertNotEqual(audio.value["pcm_sha256"], sha256(bytes(2 * _RATE)).hexdigest())
        rejection = self.registry.execute("voice-audio", ProcessingInput("audio", encoded[:46]))
        self.assertEqual((rejection.status, rejection.code), ("unsupported", "ogg_opus_header_unsupported"))

    def test_audio_cap_reports_sample_beyond_limit_without_returning_it(self):
        for extra in (b"", b"\x01\x02"):
            with self.subTest(extra=bool(extra)):
                result = self.registry.execute("voice-audio", ProcessingInput("audio", _wav(_SECOND * 8 + extra)))
                self.assertEqual(result.code, "audio_samples_decoded")
                audio, = result.segments
                self.assertEqual(audio.value["pcm_sha256"], sha256(_SECOND * 8).hexdigest())
                self.assertEqual(audio.value["sample_count"], 128_000)
                self.assertEqual(audio.value["sample_limit_reached"], bool(extra))
                self.assertEqual(audio.location, ProcessingLocation("time_range_ms", start=0, end=8000))

    def test_mp4_audio_presentation_time_does_not_rebase_to_zero(self):
        source = ProcessingInput("file", self._mp4(include_audio=True, audio_offset="0.125"))
        result = self.registry.execute("video-audio", source)
        self.assertEqual((result.status, result.code), ("partial", "audio_samples_decoded"))
        audio, = result.segments
        self.assertEqual(audio.location, ProcessingLocation("time_range_ms", start=125, end=1125))
        self.assertEqual((audio.value["start_sample"], audio.value["end_sample_exclusive"]), (2000, 18000))
        self.assertEqual(audio.value["pcm_sha256"], sha256(_SECOND).hexdigest())

    def test_stereo_wav_resamples_and_downmixes_to_one_channel(self):
        stereo = struct.pack("<hh", 5000, 5000) * 8000
        source = ProcessingInput("file", _wav(stereo, rate=8000, channels=2))
        decoded = _decode_audio(source, self.ffmpeg, video=False)
        self.assertEqual(decoded.sample_count, _RATE)
        self.assertEqual(decoded.location, ProcessingLocation("time_range_ms", start=0, end=1000))
        self.assertTrue(all(4900 <= sample <= 5100 for sample, in struct.iter_unpack("<h", decoded.pcm)))

    def test_missing_track_malformed_and_oversized_sources(self):
        self.assertEqual(self.registry.execute("video-audio", ProcessingInput("video", self.silent_video)).code,
                         "no_audio_track")
        self.assertEqual(self.registry.execute("video-frames", ProcessingInput("video", self.video[:-1])).code,
                         "mp4_unreadable")
        oversized = self.video + b"\0" * (4 * 1024 * 1024 - len(self.video) + 1)
        self.assertEqual(self.registry.execute("video-frames", ProcessingInput("video", oversized)).code,
                         "input_byte_limit")


if __name__ == "__main__":
    unittest.main()
