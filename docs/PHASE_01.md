# Phase 1: foundation implementation and validation

Status: **Phase 1 CLOSED for bounded lab acceptance**, recorded in the [November 17 UTC acceptance report](../evidence/phase-01/ACCEPTANCE.md). The [December 1 UTC baseline](../evidence/phase-02/README.md#november-30-resume-baseline-verified-phase-2-local-implementation-tested) records later scoped checks, not a fresh December 13 Azure attestation. Both exact MTP grants are accepted under the monitored lab exception; audit destination-type P2, local bootstrap-state exposure and untested restoration remain. Procedures and earlier pending statements below describe their original scope, not authority to rerun completed deployment or reopen accepted gates. New cloud work and workflow enablement need separate approval. [ADR 0002](decisions/0002-phase-01-foundation.md) preserves the original design decision.

## Roots and ownership

Platform owns `infra/bootstrap-state/` for durable state storage and `infra/bootstrap-access/` for the lab resource group, deployment identities and initial role assignments. These privileged roots are outside routine lab delivery. Initial state bootstrap uses protected local state; do not place it in Git or assume a backend migration has occurred.

The [state bootstrap root](../infra/bootstrap-state/README.md) defaults to LRS and Microsoft-managed encryption, with a durable administrative Blob audit workspace. Its first local-state bootstrap does not depend on an existing remote backend, lab resources or lab workspace. Supply approved unique storage/workspace names, location, tags and audit quota in ignored local variables. No CMK vault, encryption identity, key grant, vault diagnostic or vault-specific input is required in the default profile.

Select redundancy independently as LRS, ZRS or GZRS. Optional CMK is disabled by default; opting in adds a dedicated encryption identity, RBAC Key Vault/software RSA key, rotation, key grants and vault diagnostics. Only that profile needs vault names, approved fixed administrator IPv4 CIDRs and explicit key expiry. Routine GitHub runners do not administer keys.

Platform integrates `infra/environments/lab/`, which consumes the existing lab resource group and creates the Log Analytics workspace through the SRE-designed observability module. Lab state uses the `lab-state` container. Both the plan identity and deployment identity have scoped state data-plane access; only the deployment identity has lab resource Contributor access.

Security owns `infra/environments/subscription-security/` and `infra/modules/sentinel/` for Sentinel integration and direct subscription Activity Log diagnostics. Security also owns audit-first policy code under `infra/modules/policy/` and the security gates/fixtures. Administrative roots use the `admin-state` container with distinct keys. Confirm the exact example backend values before approved initialization; never point an existing deployment at an empty or unrelated key.

SRE owns validation, recovery and cleanup runbooks and the evidence manifest. Platform reviews Security Terraform integration; Security reviews Platform identity, state and workflows; SRE reviews negative tests and evidence. Data/AI reviews later-phase output contracts. The architecture mentor reviews boundaries and operational tradeoffs. The technical publisher updates public claims from verified results.

## State and workflow boundary

GitHub-hosted runners use the public Blob endpoint with Entra/OIDC. Shared-key and anonymous access are disabled; versioning, soft delete and native Blob lease locking support state integrity and recovery. Public reachability is accepted for the initial lab. No private endpoints, self-hosted runners or broad source-IP allowlists are provisioned. See the [state recovery procedure](runbooks/state-recovery.md).

LRS reduces initial cost but provides no zone or regional resilience. ZRS adds primary-region zones; GZRS adds asynchronous paired-region replication. Regional support, GZRS cross-region residency and failover loss of recent writes need approval; no measured RPO/RTO is claimed. If CMK is enabled, verify key access, rotation adoption and key-recovery authority. State replication does not itself provide tested key, authorization or audit continuity.

Blob read/write/delete diagnostics target a separate administrative workspace with configured 90-day retention in every profile. Vault diagnostics are present only with CMK. The workspace remains during routine lab cleanup and incurs continuing exposure alongside state storage and retained blob versions. Verify actual log rows, effective retention and quota behavior; neither configured diagnostics nor `prevent_destroy` proves collected or tamper-resistant evidence.

The plan identity has Reader on lab resources and Storage Blob Data Contributor on the lab-state container. It can write state objects, so trusted workflow code and protection of state access matter even for planning. It has no administrative-container access by design. Provider authentication and backend authentication are separate configurations.

`.github/workflows/validate.yml` performs credential-free Terraform validation. The security workflow runs clean scans and isolated negative fixtures without Azure login. `.github/workflows/terraform-plan.yml` is a default-branch manual planning workflow, with job-scoped `id-token: write`, native locking and no uploaded state or saved-plan artifact. No apply workflow is included.

Before authenticated workflow use, separately approve and configure the planning environment, branch restrictions, eligible reviewer protections, exact OIDC subject and required checks. Verify the actual subject configuration rather than assuming a legacy repository-name format. `ENVIRONMENT_PROTECTION_CONFIRMED` is an operator assertion, not a GitHub enforcement control. Restricted workflow logs can still contain identifiers and sensitive plan details.

## Local validation

Follow [the validation runbook](runbooks/phase-01-validation.md). The local Terraform helper is `python tests/validate_phase01.py`; it validates source in temporary directories with backend initialization disabled. Provider initialization downloads dependencies and writes local tool files, but does not deploy resources. Use the Security-owned procedure under `security/tests/` for Checkov, Gitleaks and expected insecure-fixture failures. A missing tool or registry/TLS error is a failed or blocked check, never a passing scan.

Capture versions, commands, timestamps, exit codes and independent review results. Review diffs before bulk changes. Provider locks and scanner results must exist before treating the local gate as complete. Local success does not establish OIDC federation, GitHub ruleset enforcement or Azure resource behavior.

Read the [scanner exception register](../security/SCANNER_EXCEPTIONS.md) before interpreting results. Exceptions and mandatory profile tests must reflect default LRS/Microsoft-managed encryption, the approved public endpoint and any selected optional controls. Semantic regression tests replace the legacy shared-key Blob diagnostic check. Positive and mutation/negative cases must execute successfully for the revised configuration; prior counts are historical. Do not add HSM or shared-key legacy insights only to satisfy a scanner.

## Future approved cloud session

The dependency order is state bootstrap, privileged access bootstrap, routine lab workspace, then subscription security integration. An authorized operator must confirm resource-provider availability, effective rights, existing diagnostics and policies before applying reviewed plans. Avoid changing or duplicating unrelated subscription settings.

Approve each exact plan and a numeric budget, region, session deadline and cleanup owner. Subscription diagnostics and Sentinel activation require explicit authorization beyond routine resource-group deployment. The lab deployer has no role-assignment authority; an authorized administrator provisions scoped roles and federation. Plan/state reads also need an approved session because native locking writes a Blob lease.

Acceptance requires real timestamped AzureActivity records, observed OIDC acceptance and denial, scoped state access, validated retention and a cost/cleanup record. Use ordinary approved provisioning activity when suitable; additional test writes require approval. Connector configuration alone is insufficient. Phase 1 does not claim an incident, a tested recovery or a functioning sales pipeline.

Every profile needs Blob audit arrival and a reviewed state-recovery path. Optional CMK adds checks for key authorization, actual rotated-key adoption, vault audit arrival and recovery under key failure; GZRS adds regional failover review. Confirm role propagation rather than broadening rights after transient failures. After deployment, enabling or disabling CMK is a reviewed encryption/state migration, not a trivial boolean toggle: protected resources and key dependencies must be retained until recovery is established. Never remove lifecycle protections or purge keys to force a profile change.

Follow [cleanup and cost procedures](runbooks/phase-01-cleanup.md). Keep durable state and access until every dependent root is accounted for. AzureActivity has documented free ingestion treatment; other tables, retention, storage and supporting services may incur charges. Do not rely on trial credits, budgets or daily quotas as a hard spending limit. [Microsoft Sentinel billing](https://learn.microsoft.com/en-us/azure/sentinel/billing) explains data-type and service distinctions.

The default still incurs state storage/transactions, blob-version retention and administrative audit ingestion/retention costs. ZRS/GZRS and CMK add their selected capacity/replication or key-operation costs. State/audit resources and any enabled key dependencies are retained unless the Lead Architect approves exact dependency-aware cleanup. No profile implies zero ongoing cost.

## Proposed next inspection and preflight

The next local inspection commands are `git diff --check`, `git diff -- infra/bootstrap-state docs security`, `python tests/validate_phase01.py` and `python security/tests/run_security_checks.py`. They are proposed here, not execution evidence; the validators download dependencies or write local temporary files. Compare default and opt-in examples, scanner applicability and independent review before requesting a cloud session. Do not run a cloud plan, initialize remote state, authenticate to Azure or change GitHub settings from this procedure without the separate session approval.

Default CMK-disabled bootstrap needs no expiry preflight or vault inputs. Only before initial key creation or initial CMK enablement, the operator runs `security/tests/cmk_expiry_preflight.py --enable-cmk --var-file` with the same reviewed concrete ignored variable file intended for Terraform. It checks initial expiry is more than 30 days ahead; it does not detect deployment existence. JSON uses standard-library Python; HCL requires the pinned Checkov Python environment. No competing CLI/environment/variable-file overrides may change the checked CMK values. See the [exact template and limits](runbooks/phase-01-validation.md#initial-cmk-expiry-preflight-only). This is an initial-operation check, not a moving-clock condition on routine plans; Terraform itself validates expiry format. Final plan review and human cloud approval still apply.

Later services remain planned: Event Hubs/Capture and AKS in Phase 2, ADF quality in Phase 3, Synapse/SQL and governance in Phase 4, grounded AI in Phase 5, and incident/recovery demonstrations in Phase 6. Cloud execution, GitHub settings, remote push/merge and publication remain separate approval gates.
