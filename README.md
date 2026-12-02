# mini-safeguard

SafeGuard is a research project for detecting scams in Vietnamese conversations as messages arrive. Partner applications send permitted messages and attachments. SafeGuard assesses the observed conversation and returns a warning action for the partner to display.

## Jev conversation service

The current service exposes scoped event ingestion, assessment jobs and a warning feed. Its engine composes a typed Jev provider with replaceable context selection, processing, state storage and warning policy. Use the [service integration guide](docs/service-v1.md) for the loopback integration, locked processing profiles and verification commands.

## Historical demo architecture

![Owner's SafeGuard architecture](docs/assets/architecture.png)

| Block | Responsibility |
|---|---|
| **Partner API and Ingress** | Admit scoped events and originals, enforce input limits, and preserve per-conversation order. |
| **Adapter** | Receive source events through Gateway and convert them through Norm. Preserve identity, provenance, and attachment references. |
| **Memory** | Keep scoped conversation state in Conversation Status and original bytes in Original Assets. The local backend uses SQLite and files. |
| **Detection** | Run the detection agent on the permitted conversation prefix and commit a validated assessment with source references. |
| **Warning Policy** | Convert a committed assessment into a warning action and retain its own warning history. |

The detection agent is the system that combines a model, an execution harness, and permitted evidence tools. The model proposes a tool request or an assessment. The harness prepares context, runs the model and tool loop, enforces execution limits, validates the result, and handles state through Memory. `AgentController`, `ExecutionHost`, and `ModelAccess` have distinct roles within the harness. [Runtime assembly](src/safeguard/runtime.py) · [Agent harness terminology](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)

The owner's [Adapter drawing](docs/assets/architecture-adapter.png) and [Memory drawing](docs/assets/architecture-memory.png) show those blocks in detail. The [target architecture](docs/research/safeguard-target-architecture.html) proposes reusing source-linked evidence across incoming messages.

## Historical demo implementation

The local MVP connects the detection agent to scoped reads, durable storage, warning delivery, and a messaging demo. The agent configured with Flash-Lite has returned an assessment and warning through the real demo API. Earlier Hydrogen functional checks covered text, tool feedback, output limits, and an authored PNG. Detector accuracy and the comparative value of new agent designs await an evaluation. Production authentication, partner delivery, and data-policy decisions remain open.

Only incoming demo messages start Detection. Outgoing text and files stay local and are withheld from the model and tools. The supported assessment verdicts are `scam`, `no_scam_evidence`, and `insufficient_evidence`. Operational failures use a separate outcome. Citation checks establish the source location. Evaluating whether the source supports the verdict requires a semantic check.

## Development

The package requires Python 3.12 or later. The [Linux environment](pixi.toml) and [lockfile](pixi.lock) pin Python and the checked dependencies. From the repository root:

```sh
pixi install --locked
pixi run --as-is checks
```

The guarded suite runs component and handoff-schema checks with independently authored inputs. It blocks access to benchmark and seed data and saves results and source hashes under `.local/runs/checks/`.

The historical demo accepts an explicit Adapter. Configure its deterministic Norm for the source of the store, and set the same source on the trusted `AccessContext`. The `demo` source remains the default access scope for existing demo callers. Ingress uses `runtime.intake`. After a reopen, `read_committed_assessment` retrieves the current committed result for an exact prefix and can match a known operation ID. Detection returns the commit disposition and flags confirmed late commits. The Warning Policy applies its usual freshness checks to late commits. [Runtime](src/safeguard/runtime.py) · [Assessment contract](src/safeguard/detection/service.py)

For the historical evidence readers, install `pixi install --locked --environment evidence` and use `.pixi/envs/evidence/bin/python`. Pass `pdf_reader=PdfTextReader()` or `qr_reader=QrReader()` to `open_agent_runtime` to grant the corresponding tool. The PDF reader extracts the available text layer by page. Scanned pages without a text layer remain empty. The QR reader preserves the original payload and can annotate supported VietQR transfer fields and explicit HTTP(S) authority without opening a URL. Set `QrReader(interpret_payloads=False)` to retain the raw-only result. Native media remains a separate application option. [PDF reader](src/safeguard/detection/tools/pdf.py) · [QR reader](src/safeguard/detection/tools/qr.py)

Check the installed Google SDK with in-memory HTTP using a fresh output directory:

```sh
timeout 90s pixi run --as-is python -I -B tests/gemini_sdk_checks.py --output-dir .local/runs/checks/gemini-sdk-checks
```

To exercise offline agent execution and storage reopen with authored HTTP replies, use a fresh `--state-dir`:

```sh
mkdir -p .local/runtime
timeout 90s env PYTHONPATH=src .pixi/envs/default/bin/python -B -m safeguard.demo --state-dir .local/runtime/agent-demo
```

## Local partner messaging demo

Run an authored-reply demo without provider access:

```sh
mkdir -p .local/runtime
timeout 1800s env PYTHONPATH=src .pixi/envs/default/bin/python -B -m safeguard.partner_demo \
  --state-dir .local/runtime/partner-demo --port 8765
```

Open `http://127.0.0.1:8765/`. Choose a conversation and use **Send as** to switch roles. Enter sends a message. Shift+Enter adds a line. Choose the verification-code sample to see a warning and follow its source link.

**Clear messages** asks for confirmation before removing the selected conversation's local messages, attachments, analysis, and warnings. Other conversations and the Gemini usage ledger have separate lifecycles. Reuse the private state directory to retain history across restarts.

### Live messaging demo

Use the authorized nonbilled Gemini Developer API project and an owner-only key file. Use authored test data because incoming content and selected evidence can be sent to Gemini.

```sh
mkdir -p .local/runtime
timeout --signal=INT 3600s env PYTHONPATH=src .pixi/envs/default/bin/python -B -m safeguard.partner_demo \
  --state-dir .local/runtime/partner-demo-live --port 8766 --gemini-key-file .env.gemini-key
```

Open `http://127.0.0.1:8766/` and send a message as **Demo contact**. Live mode uses Gemini 3.1 Flash-Lite. The demo caps itself at 500 HTTP starts per Pacific quota day, five starts per rolling 61 seconds, and two model calls per message. The local daily counter tracks starts made through that demo store.

The demo accepts up to 10 MiB per attachment and previews valid PNG and JPEG files. Detection can present the newest eligible incoming PNG, JPEG, or PDF to Gemini. The UTF-8 tool reads up to 16 KiB of a selected original. Other originals remain available as references. [Demo entry point](src/safeguard/partner_demo.py) · [Live limits](src/safeguard/partner/live.py)

### Jev messaging demo

Jev mode uses the TypeSafe System One endpoint with `jev-1.14.0`. Place the TypeSafe API key in an owner-only `.env.jev-key` file. Use authored test data. Set `APPROVED_JEV_REQUESTS` to the authorized total number of requests before starting. The store retains this count across restarts and conversation clearing. [TypeSafe models](https://docs.typesafe.ai/models)

```sh
mkdir -p .local/runtime
timeout --signal=INT 3600s env PYTHONPATH=src .pixi/envs/default/bin/python -B -m safeguard.partner_demo \
  --state-dir .local/runtime/partner-demo-jev --port 8767 \
  --jev-key-file .env.jev-key --jev-max-calls "${APPROVED_JEV_REQUESTS:?Set the approved request count}"
```

Open `http://127.0.0.1:8767/`. This configuration uses Jev as the model in the existing agent harness. The adapter sends incoming observations and tool results as structured state. Jev returns a typed choice that the adapter maps to a permitted read or an assessment. The harness executes at most one read per incoming message in this configuration. The toolset reads bounded UTF-8 and supports local QR decoding when Pillow and the Python bindings from `zxing-cpp-python` are available in Pixi. The QR reader reports unavailable processing when the libraries are missing. [Jev adapter](src/safeguard/detection/jev.py) · [QR reader](src/safeguard/detection/tools/qr.py)

For local QR decoding, run `pixi install --locked --environment qr` and use `.pixi/envs/qr/bin/python` in the command above. This optional environment leaves the default environment unchanged.

## Evaluation

The [benchmark catalog](evaluation/BENCHMARKS.md) lists the selected tasks, datasets, and interpretation limits. Corpus data stays separate from development tests. [Agent study](docs/research/agent-architecture.md) · [Agent evaluation protocol](docs/research/agent-evaluation.md)

## Documentation

| Need | Start here |
|---|---|
| Project rules | [AGENTS.md](AGENTS.md) |
| Product overview, setup, and demo | This README |
| Model and agent research | [Agent architecture study](docs/research/agent-architecture.md) |
| Benchmark selection and evidence | [Benchmark catalog](evaluation/BENCHMARKS.md) |
| Active scope in the owner checkout | Local `PLAN.md` |
| Verified status in the owner checkout | Local `STATUS.md` |
| Technical contracts in the owner checkout | Local `REFERENCE.md` |
| Workspace layout, local runs, runtime data, and archives | [Workspace layout](docs/workspace-layout.md) |

Application code is in [src/safeguard](src/safeguard/). The [partner package](src/safeguard/partner/) contains the partner service, demo stores, Gemini demo limits, and chat assets. Checks are in [tests](tests/), and documentation is in [docs](docs/).
