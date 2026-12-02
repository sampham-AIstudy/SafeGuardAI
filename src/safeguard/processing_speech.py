"""Optional offline CPU transcription of a bounded decoded audio window."""

from functools import partial
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
import re
import sys
import wave

from safeguard._processing_media import MediaProcessingError
from safeguard.processing import ProcessingResult, ProcessingSegment, Processor, _recipe
from safeguard.processing_av import _decode_audio, _find_ffmpeg, _run, _SAMPLE_RATE, av_processors


_LIMIT = 4 * 1024 * 1024
_MODEL_SIZE = 77_691_713
_MODEL_DIGEST = "be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21"
_LANGUAGES = frozenset({"en", "vi", "auto"})
_NON_SPEECH = re.compile(r"\s*[\[(](?:blank[ _]audio|silence|no speech|music|noise)[\])]\s*[.!]?\s*",
                         re.IGNORECASE)
_CLI = ("--no-gpu", "--threads", "2", "--processors", "1", "--best-of", "1", "--beam-size", "1",
        "--no-fallback", "--no-timestamps", "--suppress-nst")
_WALL_SECONDS = 10
_CPU_SECONDS = 14


def _identity(path):
    info = path.stat()
    return info.st_dev, info.st_ino, info.st_mtime_ns, info.st_size


def _installation(model):
    if model is None or _find_ffmpeg() is None:
        return None
    try:
        prefix = Path(sys.prefix).resolve(strict=True)
        binary = (prefix / "bin" / "whisper-cli").resolve(strict=True)
        model = Path(model).resolve(strict=True)
        if not binary.is_relative_to(prefix) or not binary.is_file() or not model.is_file():
            return None
        identity = _identity(model)
        if identity[3] != _MODEL_SIZE:
            return None
        with model.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != _MODEL_DIGEST:
                return None
        with binary.open("rb") as stream:
            binary_digest = file_digest(stream, "sha256").hexdigest()
        return binary, model, identity, binary_digest
    except (OSError, RuntimeError):
        return None


def _wav(pcm):
    output = BytesIO()
    with wave.open(output, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(_SAMPLE_RATE)
        audio.writeframes(pcm)
    return output.getvalue()


def _transcript(raw):
    try:
        output = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise MediaProcessingError("failed", "invalid_transcript_output") from None
    lines = [line.strip() for line in output.splitlines() if line.strip() and not _NON_SPEECH.fullmatch(line)]
    text = " ".join(lines)
    if text and (len(text.encode("utf-8")) > 2048 or not text.isprintable()):
        raise MediaProcessingError("failed", "invalid_transcript_output")
    return text


def _transcribe(source, *, installation, ffmpeg, video, language):
    binary, model, expected_identity, _ = installation
    try:
        still_valid = _identity(model) == expected_identity
    except OSError:
        still_valid = False
    if not still_valid:
        return ProcessingResult("unavailable", "speech_model_changed")
    audio = _decode_audio(source, ffmpeg, video=video)
    if audio is None:
        return ProcessingResult("empty", "no_decoded_audio_samples")
    if not any(audio.pcm):
        return ProcessingResult("empty", "silent_audio_window")
    stdout, _ = _run((str(binary), *_CLI, "--language", language, "--model", str(model),
                      "--file", "/proc/self/fd/0"), _wav(audio.pcm), 4096,
                     max_log=16 * 1024, wall_seconds=_WALL_SECONDS, cpu_seconds=_CPU_SECONDS)
    text = _transcript(stdout)
    if not text:
        return ProcessingResult("empty", "speech_not_recognized")
    return ProcessingResult("partial", "speech_candidate", (
        ProcessingSegment("speech_candidate", {"text": text, "language_profile": language,
            "coverage": "decoded_window", "sample_limit_reached": audio.sample_limit_reached}, audio.location),
    ))


def speech_processors(model, *, language="en"):
    """Register bounded transcription only with a pinned local model."""
    if language not in _LANGUAGES:
        raise ValueError("invalid_speech_language")
    installation = _installation(model)
    ffmpeg = _find_ffmpeg() if installation is not None else None
    audio_recipes = {item.candidate.processor_id: item for item in av_processors(ffmpeg=ffmpeg)}
    result = []
    for identifier, backend, kind in (
        ("voice-transcript", "voice-audio", "audio"), ("video-transcript", "video-audio", "video"),
    ):
        decoder = audio_recipes[backend]
        config = {"decoder": decoder.candidate.configuration_digest, "model": _MODEL_DIGEST,
                  "backend": installation[3] if installation else None, "language": language, "options": _CLI,
                  "wall_seconds": _WALL_SECONDS, "cpu_seconds": _CPU_SECONDS}
        result.append(Processor(
            _recipe(identifier, "2.0", config, cost="bounded_decode", advisory=True,
                    purpose="Transcribe a bounded speech window as advisory context."), frozenset({kind, "file"}), _LIMIT,
            partial(_transcribe, installation=installation, ffmpeg=ffmpeg, video=kind == "video", language=language),
            decoder.formats, available=installation is not None and ffmpeg is not None and decoder.available,
        ))
    return tuple(result)
