"""Immutable run directories and the append-only history index."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import secrets
import subprocess
import sys
import time
from pathlib import Path

from .contract import CONTRACT_VERSION, ContractError
from .registry import DATA_ROOT, PROJECT

RUNS_ROOT = DATA_ROOT / "runs"
PREPARED = ("run.json", "inputs/tasks.jsonl", "tasks.jsonl", "keys.json")
SEALED = ("run.json", "inputs/tasks.jsonl", "tasks.jsonl", "keys.json", "predictions.jsonl", "outcomes.jsonl", "replay.jsonl",
          "system.json")


def utcnow() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def code_state() -> dict:
    """Commit of the suite code and whether evaluation/suite differs from it."""
    def git(*args):
        r = subprocess.run(["git", "-C", str(PROJECT), *args], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None
    status = git("status", "--porcelain", "--", "evaluation/suite")
    return {"commit": git("rev-parse", "HEAD"), "suite_dirty": bool(status) if status is not None else None,
            "suite_changes": status.splitlines()[:50] if status else []}


def host() -> dict:
    mem = None
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                mem = int(line.split()[1]) * 1024
    except OSError:
        pass
    return {"python": sys.version.split()[0], "platform": platform.platform(), "machine": platform.machine(),
            "cpus": os.cpu_count(), "mem_total_bytes": mem}


def new_run_id(benchmark: str, condition: str) -> str:
    return f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{benchmark}-{condition}-{secrets.token_hex(3)}"


class Run:
    """One run directory. Files are written once; the directory is never reused."""

    def __init__(self, path: Path):
        self.path = Path(path)

    @classmethod
    def create(cls, root: Path, run_id: str) -> "Run":
        path = Path(root) / run_id
        path.mkdir(parents=True, exist_ok=False)
        return cls(path)

    def write_json(self, name: str, obj, *, replace: bool = False):
        p = self.path / name
        if p.exists() and not replace:
            raise ContractError(f"{p} already exists; run files are write-once")
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
        tmp.replace(p)

    def read_json(self, name: str):
        return json.loads((self.path / name).read_text())

    def jsonl(self, name: str):
        p = self.path / name
        if not p.exists():
            return []
        return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]

    def open_jsonl(self, name: str):
        p = self.path / name
        if p.exists():
            raise ContractError(f"{p} already exists; run files are write-once")
        return JsonlWriter(p)

    def seal(self) -> dict:
        """Record hashes of system-facing artifacts before references are read."""
        seal = {"sealed_at": utcnow(), "files": {}}
        for name in SEALED:
            p = self.path / name
            if p.exists():
                seal["files"][name] = file_sha256(p)
        self.write_json("seal.json", seal)
        return seal

    def _input_files(self) -> dict[str, str]:
        """Every attachment copy and event stream under inputs/, by path relative to the run."""
        root = self.path / "inputs"
        return {str(p.relative_to(self.path)): file_sha256(p) for p in sorted(root.rglob("*"))
                if p.is_file() and p != root / "tasks.jsonl"}

    def seal_prepared(self) -> None:
        """Hash the manifest and every system-facing input before any system sees them."""
        self.write_json("prepare.seal.json", {"sealed_at": utcnow(), "files": {
            name: file_sha256(self.path / name) for name in PREPARED}, "inputs": self._input_files()})

    def prepared_integrity(self) -> list[dict]:
        try:
            seal = self.read_json("prepare.seal.json")
        except (OSError, ValueError):
            return [{"level": "error", "code": "integrity.prepare",
                     "message": "Thiếu niêm phong lúc chuẩn bị."}]
        out = []
        for name in PREPARED:
            p = self.path / name
            if name not in seal.get("files", {}) or not p.exists() or file_sha256(p) != seal["files"][name]:
                out.append({"level": "error", "code": "integrity.prepare",
                            "message": f"{name} khác bản niêm phong lúc chuẩn bị."})
        if self._input_files() != seal.get("inputs"):
            out.append({"level": "error", "code": "integrity.prepare_inputs",
                        "message": "Tệp đính kèm hoặc luồng sự kiện khác bản niêm phong lúc chuẩn bị."})
        return out

    def integrity(self) -> list[dict]:
        """Built-in checks: prepared inputs and sealed results unchanged, seal before scoring."""
        out = self.prepared_integrity()
        try:
            seal = self.read_json("seal.json")
        except FileNotFoundError:
            return out + [{"level": "error", "code": "integrity.unsealed", "message": "Lần chạy chưa niêm phong."}]
        for name, sha in seal["files"].items():
            p = self.path / name
            if not p.exists() or file_sha256(p) != sha:
                out.append({"level": "error", "code": "integrity.changed",
                            "message": f"{name} khác bản đã niêm phong."})
        try:
            declared = self.read_json("run.json")["inputs"]
            for rel, key in (("inputs/tasks.jsonl", "tasks_sha256"), ("tasks.jsonl", "index_sha256"),
                             ("keys.json", "keys_sha256")):
                if file_sha256(self.path / rel) != declared[key]:
                    out.append({"level": "error", "code": "integrity.inputs",
                                "message": f"{rel} khác bản kê lúc chuẩn bị."})
        except (OSError, KeyError, ValueError):
            out.append({"level": "error", "code": "integrity.inputs", "message": "Thiếu bản kê đầu vào."})
        score = self.path / "score.json"
        if score.exists():
            try:
                ss = self.read_json("score.seal.json")
                if file_sha256(score) != ss["score_sha256"]:
                    out.append({"level": "error", "code": "integrity.score",
                                "message": "score.json khác bản đã niêm phong sau khi chấm."})
            except (OSError, KeyError, ValueError):
                out.append({"level": "error", "code": "integrity.score", "message": "Thiếu niêm phong điểm."})
            s = json.loads(score.read_text())
            if s.get("references_loaded_at", "") < seal["sealed_at"]:
                out.append({"level": "error", "code": "integrity.order",
                            "message": "Đáp án được đọc trước khi niêm phong."})
        return out


class JsonlWriter:
    def __init__(self, path: Path):
        self.f = path.open("x", encoding="utf-8")

    def write(self, obj):
        self.f.write(json.dumps(obj, ensure_ascii=False, sort_keys=True) + "\n")
        self.f.flush()

    def close(self):
        self.f.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def append_index(root: Path, entry: dict):
    root.mkdir(parents=True, exist_ok=True)
    with (root / "index.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")


def history(root: Path) -> list[dict]:
    """Latest index entry per run, in first-seen order."""
    p = root / "index.jsonl"
    if not p.exists():
        return []
    latest: dict[str, dict] = {}
    for line in p.read_text().splitlines():
        if line.strip():
            e = json.loads(line)
            latest[e["run_id"]] = {**latest.get(e["run_id"], {}), **e}
    return list(latest.values())


def resolve(root: Path, ref: str) -> Run:
    """Accept a run id, a unique id prefix or a directory path."""
    if not ref or not ref.strip():
        # An empty prefix would match every run, and silently pick the only one when there is one.
        raise ContractError("run reference is empty")
    p = Path(ref)
    if p.is_dir() and (p / "run.json").exists():
        return Run(p)
    matches = [d for d in root.iterdir() if d.is_dir() and d.name.startswith(ref)] if root.exists() else []
    if len(matches) != 1:
        raise ContractError(f"run {ref!r} matches {len(matches)} directories")
    return Run(matches[0])


__all__ = ["Run", "RUNS_ROOT", "append_index", "history", "resolve", "new_run_id", "code_state", "host",
           "CONTRACT_VERSION", "utcnow"]
