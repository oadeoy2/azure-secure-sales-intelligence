# ADR 0002: Phase 1 foundation and public authenticated state

**Original decision date:** 2026-11-13. **Historical status at that decision:** accepted for scoped local implementation; cloud and GitHub verification had not run. **Later outcome:** [Phase 1 closed for bounded lab acceptance November 17 UTC](../../evidence/phase-01/ACCEPTANCE.md), with both exact MTP grants accepted under the monitored lab exception. The [December 1 UTC baseline](../../evidence/phase-02/README.md#november-30-resume-baseline-verified-phase-2-local-implementation-tested) records later scoped observations, not fresh December 13 verification. Audit P2, accepted local bootstrap-state exposure and untested restoration remain. The original decision and prospective gates below are preserved; they do not authorize further cloud work or assert optional controls were deployed.

## Context

Phase 1 needs reproducible infrastructure delivery, protected Terraform state and real security telemetry without introducing a runner platform before the sales workload exists. ADR 0001 establishes the integrated architecture. Its high-level status does not authorize cloud execution, subscription changes or publication.

## Decision

Use GitHub-hosted runners with an authenticated public Azure Blob state endpoint. Disable shared-key and anonymous access, require HTTPS and Entra data-plane authorization, scope RBAC to the appropriate state container and enable blob versioning and soft delete. Retain native Blob lease locking. There are no private endpoints, self-hosted runners or broad dynamic-runner IP allowlists in the initial lab.

The revised default is LRS with Microsoft-managed encryption. Redundancy is independently selectable as LRS, ZRS or GZRS; customer-managed encryption is disabled by default. The default creates no CMK vault, encryption identity, key grants or vault diagnostics and requires no vault-specific input values. Microsoft-managed encryption remains encryption at rest; this decision defers customer key custody rather than disabling encryption.

A durable administrative workspace receives Blob read/write/delete diagnostics with configured 90-day retention regardless of redundancy or encryption selection. It is separate from disposable lab telemetry, not immutable or independent of privileged subscription administration. Retained state, versions and audit logs continue to incur costs.

Optional CMK adds a dedicated encryption identity, scoped key grants, a rotating software RSA key in an RBAC-enabled Standard Key Vault and vault diagnostics. The vault has purge protection, 90-day soft delete, approved fixed administrator IPv4 firewall rules and trusted-service bypass for Storage. Explicit key expiry, rotation ownership and recovery access become prerequisites. Routine CI gets no key-administration grant. No HSM service is introduced to satisfy a scanner rule.

Initial CMK creation/enablement requires an explicit offline expiry preflight: the initial UTC expiry must be more than 30 days ahead. The operator selects this initial-operation check; it does not inspect Azure to infer whether resources exist. It uses the same reviewed concrete ignored variable file intended for Terraform, with no competing value overrides. Terraform validates timestamp format only; a recurring moving-clock condition would eventually block ordinary plans for an otherwise unchanged deployment. Default CMK-disabled bootstrap needs neither the script nor CMK inputs. Rotation monitoring remains separate from this initial check. See the [preflight procedure](../runbooks/phase-01-validation.md#initial-cmk-expiry-preflight-only).

Keep durable state bootstrap, privileged identity/access bootstrap, routine lab resources and privileged subscription-security integration in separate Terraform roots. Administrative state uses a separate container from lab state. Bootstrap resources survive routine lab cleanup; initial local bootstrap state must remain protected outside Git until an explicitly reviewed migration or retention procedure is approved.

Separate plan and deployment federated identities, with exact approved subjects and no client secrets. The plan identity is Reader on lab resources but Storage Blob Data Contributor on lab state to acquire a lease. That grant includes state-write capability and must not be described as a read-only state identity. The routine deployment identity cannot grant itself roles or administer subscription diagnostics. An authorized administrator handles those boundaries.

Untrusted PR validation receives no Azure identity. Authenticated planning is manually dispatched against the default branch and uses the planning environment. No apply workflow is supplied. Environment protection rules, eligible human approval and required checks must be configured and independently verified through a separately approved GitHub settings task. A confirmation variable is only an operator guard.

Phase 1 includes Sentinel onboarding and direct AzureActivity diagnostic export into the workspace. Real ingestion remains a live acceptance requirement. Audit-first policy scaffolding prepares later governance; full governance and Defender posture verification remain Phase 4, and scheduled detection/incident response remain Phase 6.

## Alternatives and consequences

Private state endpoints with a connected controlled runner provide a stronger network boundary. They also require runner lifecycle management, private DNS, network access, patching and a recovery path. Those costs and responsibilities are deferred to a future production design. Public authenticated state accepts network reachability in return for simpler initial operations; authentication and RBAC do not turn it into a private endpoint.

Dynamic GitHub-hosted runner addresses do not support a small stable source-IP allowlist. Broad allowlists or opportunistic firewall changes would obscure the approved boundary. Long-lived storage keys and a subscription Owner CI identity were rejected because they expand credential and administrative exposure.

Separating roots and state containers adds bootstrap ordering and recovery responsibilities, but limits routine workflow access to administrative state and avoids routine lab teardown deleting its backend. State and plans remain sensitive even when no credentials are intentionally stored.

LRS is the lower-cost lab choice and does not provide zone or regional resilience. ZRS adds primary-region zone resilience without paired-region replication. GZRS adds asynchronous paired-region replication and associated residency/cost exposure; regional failover can lose recent state writes. Approve regional support, the selected redundancy's recovery limits and budget before deployment. Storage redundancy is not a substitute for protected backup or tested recovery.

CMK is a separate custody/control choice with key-operation, rotation and authorization costs and availability dependencies. Geo-replication does not itself establish continuity of the key vault or audit destination. Once resources are deployed, CMK enablement or disablement requires a reviewed encryption/state migration, retained dependencies and recovery proof. Protected resources may block a toggle-driven destroy; do not remove lifecycle guards or purge keys to force a profile change. Preserve key material until reviewed rotation and recovery checks establish that retirement is safe.

Scanner exceptions must remain resource-scoped and documented in the [exception register](../../security/SCANNER_EXCEPTIONS.md). The ledger and mandatory profile/regression tests must reflect the selected redundancy and encryption, including default LRS/Microsoft-managed limitations and optional software RSA. The legacy shared-key Blob rule is replaced by mandatory semantic regression tests for the actual Entra/diagnostic controls. Neither blanket scanner suppression nor reintroducing shared-key insights is an acceptable substitute. Earlier test counts apply only to their recorded configuration; revised-profile execution remains an evidence gate.

## Verification and approvals

Local formatting, provider validation, security scans, negative fixtures and independent review must be recorded with exact results. Live verification must separately prove trusted OIDC access, untrusted-context denial, effective RBAC, state controls/locking, real AzureActivity arrival and measured cost/cleanup status. No such result is implied by this decision.

Every profile needs audit-row arrival and state-recovery verification. Optional CMK adds access/rotation/key-recovery gates; GZRS adds reviewed regional failover and residency gates. Redundancy, `prevent_destroy`, purge protection and a written runbook do not establish measured recovery. Lifecycle guards cannot prevent direct privileged Azure changes or deletion after declarations are removed. Initial bootstrap starts with protected local state independently of the lab and remote backend; any later migration is explicit and separately approved.

Azure writes, identity/RBAC changes, subscription diagnostics, Sentinel activation, paid services, test events, cleanup, GitHub settings, push/merge and external publication require separate human authorization. Approve a numeric cost ceiling, region, observation deadline and cleanup owner before a cloud session. Budget alerts and workspace quotas are not guaranteed spending stops.

References: [AzureRM backend authentication and locking](https://developer.hashicorp.com/terraform/language/backend/azurerm), [GitHub OIDC in Azure](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-azure), [Azure Storage network security](https://learn.microsoft.com/en-us/azure/storage/common/storage-network-security-overview), [Sentinel diagnostic-setting connections](https://learn.microsoft.com/en-us/azure/sentinel/connect-services-diagnostic-setting-based).

Control references: [Storage redundancy and geo-replication](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy), [customer-managed encryption keys](https://learn.microsoft.com/en-us/azure/storage/common/customer-managed-keys-overview), [automatic key-version updates](https://learn.microsoft.com/en-us/azure/storage/common/customer-managed-keys-configure-existing-account).
