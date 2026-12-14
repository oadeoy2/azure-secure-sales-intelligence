# Architecture: secure sales intelligence platform

## Purpose

The target synthetic sales workload will provide auditable revenue and product-category analytics alongside repeatable platform provisioning and a measurable operational/security response. The architecture prioritizes data correctness, access isolation, observability and deployment evidence. [Phase 1 is closed for bounded lab acceptance](../../evidence/phase-01/ACCEPTANCE.md), with verified foundation, federated access and Administrative AzureActivity arrival. [Phase 2 is implemented and locally tested](../../evidence/phase-02/README.md), without Azure deployment or managed Capture evidence. The connected end-to-end workload below remains planned.

## Connected workload

```text
Python synthetic producer -> Event Hubs Standard + Capture -> ADLS Bronze Avro
    -> ADF validation / reject metrics -> ADLS Silver Parquet
    -> Synapse serverless SQL Gold -> idempotent Azure SQL KPI serving
    -> Azure AI executive summary (current SQL snapshot + provenance)
```

**Why these components:** Event Hubs decouples event producers, Capture preserves source records for replay, ADF provides orchestration/quality gates, ADLS maintains raw and trusted layers, Synapse gives on-demand analytical views, and Azure SQL serves small auditable KPI snapshots. AI output uses current, checked values rather than invented sample numbers. Capture and downstream jobs introduce bounded staged latency; show actual freshness.

## Platform and security planes

- **Provision and authenticate:** Terraform, GitHub Actions OIDC, Entra identities and scoped RBAC make resource changes reproducible, attributable and passwordless.
- **Prevent:** Checkov/Gitleaks gates and audit-first policy code exist. Six unsuppressed Phase 2 Checkov findings keep the current security gate RED; full Azure Policy and Defender posture demonstrations remain later work.
- **Observe:** Blob audit and Administrative AzureActivity arrival were verified in Phase 1. Workload ingestion, pipeline and SQL health signals remain planned.
- **Detect and respond:** Sentinel onboarding and Administrative export are verified. Scheduled detection, an actual incident and reviewed response remain Phase 6 acceptance requirements.
- **Kubernetes integration:** A later time-boxed AKS Job will run the shared producer with Workload Identity and a restricted container security context; no AKS outcome is claimed.

## Verification status

Phase 1 acceptance includes both exact Microsoft-generated MTP workspace/solution grants, with the solution grant retained as a monitored lab exception. Manual drift review is required before the next cloud approval; automated monitoring is not deployed. Closure does not establish production readiness or tested restoration. Phase 2 records 30 producer and 22 capture tests plus Terraform validation/mocks, and a prospective nine-create plan with Capture OFF. No Phase 2 resources, live sends or actual Capture output are verified. Scanner dispositions, backend/runtime custody and final deployment approvals remain open. See the [handoff](../../HANDOFF.md), [development guide](../development/CODEX_CLOUD.md) and [dependency integrity review](../security/DEPENDENCY_INTEGRITY.md) for continuation boundaries.

## Phase 1 trust boundaries

The initial lab uses GitHub-hosted runners and a public Azure Blob endpoint for Terraform state. Entra/OIDC and container-scoped RBAC authorize access; shared-key and anonymous access are disabled. Scoped runtime checks and normal lease behavior are recorded in Phase 1 acceptance, along with versioning/soft-delete safeguards. Independent lock-contention and restoration drills remain unexecuted. Public reachability remains an explicit tradeoff: there is no private network isolation and no broad dynamic-runner IP allowlist.

Bootstrap state storage defaults to LRS and Microsoft-managed encryption. This avoids the optional key-management stack and limits initial cost, but LRS supplies neither zone nor regional resilience. Redundancy is independently selectable as LRS, ZRS or GZRS. ZRS adds primary-region zone resilience; GZRS also asynchronously replicates to the paired secondary region. Recent writes can be lost during regional failover, and regional availability, residency and additional cost need approval. No measured RPO/RTO is claimed.

A separate administrative workspace receives Blob read/write/delete diagnostic logs with configured 90-day retention in every profile. Sample log arrival and scoped effective-retention checks passed; the diagnostic destination-type read-back P2 remains recorded. It survives routine lab teardown and retains nonzero cost exposure. This is neither immutable evidence storage nor independent protection against a subscription administrator. Tested restoration and finalized retention-tail costs remain unverified.

Customer-managed encryption is disabled by default and is independent of redundancy. Opting in adds a dedicated identity, encryption grants, a rotating software RSA key in a purge-protected RBAC Key Vault, and vault diagnostics. The vault firewall uses approved fixed administrator IPv4 CIDRs plus the trusted-service encryption integration. Key availability and rotation become storage dependencies. GZRS does not automatically provide tested key, authorization or audit continuity. After deployment, enabling or disabling CMK requires a reviewed encryption/state migration and recovery plan; it is not a routine toggle or teardown.

State bootstrap owns durable storage. A separate privileged access root owns the lab resource group, federated identities and role assignments. The routine lab root owns the workspace; a separate subscription-security root owns Sentinel integration, subscription diagnostics and any approved audit policy assignment. Routine CI does not receive administrative state access or role-assignment authority.

The plan identity has Reader access to lab resources and Storage Blob Data Contributor on the lab-state container so Terraform can acquire a lease. It is therefore a state writer, even though its Azure resource permissions are read-only. Privileged administrative state is held in a separate container. State, plans and workflow logs remain sensitive.

PR validation has no Azure identity. Manual plan/apply workflows use trusted default-branch dispatch and protected environments; their production enable flags remained false at the last recorded verification, with no OIDC Terraform plan/apply outcome claimed. GitHub protections and required checks were verified under the disclosed single-owner/manual approval model, not independent human approval. A YAML environment reference or confirmation variable alone does not establish enforcement. New settings or workflow enablement retain separate approval gates.

Private endpoints with controlled, connected runners are a future production option. That design would also need runner isolation, DNS, egress, patching and recovery access. It is not part of the initial lab. See [ADR 0002](../decisions/0002-phase-01-foundation.md) and [Phase 1 procedures](../PHASE_01.md).
