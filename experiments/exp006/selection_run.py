"""The registered EXP-006 Jev selection run on the 84 development cases.

Usage (the key is read from the environment, never printed or logged):
  env JEV_API_KEY="$(cat KEYFILE)" python3 -B -m experiments.exp006.selection_run \\
      --registration SHA --out DIR --tokens tokens.json

It refuses to start unless the registration commit is an ancestor of HEAD and the code, the case
file and the registration are byte-identical to that commit. Only development prefixes (`synthetic`)
are sent. Each POST result is written before the next one starts.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time

from experiments.exp006 import branches, jev
from experiments.exp006.candidates import Prefix

CASES = Path("experiments/fixtures/exp006/development/cases.jsonl")
CASES_SHA = "f26d1f6fd091f7c8dceffc5f8c0dc28ad1e87fdb840e223f367b859908ffdee0"
REGISTRATION = Path("docs/experiments/EXP-006-relation-extraction/jev-selection-registration.md")
PRIOR_TOKENS = 3239  # 0.000136 USD of EXP-006 feasibility-probe spending (a310911), at 0.042 USD per million
PRIOR_NOTE = "EXP-006 relation-feasibility probe a310911, about 0.000136 USD"
MILESTONES = (1, 2, 3)
SELECTION_STOP_USD = 0.20
FIT_SLOPE, FIT_INTERCEPT = 1.0384, 282.7  # billed Jev tokens ~ slope x Qwen tokens + intercept, per POST (a0ae3f3 fit)


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def check_registration(sha):
    if git("branch", "--show-current") != "g3m":
        raise SystemExit("must run on branch g3m")
    subprocess.run(["git", "merge-base", "--is-ancestor", sha, "HEAD"], check=True)
    paths = ["experiments/exp006", str(CASES), str(REGISTRATION)]
    subprocess.run(["git", "diff", "--exit-code", sha, "--", *paths], check=True)
    if git("status", "--porcelain", "--", *paths):
        raise SystemExit("code, cases or registration differ from the registration commit")
    text = REGISTRATION.read_text(encoding="utf-8")
    if CASES_SHA[:8] not in text or jev.MODEL not in text:
        raise SystemExit("registration must name the pinned cases hash and model")


def load_prepared():
    raw = CASES.read_bytes()
    if sha256(raw).hexdigest() != CASES_SHA:
        raise SystemExit("cases.jsonl does not match the registered hash")
    rows = [json.loads(line) for line in raw.splitlines()]
    if len(rows) != 84 or not all(row["synthetic"] is True for row in rows):
        raise SystemExit("expected 84 synthetic cases")
    return {(row["case_id"], m): branches.Prepared.from_prefix(Prefix.from_case(row, m))
            for row in rows for m in MILESTONES}, [row["case_id"] for row in rows]


def schedule(case_ids):
    """First the smoke stage (first case, A, three milestones), then case, milestone, A then C."""
    first = case_ids[0]
    smoke = [(first, m, "A") for m in MILESTONES]
    rest = [(c, m, b) for c in case_ids for m in MILESTONES for b in "AC" if (c, m, b) not in smoke]
    return smoke, rest


def project_usd(smoke_tokens, tokens_json):
    """Dev-run cost from the six smoke POSTs (A) and the registered fit applied to C's Qwen counts."""
    per_milestone = {m: sum(t) / len(t) for m, t in smoke_tokens.items()}
    a = sum(per_milestone[m] * 84 * 2 for m in MILESTONES)
    c = sum((FIT_SLOPE * q + FIT_INTERCEPT) * 2 for key, (_, q) in tokens_json.items() if key.startswith("C|"))
    return (a + c) * float(jev.PRICE_PER_TOKEN), a, c


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--registration", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--tokens", required=True)
    parser.add_argument("--ledger", default=str(jev.DEFAULT_LEDGER))
    args = parser.parse_args(argv)
    check_registration(args.registration)
    prepared, case_ids = load_prepared()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows_path = out / "jev-rows.jsonl"
    done = set()
    if rows_path.exists():
        done = {(r["case_id"], r["milestone"], r["branch"], r["pass"])
                for r in map(json.loads, rows_path.read_text(encoding="utf-8").splitlines())}
    ledger = jev.Ledger(args.ledger)
    seeded = ledger.ensure_prior(PRIOR_TOKENS, PRIOR_NOTE)
    print("ledger seeded with prior spending" if seeded else "ledger already seeded", flush=True)
    client = jev.JevClient(allow_jev=True, ledger=ledger)
    tokens_json = json.loads(Path(args.tokens).read_text())
    smoke, rest = schedule(case_ids)
    started = time.monotonic()

    def run(case_id, milestone, branch):
        """Both passes of one payload, each written before the next POST. Returns tokens per pass."""
        scene = prepared[case_id, milestone]
        tokens = []
        for number in (1, 2):
            if (case_id, milestone, branch, number) in done:
                continue
            reply = client.fetch(branch, scene)
            with rows_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps({
                    "case_id": case_id, "milestone": milestone, "branch": branch, "pass": number,
                    "probabilities": reply.probabilities, "attempts": list(reply.attempts),
                    "input_tokens": reply.input_tokens, "error": reply.error,
                }, ensure_ascii=False) + "\n")
            tokens.append(reply.input_tokens or 0)
        return tokens

    smoke_tokens = {}
    try:
        for case_id, milestone, branch in smoke:
            tokens = run(case_id, milestone, branch)
            if len(tokens) == 2:
                smoke_tokens[milestone] = tokens
        if smoke_tokens:
            if set(smoke_tokens) != set(MILESTONES) or not all(all(t) for t in smoke_tokens.values()):
                raise jev.JevStopped("smoke stage did not return metered tokens at every milestone")
            usd, a, c = project_usd(smoke_tokens, tokens_json)
            report = {"projected_usd": usd, "projected_A_tokens": a, "projected_C_tokens": c,
                      "smoke_tokens": smoke_tokens, "posts": client.posts}
            (out / "smoke-projection.json").write_text(json.dumps(report, indent=1))
            print("smoke projection USD", round(usd, 4), flush=True)
            if usd > SELECTION_STOP_USD:
                raise jev.JevStopped(f"projected selection cost {usd:.3f} USD exceeds {SELECTION_STOP_USD} USD")
        for number, (case_id, milestone, branch) in enumerate(rest, 1):
            run(case_id, milestone, branch)
            if number % 24 == 0:
                print("posts", client.posts, "run tokens", client.input_tokens,
                      "ledger USD", round(client.committed_tokens() * float(jev.PRICE_PER_TOKEN), 4), flush=True)
    except jev.JevStopped as stop:
        (out / "stopped.json").write_text(json.dumps({"reason": str(stop), "attempts": list(stop.attempts),
                                                      "posts": client.posts}, ensure_ascii=False))
        print("STOPPED:", stop, flush=True)
        return 3
    summary = {"posts": client.posts, "input_tokens": client.input_tokens, "uncertain_tokens": client.uncertain_tokens,
               "cost_usd_billed": float(client.cost_usd), "ledger_total_tokens": client.committed_tokens(),
               "ledger_usd": client.committed_tokens() * float(jev.PRICE_PER_TOKEN),
               "elapsed_seconds": time.monotonic() - started}
    (out / "runtime.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
