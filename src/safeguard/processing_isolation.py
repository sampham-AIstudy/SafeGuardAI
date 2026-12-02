"""Explicit Linux decoder profile with a small binary result boundary."""

from dataclasses import asdict
import json
import os
from pathlib import Path
import sys

# The isolated interpreter starts in -I mode with only the read-only app mount.
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from safeguard.ingress.limits import InputLimits
from safeguard.processing import (
    ProcessingArtifact, ProcessingInput, ProcessingLocation, ProcessingResult, ProcessingSegment,
    default_processors, fixture_media_processors, media_recipes,
)
from safeguard._processing_media import MediaProcessingError
from safeguard.processing_av import _run


_BWRAP = Path("/usr/bin/bwrap")
_LIB = "/usr/lib/x86_64-linux-gnu"
_LIB64 = "/usr/lib64"
_APP = Path(__file__).resolve().parent
_SEGMENTS = {
    "qr": ("whole_asset", {"qr_payload"}),
    "pdf-text": ("page", {"pdf_text", "reference", "amount"}),
    "image-normalize": ("image_region", {"image_geometry"}),
    "pdf-page-render": ("page", {"pdf_page_geometry"}),
    "image-ocr": ("image_region", {"ocr_text"}),
    "pdf-ocr": ("page", {"ocr_text"}),
    "video-frames": ("time_range_ms", {"video_frame"}),
    "video-scene-frame": ("time_range_ms", {"video_frame"}),
    "video-audio": ("time_range_ms", {"decoded_audio"}),
    "voice-audio": ("time_range_ms", {"decoded_audio"}),
}
_ARTIFACTS = frozenset({"image-normalize", "pdf-page-render", "video-frames", "video-scene-frame"})
_INPUT_BYTES = 4 * 1024 * 1024
_METADATA = InputLimits(256 * 1024, 256 * 1024, 16, 4096, 32, 1)
_RESULT_BYTES = 4 + _METADATA.max_bytes + 3 * 1024 * 1024


def _location(value: dict) -> ProcessingLocation:
    region = value["region"]
    if region is not None and type(region) is not list:
        raise ValueError("invalid_worker_region")
    return ProcessingLocation(**(value | {"region": tuple(region) if region is not None else None}))


def _unpack(raw, expected_config, processor_id):
    length = int.from_bytes(raw[:4], "big")
    if not 0 < length <= min(_METADATA.max_bytes, len(raw) - 4):
        raise ValueError("invalid_worker_frame")
    metadata = _METADATA.decode(raw[4:4 + length])
    _METADATA.inspect(metadata)
    if (type(metadata) is not dict or metadata.keys() != {"configuration", "status", "code", "segments", "artifact"}
            or metadata["configuration"] != expected_config or type(metadata["segments"]) is not list
            or len(metadata["segments"]) > 32):
        raise ValueError("invalid_worker_identity")
    segments = []
    allowed_location, allowed_kinds = _SEGMENTS[processor_id]
    for item in metadata["segments"]:
        if type(item) is not dict or item.keys() != {"kind", "value", "location"}:
            raise ValueError("invalid_worker_segment")
        location = _location(item["location"])
        if location.kind != allowed_location or item["kind"] not in allowed_kinds:
            raise ValueError("unexpected_worker_segment")
        segments.append(ProcessingSegment(item["kind"], item["value"], location))
    pixels = raw[4 + length:]
    artifact = metadata["artifact"]
    if artifact is None:
        if pixels:
            raise ValueError("unexpected_worker_pixels")
        images = ()
    else:
        if (processor_id not in _ARTIFACTS or type(artifact) is not dict
                or artifact.keys() != {"width", "height", "location"}):
            raise ValueError("invalid_worker_artifact")
        location = _location(artifact["location"])
        if location.kind != allowed_location:
            raise ValueError("unexpected_worker_artifact")
        images = (ProcessingArtifact(artifact["width"], artifact["height"], pixels, location),)
    return ProcessingResult(metadata["status"], metadata["code"], tuple(segments), images)


class BubblewrapDecoder:
    """Run built-in recipes in dedicated namespaces with read-only tool mounts."""

    def __init__(self, *, private_paths=(), aggregate_resources=False):
        if type(aggregate_resources) is not bool:
            raise ValueError("invalid_decoder_resource_profile")
        self._prefix = Path(sys.prefix).resolve()
        self._sandbox_prefix = f"/tools/.pixi/envs/{self._prefix.name}"
        mounted = (self._prefix, _APP, Path(_LIB).resolve(), Path(_LIB64).resolve())
        if any(Path(item).resolve().is_relative_to(root) for item in private_paths for root in mounted):
            raise ValueError("private_path_visible_to_decoder")
        self._available = (
            sys.platform == "linux" and os.access(_BWRAP, os.X_OK) and Path(_LIB).is_dir()
            and Path(_LIB64).is_dir() and self._prefix.parent.parent.name == ".pixi"
            and self._prefix.parent.name == "envs" and (self._prefix / "conda-meta").is_dir()
        )
        self._managed = aggregate_resources
        if aggregate_resources:
            from safeguard.processing_cgroup import available

            self._available = self._available and available()

    def supports(self, processor_id):
        return self._available and processor_id in _SEGMENTS

    def _command(self, candidate, source):
        prefix = self._sandbox_prefix
        return (
            str(_BWRAP), "--unshare-user", "--disable-userns", "--unshare-ipc", "--unshare-pid",
            "--unshare-net", "--unshare-uts", "--die-with-parent", "--new-session",
            "--cap-drop", "ALL", "--clearenv", "--setenv", "LC_ALL", "C.UTF-8",
            "--setenv", "TMPDIR", "/tmp", "--ro-bind", _LIB, _LIB, "--ro-bind", _LIB64, _LIB64,
            "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
            "--ro-bind", str(self._prefix), prefix, "--ro-bind", str(_APP), "/app/safeguard",
            "--proc", "/proc", "--dev", "/dev", "--size", str(16 * 1024 * 1024), "--tmpfs", "/tmp",
            "--remount-ro", "/", "--chdir", "/tmp", prefix + "/bin/python", "-I", "-B",
            "/app/safeguard/processing_isolation.py", candidate.processor_id, source.kind,
            str(source.page or 0), candidate.configuration_digest,
        )

    def execute(self, candidate, source, *, timeout=None):
        if not self.supports(candidate.processor_id):
            return ProcessingResult("unavailable", "decoder_isolation_unavailable")
        if len(source.data) > _INPUT_BYTES:
            return ProcessingResult("limited", "input_byte_limit")
        if timeout is not None and timeout <= 0:
            return ProcessingResult("limited", "processing_deadline")
        try:
            command = self._command(candidate, source)
            if self._managed:
                from safeguard.processing_cgroup import run_managed

                payload, _ = run_managed(command, source.data, _RESULT_BYTES, max_log=4096, timeout=timeout)
            else:
                payload, _ = _run(command, source.data, _RESULT_BYTES, max_log=4096,
                                  wall_seconds=10 if timeout is None else min(10, timeout),
                                  intermediate_file_limit=16 * 1024 * 1024)
        except MediaProcessingError as error:
            if error.status == "limited":
                return ProcessingResult("limited", "isolated_decoder_limit")
            if error.code in ("decoder_resource_scope_unavailable", "decoder_cleanup_unverified"):
                return ProcessingResult(error.status, error.code)
            return ProcessingResult("unavailable", "isolated_worker_failed")
        try:
            return _unpack(payload, candidate.configuration_digest, candidate.processor_id)
        except (AttributeError, KeyError, TypeError, ValueError):
            return ProcessingResult("failed", "invalid_isolated_worker_result")


def isolated_media_processors(*, private_paths=(), aggregate_resources=False):
    """Compose the optional Linux namespace executor for supported built-ins."""
    decoder = BubblewrapDecoder(private_paths=private_paths, aggregate_resources=aggregate_resources)
    return default_processors(additional=media_recipes(), decoder=decoder)


def _worker(identifier, kind, page, configuration):
    if identifier not in _SEGMENTS:
        return 2
    data = sys.stdin.buffer.read(_INPUT_BYTES + 1)
    if len(data) > _INPUT_BYTES:
        return 2
    source = ProcessingInput(kind, data, page or None)
    registry = fixture_media_processors()
    matches = [recipe for recipe in registry.eligible(source) if recipe.processor_id == identifier]
    if len(matches) != 1 or configuration != matches[0].configuration_digest:
        return 2
    result = registry.execute(identifier, source)
    artifact = None
    pixels = b""
    if result.artifacts:
        item, = result.artifacts
        artifact = {"width": item.width, "height": item.height, "location": asdict(item.location)}
        pixels = item.rgb
    metadata = json.dumps({
        "configuration": configuration, "status": result.status, "code": result.code,
        "segments": [asdict(item) for item in result.segments], "artifact": artifact,
    }, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
    if len(metadata) > _METADATA.max_bytes:
        return 2
    sys.stdout.buffer.write(len(metadata).to_bytes(4, "big") + metadata)
    sys.stdout.buffer.write(pixels)
    return 0


if __name__ == "__main__":
    recipe, source_kind, page_number, digest = sys.argv[1:]
    sys.exit(_worker(recipe, source_kind, int(page_number), digest))
