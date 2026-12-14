# Synthetic sales producer and local Capture verification

**Implemented / locally tested; Azure sending and service-produced Capture verification NOT RUN.** Python 3.12. Generation, replay and fake-ledger simulation use the standard library. The selected SDK sender and local Avro verifier need the pinned dependencies below. `send` defaults to dry-run and constructs no credential/client unless `--enable-live` is supplied. Current authorization covers local work only; that flag is a software guard, not deployment/test-event approval.

From the repository root:

```powershell
python -m scripts.producer generate --seed 7 --count 3 --base-time-utc 2026-11-17T00:00:00Z --run-id 11111111-1111-4111-8111-111111111111
python -m scripts.producer replay data/fixtures/phase-02/baseline-manifest.json
python -m scripts.producer send data/fixtures/phase-02/baseline-manifest.json
```

The last command is a safe dry-run with no network operation or journal write. For integration tests, create an ignored venv, install the reviewed lock and use that interpreter:

```powershell
python -m venv .local/phase02-venv
.local/phase02-venv/Scripts/python.exe -m pip install --require-hashes -r scripts/producer/requirements.lock
.local/phase02-venv/Scripts/python.exe -m unittest discover -s tests/producer
.local/phase02-venv/Scripts/python.exe -m unittest discover -s tests/capture
```

`requirements.txt` records direct pins; `requirements.lock` preserves all 18 installed artifact versions and SHA-256 values for CPython 3.12 on Windows x86_64. `requirements-linux.lock` uses the exact same versions with reviewed wheel hashes for CPython 3.12 on Linux x86_64 with glibc 2.28 or newer. Official PyPI metadata hashes were checked against independently downloaded archive bytes; this verifies artifacts, not Linux execution. Other operating systems, architectures or Python versions need their own reviewed lock. Package installation contacts the package registry; tests use fake SDK clients and synthetic local Avro only.

For the Linux profile, from the repository root:

```bash
python3.12 -m venv .local/phase02-venv-linux
.local/phase02-venv-linux/bin/python -m pip install --only-binary=:all: --require-hashes -r scripts/producer/requirements-linux.lock
.local/phase02-venv-linux/bin/python -m pip check
.local/phase02-venv-linux/bin/python -m unittest discover -s tests/producer
.local/phase02-venv-linux/bin/python -m unittest discover -s tests/capture
```

Linux installation and test execution have not run in this Windows session. Stop on an unavailable wheel, hash mismatch or dependency conflict; do not fall back to source builds, remove hash enforcement or change versions automatically. These commands need no Azure credentials and do not authorize live sending, Capture reads or deployment. Cloud SDK validation does not establish the separately approved runtime, network or identity prerequisites.

The run ID is required. Assign a new UUID to each new logical run; reuse the saved manifest for replay. The same seed, run ID, base time and count produce identical events and hashes. UUIDv5 event IDs derive from run ID, seed and row index. Timestamps advance one second per row, count is bounded to 1..1000, and seed to unsigned 32-bit. Reusing a run ID with different generation inputs is a caller error that this stateless tool cannot detect across files.

The manifest embeds original events and SHA-256 hashes of canonical JSON bytes (sorted keys, ASCII escaping, no whitespace, no NaN). Replay validates original payloads and never regenerates them. Hashes detect accidental content changes only; a party able to rewrite both payload and hash can forge the manifest. Store authoritative manifests with appropriate access controls later. A manifest is a local expectation, not evidence of a send or acknowledgement.

The JSON Schema is `data/contracts/sales-event.schema.json`. Runtime validation is an explicit standard-library validator for the same narrow profile, not a general JSON Schema engine. This profile fixes money to nonnegative two-decimal strings up to `999999999.99`, enumerated synthetic regions/categories and strict UTC seconds ending in Z. These offline choices require review before live ingestion. Phase 3 still owns refund aggregation rules, quality rejects and KPI precision. No revenue is computed here.

`reconcile_envelopes` in `reconcile.py` accepts an iterable of already-decoded dictionaries with a byte-valued `Body`. It does not decode Avro, fetch blobs, poll Capture or contact Azure. It validates sales bodies independently of generation and compares their canonical hashes with saved expectations, reporting missing/duplicate/unexpected IDs, wrong-run rows, malformed bodies and hash mismatches. It retains no replacement data and never deduplicates Bronze. A match requires every expected row exactly once with no extra anomalies. Raw JSON formatting differences do not cause hash mismatch because comparison uses the agreed canonical sales representation.

`send_ledger.py` adds a scripted fake-transport simulation through `simulate_batches(manifest, steps, ...)`, not a live sender. `FakeStep` supplies per-event outcomes and a virtual duration. There are no callbacks, credentials, network calls, SDK dependencies or sleeps. The simulated deadline is virtual time, not a tested network timeout. Batch size is 1..100, attempts per event 1..3 and deadline 0.001..300 seconds; the manifest still bounds the total event count.

Only `not_sent` proves that a retry is safe within this fake model. `acknowledged` is terminal, `rejected` is terminal failed, and `indeterminate` is terminal because a possible send may have succeeded. Lost or malformed responses make the whole batch indeterminate and never cause automatic resend. Partial responses with valid per-event outcomes retry only definitely-not-sent rows, preserving the original IDs and hashes. A deadline stops new attempts; a known late acknowledgement remains acknowledged. Entries without an attempt or retry budget remain failed with an explicit reason, not acknowledged. The ledger includes per-event attempts, batch outcomes, virtual elapsed time and a binding hash of the original manifest.

Simulation results are not delivery proof and supply no exactly-once guarantee. Do not treat restarting this stateless simulation as a safe resume policy for a future real sender. Live operation will require a durable acknowledgement journal and explicit handling of indeterminate events; rewriting or resending a manifest cannot make an uncertain outcome safe.

## Selected SDK transport and durable journal

`transport.py` constructs only the explicitly selected credential: `ManagedIdentityCredential` with required user-assigned client ID, or `AzureCliCredential` with required tenant/subscription IDs. Both modes require an explicit expected principal object ID; an SDK-issued token context guard rejects another principal (and, for CLI, another tenant) without logging or storing tokens. This guard is not signature validation or RBAC verification. Event Hubs authenticates and authorizes the token. There is no `DefaultAzureCredential`, shared-key path or automatic credential fallback.

Managed identity requires a supported Azure-hosted managed identity endpoint. A local Azure CLI login does not become the newly provisioned managed identity by passing its client ID. CLI mode uses the actual logged-in principal, which must separately receive the reviewed hub-scoped sender permission. Before live approval, inspect that principal, tenant, subscription and exact RBAC scope; creating an unhosted user-assigned identity is insufficient. Workload federation and an AKS runtime remain separate work.

`send.py` uses unbuffered `send_batch`, SDK `retry_total=0`, bounded batches/count and cooperative monotonic deadlines. It creates a new exclusive JSONL journal, flushes and fsyncs the session and each `started` batch before a possible send, then fsyncs acknowledgement or indeterminate completion. The journal stores original event IDs/hashes, the manifest hash and UTC record times, not event bodies, tokens or SDK exception text. Store it in an ignored private path with appropriate filesystem access controls; POSIX mode 0600 is requested at creation but does not establish a Windows ACL policy.

Only successful synchronous SDK return is recorded acknowledged. Any exception during `send_batch`, including timeout, makes that batch indeterminate and stops later sends. Preparation failures are definitely-not-sent; they are recorded failed and stop the run. This increment deliberately makes no application retry of real sends. The fake-ledger simulator tests selective safe-retry accounting separately. SDK/provider behavior and network outcomes remain unverified in Azure; no exactly-once or Capture-delivery guarantee is claimed.

`read_journal` provides a conservative crash-recovery view: a started batch without completion is indeterminate, including when its last JSONL record was truncated. Existing journal paths always refuse reuse. No automatic resume/resend exists. A new journal filename does not make resending uncertain events safe; an operator must reconcile them with Capture and approve any subsequent action. Hashes/journals are not tamper-proof, and filesystem fsync is not an independently tested disaster-recovery guarantee.

The 1..300 second deadline prevents starting another batch after expiry and passes remaining time to sends. SDK credential acquisition, connection establishment, batch creation and cleanup use underlying timeouts and may overrun the deadline. It is a cooperative limit, not a strict process wall-clock kill. Count defaults to a maximum of 100 saved events, configurable up to 1000; batch size is 1..100. SDK batch-size overflow fails before dispatch rather than splitting silently. Known acknowledgements received after deadline remain acknowledged. CLI exit 3 means some rows were not acknowledged or local reconciliation mismatched; exit 2 means an operation/input error. Inspect the durable journal after any interruption.

`python -m scripts.producer send --help` lists live arguments, but do not supply `--enable-live` until separately approved. Live inputs are a saved manifest, private namespace/hub, explicit credential selection and expected principal ID, a new private journal path, maximum count, batch size and deadline. No live command was executed for this implementation.

## Read-only local Avro files

`avro_capture.py` reads explicit local Avro object-container files via pinned `fastavro`, then reconciles decoded bodies with the original manifest. CLI example after files have been obtained through a separately approved process:

```powershell
python -m scripts.producer verify-local-avro data/fixtures/phase-02/baseline-manifest.json .private/capture/partition0.avro
```

There is no Azure listing/download or polling operation in this command. Limits are 32 files, 16 MiB per file, 32 MiB aggregate and 10000 rows; a smaller row limit is selectable. Header/block framing and declared row counts are checked before decoding. Only the uncompressed `null` Avro codec is supported; compressed files are rejected to avoid unbounded decompression. Inputs must be trusted local captures within this supported profile, not arbitrary adversarial Avro schemas. A nullable `Body` follows the documented Capture schema: byte bodies are validated; null bodies count as malformed sales rows. Empty files/archives never establish successful capture. Tests generate actual synthetic Avro containers at runtime with populated property unions, but none came from Azure.

The [Microsoft SDK reference](https://learn.microsoft.com/en-us/python/api/azure-eventhub/azure.eventhub.eventhubproducerclient) defines synchronous acknowledgement and retry behavior. The [Microsoft Capture schema](https://learn.microsoft.com/en-us/azure/event-hubs/explore-captured-avro-files) supplies the envelope field/types used in synthetic tests; attribution belongs to Microsoft Learn. The [fastavro reader documentation](https://fastavro.readthedocs.io/en/latest/reader.html) describes the local reader API. These sources explain the implementation, not deployment success.

## Opt-in read-only Capture polling

`verify_capture.py` implements the remaining Blob listing/download adapter with `azure-storage-blob`; tests use fake Blob clients. The CLI command `verify-capture` requires exact account, namespace/hub prefix, UTC modification window and the same explicit identity/principal configuration as sending. It defaults to dry-run. Only `--enable-live-read` constructs a credential/client; that switch does not provide human authorization. No Azure read was executed during this implementation.

The container is fixed to `bronze`, and prefix must begin with the selected namespace/hub. The positive UTC last-modified window is at most one hour. Time filtering occurs on returned metadata after prefix-limited listing; it is not a server-side time filter or event-time predicate. HNS directory markers/non-Avro entries are skipped while counting the scan budget. Only matched-window `.avro` files are conditionally downloaded using their exact listed ETag, so a concurrently replaced file fails closed. The adapter never uploads, deletes, modifies metadata, creates containers, reads keys or obtains shared-key credentials.

Bounds are 1..32 selected files, 16 listing pages per poll, 256 scanned entries across the operation, 16 MiB per archive, 32 MiB cumulative downloaded bytes, 10000 decoded rows, 1..10 polls and a cooperative 1..300-second deadline. SDK retries are disabled. Download chunks are configured to 1 MiB; temporary files are created in an automatically cleaned local temporary directory, then passed to the same Avro verifier. This is bounded read work with soft SDK/OS timing, not a hard process deadline or zero-cost read guarantee.

Results distinguish `matched`, `missing_capture`, `mismatch`, `malformed_capture`, `permission_error`, `read_error`, `bounded_limit` and `deadline_exceeded`. Missing files or expected events after finite polling are not success. Malformed Avro does not trigger more sends or automatic repair. Observed UTC time reflects verification, not measured ingestion latency or an SLO. Exit 3 reports a nonmatched verification result; exit 2 reports invalid input/operation setup errors. See [Microsoft Blob listing](https://learn.microsoft.com/en-us/python/api/azure-storage-blob/azure.storage.blob.containerclient) and [conditional download parameters](https://learn.microsoft.com/en-us/python/api/azure-storage-blob/azure.storage.blob.blobclient) for the SDK contracts.

Remaining work: live Entra/RBAC verification, actual sends, actual Capture arrival/reconciliation and read-only polling validation, latency/cost measurements, Linux/container dependency locking, AKS workload identity and separately approved deployment/cleanup. Infrastructure status is tracked separately. Passing local tests does not close Phase 2.
