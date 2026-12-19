"""Verify locked benchmark files by SHA-256.

A stat cache avoids rehashing unchanged multi-GB files. A cache hit requires
the same device, inode, size, mtime_ns and ctime_ns as at the last full hash. --full
ignores the cache. The mode used is recorded in every run manifest.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

from .contract import LockedFile, digest


def sha256_file(path: Path, chunk: int = 1 << 22) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def _stat_key(st: os.stat_result) -> list:
    # ctime changes on every content or metadata write and cannot be set back with utime.
    return [st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns]


class VerifyCache:
    def __init__(self, path: Path):
        self.path = path
        try:
            self.entries = json.loads(path.read_text())
        except (OSError, ValueError):
            self.entries = {}

    def get(self, abspath: Path, st) -> str | None:
        e = self.entries.get(str(abspath))
        return e["sha256"] if e and e.get("stat") == _stat_key(st) else None

    def put(self, abspath: Path, st, sha: str):
        self.entries[str(abspath)] = {"stat": _stat_key(st), "sha256": sha,
                                      "hashed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.entries, indent=1, sort_keys=True))
        tmp.replace(self.path)


def verify(files: tuple[LockedFile, ...] | list[LockedFile], root: Path, *, full: bool = False,
           cache: VerifyCache | None = None, only: set[str] | None = None) -> dict:
    """Check each locked file. Returns a JSON report; ok is False on any mismatch."""
    results = []
    for f in files:
        if only is not None and f.path not in only:
            continue
        p = root / f.path
        r = {"path": f.path, "expected_sha256": f.sha256, "expected_size": f.size}
        try:
            st = p.stat()
        except FileNotFoundError:
            results.append({**r, "status": "missing"})
            continue
        if not p.is_file() or p.is_symlink():
            results.append({**r, "status": "not_regular_file"})
            continue
        if st.st_size != f.size:
            results.append({**r, "status": "size_mismatch", "size": st.st_size})
            continue
        sha, how = None, "hashed"
        if cache is not None and not full:
            sha = cache.get(p, st)
            how = "stat_cache" if sha else "hashed"
        t0 = time.monotonic()
        if sha is None:
            sha = sha256_file(p)
            if cache is not None:
                cache.put(p, st, sha)
        results.append({**r, "status": "ok" if sha == f.sha256 else "sha256_mismatch", "sha256": sha,
                        "method": how, "seconds": round(time.monotonic() - t0, 3)})
    if cache is not None:
        cache.save()
    return {"ok": all(x["status"] == "ok" for x in results), "full": full,
            "lock_sha256": digest([[f.path, f.sha256, f.size] for f in files if only is None or f.path in only]),
            "files": results}
