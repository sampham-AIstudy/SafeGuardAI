"""Authorize the held-out split before touching files from its handoff."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


REPO = Path(__file__).resolve().parents[2]
CODE = "experiments/exp004"
DOCS = "docs/experiments/EXP-004-assessment-independence"
PLAN, REGISTRATION, LOG = (f"{DOCS}/{name}" for name in ("plan.md", "fixtures-lock.md", "log.md"))
FILES = ("cases.jsonl", "labels.jsonl", "expected.jsonl")


def lock_digest(repo=REPO):
    digest = sha256()
    for path in sorted((repo / CODE).glob("*.py")):
        digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


def git(repo, *args):
    result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise ValueError(f"git {' '.join(args)} failed ({result.returncode}): {result.stderr.strip()}")
    return result.stdout.strip()


def explicit_commit(repo, revision):
    if not revision or not re.fullmatch(r"[0-9a-f]{7,40}", revision):
        raise ValueError("supply separate plan, fixture registration and code lock commits")
    return git(repo, "rev-parse", "--verify", f"{revision}^{{commit}}")


@dataclass(frozen=True)
class Authorization:
    plan: str
    registration: str
    lock: str
    digest: str
    manifest_hash: str


def authorize(plan, registration, lock, *, repo=REPO):
    plan, registration, lock = (explicit_commit(repo, arg) for arg in (plan, registration, lock))
    if len({plan, registration, lock}) != 3:
        raise ValueError("plan, registration and code lock must be distinct")
    for earlier, later in ((plan, registration), (registration, lock), (lock, "HEAD")):
        git(repo, "merge-base", "--is-ancestor", earlier, later)
    if not re.search(r"^Trạng thái \*\*planned\*\*", git(repo, "show", f"{plan}:{PLAN}"), re.MULTILINE):
        raise ValueError("the chosen plan is not planned")
    for path, ref in ((PLAN, plan), (REGISTRATION, registration)):
        if git(repo, "rev-parse", f"{ref}:{path}") != git(repo, "rev-parse", f"{lock}:{path}"):
            raise ValueError(f"wrong version of locked document: {path}")
    hashes = re.findall(r"^`([0-9a-f]{64})`$", git(repo, "show", f"{registration}:{REGISTRATION}"), re.MULTILINE)
    if len(hashes) != 1:
        raise ValueError("the public registration must contain one manifest digest")
    manifest_hash, = hashes
    digest = lock_digest(repo)
    log = git(repo, "show", f"{lock}:{LOG}")
    required = (f"SHA-256 mã khóa: `{digest}`", f"Kế hoạch: `{plan}`",
                f"Chốt tập ẩn: `{registration}`", f"SHA-256 manifest: `{manifest_hash}`",
                "Chưa mở nội dung tập ẩn trước khi khóa mã.")
    if any(item not in log for item in required):
        raise ValueError("the committed log does not match the code digest or has no unopened-set attestation")
    git(repo, "diff", "--quiet", lock, "--", CODE)
    if git(repo, "ls-files", "--others", "--exclude-standard", "--", CODE):
        raise ValueError("untracked experiment modules beside the code lock")
    return Authorization(plan, registration, lock, digest, manifest_hash)


def records(raw, name):
    result = []
    for number, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        value = json.loads(line)
        if type(value["schema_version"]) is not int or value["schema_version"] != 1 or value["synthetic"] is not True:
            raise ValueError(f"{name}:{number}: expected synthetic schema 1")
        result.append(value)
    return result


@dataclass(frozen=True)
class Handoff:
    root: Path
    hashes: dict

    @classmethod
    def open(cls, directory, auth):
        raw = (directory / "MANIFEST.sha256").read_bytes()
        if sha256(raw).hexdigest() != auth.manifest_hash:
            raise ValueError("the handoff manifest does not match preregistration")
        rows = raw.decode("ascii").splitlines()
        if len(rows) != len(FILES):
            raise ValueError("unexpected manifest length")
        hashes = {}
        for line, name in zip(rows, FILES):
            expected = re.fullmatch(r"([0-9a-f]{64})  " + re.escape(name), line)
            if not expected:
                raise ValueError(f"invalid manifest entry for {name}")
            hashes[name] = expected[1]
        return cls(directory, hashes)

    def read(self, name):
        if name not in FILES:
            raise ValueError("unregistered fixture filename")
        raw = (self.root / name).read_bytes()
        if sha256(raw).hexdigest() != self.hashes[name]:
            raise ValueError(f"fixture checksum mismatch for {name}")
        return records(raw, name)
