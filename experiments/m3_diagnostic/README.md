# M3 · Diagnostic runner for revising an assessment

The runner implements the [protocol](protocol.md) on the package `.local/m3-diagnostic/input-v2`. Each distinct request is sent at most once, traced as soon as its result arrives, and never retried automatically. The runner reads only the three input files, the license and the 12 images after checking their hashes against the manifest, including the hash of `protocol.md`. Only `score.py` reads the answer key, on this machine. Prompts contain only the question, the prior assessment, source ids, source contents and images. Case ids, steps, file names, arms and labels stay in the local trace.

Reused from M3: the generation contract (`MAX_GENERATION` 2,048, `MAX_CONTEXT` 8,192), `final_json`, `ServiceError`, redirect blocking when calling Workers AI, the Omni weight Volume `safeguard-m3-omni-weights` and the Modal base image. Specific to this runner: three GPU classes, because the M3 class accepts two images and has a 90-second limit; a separate Volume for Qwen3-4B and Qwen3-VL-4B-Instruct; and the Clef axis-coverage question.

| File | Role |
| --- | --- |
| `runner.py` | Checks the package, builds 80 requests, limits, tracing, resume, optional run guard, simulated responses, estimate, Clef client |
| `local_controls.py` | Local llama.cpp controls behind the run guard ([local_README.md](local_README.md)) |
| `modal_app.py` | Control weight download, three GPU classes, bounded wait and cancel, entry points for the Lead (fail closed, see below) |
| `score.py` | Blind export, mechanical scores from the local answer key, pairwise arm comparison |
| `template_check.py` | Applies the real chat templates and image processors of the three pinned revisions, counts tokens, no weights needed |
| `test_diagnostic.py` | Offline tests: the runner on a temporary package copy, and the guarded call paths on synthetic fixtures |

Prompts, simulated responses and every string stored in trace rows (skip reasons, format and service errors) are research data. They stay exactly as recorded in earlier runs, in Vietnamese, so traces stay comparable.

## Request plan

| Comparison | Backend | Requests |
| --- | --- | ---: |
| Text, model × reading method | Omni, Qwen3-4B (thinking) | 2 shared first steps + 4 second steps, × 2 reading methods = 6 × 2 per model |
| Text–image, model × reading method | Omni, Qwen3-VL-4B-Instruct | 4 scenes × 2 steps × 2 reading methods = 16 per model |
| Source selection | Clef | 4 scenes × 3 images = 12 |
| Source selection | Omni, hypothesis-testing method | latest image, Clef-selected image, all three images = 12; the answer is shared when Clef selects the latest image |

Total cap 80: Omni 40, Qwen3-4B 12, Qwen3-VL-4B 16, Clef 12. The second step receives the short assessment, state and evidence ids of the same arm's first step. A failed first step passes an empty prior and records `prior_status`. When the first step has not run, the second step is skipped so it runs on resume. The Clef image arm waits for all 3 Clef scores. Selection rule: highest P(full) among images where full is not below partial and unrelated; ties take the newer image; with no eligible image, fall back to the latest image. The all-three-images request keeps the order front, side, top.

## Limits

| Item | Value |
| --- | --- |
| Generation | Greedy, seed 0, at most 2,048 tokens including thinking, 8,192 in total |
| Images | At most 3 images per request, 1 MB, 1,048,576 pixels; original PNG, converted to RGB, default processor of the model |
| Omni | H200, 4 cores, 64 GiB; start ≤ 900 s, each request ≤ 300 s, default phase 3,600 s (ceiling 7,200) |
| 4B controls | A10, 2 cores, 16 GiB; start ≤ 480 s, each request ≤ 150 s, default phase 1,800 s (ceiling 2,400) |
| Clef | Direct call, no Gateway; 45 s per request, budget 24,000 input tokens, 2,000 reserved per request |
| Early stop | Requests exhausted, phase time over, token budget exhausted or 2 consecutive service errors; remaining requests are recorded as `skipped` |
| Container | `max_containers=1`, `retries=0`, `scaledown_window=30`; a late wait is cancelled and the container terminated |

## Run guard

`Runner` accepts an optional `guard`, an open [`experiments.m4.run_guard.Guard`](../m4/run_guard.py) on the same output directory. With a guard, each request is reserved with `before_send` right before its backend is called, and settled with `after_result` only after its trace row is on disk. The stop file, the cumulative time, request and cost limits, and the never-resend rule for lost keys then hold across resumes. A guard refusal becomes a `skipped` row; nothing was sent.

Every real sender calls `run_guard.checkpoint()` before a model load and `run_guard.checkpoint(send=True)` as the last step before a request leaves the process: `LocalEngine` (llama.cpp: right before `Popen`, after the old server is closed, and right before opening the request), `ClefCoverage.__call__` (after building the request), the Modal `remote` closure here, and in M3 `CloudflareClef.__call__` and the Omni closure. Without an open guard and an unused reservation they refuse. `send=True` uses the reservation up, so one `before_send` allows exactly one request, and a second `before_send` is refused while one is pending. Simulated backends need no guard.

**Modal and Cloudflare entry points are fail closed.** `modal_app::main` calls `run_guard.require_active()` first and `modal_app::cache` calls `run_guard.checkpoint(send=True)` (a download is paid Modal CPU time, reserved like a request); both refuse, before reading credentials or spawning anything, because no entry point opens a guard yet. Wiring one needs approved cumulative limits (time, requests, cost, per-request cost) and a stop file; that is a decision for the Lead and the user, not an engineering default.

## Commands

Local checks, no service calls:

```bash
python3 -B -m unittest experiments.m3_diagnostic.test_diagnostic
python3 -B -m experiments.m3_diagnostic.runner .local/m3-diagnostic/offline-02
python3 -B -m experiments.m3_diagnostic.score .local/m3-diagnostic/offline-02
python3 -B -m experiments.m3_diagnostic.runner --estimate [--engine hf] [--speed-from .local/m3-live-paired/trace.jsonl]
# Needs an environment with transformers and the Modal client; uses config files only, no weights.
pixi run --manifest-path .local/m3d-template-env/pixi.toml \
  python -B -m experiments.m3_diagnostic.template_check .local/m3d-template-env/hf
```

The service commands below are the Lead's. They refuse until the entry points are wired to a run guard with approved limits (see *Run guard*). The engine is chosen with `M3D_ENGINE` (default `vllm`, or `hf`) and shared by all three models. The Omni weights must already be in the Volume through the M3 download step. The Clef arm reads `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` from the environment. Runs can be split into batches and resumed: a sent request, even a failed one, is never sent again.

```bash
modal run -m experiments.m3_diagnostic.modal_app::cache          # downloads ~15.8 GiB of control weights on CPU
M3D_ENGINE=vllm modal run -m experiments.m3_diagnostic.modal_app::main \
  --output .local/m3-diagnostic/live-01 --only clef,omni
M3D_ENGINE=vllm modal run -m experiments.m3_diagnostic.modal_app::main \
  --output .local/m3-diagnostic/live-01 --resume --only qwen3_4b,qwen3_vl_4b
python3 -B -m experiments.m3_diagnostic.score .local/m3-diagnostic/live-01
```

`--omni-seconds` and `--control-seconds` set phase limits within the ceiling. A resume must use the same engine; the manifest records each batch.

## Estimate

Modal list prices checked on 15/12/2026: H200 0.001386 USD/s, A10 0.000275 USD/s, 0.0000131 USD/core/s, 0.00000222 USD/GiB/s. Volumes are free up to 1 TiB/month, so the extra ~15.8 GiB of controls adds no storage fee according to the price list. Generation speed and load time below are unmeasured assumptions; the expectation uses 1,500 output tokens for thinking models and 400 for Qwen3-VL Instruct. Caps use the default phase limits plus 90 s to keep and cancel the container.

| Engine | Omni expected | Controls expected | Total expected | Cap from phase limits |
| --- | ---: | ---: | ---: | ---: |
| vLLM (80 and 60 tokens/s, load 600 and 180 s) | 2.50 USD | 0.32 USD | **2.82 USD** | **7.11 USD** |
| transformers (15 and 30 tokens/s, load 300 and 90 s) | 5.83 USD, phase ends before all 40 requests | 0.40 USD | 6.23 USD | 7.11 USD |

Clef: expected ~13,200 tokens (~180 neurons), cap 24,000 tokens (~327 neurons), below the free 10,000 neurons per day; the neuron ratio comes from the M3 estimate. Not included: building the container image, CPU time to download control weights (at most ~0.04 USD with the 900 s cap) and technical check runs. Rerun `--estimate --speed-from` with the real trace of the paired M3 run before sending.

## Output format

The output directory is new, owner-only permissions.

- `manifest.json`: schema `m3-diagnostic-run-v1`, simulated flag, protocol hash, manifest and file hashes of the package, models with revisions, request caps and phase limits, generation settings, Clef settings, the system prompt of each family × reading method, code hashes, and the `runs` list (start time, git HEAD, `only`, phase limits, engine, pins, hardware).
- `trace.jsonl`: one row per request key `<backend>|<text|image|rank>|<direct|hypothesis|coverage>|<case or group>|<step>`. Main fields: `status` (`ok`, `format_error`, `model_error`, `service_error`, `skipped`, `reused`), `request` exactly as sent with images replaced by SHA-256 and size, `request_sha256`, `prior` and `prior_status`, `raw` verbatim including thinking, `answer` after the format check, `unknown_ids`, `error`, `usage` (input/output tokens, generation time, `wall_ms`, load time on the first request, GPU, package versions, `finish_reason` with vLLM), `selection` for the Clef arm, `result` with `choice` and three probabilities for Clef.
- `summary.json`: per backend, status counts, requests sent, tokens, wall seconds, generation seconds, load seconds, the USD estimate at list price for the real waiting time, Clef neurons.
- `guard.json` (guarded runs only): the cumulative ledger of the run guard.
- `score.py` adds `blind.jsonl` (shuffled order, no model or reading method), `blind-key.local.json` to join after the annotation is final, and `scores.local.json`: state, action and cited-id scores for text; pass by pair; per-axis scores, trajectories (fixed, kept correct, kept wrong, flipped a correct conclusion) and the I1, I2 citation conditions at the second step; coverage of the selected image, chance-correct when a view is missing; better/equal/worse counts for each comparison. Target, role, value, scope and equivalent evidence need human annotation on the blind copy.

## Known configuration differences

- The protocol only names the symbols `+/-/0/?`. The image prompt adds the sign direction: centre of the asked object relative to the centre of the reference object. The text prompt adds the meaning of the three states in the order of the question. The Clef instruction adds the same axis colour convention as Omni.
- Omni and Qwen3-VL both produce 484 tokens per 720×720 image with the default processor; the longest prompt is 1,767 tokens. The fast image processor is loaded by default in transformers 4.57.
- Qwen3-4B here uses BF16 `Qwen/Qwen3-4B` `1cfa9a72…`, unlike the GGUF Q4_K_M of M1/M2. Qwen3-VL-4B-Instruct uses `ebb281ec…`. Omni runs on H200, the controls on A10; BF16 precision for all three.
- The vLLM pins follow what the Lead was trying in M3 (`vllm==0.14.1`, `transformers==4.57.6`); the transformers pins keep the committed M3 versions. Both are pinned separately here.

## Not yet checked

No weights loaded or generation on a GPU yet, no container image built, no Clef call with the coverage question. The vLLM path is only checked with a fake module; the transformers path repeats the M3 approach, whose first paired run hit a service error of unknown cause. Speed, load time, Clef tokens per image and real cost wait for a real run.
