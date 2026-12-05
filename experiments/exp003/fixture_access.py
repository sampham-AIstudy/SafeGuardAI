"""Allow reading committed held-out files only after the planned run is locked."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


REPO = Path(__file__).resolve().parents[2]
EXPERIMENT = "experiments/exp003"
FIXTURES = "experiments/fixtures/exp003/hidden"
DOCS = "docs/experiments/EXP-003-closed-loop-minimal"
PLAN = f"{DOCS}/plan.md"
LOG = f"{DOCS}/log.md"
DEPENDENCIES = ("experiments/exp001/scoring.py", "simulator/replay.py")
FILES = ("cases.json", "labels.json", "expected.json")


def lock_digest(repo: Path = REPO) -> str:
    paths = [path.relative_to(repo).as_posix() for path in (repo / EXPERIMENT).glob("*.py")]
    digest = sha256()
    for name in sorted((*paths, *DEPENDENCIES)):
        digest.update(name.encode() + b"\0" + (repo / name).read_bytes() + b"\0")
    return digest.hexdigest()


def git(repo, *args):
    command = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if command.returncode:
        raise ValueError(f"git {' '.join(args)} failed ({command.returncode}) {command.stderr.strip()}")
    return command.stdout.strip()


def commit(repo, revision):
    if not revision or not re.fullmatch(r"[a-fA-F0-9]{7,40}", revision):
        raise ValueError("use explicit plan, held-out and code-lock commit hashes")
    return git(repo, "rev-parse", "--verify", f"{revision}^{{commit}}")


def parse_fixture(value: str, name: str) -> dict:
    payload = json.loads(value)
    if type(payload.get("schema_version")) is not int or payload["schema_version"] != 1 or payload.get("synthetic") is not True:
        raise ValueError(f"{name}: expected schema 1 synthetic fixture")
    return payload


@dataclass(frozen=True)
class AuthorizedSplit:
    repo: Path
    plan: str
    fixtures: str
    lock: str
    digest: str

    def read(self, name: str) -> dict:
        if name not in FILES:
            raise ValueError("unregistered fixture filename")
        return parse_fixture(git(self.repo, "show", f"{self.fixtures}:{FIXTURES}/{name}"), name)


def authorize(plan: str, fixtures: str, lock: str, *, repo: Path = REPO) -> AuthorizedSplit:
    plan, fixtures, lock = (commit(repo, item) for item in (plan, fixtures, lock))
    for before, after in ((plan, fixtures), (fixtures, lock), (lock, "HEAD")):
        if before == after:
            raise ValueError("plan, fixtures and lock must be separate commits")
        git(repo, "merge-base", "--is-ancestor", before, after)
    content = git(repo, "show", f"{plan}:{PLAN}")
    if not re.search(r"^Trạng thái \*\*planned\*\*", content, flags=re.MULTILINE):
        raise ValueError("the experiment plan is not planned")
    if git(repo, "rev-parse", f"{plan}:{PLAN}") != git(repo, "rev-parse", f"{lock}:{PLAN}"):
        raise ValueError("the locked plan differs from the specified plan")
    digest = lock_digest(repo)
    log = git(repo, "show", f"{lock}:{LOG}")
    fields = (
        f"SHA-256 mã khóa: `{digest}`",
        f"Kế hoạch chấm: `{plan}`",
        f"Tập chấm ẩn: `{fixtures}`",
        "Chưa mở nội dung tập ẩn trước khi khóa mã.",
    )
    if any(field not in log for field in fields):
        raise ValueError("committed log does not attest to this code, plan and held-out commit")
    git(repo, "diff", "--quiet", lock, "--", EXPERIMENT, *DEPENDENCIES)
    if git(repo, "ls-files", "--others", "--exclude-standard", "--", EXPERIMENT):
        raise ValueError("untracked experiment code beside the locked implementation")
    if git(repo, "rev-parse", f"{fixtures}:{FIXTURES}") != git(repo, "rev-parse", f"{lock}:{FIXTURES}"):
        raise ValueError("held-out tree differs from the registered fixture commit")
    for name in FILES:
        path = f"{FIXTURES}/{name}"
        row = git(repo, "ls-tree", fixtures, "--", path).split()
        if len(row) != 4 or row[0] != "100644" or row[1] != "blob" or row[3] != path:
            raise ValueError(f"unavailable committed fixture {name}")
    return AuthorizedSplit(repo, plan, fixtures, lock, digest)
