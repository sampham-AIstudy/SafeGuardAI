# M3 · Local controls

Run from the repository root with Python 3.11 or later, CUDA on WSL and the GGUF artifacts already used in M1. The runner checks the SHA-256 of the package, the weights and the image projector, and records the version and hashes of the llama.cpp binary and libraries. The server listens on `127.0.0.1` only, network downloads are off, and at most one model is on the GPU at a time. The output directory must be new.

```bash
python3 -B -m experiments.m3_diagnostic.local_controls .local/m3-diagnostic/controls-local-replay
python3 -B -m experiments.m3_diagnostic.local_verify .local/m3-diagnostic/controls-local-replay
```

## Run guard

`local_controls` opens an [`experiments.m4.run_guard`](../m4/run_guard.py) guard before anything else. Every model load and every request passes the guard inside `LocalEngine`: `run_guard.checkpoint()` right before `Popen` (after the old server is closed) and `run_guard.checkpoint(send=True)` right before the request is opened. A direct call to the engine without an open guard and an unused reservation is refused before llama.cpp starts or a request leaves the process, and one reservation allows exactly one request.

- **Shared stop file and lock.** The default stop file is `.local/m4/dere.STOP`, shared with DeReLab because both use the same GPU and llama.cpp runtime. One stop file and one lock (`.local/m4/dere.STOP.guard/`) cover every local llama.cpp run. `--stop-file` selects another file.
- **Limits.** Cumulative across runs in `guard.json`: 3,600 seconds (the default phases of Qwen3-4B and Qwen3-VL-4B), 28 requests (12 + 16 from the protocol table), 150 seconds per request, 0 USD. Limits cannot change on resume.
- **Resume.** A directory with progress needs `--resume`. A request sent without a recorded result is never sent again. Resume never clears a stop; use `python3 -B -m experiments.m4.run_guard check|clear`.
- **Exit codes.** 4 when refused to start, 3 when stopped. Neither is a signal to restart automatically.

## Requests and outputs

12 text requests and 16 text–image requests use the same identifiers, sources, prompts and JSON reader as the Omni arm. The second step carries the assessment of the same revision and reading method. The two text cases share the first step. Generation is deterministic, seed 0, window 8,192 tokens, at most 2,048 generated tokens including thinking. Qwen3-4B has thinking on; Qwen3-VL-4B is the Instruct build. The runner keeps the raw output and records the status when the cap is hit. Requests are never retried automatically.

- `manifest.json` holds the actual model revisions, context, planned parameters, code hashes and package hashes.
- `trace.jsonl` holds the text, ordered image hashes, prior assessment, raw output, parsed JSON, time and tokens of each request. Join with Omni by the key part after the model arm name. At the second step each model receives its own prior assessment, so this part may differ between models.
- `summary.json` holds request counts, resources and the guard summary. `guard.json` holds the cumulative guard ledger. `compliance.local.json` holds the check against the plan. `scores.local.json` holds the mechanical scores. `blind.jsonl` and `blind-key.local.json` separate outputs so explanations are annotated before the arm mapping is opened.

Both controls are GGUF Q4_K_M, with a Q8_0 image projector, served by llama.cpp CUDA on a 6 GiB GPU. The planned BF16 builds need other weights and another environment. Checkpoint name, chat template, tokenizer, image processing and runtime are also part of the configuration; the comparison with Omni estimates the effect of the whole serving configuration. Two extra explanatory sentences about the text state and the image axis direction are shared with the Omni runner. Token counts across environments depend on the tokenizer and image processing. Mechanical scores do not check the meaning of the evidence or generalization to new data.
