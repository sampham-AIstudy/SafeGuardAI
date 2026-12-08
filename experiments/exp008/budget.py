"""One durable EXP-008 ledger, shared by both stages."""

from contextlib import contextmanager
import fcntl
import json
from math import ceil
import os
from pathlib import Path
from time import monotonic


GPU_SECONDS = 1800
CALLS = 20
PACKAGE_TOKENS = 768
START_BUFFER = 3


def atomic_json(path, value):
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


@contextmanager
def exclusive(directory):
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if directory.is_symlink() or directory.stat().st_mode & 0o077:
        raise ValueError("the run directory must be private and local")
    with (directory / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield directory / "state.json"


class Ledger:
    def __init__(self, path, state):
        self.path = Path(path)
        self.state = state

    @classmethod
    def read(cls, path):
        return cls(path, json.loads(path.read_text()))

    def save(self):
        atomic_json(self.path, self.state)

    def phase(self, phase):
        self.state["phase"] = phase
        self.save()

    def reserve(self, phase, stage_limit=None):
        remaining = GPU_SECONDS - self.state["gpu_seconds"]
        duration = remaining if stage_limit is None else min(remaining, stage_limit)
        if duration <= START_BUFFER:
            raise RuntimeError("not enough GPU time left to launch")
        self.state["gpu_seconds"] += duration
        entry = {"phase": phase, "reserved_seconds": duration, "charged_seconds": None}
        self.state["sessions"].append(entry)
        self.phase(phase + "_active")
        return entry, monotonic()

    def finish(self, entry, started, *, stopped):
        # Refund only when the owned process group has stopped. An interrupted
        # run keeps its reservation and its active phase, with no automatic retry.
        if stopped:
            seconds = min(entry["reserved_seconds"], ceil(monotonic() - started))
            entry["charged_seconds"] = seconds
            self.state["gpu_seconds"] -= entry["reserved_seconds"] - seconds
            self.save()

    def debit(self, package, stage, tokens):
        calls = self.state["calls"]
        previous = [call for call in calls if call["id"] == package]
        if (len(calls) >= CALLS or len(previous) >= 2
                or stage in {call["stage"] for call in previous}
                or tokens + sum(call["reserved_tokens"] for call in previous) > PACKAGE_TOKENS):
            raise RuntimeError("call or token budget exhausted")
        if stage == "decide" and (len(previous) != 1 or previous[0]["status"] != "completed"):
            raise RuntimeError("decision needs one usable locked extraction")
        entry = {"id": package, "stage": stage, "reserved_tokens": tokens, "status": "started"}
        calls.append(entry)
        self.save()
        return entry

    def complete(self, entry, status, *, generated=None, elapsed=None):
        entry.update(status=status, generated_tokens=generated, seconds=elapsed)
        self.save()
