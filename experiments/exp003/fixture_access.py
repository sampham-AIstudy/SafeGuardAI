"""Keep the previously exposed regression split separate from new acceptance."""

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


REPO = Path(__file__).resolve().parents[2]
EXPERIMENT = "experiments/exp003"
FIXTURE_ROOT = "experiments/fixtures/exp003"
OLD_FIXTURES = f"{FIXTURE_ROOT}/hidden"
NEW_FIXTURES = f"{FIXTURE_ROOT}/hidden-v2"
REGRESSION_REVISION = "d1dbdc132b30e1da46f0bbcd43f3ff61b1350c6d"
CONTRACT = f"{FIXTURE_ROOT}/README.md"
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


def parse_fixture(value: str, name: str, version: int = 1) -> dict:
    payload = json.loads(value)
    if (type(payload.get("schema_version")) is not int or payload["schema_version"] != version
            or payload.get("synthetic") is not True):
        raise ValueError(f"{name}: expected schema {version} synthetic fixture")
    return payload


@dataclass(frozen=True)
class CommittedSplit:
    repo: Path
    fixtures: str
    root: str
    schema: int

    def read(self, name: str) -> dict:
        if name not in FILES:
            raise ValueError("unregistered fixture filename")
        return parse_fixture(git(self.repo, "show", f"{self.fixtures}:{self.root}/{name}"), name, self.schema)

    def verify_files(self) -> None:
        for name in FILES:
            path = f"{self.root}/{name}"
            row = git(self.repo, "ls-tree", self.fixtures, "--", path).split()
            if len(row) != 4 or row[0] != "100644" or row[1] != "blob" or row[3] != path:
                raise ValueError(f"unavailable committed fixture {name}")


@dataclass(frozen=True)
class Acceptance:
    split: CommittedSplit
    plan: str
    lock: str
    digest: str


def regression_split(*, repo: Path = REPO) -> CommittedSplit:
    split = CommittedSplit(repo, REGRESSION_REVISION, OLD_FIXTURES, 1)
    split.verify_files()
    return split


def authorize(plan: str, fixtures: str, lock: str, *, repo: Path = REPO) -> Acceptance:
    plan, fixtures, lock = (commit(repo, item) for item in (plan, fixtures, lock))
    if len({plan, fixtures, lock}) != 3 or fixtures == REGRESSION_REVISION:
        raise ValueError("acceptance requires distinct plan, new fixtures and code-lock commits")
    for before, after in ((plan, fixtures), (plan, lock), (fixtures, "HEAD"), (lock, "HEAD")):
        git(repo, "merge-base", "--is-ancestor", before, after)
    content = git(repo, "show", f"{plan}:{PLAN}")
    if not re.search(r"^Trạng thái \*\*planned\*\*", content, flags=re.MULTILINE):
        raise ValueError("the experiment plan is not planned")
    for path in (PLAN, CONTRACT):
        if git(repo, "rev-parse", f"{plan}:{path}") != git(repo, "rev-parse", f"{lock}:{path}"):
            raise ValueError(f"the locked document differs from the specified revision: {path}")
    digest = lock_digest(repo)
    log = git(repo, "show", f"{lock}:{LOG}")
    fields = (
        f"SHA-256 mã khóa lượt 2: `{digest}`",
        f"Đặc tả công khai lượt 2: `{plan}`",
        f"Tập nghiệm thu lượt 2: `{NEW_FIXTURES}`",
        "Chưa mở nội dung tập ẩn mới trước khi khóa mã.",
    )
    if any(field not in log for field in fields):
        raise ValueError("committed log does not attest to this code, plan and held-out commit")
    git(repo, "diff", "--quiet", lock, "--", EXPERIMENT, *DEPENDENCIES)
    if git(repo, "ls-files", "--others", "--exclude-standard", "--", EXPERIMENT):
        raise ValueError("untracked experiment code beside the locked implementation")
    if git(repo, "rev-parse", f"{fixtures}:{NEW_FIXTURES}") != git(repo, "rev-parse", f"HEAD:{NEW_FIXTURES}"):
        raise ValueError("held-out tree differs from the registered fixture commit")
    split = CommittedSplit(repo, fixtures, NEW_FIXTURES, 2)
    split.verify_files()
    return Acceptance(split, plan, lock, digest)
