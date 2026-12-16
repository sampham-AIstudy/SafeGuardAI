# M4 · Local DeReLab probe

Design and rationale are in the [M4 history](../../docs/experiments/m4-lich-su.md), section *Tách tác dụng của lịch sử và dự đoán cũ*, part *Phạm vi 4B*. The probe checks the run path and gives a first signal on the M4 question: when new information arrives, does the model correctly change the steps that must change and keep the steps that must stay, and does carrying the model's own previous prediction change the result. This is a small development sample. Results are not used to choose a configuration or to generalize.

## Data and lock

- **Source.** The six main JSON files of [DeReLab](https://github.com/Jayanta47/DeReLab/tree/21d8e471005354859a4ff0947123a3a1d412b69e/datasets) at commit `21d8e471005354859a4ff0947123a3a1d412b69e`, CC BY 4.0 license. The shuffled-order, regenerated and real-entity variants are left out. The reader checks the Git blob id of each file and of LICENSE before use.
- **Groups and split.** Each sample is one graph. The content key is the SHA-256 of the set of released edge sentences. No two samples share content across files. A group goes to `dev` when its hash salted with `m4-dere-split-v1|` is below 0.2; the rest is held out for evaluation. Dev counts across the six tiers: 28, 35, 36, 27, 22, 28 out of 150.
- **Probe sample.** Within the dev part of each tier, the first two graphs by hash salted with `m4-dere-probe-v1|`. The selection reads no labels or model outputs; a test confirms that flipping every label leaves the selection unchanged. The lock was written before any model run at `.local/m4/dere-lock/lock.json`.
- **Change and keep.** Each hypothesis segment starts at `initial_answer` and resets the previous step. At each `update_answer`, the label is compared with the label just before it in the same segment. The six files hold 2,436 change steps and 9,246 keep steps, of which 1,621 keep steps have a `weaken` effect, matching the section *Khảo sát và kiểm trực tiếp* of the [M4 history](../../docs/experiments/m4-lich-su.md).

## Three predictions

The same Qwen3-4B Q4_K_M with thinking on, through the M3 llama.cpp CUDA server, loopback only, deterministic generation, seed 0, at most 2,048 generated tokens, context 8,192, 150 seconds per request, no automatic retry.

- **Reread (`reread`).** All user information up to step t, verbatim, without the questions of earlier turns and the effect questions. The question of step t stays verbatim.
- **Carry (`carry`).** The same prompt plus exactly one sentence with the `reread` answer at step t-1. When the previous step has no valid answer, that sentence says `not available`.
- **Keep (`keep`).** No model call; takes the `reread` answer at step t-1.

Prompts contain no labels, effects, update types, distances, configurations, sample ids or file names. The scanner checks the 13,268 prompts that can be built from the six files and every request actually sent. Effect questions are never asked. Prompt texts and the parse error strings stored in trace rows are research data and stay unchanged.

## Commands

Run from the repository root. The lock directory must be new.

```bash
python3 -B -m experiments.m4.dere_data .local/m4/dere-lock-replay      # relock, compare with lock.json
python3 -B -m unittest experiments.m4.dere_test
python3 -B -m experiments.m4.dere_run .local/m4/dere-probe-replay
python3 -B -m experiments.m4.dere_score .local/m4/dere-probe-replay
```

The release goes in `.local/m4/dere-input/upstream`, with the same directory tree as the authors' repository.

## Stop, resume and limits

[`run_guard.py`](run_guard.py) opens before the model server. When it refuses, the run exits with code 4 and sends nothing. When stopped, it exits with code 3. Exit code 3 or 4 means: do not restart automatically.

- **In-process gate.** `LocalEngine` (shared with the M3 local controls) calls `run_guard.checkpoint()` right before starting llama.cpp (after closing the old server) and `run_guard.checkpoint(send=True)` right before a request is opened. Without an open guard and an unused reservation it refuses, one reservation allows exactly one request, and a second reservation is refused while one is pending, so calling the engine directly cannot bypass the stop file or the limits. The llama.cpp server pid is recorded in the active guard as soon as it starts.
- **Shared lock.** Every run holds the lock `.local/m4/dere.STOP.guard/` while it runs, so only one guarded local run is active at a time, across all run directories. The M3 local controls use the same stop file and lock by default. A run that dies uncleanly (SIGKILL, power loss) is detected on the next open, from any directory: the stop file is written, the in-flight request is charged, and starting is blocked while a child process is still alive.
- **Stop.** `python3 -B -m experiments.m4.run_guard stop .local/m4/dere.STOP "reason"`. The runner checks right before reserving a request, again before loading the model and again right before the request leaves the process. SIGTERM, SIGINT, SIGHUP, two consecutive service errors (counted across runs), an abnormal error or an unfinished request at exit also write this file. An empty, `{}` or unreadable file still means stopped.
- **Clearing is a separate command.** The run command cannot clear a stop. The old `--clear-stop` is always refused. An authorized person reads the stop file and its id with `python3 -B -m experiments.m4.run_guard check .local/m4/dere.STOP`, then clears it with `python3 -B -m experiments.m4.run_guard clear .local/m4/dere.STOP <stop-id> "<authorizing evidence>"`. Clearing is refused when the evidence is blank, the id does not match the current file (so replaying an old clear command cannot clear a newer stop), a run is active, or a child process of the previous run is still alive. The evidence is recorded in the shared ledger and in the next run in `guard.json`. Clear first renames the stop file to `dere.STOP.clearing`, then records the clearance and deletes it: a stop written meanwhile stays at `dere.STOP`, and the `.clearing` file still counts as a stop, so an interrupted clear leaves the experiment stopped. The next clear puts it back and asks to check again.
- **Resume.** A directory with progress needs `--resume`. A key that was sent without a recorded result is never sent again and is reported in `lost_not_resent`.
- **Cumulative limits.** `guard.json` keeps run time (model loads included, pauses between runs excluded), request count and cost across all runs. Each request is reserved before sending, together with the maximum cost of one request `--call-cost-usd`. The reservation is replaced by a measured cost only after the trace row is written. A missing measurement, a service error or an unfinished request keeps the maximum. Limits cannot be raised on resume. Defaults: 4 hours, requests equal to the number of planned calls, 0 USD. `--max-requests 0` means send nothing.
- **Old directory without `guard.json`.** Requires reconciled usage together with `--resume`: `--legacy-requests` (an integer, not below the number of trace rows), `--legacy-elapsed-seconds` (greater than 0), `--legacy-cost-usd` and a non-blank `--legacy-source`. Any missing item is refused. The keys lost in an old run are unknown, so they are not blocked individually from being resent. They only count against the request cap.
- **Status.** `python3 -B -m experiments.m4.run_guard status <run-directory>`.

This mechanism covers the local runners that use the shared stop file and every sender that calls `run_guard.checkpoint()`. It does not block other commands that use the GPU, does not tell who runs the clear command, and does not replace asking the user before clearing. The M3 Modal and Cloudflare entry points refuse until they are wired to a guard with approved limits.

## Outputs

- `manifest.json`: lock and file hashes, weights, llama.cpp version and hash, server command, generation parameters, prompts, code hashes, HEAD, each run batch.
- `trace.jsonl`: one row per key `graph|conversation|step|arm`, with the verbatim request and its hash, the carried prediction, the label-leak scan result, the raw output, the parsed answer, status, tokens and time. The trace holds no labels.
- `summary.json`: request counts by status, tokens, generation time, stop reason and the cumulative guard figures.
- `guard.json`: limits, each run (start, last activity, how it ended, child process pids, earlier stop clearances with their evidence), requests sent, unrecorded requests, cost, consecutive service errors, figures imported from an old trace.
- `.local/m4/dere.STOP.guard/state.json`: the shared ledger, with the active run, earlier runs and every stop clearance.
- `scores.json`: first-step accuracy, accuracy on change and keep steps, their unweighted mean, both steps correct, valid-output rate, paired `carry` versus `reread`, agreement with the prior prediction when that prediction was right or wrong, split by effect and update type, with 95% confidence intervals resampled by graph.

## Limitations

- The authors' repository at this commit has no evaluation code or original prompts. The prompts here were written by the team, so scores are not comparable with the paper.
- The `initial_answer` label is always `yes` in all six files. The first-step score does not measure understanding.
- Reread and carry share the previous-step prediction of `reread`, so the comparison isolates showing the prediction; it does not simulate a chain carried over many steps.
- Small sample, change/keep distribution uneven across tiers, and the two easy default graphs that were selected have no change step. No reselection by label.
- Templated, public, English synthetic data that may already be in training data. Labels come from a graph algorithm and were not checked against people.
