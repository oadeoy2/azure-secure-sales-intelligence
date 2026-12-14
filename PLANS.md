# Six-phase implementation roadmap

**Status as of December 13, 2026:** Phase 1 is closed for its bounded lab acceptance scope. Phase 2 is implemented and tested locally, with six unsuppressed Checkov findings keeping its security gate red; no Phase 2 deployment or live Capture result is recorded. Phases 3–6 remain planned. Start a new device/session with [HANDOFF.md](HANDOFF.md), the [Cloud/VS Code setup](docs/development/CODEX_CLOUD.md) and the [cross-device validation record](evidence/development/cross-device-readiness.md). Dated Azure evidence is not a current subscription recheck.

| Phase | Deliverables | Acceptance evidence | Lead agents | Status |
| --- | --- | --- | --- | --- |
| 01 — Secure foundation | Terraform state and Azure baseline, Entra/RBAC, GitHub OIDC security checks, Sentinel workspace + AzureActivity | [Bounded acceptance](evidence/phase-01/ACCEPTANCE.md), scoped federation/data boundaries and real activity arrival; residuals retained | Platform + Security | Closed for bounded lab acceptance; not production readiness |
| 02 — Ingestion | Synthetic Python events via identity-based Event Hubs sender; Capture to Bronze Avro; optional AKS Workload Identity exercise | Local producer/Avro tests and mocked infrastructure only; real Capture, runtime isolation and billing still gated | Data/AI + Platform | Implemented / locally tested; six Checkov failures; Azure NOT RUN |
| 03 — Data quality | ADF Bronze to validated Silver Parquet, dedup and reject diagnostics | Reconciliation, reproducible fixtures, observed failure signal | Data/AI + SRE | Planned |
| 04 — Analytics and governance | Synapse Gold aggregates, Azure SQL KPI serving, Policy and Defender posture | Gold-to-SQL numeric match, idempotent retry, scoped access and policy test | Data/AI + Security + Platform | Planned |
| 05 — AI report | Azure AI executive report grounded in current SQL snapshot | SQL figure cross-check, report ID, freshness and quality disclosures | Data/AI + SRE | Planned |
| 06 — Security operations and demo | Monitor workbook, Sentinel scheduled KQL, controlled test incident, safe triage, runbooks and cleanup | Actual incident fields, documented resolution, recovery and full data replay, measured bill and teardown | Security + SRE | Planned |

## Phase-level process

**Preflight -> local implementation -> cross-review -> local tests -> human deployment approval -> bounded Azure verification -> measured cost / teardown -> architecture debrief -> publication review.**

Do not advance a phase without a verifiable acceptance result or an explicitly recorded blocker. One coherent workload is carried through the entire implementation. Record actual hours and actual costs rather than forecasts as results.

## Cross-device review and exact next task

The `codex/cloud-handoff-phase1-phase2` draft PR publishes the reviewed source,
agent guidance, portable locks and sanitized records without laptop credentials,
state, saved plans, real variables or personal learning. GitHub is authoritative
for code; Terraform state remains separate. Main is not updated until human
review/merge. The required Security check remains failing while the six Phase 2
findings are unresolved; no branch rule, suppression or approval gate is relaxed.

Next, prepare a local-only, independently reviewed disposition change set for
those six findings. Separate architecture/risk decisions from logging-rule
compatibility, retain the red gate until scoped Lead Architect approval, and
show semantic negative tests. Preserve the reviewed producer/scanner Linux hash
locks and verify actual Linux CI outcomes. Full task boundaries and continuation
commands are in [the handoff](HANDOFF.md).
Do not initialize Phase 2 backends, authenticate to Azure, register a runner,
send events or apply a private prospective plan. Later cloud work requires fresh
cost/alert, runtime/egress, exact trust/backend and state-bound plan approvals.

Phase 1's exact Microsoft-managed MTP grants were accepted for the lab; the
[monitored exception](security/exceptions/mtp-unified-rbac-lab.md) remains in
force. Its historical stop is resolved, not an invitation to change those
grants. The original bootstrap's privately retained local state remains a
recovery/custody dependency unavailable from a fresh clone.

## Engineering artifacts

- Infrastructure: `infra/bootstrap-state`, `infra/bootstrap-access`, `infra/environments/lab`, `infra/environments/subscription-security`, `infra/modules/`
- Event and serving code: `scripts/`, `pipelines/adf/`, `sql/`, `k8s/producer-job/`
- Security: `security/kql/`, `security/playbooks/`, `security/tests/`
- Reliability and review: `tests/`, `docs/runbooks/`, `docs/decisions/`
- Public proof: `docs/PROJECT_WALKTHROUGH.md`, `docs/case-studies/`, `evidence/phase-0N/`

## Phase 1 boundary

The approved local design uses GitHub-hosted runners and public, authenticated Blob state access. Bootstrap state and privileged access/subscription administration remain separate from routine lab state. Private endpoints and self-hosted runners are future design alternatives, not initial lab resources. See [Phase 1 procedures](docs/PHASE_01.md) and [ADR 0002](docs/decisions/0002-phase-01-foundation.md).

Phase 1 implements foundation, identity, observability, Sentinel onboarding and AzureActivity export code, CI security gates and audit-first policy scaffolding. Full policy enforcement and Defender posture verification belong to Phase 4; a tested Sentinel detection and incident belong to Phase 6. Event Hubs, AKS, ADF, Synapse, SQL and AI implementation remain outside this phase.

The implementation sequence is state bootstrap, privileged identity/access bootstrap, routine lab workspace, then privileged subscription security integration. Every code change needs an independent specialist review. Cloud execution, GitHub protection settings and remote publication remain separately approved. A workflow file or an environment confirmation variable does not enforce human approval.

The default state profile is LRS with Microsoft-managed encryption and a durable administrative workspace for Blob diagnostics. No Key Vault, encryption identity, key grants or vault diagnostics are required by that profile. Redundancy can independently be LRS, ZRS or GZRS; customer-managed encryption is disabled by default and can be opted into with separate regional, key-lifecycle, cost and recovery review. Existing deployed encryption must be migrated through a reviewed procedure, not removed with a toggle. State and audit retention remain billable. Scoped scanner exceptions and mandatory semantic profile/regression tests must reflect the selected profile; previous test counts are historical until the revised suite executes. See [state bootstrap](infra/bootstrap-state/README.md) and the [scanner exception register](security/SCANNER_EXCEPTIONS.md).
