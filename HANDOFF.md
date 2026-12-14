# Cross-device engineering handoff

Reviewed handoff date: **December 13, 2026**. Start here in a new Cloud or VS Code
checkout. GitHub is authoritative for reviewed source, decisions and sanitized
evidence. This branch is a **draft review**, not an approved deployment or merge.

## Get the right source

Until the PR is merged by the Lead Architect, select branch
`codex/cloud-handoff-phase1-phase2`, not the older `main` implementation snapshot.
Clone the repository through its GitHub connection or ordinary Git and verify:

```bash
git status --short --branch
git log -1 --oneline
```

Read `AGENTS.md`, `PLANS.md`, `docs/architecture/OVERVIEW.md`,
`docs/architecture/DATA_CONTRACT.md`, and `docs/agents/WORKFLOW.md` before work.
Use [Cloud/VS Code setup](docs/development/CODEX_CLOUD.md) and the
[dependency-integrity assessment](docs/security/DEPENDENCY_INTEGRITY.md).
Do not infer current Azure state from dated observations in these files.

## Current implementation

- **Phase 1: closed for bounded lab acceptance**, not production readiness.
  [Acceptance](evidence/phase-01/ACCEPTANCE.md) records state storage/auditing,
  scoped Entra identities and GitHub OIDC, the lab Log Analytics workspace,
  Sentinel onboarding and Administrative-only subscription export. Real
  AzureActivity arrival, later scoped correlation and retention checks are
  recorded there. Detection/incident testing remains a later milestone.
- **Microsoft-managed permission exception: accepted, monitored manually.**
  The two resource-scoped MTP Unified RBAC User Access Administrator grants are
  outside Terraform management. The original stop was resolved by explicit
  Lead Architect acceptance. Preserve the
  [exact lab exception](security/exceptions/mtp-unified-rbac-lab.md); never remove,
  import, modify or broaden these grants automatically. A fresh privileged
  operation requires the recorded manual baseline review.
- **Phase 2: implemented and tested locally, not deployed.** Source includes
  separate ingestion/access roots, a Standard Event Hubs/Capture and ADLS Bronze
  module, deterministic synthetic events, explicit-identity SDK transport,
  write-ahead send accounting, local Avro reconciliation and bounded read-only
  Blob verification. [Readiness](docs/PHASE_02_READINESS.md) and
  [evidence](evidence/phase-02/README.md) distinguish a private prospective
  nine-create **Capture-OFF** plan from deployed resources. No actual Phase 2
  sending, Capture-produced Avro or live workload-identity proof is recorded.
- **Phases 3–6: planned.** ADF, Silver/Gold transformation, Synapse/Azure SQL,
  grounded AI reporting and the temporary AKS exercise are not implemented by
  directory placeholders.

## Reproduce local checks without laptop files or Azure

The checked-in installer pins Terraform **1.15.2** for Linux AMD64 and verifies
both the official archive and extracted binary hashes before installation.
AzureRM **4.81.0** stays selected by committed dependency locks. Python's tested
target is **3.12.10**. Do not run automatic dependency upgrades or replace locks.

For an already reviewed Python runtime, the first checks need no Azure SDK:

```bash
python3 -m unittest discover -s tests/producer -p test_events.py
python3 -m unittest discover -s tests/producer -p test_send_ledger.py
python3 -m unittest discover -s tests/capture -p test_reconcile.py
```

For the full Linux SDK/Avro suite, create an isolated environment and install
only binary artifacts from `scripts/producer/requirements-linux.lock` using
`--require-hashes`; use the separate Windows lock on Windows. Exact commands are
in [setup](docs/development/CODEX_CLOUD.md). The 18 Linux artifact hashes were
reviewed independently; Windows execution does not establish Linux execution.
The credentialless PR `producer-linux` job supplies Linux runtime verification.

**Observed Linux CI:** on December 13, 2026 (December 14 UTC),
[draft PR #3](https://github.com/oadeoy2/azure-secure-sales-intelligence/pull/3)
revision `d4927e0` passed Ubuntu 24.04/Python 3.12.10 producer/Capture tests
**30 + 22**, dependency compatibility, 12-directory Terraform validation and
**11 + 6 + 8** mocked plans. The hash-locked scanner installation and its
offline/semantic checks ran, but the required Checkov baseline returned exit 1.
Exact Linux finding counts were not emitted by the harness; the six named
findings below come from the directly observed local scan. See the
[dated run links](evidence/development/cross-device-readiness.md) and current PR
checks. This verifies Linux GitHub Actions execution, not an actual Codex Cloud
environment or an Azure operation. Reviewed Terraform, provider and locked
Python package versions stayed unchanged; an initial incompatible
`ubuntu-latest` label was pinned to Ubuntu 24.04.

After verified tooling setup:

```bash
python tests/validate_phase01.py
python tests/validate_phase02.py
python -m unittest discover -s tests/producer
python -m unittest discover -s tests/capture
python -m pip check
```

The Terraform validator copies only source, locks and mocks into temporary
directories and uses `init -backend=false -lockfile=readonly`. This is distinct
from initializing any live root. Do not use raw root `terraform init`, a real
plan, `apply`, `destroy`, live send/read flags or egress probes for these checks.

Fresh local results and observed CI outcomes belong in
[cross-device validation evidence](evidence/development/cross-device-readiness.md).
Existing Windows results include 30 producer and 22 Capture tests plus offline
identity/workflow checks. The full security harness remains **RED**: Checkov
reports 27 passed, **six failed**, nine existing Phase 1 skips and no parsing
errors. Successful tests are not a security-gate pass.

## Security and operational boundaries

1. **Six Phase 2 scanner findings remain unsuppressed and unapproved.** See
   [the scoped register](security/SCANNER_EXCEPTIONS.md#phase-2-ingestion-proposed-scoped-dispositions-not-suppressions).
   Workload public networking, private endpoints, Queue applicability, LRS,
   key custody and modern Blob-audit compatibility require their explicit
   dispositions. Do not copy bootstrap exceptions or use soft-fail to make CI
   green. The required Security check is expected to prevent merge meanwhile.
2. **Dependency incident precautions remain active.** HCSEC-2026-64 concerns
   HashiCorp/HCP systems; this repository uses Azure Blob state, not HCP
   Terraform. Preserve exact versions and locks. The assessment records official
   release/hash checks and their limits. No host/cloud forensics or fresh
   detached-signature verification is claimed. Checkov 3.2.495 and its 94-package
   Linux dependency closure now have reviewed artifact hashes, preserving the
   existing environment's versions. CI installs only those hash-locked wheels;
   actual Linux execution must be checked separately from artifact verification.
3. **State and privileged configuration are deliberately absent from Git.**
   Existing remote keys are `admin-state/bootstrap-access.tfstate`,
   `lab-state/lab.tfstate` and `admin-state/subscription-security.tfstate`.
   Phase 2 proposes new distinct keys `lab-state/ingestion.tfstate` and
   `admin-state/ingestion-access.tfstate`; their initialization is not approved.
   Storage/tenant/subscription identifiers and actual variables must come through
   an authorized secure channel, never guessed or copied into public evidence.
4. **Bootstrap recovery is not portable through Git.** Its canonical state is
   retained privately by the Lead Architect under the accepted local-state
   waiver. This checkout does not contain a recovery copy. Do not reconstruct,
   import, migrate, initialize or apply bootstrap from a clean Cloud checkout.
   Secure custody/recovery access requires a separate owner decision. Read
   [the recovery runbook](docs/runbooks/state-recovery.md).
5. **Cloud source access does not supply an Azure runtime.** GitHub environments,
   Azure federated subjects, workstation routes, CLI caches and isolated runners
   do not transfer with a clone. The proposed Phase 2 workstation runner and
   stable egress require separate isolation/network/trust approval. Do not reuse
   the owner's Azure identity as a workload identity or register a runner.
6. **No deployment authorization is inherited by this handoff.** Keep existing
   privileged workflow enable flags false; do not alter GitHub environments,
   branch protection, repository visibility or Azure permissions. The $75
   total-project ceiling is not renewed by a monthly budget reset. Confirm
   current accumulated costs, alert coverage, retention and cleanup before any
   future paid operation. Historical budget and price observations are not a
   current subscription balance.
7. **Known residuals remain explicit.** The bootstrap Blob diagnostic
   destination-type read-back discrepancy is a monitored P2; working resource-
   specific logs are not authorization to repair it. Independent disaster
   recovery, broad privilege audits, production isolation and a real Sentinel
   incident are not established by lab acceptance.

Personal learning, private evidence and local tooling are excluded. Repository
agent definitions may be available differently across Codex surfaces; `AGENTS.md`
and the review contract remain authoritative. If specialist delegation is
unavailable, state that and request an independent review before publication.

## Exact next task

**Prepare an independently reviewed, local-only disposition change set for the
six Phase 2 Checkov findings, preserving the failing gate until Lead Architect
approval.** Read the scanner register and Phase 2 readiness first. Separate
actual network/resilience/key-custody decisions from rule applicability and
logging compatibility. Show the proposed diff and semantic negative-test
evidence, and request the narrow remaining human decisions. No suppression,
paid infrastructure, backend initialization, runner registration, Azure login,
event send, firewall change or deployment is authorized by this task.

Preserve the reviewed producer and scanner Linux locks and check the PR's actual
Linux test outcomes before relying on them. Any suspicious finding stops
dependency execution/publication. Only after approved dispositions and a
green security gate should an owner prepare final backend-bound plans and
separately request the first Phase 2 deployment.
