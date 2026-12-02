"""Run a decoder in a transient user service with aggregate Linux limits."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

from safeguard._processing_media import MediaProcessingError
from safeguard.processing_av import _run


_RUN = Path("/usr/bin/systemd-run")
_CONTROL = Path("/usr/bin/systemctl")
_CONTROL_OPTIONS = ("--user", "--no-pager", "--no-ask-password")
_PROPERTIES = (
    "TasksMax=32", "MemoryMax=512M", "MemorySwapMax=0", "CPUQuota=100%", "CPUQuotaPeriodSec=100ms",
    "TimeoutStopSec=1s", "KillMode=control-group", "ExitType=main",
    "LimitAS=1G", "LimitCPU=3:4", "LimitFSIZE=16M", "LimitCORE=0",
    "UnsetEnvironment=LD_PRELOAD LD_LIBRARY_PATH LD_AUDIT GLIBC_TUNABLES",
)
_GUARD = """
import os, sys
from pathlib import Path
from time import monotonic

unit, permit, parent_stat, birth, deadline = sys.argv[1:6]
membership = Path("/proc/self/cgroup").read_text().strip()
root = Path("/sys/fs/cgroup")
if not membership.startswith("0::/"):
    sys.exit(2)
group = (root / membership[4:]).resolve(strict=True)
limits = {"pids.max": "32", "memory.max": "536870912", "memory.swap.max": "0",
          "cpu.max": "100000 100000"}
if (not group.is_relative_to(root) or group.name != unit
        or any((group / name).read_text().strip() != value for name, value in limits.items())):
    sys.exit(2)
try:
    parent = Path(parent_stat).read_text().rpartition(")")[2].split()
    if parent[0] == "Z" or parent[19] != birth or monotonic() >= float(deadline) or not Path(permit).is_file():
        sys.exit(2)
except (OSError, IndexError):
    sys.exit(2)
os.execv(sys.argv[6], sys.argv[6:])
"""


def _client_environment():
    if sys.platform != "linux" or not all(os.access(path, os.X_OK) for path in (_RUN, _CONTROL)):
        return None
    runtime = Path(f"/run/user/{os.getuid()}")
    try:
        if (not (runtime / "bus").is_socket() or not runtime.is_dir()
                or runtime.stat().st_uid != os.getuid() or runtime.stat().st_mode & 0o077):
            return None
    except OSError:
        return None
    return {"LC_ALL": "C", "XDG_RUNTIME_DIR": str(runtime)}


def available():
    return _client_environment() is not None


def _wait_for_cleanup(unit, environment):
    options = {"env": environment, "timeout": 2, "check": False, "stderr": subprocess.DEVNULL}
    try:
        command = (str(_CONTROL), *_CONTROL_OPTIONS)
        subprocess.run((*command, "stop", unit), stdout=subprocess.DEVNULL, **options)
        state = subprocess.run((*command, "show", "--property=LoadState", "--property=ActiveState",
                                "--property=ControlGroup", unit), stdout=subprocess.PIPE, **options)
    except (OSError, subprocess.TimeoutExpired):
        raise MediaProcessingError("unavailable", "decoder_cleanup_unverified") from None
    fields = dict(line.split(b"=", 1) for line in state.stdout.splitlines() if b"=" in line)
    if fields.get(b"LoadState") == b"not-found":
        return
    group = fields.get(b"ControlGroup", b"")
    root = Path("/sys/fs/cgroup")
    if fields.get(b"ActiveState") not in (b"inactive", b"failed"):
        raise MediaProcessingError("unavailable", "decoder_cleanup_unverified")
    if group:
        try:
            path = (root / os.fsdecode(group.lstrip(b"/"))).resolve()
            if path.is_relative_to(root) and path.name == unit:
                path.stat()
        except FileNotFoundError:
            return
        except OSError:
            pass
        raise MediaProcessingError("unavailable", "decoder_cleanup_unverified")


def run_managed(command, data, max_output, *, max_log, timeout=None):
    environment = _client_environment()
    if environment is None:
        raise MediaProcessingError("unavailable", "decoder_resource_scope_unavailable")
    unit = f"safeguard-decoder-{uuid4().hex}.service"
    window = 14 if timeout is None else min(14, timeout)
    deadline = monotonic() + window
    parent = Path(f"/proc/{os.getpid()}/stat")
    birth = parent.read_text().rpartition(")")[2].split()[19]
    with TemporaryDirectory(prefix="safeguard-decoder-") as scratch:
        permit = Path(scratch) / "run"
        permit.touch(mode=0o600)
        start = (
            str(_RUN), "--user", "--wait", "--pipe", "--collect", "--quiet", "--expand-environment=no",
            "--no-ask-password",
            "--service-type=exec", "--working-directory=/", f"--unit={unit}",
            *(f"--property={item}" for item in _PROPERTIES),
            f"--property=TimeoutStartSec={min(3, window):.6f}s",
            f"--property=RuntimeMaxSec={min(10, window):.6f}s",
            "/usr/bin/env", "-i", "LC_ALL=C.UTF-8", sys.executable, "-I", "-B", "-S", "-c", _GUARD,
            unit, str(permit), str(parent), birth, str(deadline), *command,
        )
        def cleanup():
            permit.unlink(missing_ok=True)
            _wait_for_cleanup(unit, environment)

        remaining = deadline - monotonic()
        if remaining <= 0:
            raise MediaProcessingError("limited", "processing_deadline")
        return _run(start, data, max_output, wall_seconds=remaining, max_log=max_log,
                    intermediate_file_limit=16 * 1024 * 1024, launcher_env=environment, finalize=cleanup)
