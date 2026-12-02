"""Bounded FFmpeg recipes for the trusted fixture profile."""

from dataclasses import dataclass, field
from functools import partial
from hashlib import file_digest, sha256
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from tempfile import TemporaryFile

from safeguard._processing_media import MediaProcessingError, mp4_metadata, wav_metadata
from safeguard.processing import (
    ProcessingArtifact, ProcessingInput, ProcessingLocation, ProcessingResult, ProcessingSegment,
    Processor, _recipe,
)


_INPUT_BYTES = 4 * 1024 * 1024
_ADDRESS_SPACE_BYTES = 1024 * 1024 * 1024
_ALLOCATION_BYTES = 64 * 1024 * 1024
_CPU_SECONDS = 3
_WALL_SECONDS = 5
_LOG_BYTES = 128 * 1024
_FRAME_SIDE = 512
_SCENE_SECONDS = 8
_SAMPLE_RATE = 16_000
_SAMPLE_CAP = 8 * _SAMPLE_RATE
_AUDIO_SAMPLE_BYTES = 2

# Set limits before exec without running Python code in a forked, threaded server.
_LIMITED_EXEC = """
import os, resource, sys
address_space, seconds, output = map(int, sys.argv[1:4])
resource.setrlimit(resource.RLIMIT_AS, (address_space, address_space))
resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds + 1))
resource.setrlimit(resource.RLIMIT_FSIZE, (output, output))
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
os.execv(sys.argv[4], sys.argv[4:])
"""

_FFMPEG = (
    "-nostdin", "-hide_banner", "-nostats", "-loglevel", "info", "-xerror", "-copyts",
    "-filter_threads", "1", "-max_alloc", str(_ALLOCATION_BYTES), "-threads", "1",
    "-err_detect", "explode", "-probesize", str(_INPUT_BYTES), "-analyzeduration", "8000000",
    "-protocol_whitelist", "fd",
)
_MOV = ("-f", "mov", "-enable_drefs", "0", "-use_absolute_path", "0")
_WAV = ("-f", "wav",)
_OGG_OPUS = ("-f", "ogg", "-c:a", "opus")
_PIPE_OUTPUT = ("-protocol_whitelist", "pipe", "pipe:1")
_VIDEO_OUTPUT = (
    "-map", "0:V:0", "-an", "-sn", "-dn", "-vf",
    f"trim=end_frame=1,scale=w=min(iw\\,{_FRAME_SIDE}):h=min(ih\\,{_FRAME_SIDE}):"
    "force_original_aspect_ratio=decrease,format=rgb24,showinfo",
    "-frames:v", "1", "-fps_mode", "passthrough", "-threads", "1", "-c:v", "ppm",
    "-f", "image2pipe", *_PIPE_OUTPUT,
)
_SCENE_OUTPUT = tuple(argument.replace("trim=end_frame=1,", "select=gt(scene\\,0.25),")
                      for argument in _VIDEO_OUTPUT)
_AUDIO_OUTPUT = (
    "-map", "0:a:0", "-vn", "-sn", "-dn", "-af",
    f"aformat=sample_fmts=s16:sample_rates={_SAMPLE_RATE}:channel_layouts=mono,asettb=1/{_SAMPLE_RATE},"
    f"atrim=end_sample={_SAMPLE_CAP + 1},ashowinfo",
    "-threads", "1", "-c:a", "pcm_s16le", "-f", "s16le", *_PIPE_OUTPUT,
)

_SHOWINFO = rb"^\[Parsed_showinfo_\d+ @ 0x[0-9a-f]+\] "
_VIDEO_TIME_BASE = re.compile(_SHOWINFO + rb"config in time_base: (\d{1,10})/(\d{1,10}),", re.MULTILINE)
_VIDEO_PTS = re.compile(_SHOWINFO + rb"n:\s*0\s+pts:\s*(-?\d{1,19})\s+pts_time:", re.MULTILINE)
_AUDIO_FRAME = re.compile(
    rb"^\[Parsed_ashowinfo_\d+ @ 0x[0-9a-f]+\] n:(\d{1,9}) pts:(-?\d{1,19}) pts_time:\S+ "
    rb"fmt:s16 channels:1 chlayout:mono rate:" + str(_SAMPLE_RATE).encode() + rb" nb_samples:(\d{1,9})\b",
    re.MULTILINE,
)
_PPM = re.compile(rb"P6\n([1-9]\d{0,2}) ([1-9]\d{0,2})\n255\n")


def _find_ffmpeg(explicit: Path | None = None) -> Path | None:
    if sys.platform != "linux":
        return None
    try:
        if explicit is None:
            prefix = Path(sys.prefix).resolve(strict=True)
            if (prefix.parent.parent.name != ".pixi" or prefix.parent.name != "envs"
                    or not (prefix / "conda-meta").is_dir()):
                return None
            path = (prefix / "bin" / "ffmpeg").resolve(strict=True)
            if not path.is_relative_to(prefix):
                return None
        else:
            if not explicit.is_absolute():
                return None
            path = explicit.resolve(strict=True)
        if path.is_file() and os.access(path, os.X_OK):
            return path
    except (OSError, RuntimeError, ValueError):
        pass
    return None


def _run(command: tuple[str, ...], data: bytes, max_output: int, *, max_log: int = _LOG_BYTES,
         wall_seconds: float = _WALL_SECONDS, cpu_seconds: int = _CPU_SECONDS,
         intermediate_file_limit: int = 0, launcher_env=None, finalize=None) -> tuple[bytes, bytes]:
    file_limit = max(max_output + 1, max_log + 1, intermediate_file_limit)
    launcher = (sys.executable, "-I", "-B", "-c", _LIMITED_EXEC, str(_ADDRESS_SPACE_BYTES), str(cpu_seconds),
                str(file_limit))
    try:
        with TemporaryFile() as source, TemporaryFile() as output, TemporaryFile() as diagnostics:
            source.write(data)
            source.flush()
            # A decoder may reopen stdin through procfs. Give it a read-only
            # descriptor for the anonymous source file.
            try:
                with (open(f"/proc/self/fd/{source.fileno()}", "rb") as input_file,
                      subprocess.Popen((*launcher, *command), stdin=input_file, stdout=output, stderr=diagnostics,
                                       env={"LC_ALL": "C"} if launcher_env is None else launcher_env,
                                       cwd="/", start_new_session=True) as child):
                    try:
                        return_code = child.wait(timeout=wall_seconds)
                    except BaseException:
                        try:
                            os.killpg(child.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        child.wait()
                        raise
            finally:
                if finalize is not None:
                    finalize()
            output.seek(0)
            diagnostics.seek(0)
            payload, log = output.read(max_output + 1), diagnostics.read(max_log + 1)
    except subprocess.TimeoutExpired:
        raise MediaProcessingError("limited", "av_timeout") from None
    except OSError:
        raise MediaProcessingError("unavailable", "decoder_unavailable") from None
    if (len(payload) > max_output or len(log) > max_log
            or return_code in (-signal.SIGXCPU, -signal.SIGXFSZ, -signal.SIGKILL)):
        raise MediaProcessingError("limited", "av_resource_limit")
    if return_code:
        raise MediaProcessingError("failed", "av_decode_failed")
    return payload, log


def _decode(ffmpeg: Path | None, data: bytes, inputs: tuple[str, ...], outputs: tuple[str, ...],
            max_output: int) -> tuple[bytes, bytes]:
    if ffmpeg is None:
        raise MediaProcessingError("unavailable", "decoder_unavailable")
    if len(data) > _INPUT_BYTES:
        raise MediaProcessingError("limited", "input_byte_limit")
    command = (str(ffmpeg), *_FFMPEG, *inputs, "-fd", "0", "-i", "fd:", *outputs)
    return _run(command, data, max_output)


def _mp4_input(data: bytes, track: str) -> None:
    metadata = mp4_metadata(data)
    if not metadata["has_movie_box"] or not metadata["has_media_data_box"]:
        raise MediaProcessingError("unsupported", "mp4_media_data_missing")
    if track not in metadata["declared_track_kinds"]:
        raise MediaProcessingError("empty", f"no_{track}_track")


def _video_frame(source: ProcessingInput, ffmpeg: Path | None, *, scene_change=False) -> ProcessingResult:
    _mp4_input(source.data, "video")
    window = ("-t", str(_SCENE_SECONDS)) if scene_change else ()
    outputs = _SCENE_OUTPUT if scene_change else _VIDEO_OUTPUT
    ppm, log = _decode(ffmpeg, source.data, (*_MOV, *window, "-noautorotate"), outputs, 3 * _FRAME_SIDE**2 + 32)
    if not ppm:
        return ProcessingResult("empty", "no_scene_change_in_window" if scene_change else "no_decoded_video_frame")
    header = _PPM.match(ppm)
    if header is None:
        raise MediaProcessingError("failed", "invalid_frame_output")
    width, height = map(int, header.groups())
    rgb = ppm[header.end():]
    if max(width, height) > _FRAME_SIDE or len(rgb) != 3 * width * height:
        raise MediaProcessingError("failed", "invalid_frame_output")
    bases, stamps = _VIDEO_TIME_BASE.findall(log), _VIDEO_PTS.findall(log)
    if len(bases) != 1 or len(stamps) != 1:
        raise MediaProcessingError("failed", "video_timestamp_unavailable")
    numerator, denominator = map(int, bases[0])
    pts = int(stamps[0])
    if numerator <= 0 or denominator <= 0 or pts < 0:
        raise MediaProcessingError("unsupported", "video_timestamp_unsupported")
    ms = 1000 * pts * numerator // denominator
    location = ProcessingLocation("time_range_ms", start=ms, end=ms + 1)
    selection = ("first_scene_change_in_eight_second_window" if scene_change
                 else "first_decoded_frame_of_first_non_attached_video_stream")
    info = {"pts_ticks": pts, "time_base_numerator": numerator, "time_base_denominator": denominator,
            "timestamp_reference": "decoded_presentation_timestamp", "location_coverage": "timestamp_bin",
            "selection": selection, "sampled_frame_count": 1,
            "rotation_applied": False, "width": width, "height": height, "pixel_format": "rgb24"}
    return ProcessingResult("partial", "video_frame_sampled", (ProcessingSegment("video_frame", info, location),),
                            (ProcessingArtifact(width, height, rgb, location),))


@dataclass(frozen=True, slots=True)
class DecodedAudio:
    pcm: bytes = field(repr=False)
    start_sample: int
    sample_limit_reached: bool

    @property
    def sample_count(self) -> int:
        return len(self.pcm) // _AUDIO_SAMPLE_BYTES

    @property
    def location(self) -> ProcessingLocation:
        end_sample = self.start_sample + self.sample_count
        return ProcessingLocation("time_range_ms", start=1000 * self.start_sample // _SAMPLE_RATE,
                                  end=(1000 * end_sample + _SAMPLE_RATE - 1) // _SAMPLE_RATE)


def _decode_audio(source: ProcessingInput, ffmpeg: Path | None, *, video: bool) -> DecodedAudio | None:
    if video:
        _mp4_input(source.data, "audio")
        demuxer = _MOV
    elif source.data.startswith(b"OggS"):
        # RFC 7845 puts the complete OpusHead packet alone on the first page.
        header = source.data[:47]
        if len(header) != 47 or header[4] != 0 or header[5] != 2 or header[26:28] != b"\x01\x13":
            raise MediaProcessingError("unsupported", "ogg_opus_header_unsupported")
        if header[28:37] != b"OpusHead\x01" or header[37] not in (1, 2) or header[46] != 0:
            raise MediaProcessingError("unsupported", "ogg_opus_header_unsupported")
        demuxer = _OGG_OPUS
    else:
        wav_metadata(source.data)
        demuxer = _WAV
    pcm, log = _decode(ffmpeg, source.data, demuxer, _AUDIO_OUTPUT,
                       _AUDIO_SAMPLE_BYTES * (_SAMPLE_CAP + 1))
    if not pcm:
        return None
    frames = _AUDIO_FRAME.findall(log)
    if not frames or len(pcm) % _AUDIO_SAMPLE_BYTES:
        raise MediaProcessingError("failed", "audio_timestamp_unavailable")
    start_sample = expected_pts = int(frames[0][1])
    if start_sample < 0:
        raise MediaProcessingError("unsupported", "audio_timestamp_unsupported")
    for index, frame in enumerate(frames):
        number, pts, samples = map(int, frame)
        if number != index or pts != expected_pts or samples <= 0:
            raise MediaProcessingError("unsupported", "audio_timeline_discontinuous")
        expected_pts += samples
    if expected_pts - start_sample != len(pcm) // _AUDIO_SAMPLE_BYTES:
        raise MediaProcessingError("failed", "invalid_audio_output")
    capped = len(pcm) > _SAMPLE_CAP * _AUDIO_SAMPLE_BYTES
    return DecodedAudio(pcm[:_SAMPLE_CAP * _AUDIO_SAMPLE_BYTES], start_sample, capped)


def _audio_facts(source: ProcessingInput, ffmpeg: Path | None, *, video: bool) -> ProcessingResult:
    audio = _decode_audio(source, ffmpeg, video=video)
    if audio is None:
        return ProcessingResult("empty", "no_decoded_audio_samples")
    info = {"sample_format": "pcm_s16le", "channels": 1, "sample_rate_hz": _SAMPLE_RATE,
            "start_sample": audio.start_sample, "end_sample_exclusive": audio.start_sample + audio.sample_count,
            "sample_count": audio.sample_count, "sample_limit": _SAMPLE_CAP,
            "sample_limit_reached": audio.sample_limit_reached, "selection": "first_audio_stream",
            "timestamp_reference": "decoded_presentation_time_in_resampled_ticks",
            "pcm_sha256": sha256(audio.pcm).hexdigest()}
    return ProcessingResult("partial", "audio_samples_decoded", (ProcessingSegment("decoded_audio", info, audio.location),))


def av_processors(*, ffmpeg: Path | None = None) -> tuple[Processor, ...]:
    """Register fixture recipes from the running Pixi prefix or a trusted explicit path."""
    tool = _find_ffmpeg(ffmpeg)
    identity = None
    if tool is not None:
        try:
            version, _ = _run((str(tool), "-version"), b"", 16 * 1024, max_log=4096)
            if version.startswith(b"ffmpeg version "):
                with tool.open("rb") as binary:
                    identity = {"binary_sha256": file_digest(binary, "sha256").hexdigest(),
                                "version_output_sha256": sha256(version).hexdigest()}
        except (MediaProcessingError, OSError):
            pass
    if identity is None:
        tool = None
    bounds = {"tool": identity, "input_bytes": _INPUT_BYTES, "log_bytes": _LOG_BYTES,
              "address_space_bytes": _ADDRESS_SPACE_BYTES, "cpu_seconds": _CPU_SECONDS,
              "wall_seconds": _WALL_SECONDS, "input_args": _FFMPEG}
    files = frozenset({"file"})
    recipes = (
        ("video-frames", files | {"video"}, ("mp4",), partial(_video_frame, ffmpeg=tool),
         "Inspect the opening video frame with its source time.", {
            "demux_args": (*_MOV, "-noautorotate"), "output_args": _VIDEO_OUTPUT,
            "output_bytes": 3 * _FRAME_SIDE**2 + 32,
        }),
        ("video-scene-frame", files | {"video"}, ("mp4",), partial(_video_frame, ffmpeg=tool, scene_change=True),
         "Inspect the first visually distinct scene within the opening video window.", {
            "demux_args": (*_MOV, "-t", str(_SCENE_SECONDS), "-noautorotate"), "output_args": _SCENE_OUTPUT,
            "output_bytes": 3 * _FRAME_SIDE**2 + 32,
        }),
        ("voice-audio", files | {"audio"}, ("wav", "ogg"), partial(_audio_facts, ffmpeg=tool, video=False),
         "Measure sample and duration properties of the decoded audio window.", {
            "demux_args": (_WAV, _OGG_OPUS), "output_args": _AUDIO_OUTPUT, "output_bytes": 2 * (_SAMPLE_CAP + 1),
        }),
        ("video-audio", files | {"video"}, ("mp4",), partial(_audio_facts, ffmpeg=tool, video=True),
         "Measure sample and duration properties of the decoded video audio track.", {
            "demux_args": _MOV, "output_args": _AUDIO_OUTPUT, "output_bytes": 2 * (_SAMPLE_CAP + 1),
        }),
    )
    return tuple(Processor(_recipe(name, "1.0", {**bounds, **config}, cost="bounded_decode", purpose=purpose),
                           kinds, _INPUT_BYTES,
                           extract, frozenset(containers), available=identity is not None)
                 for name, kinds, containers, extract, purpose, config in recipes)
