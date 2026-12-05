"""Read only the committed split chosen by the experiment stage."""

import json
from pathlib import PurePosixPath
import subprocess


FIXTURES = "experiments/fixtures/exp002"
PLAN = "docs/experiments/EXP-002-hybrid-retrieval/plan.md"
LOG = "docs/experiments/EXP-002-hybrid-retrieval/log.md"


def git(repo, *args):
    result = subprocess.run(
        ["git", *args], cwd=repo, check=False, text=True, capture_output=True, encoding="utf-8",
    )
    if result.returncode:
        raise ValueError(f"Git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def read_split(repo, revision, split, filenames):
    root = f"{FIXTURES}/{split}"
    if any(PurePosixPath(name).name != name or not name.endswith(".jsonl") for name in filenames):
        raise ValueError("expected plain JSON Lines fixture filenames")
    paths = {name: f"{root}/{name}" for name in filenames}
    for path in paths.values():
        entry = git(repo, "ls-tree", revision, "--", path).split()
        if len(entry) != 4 or entry[0] not in {"100644", "100755"} or entry[1] != "blob" or entry[3] != path:
            raise ValueError(f"missing committed fixture {path}")
    return {
        name: [json.loads(line) for line in git(repo, "show", f"{revision}:{path}").splitlines() if line]
        for name, path in paths.items()
    }


def read_dev(repo, filenames):
    revision = git(repo, "rev-parse", "HEAD^{commit}").strip()
    return revision, read_split(repo, revision, "dev", filenames)


def read_test(repo, filenames, *, reviewed_plan, freeze_marker):
    if not reviewed_plan:
        raise ValueError("held-out run requires the accepted plan commit")
    approved = git(repo, "rev-parse", "--verify", f"{reviewed_plan}^{{commit}}").strip()
    revision = git(repo, "rev-parse", "HEAD^{commit}").strip()
    if git(repo, "rev-parse", f"{approved}:{PLAN}") != git(repo, "rev-parse", f"{revision}:{PLAN}"):
        raise ValueError("the committed plan differs from the accepted plan")
    if freeze_marker not in git(repo, "show", f"{revision}:{LOG}"):
        raise ValueError("the committed experiment log must register the parameter digest")
    return revision, read_split(repo, revision, "test", filenames)
