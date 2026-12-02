# SafeGuard conversation risk service

The v1 integration uses the transport-independent conversation engine, a scoped event log, and a versioned warning feed. The integrating application supplies authorized observations and decides how to render advisory warnings.

## Run the synthetic testbed

From the repository root, use the existing Pixi evidence environment and a private state directory.

```sh
PYTHONPATH=src .pixi/envs/evidence/bin/python -B -m safeguard.service \
  --synthetic-fixtures --state-dir /tmp/safeguard-fixture-state --port 8791
```

The process binds IPv4 loopback and uses authored typed answers without calling a provider. The fixture bearer token below belongs to this isolated profile. Start with an empty directory to repeat the example from the beginning.

```sh
curl -sS http://127.0.0.1:8791/v1/conversations/alpha/events \
  -H 'Authorization: Bearer safeguard-local-fixture' \
  -H 'Content-Type: application/json' \
  --data '{"id":"notice-1","kind":"upsert","message_id":"m1","revision":1,"actor":"seller","parts":[{"id":"body","kind":"text","text":"fixture payment request outside the app for order FX-1001"}]}'
```

The response is HTTP 202 with a stable receipt and `status_path`. Poll that path or `/v1/conversations/alpha/status` until the worker settles the job. Poll the feed with the same authorization.

```sh
curl -sS 'http://127.0.0.1:8791/v1/conversations/alpha/warning-events?limit=1' \
  -H 'Authorization: Bearer safeguard-local-fixture'
```

A fixture message from a different actor containing `fixture correction confirmed for order FX-1001` exercises retraction. The default correction strategy compares identifiers deterministically: a correction must come from a participant other than the warned actor and share an identifier with the cited evidence: the same order code (`FX-1001` or `fx1001`), a bare number equal to its digits (`1001`, at least four digits), or the same account or phone number of at least eight digits. A shared digit suffix between different codes (`TX001` and `AB001`) or a shared amount does not bind, and two different order codes exclude each other. Jev then classifies that message alone and verifies its statement. A confirmation without a matching identifier leaves the warning active and reports `correction_binding_unresolved`. Pass `correction=JointCorrection()` to `open_service` to use the earlier cross-message strategy. Identifiers from conversation text are derived observations, not authoritative identity. The notice version and feed position advance. Stop with Ctrl-C and reopen the same directory to recover the receipt, worker queue, and signed cursors.

## Optional processing profiles

Install the locked project environment for OCR and audiovisual tools. Use a separate private state directory for comparisons.

```sh
pixi install --locked -e media
PYTHONPATH=src .pixi/envs/media/bin/python -B -m safeguard.service \
  --synthetic-fixtures --isolated-media --state-dir /tmp/safeguard-media-fixtures --port 8792
```

The optional `--isolated-media` profile requires Bubblewrap and Linux user, PID, mount, IPC and network namespaces on the host. The process sees the read-only Pixi environment and SafeGuard source, host system libraries and its own size-limited scratch mount. The fixture CLI rejects a state directory visible inside these mounts. Programmatic composition should use `isolated_media_processors(private_paths=(...))` and keep private state, credentials and host IPC out of the mounted directories. Missing or failed isolation yields an explicit unavailable outcome. The local proof used Bubblewrap 0.11.1 on x86-64 WSL2. Hostile-input deployment still needs aggregate process, memory and CPU controls for the worker tree and verification on its deployment platform.

On a host with cgroup v2 and an accessible user systemd manager, `--managed-media` adds a transient cgroup per decoder call. Programmatic callers can select `aggregate_resources=True` on the isolated registry. The profile verifies the kernel limits before it starts the decoder. Limits are 32 tasks, 512 MiB memory, zero swap and CPU rate equivalent to one core for the decoder tree. The launch observes the remaining work deadline, with a bounded manager cleanup grace. Startup and cleanup failure leave the operation unavailable. A quiet manager failure can include a resource termination and currently uses the generic worker failure outcome. Validate the platform and mounted paths before using this profile outside the fixture scope.

Use `--media-tools` for authored local fixtures when the Linux namespace profile is unavailable. This profile executes QR/VietQR, PDF text and bounded page views, image normalization, English/Vietnamese OCR, and audio from PCM WAV, mono/stereo Ogg Opus and MP4. MP4 visual recipes can select the opening frame or the first scene change in a bounded opening window. For optional speech, start the same fixture service with the locked `speech` environment and add `--speech-model /path/to/ggml-tiny.bin --speech-language en`. The [upstream Whisper Tiny asset](https://huggingface.co/ggerganov/whisper.cpp/blob/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny.bin) must match SHA-256 `be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21`. CPU transcription covers at most eight decoded seconds. Transcript text is advisory and cannot supply a warning citation. The Vietnamese fixture also produced substantial errors and speech on silence at the raw model boundary. The processor checks zero PCM before inference. Vietnamese and automatic language modes remain experimental.

For a scanned PDF, a recent text cue such as `page 2` or `trang 2` can add a page option for a single available PDF in the same observation or the immediately preceding observation. The typed decision selects a registered source and reader with that page. Unresolved attachments and competing PDFs prevent that association. A selected page that cannot be read produces coverage details and can leave the assessment inconclusive. To reevaluate a warning, the agent can reread its cited page using the original source and processor. A semantic correction requires the cited evidence for that claim to be present. PDF OCR uses Tesseract with Vietnamese first and English second. Image OCR retains its separately measured profile.

## Integration contract

| Method and path | Behavior |
|---|---|
| `POST /v1/conversations/{id}/events` | Admit a canonical upsert, delete, or attachment resolution. An identical replay returns the same receipt. A changed command under the same event ID conflicts. |
| `GET /v1/conversations/{id}/jobs/{job_id}` | Return scoped work state. A wire or processing failure is reflected separately from assessed outcomes. Rich derived values stay out of this response. |
| `GET /v1/conversations/{id}/status` | Return observed, settled and latest evaluated positions. |
| `GET /v1/conversations/{id}/warning-events?after={cursor}&limit={count}` | Page stable warning changes. If the retained history cannot satisfy a cursor, return `reset`, the authoritative active set, and a matching cursor. |
| `POST /v1/conversations/{id}/warning-ack` | Advance the registered consumer's latest applied cursor. The body contains `{"cursor":"…"}`. |
| `POST /v1/conversations/{id}/withdraw` | Requires `withdraw` for the scope. The body contains `{"egress_only":true}` or `{"egress_only":false}`. Egress-only withdrawal prevents new provider dispatch. Conversation withdrawal also fences new events and outstanding work, hides invalidated source claims, and retracts an active warning. Repeating the operation is idempotent. |

An upsert carries a stable delivery ID, message ID, positive revision, attributed actor, optional direction and original source time, and a list of typed parts. Text parts carry `text`. Available binary parts carry `data_base64`. Known but unsupplied attachment slots carry `availability: "pending"`. An upsert can also carry up to eight `relations` that the application UI shows: `{"kind":"reply_to","message_id":"m1"}`, `{"kind":"quotes","message_id":"m1"}` or `{"kind":"forwards","message_id":null}`. Relations state conversation structure only. They do not assert a transaction or the truth of the content. The engine loads relation targets that fall outside the recent window, shows reply and quote links between projected evidence, and binds a correction that replies to or quotes the warned message. A forwarded message cannot withdraw a warning on its own. Conflicting order codes override a reply link. An event without relations keeps its earlier digest. A resolve event supplies one named slot for exactly one revision. Retractions, deleted sources, unsupported attachments, and insufficient evidence have different meanings. The response contains localized-ready reason and claim codes plus evidence references. Treat the derived locator as opaque. A single part can yield several exact references. Use a notice ID and version to apply warning changes idempotently.

An integration issues a `Principal` from its authenticated account and configured source scope. The supplied message actor is attributed source metadata. The incoming HTTP body does not create an authenticated principal. The fixture router demonstrates the wire mapping and the in-process interface supports an independent native event mapper. Cursor tokens bind scope, registered consumer and subscription generation to the caller-owned cursor secret.

Grant withdrawal separately from event submission and reading. The fixture bearer token has no withdrawal permission. Conversation withdrawal is a logical access and publication operation. Physical erasure of stored data and backups requires an integration-specific retention policy and storage procedure.

## Compose and evaluate

Use `safeguard.service.runtime.open_service` with a scope-aware store, typed decision provider, cursor key and processor registry. `AgentLimits` sets the decision gates. Its defaults let an uncertain processing-route answer pass a supported claim on to verification. A verification or conflict answer withholds a claim only when a contrary option holds at least 0.5 probability (`veto_floor`). A claim needs support of at least 0.6 (`support_floor`, 0.6 since JEV-67). Since JEV-127, attachments of the job's own message are processed before the first decision (`process_current_attachments`). The claim and comparison choices that form a claim need confidence of at least 0.5 (`claim_confidence_floor`), and their chosen option still needs `support_floor` probability. After a processing step, the agent looks up earlier messages that share an identifier or a distinctive name with the processed text. `verify_margin` (default `None`) optionally requires the verifier's `supported` probability to exceed `conflicted` by a margin. Known limitation: a scam text that a participant quotes in order to ask about it can still be warned. The experimental `speaker_check` option (default `False`) asks verification whether the actor makes the request or reports one; it is awaiting confirmation. Set `route_uncertainty_blocks_claims=True, veto_floor=None, support_floor=0.7, process_current_attachments=False, claim_confidence_floor=None` to restore the stricter earlier gates. Use `workers=0` for a caller-controlled `process_one()` step and configure a positive worker count for concurrent conversations. Memory and SQLite implementations share a behavioral contract. A store supplies short `evidence_access` grants that fence the exact source and current worker attempt. Keep blocking decoder, provider and policy work outside the grant transaction. A `DecoderRunner` accepts an optional `timeout` in seconds and applies its own limit when the caller omits it. SQLite uses DELETE journaling with FULL synchronization for the verified local one-owner profile. Keep the provider and the store alive until the runtime closes.

The v1 runtime requires providers to declare `external_recipient`. Use `None` only for trusted in-process evaluation. An external provider implements `evaluate_for_scope` and obtains a permit for the exact prepared request SHA-256 immediately before dispatch. `JevTransport` declares `"typesafe"` and implements this contract. Composition remains responsible for the provider's behavior, credential, permitted venue, and spending controls.

Before admitting observations permitted for external assessment, a trusted application operator can configure one grant on the exact scope:

```python
from safeguard.domain import EgressPolicy, Scope

scope = Scope("tenant", "platform", "account", "conversation")
store.configure_egress(scope, EgressPolicy("typesafe"))
```

This grant includes incoming text from subsequent observations. Set `kinds` explicitly to include other canonical part kinds and their derived evidence. Attachment labels require `allow_labels=True`. Outgoing observations and raster projections need corresponding scope and agent allowances. Raster projections additionally need the provider's vision configuration. Reapplying an identical grant keeps its activation boundary. Existing scopes need a grant regardless of historical flags. The public HTTP contract has no grant endpoint. Egress-only withdrawal durably blocks this recipient's later calls and publication dependent on a revoked permit. Trusted local evaluation and local reads can continue. A call that has already received its permit can be in flight.

For budgeted jobs, bind the authorized wire ledger before network use. The Jev adapter reserves against the ledger, checks the conversation permit and settles a pre-wire denial with no attempted call. Owner-approved standalone probes can use the direct transport for already-authorized synthetic packets. Those probes retain their own registered sources and budget limits.

```sh
timeout 120s .pixi/envs/evidence/bin/python -I -B tests/run_checks.py
timeout 100s .pixi/envs/default/bin/python -I -B tests/gemini_sdk_checks.py \
  --output-dir /tmp/safeguard-gemini-sdk-checks
```

The guarded component suite checks the new service and retained research entry points. The TypeSafe transport integration test exercises the typed HTTP serializer with an in-memory endpoint. Platform isolation, provider compatibility, detection quality, partner authorization and production latency require separate evidence. The old demo and its historical research configurations retain their separate entry points.
