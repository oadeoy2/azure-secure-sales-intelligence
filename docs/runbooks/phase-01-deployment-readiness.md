# Phase 1 bootstrap deployment and state readiness

Status: **Phase 1 CLOSED for bounded lab acceptance**, per the [November 17 UTC acceptance report](../../evidence/phase-01/ACCEPTANCE.md). The later Lead Architect decision accepted both exact MTP grants under the monitored lab exception and resolved the historical P1 stop below; no grant was removed or modified. Deployment and scoped telemetry/access observations remain recorded facts. The [December 1 UTC baseline](../../evidence/phase-02/README.md#november-30-resume-baseline-verified-phase-2-local-implementation-tested) is the later scoped check, not a fresh December 13 attestation. Audit destination-type P2, accepted local bootstrap-state exposure, untested restoration and billing limitations remain. Dated pending/stop statements below preserve chronology; this header does not authorize another apply, permission change or phase advancement.

## Bootstrap scope and observed outcome

The authorized default profile is eastus2, LRS and Microsoft-managed encryption, with CMK disabled. Its six managed instances are the resource group, StorageV2 account, two private-access state containers (`lab-state` and `admin-state`), administrative Log Analytics workspace and Blob diagnostic setting. Core ARM checks confirmed the configured security controls, 90-day workspace retention and 0.1 GB/day quota. The observed `StorageBlobLogs` query returned five rows, verifying resource-specific arrival in that query. CLI/raw ARM returned null destination type versus planned `Dedicated`, retained as P2; do not reapply or change functioning diagnostics merely to force the field to pass. Backend access and recovery are separate unverified claims.

The exact reviewed plan proposed six creates and no updates/deletes. Platform and Security reviewed its saved JSON. The coordinator reports applying that same saved binary succeeded with exit 0 and six managed instances. Do not rerun the initial-create plan now that resources exist. Terraform source, provider lock and backend configuration are unchanged; the bootstrap still uses its explicit Git-ignored private local-state path and private TF_DATA_DIR. No CMK, Key Vault, crypto grants, GitHub OIDC, lab resource group, subscription activity export or Sentinel is included.

The pinned provider manages containers through ARM and can also probe account service endpoints under the operator's existing Owner control-plane actions. The whole bootstrap must not be described as ARM-only. These probes alone do not establish Blob read/write/lease access, and Owner management-plane authority is not a Blob data grant. Separately, the coordinator verified exactly one approved-operator Storage Blob Data Contributor assignment at each of the two container scopes and successful Entra-authenticated Blob listing. No account/subscription-wide data grant was added.

Core ARM checks passed for the public storage endpoint, disabled shared keys/anonymous access, LRS, versioning and soft deletion. Diagnostic target/workspace/categories and observed arrival passed; the destination-type read-back P2 remains. LRS provides no zone/regional recovery, and no recovery time or recovery point has been measured.

## Accepted temporary local-state exposure

The Lead Architect expressly waived the off-device-backup deployment gate and accepted temporary local Terraform state. This supersedes earlier hardware, full-drive encryption, encrypted off-device adapter and mandatory-before-apply backup holds. Off-device recovery remains recommended advice, not a blocker retroactively imposed on the authorized bootstrap. No independent backup, encryption or restoration test is claimed.

Retain bootstrap state at the exact `.local/phase01-bootstrap/bootstrap.tfstate` path and private logs/tooling under restrictive ACLs and Git ignores. Record lineage/serial privately, minimize duplicate plaintext copies and retention, and avoid transcripts/raw public outputs. State can contain provider-computed secrets even with Microsoft-managed keys. A second local copy, sync folder or ACL does not establish independently recoverable off-device backup. Workstation-loss exposure remains accepted and unmitigated by independent backup. Do not delete the only recoverable copy, move the reviewed paths, or migrate bootstrap merely because another root uses a remote backend. Lost-state recovery requires separately reviewed Azure inventory/import mapping, not an automatic initial-plan retry.

Optional backup should use an authorized encrypted-at-rest/in-transit destination independently recoverable after workstation loss, with independent account/key custody. Hardware and BitLocker are not prescribed. A mounted filesystem copy alone does not prove remote upload; a chosen service needs completion plus independent retrieval/hash confirmation. An API-only vault/object store needs its own reviewed adapter. No such service or adapter has been selected, implemented or tested here.

## Authorized new backends; bootstrap migration excluded

The two container-scoped grants, three-project-group budget expansion and Entra backend initialization of `infra/bootstrap-access`, `infra/environments/lab` and `infra/environments/subscription-security` completed and were read back. All three roots validated with exit 0. No apply occurred for these roots; initialization created no workload/identity resources and activated no GitHub OIDC, subscription diagnostics or Sentinel integration.

The three new keys are `admin-state/bootstrap-access.tfstate`, `lab-state/lab.tfstate` and `admin-state/subscription-security.tfstate`. Authorized initialization created a new empty blob for each; state listing was empty in the default workspace. Observed lease state was available, not a contention/recovery test. No existing bootstrap state was moved or uploaded. Successful initialization does not prove future plans/applies or independent locking/recovery behavior.

Every future command must use the matching **private per-root `TF_DATA_DIR`** and reviewed Entra/backend environment from the restricted execution record. The default `TF_DATA_DIR` will not find the private initialized backend metadata. Do not guess directory paths, reuse another root's tooling, silently reinitialize or change the key/workspace to resolve that error. Keep backend metadata and real identifiers out of Git.

Bootstrap stays local with its Terraform source/backend unchanged. Its private backend parameter file/proposed declaration is preparation only and must not be initialized or migrated under this scope. Preserve exact local lineage/serial and the only recoverable copy. A future bootstrap migration or deletion of local state requires separate review/approval and verified destination state, authentication, locking and recovery access.

## Cost, ownership and retained resources

All amounts are USD. The approved ceiling is $75 for the whole project, not $75 per month. Lead Architect recovery/retained-resource ownership, the 60-minute controlled deployment/verification window and whole-project state/audit retention remain in effect. Retained infrastructure continues accruing charges after the window; do not automatically destroy it at minute 60. On a window overrun, stop new work and assess an active Terraform writer safely rather than interrupting it blindly.

The $3-$5 bootstrap and $25-$50 project forecasts assume the earlier 14-calendar-day lab horizon and are not measured bills. Reforecast if the project extends or log/retention volume changes. The 0.1 GB/day quota is a visibility guardrail, not a hard cost cap. Retention and supporting services still cost money. Track all project resource groups plus charges without resource-group attribution, exclude unrelated workloads and reconcile delayed/finalized costs. A monthly budget reset never renews total-project spending authority.

The $75 USD budget was expanded and GET-verified to cover the three project groups for bootstrap/state, identity administration and lab workload. Its reviewed monthly period and all four enabled actual/forecast notifications were preserved, with the approved recipient checked privately. Actual thresholds remain 50/80/100 percent ($37.50/$60/$75), forecast 100 percent ($75). Email delivery is untested and there is no hard spending stop. Human review at projected total cost $50 is separate. Later additional groups/unattributed costs still need reviewed coverage/ledger reconciliation; unrelated scope/period changes and renewal require review.

The [prepared budget request and offline checks](../../security/budgets/README.md) and [request-body example](../../security/budgets/bootstrap-budget.example.json) are outside Terraform roots. Their initial filter covers bootstrap only; deliberately expand it before later phases. Confirm billing currency, recipient, period and the exact resource-group inventory for the authorized request. A local request body is not evidence of budget existence or email delivery and does not authorize overwriting another budget.

## Remaining verification and phase boundary

The role assignments, expanded budget and three new backend initializations are recorded in evidence. Recovery, bootstrap migration, independent locking tests, measured costs, cleanup and Phase 1 completion remain unverified. The observed resource-specific log arrival does not prove Sentinel/AzureActivity integration. Keep the diagnostic destination-type P2 unchanged pending review. The removed pre-waiver initial-create apply example is obsolete and must not be reused. Later applies require fresh reviewed plans and scoped approval.

## November 16 lab workspace proposal: reviewed before the authorized apply

The initial local plan for `infra/environments/lab` succeeded using the existing private Entra/CLI remote backend and matching per-root `TF_DATA_DIR`. It used native temporary locking separately from the no-lease identity probes. Security checked the exact saved binary, inputs and six source/dependency fingerprints. This proposal was subsequently approved and applied exactly as recorded in the next section; the original plan alone was not deployment evidence.

The only new planned managed resource is `module.observability.azurerm_log_analytics_workspace.this`, named `law-sales-lab`, in the existing lab resource group in `eastus2`. The plan selects `PerGB2018`, **30-day retention**, **0.1 GB/day quota**, local authentication disabled and resource-context-only log access disabled. This requires Entra/workspace-permission evaluation; no new role assignment is included. Retention defaults and public service access remain the approved lab posture, not private network isolation. The 90-day bootstrap audit workspace is a separate existing resource.

There are **no new resource groups, identities, RBAC, Sentinel onboarding or subscription AzureActivity diagnostics** in this lab plan. Future Sentinel/Activity integration remains a separate root, scope and approval. An earlier state-diagnostic destination-type P2 is not being repaired by this workspace plan.

The coordinator verified the current East US 2 retail API paid ingestion row at **$2.76 USD/GB**, with a tier minimum of 5 GB. Applying that paid unit rate conservatively to 0.1 GB/day gives **$0.276/day**, or **$8.28 per 30 days before benefits**, not an observed bill or guaranteed charge. Actual free-tier/offer benefits, table classification, retention, overrun and other services can change costs. Quotas can reduce visibility and are not hard spending stops; the existing budget is not one either. The **$75 total-project ceiling** and all-project ledger remain authoritative, without monthly spending renewal.

The November 16 read-only identity jobs passed their bounded positive/negative cases without providing apply authority. The Lead Architect then separately approved this exact one-workspace plan, whose execution is recorded below. That approval did not include Sentinel, Activity export, extra grants, OIDC apply or another phase. Keep both production workflow flags false; ingestion/effective table retention, final cost and recovery require their own evidence.

## November 16 lab apply and post-apply verification

The coordinator applied the exact approved one-create plan from **2026-11-16 20:03:59.922777 UTC to 20:05:01.829968 UTC**, **exit 0**. Before execution, plan/source hashes, subscription/operator, backend, prior empty lab state and group tags passed checks. A protected private execution mirror matched the six approved source/dependency fingerprints, used the same initialized backend and protected the emergency-state working directory. No backend reinitialization, regenerated apply plan or repeat apply was used.

Post-apply verification at **20:10:06.727174 UTC** confirmed `law-sales-lab` in the existing lab group: eastus2, `PerGB2018`, local authentication disabled, resource-context-only permission setting false, retention **30 days**, quota **0.1 GB/day** and matching tags. The actual remote lab state held exactly one workspace at **serial 2**, with lease unlocked and semantic agreement with Terraform state pull. Comparison normalized only the order of three matching passing variable-check records while preserving all other fields and duplicate records; it did not discard state differences wholesale or claim raw serialization hashes were identical. Both admin-root states and canonical local bootstrap state remained unchanged.

The lab resource-group inventory independently contained exactly one resource, `law-sales-lab`, with no unexpected resource observed in that group.

The post-apply no-op Terraform plan returned **exit 0**, supporting no unexpected configuration drift in that reviewed lab scope. An initial read-back stopped on a CLI download progress-only notice and then on check-record ordering; preserved attempts were resolved through reviewed read-only output/comparison fixes, not resource reconfiguration or another apply. This does not establish every Azure setting, table-level retention behavior, ingestion or recovery.

The existing **$75 USD** three-group budget reported `currentSpend` **$0.000223936 USD**. This is delayed scoped budget data, not a real-time/full-project invoice or all charges attributable to the new workspace. Do not round it into a zero-cost claim or infer finalized remaining headroom. Retained resources, quotas and delayed billing remain subject to the total-project ledger and ceiling.

The separately prepared Sentinel plan has now passed independent review as described below. No Sentinel resource, subscription diagnostics or AzureActivity ingestion is verified by the lab apply or the new plan; there is no automatic continuation from a successful workspace deployment.

### Sentinel preflight and pricing boundary

Read-only preflight found Microsoft Sentinel absent on the new lab workspace, using a narrowly recognized expected `404 / NotFound` response; other errors must not be treated as absence. The first preflight attempt was preserved, exact wrapper/code/message handling passed Security review and preparation was retried. No onboarding or diagnostics write occurred during that preflight.

The coordinator verified [Sentinel billing](https://learn.microsoft.com/en-us/azure/sentinel/billing) documents Azure Activity Logs as free ingestion in Sentinel and Log Analytics. Do not assume a trial. The current East US 2 [retail API](https://prices.azure.com/api/retail/prices) simplified Sentinel pay-as-you-go analysis quote was **$4.76 USD/GB**, tier minimum 0. This combined/simplified meter **replaces**, rather than adds to, the standalone $2.76 Log Analytics quote for the same billable volume. Hypothetical other billable logs at 0.1 GB/day would be **$0.476/day / $14.28 per 30 days before benefits**. These are conditional rate examples, not measured spend or hard caps; an Activity-only ingestion proposal is expected to use the documented free-source treatment, while retained state/audit costs continue.

The lab workspace remains configured for **30 days**, not a verified full 90-day Sentinel feature/retention posture. Thirty-day data retention is not a resource lifetime or automatic teardown. Before onboarding, review automatic Defender portal onboarding behavior in the [official onboarding guide](https://learn.microsoft.com/en-us/azure/sentinel/quickstart-onboard), including applicability to the intended deployment path. There is **no authorization for a paid Defender plan**.

## Historical November 16 Sentinel proposal and review

This proposal was subsequently separately approved and applied as recorded in the next dated section. Its original plan/review remains the scope reference, not a current statement that activation is still unexecuted.

The coordinator prepared the private subscription-security plan at **2026-11-16 20:14:21.631359 UTC** using its existing initialized admin backend. Independent Security review verified the exact binary, inputs and all **four source/dependency fingerprints**, with `applyable = true`, `complete = true` and `errored = false`. The plan has exactly **two managed creates, zero updates/deletes or data changes**: Sentinel onboarding of the existing lab workspace, and subscription diagnostic setting `sales-lab-administrative-activity` sending **Administrative only** to that workspace. Policy is false; no resource group, IAM/RBAC, key/CMK, metrics, partner, storage or Event Hub destination is added.

Preflight confirmed the current operator's relevant write permissions and three provider registrations, no existing subscription diagnostic setting, and Sentinel absence through the exact expected NotFound result. These are prerequisites, not permission to apply. Lab and identity state ETags and the canonical bootstrap hash stayed unchanged. The subscription-security plan's own native admin-backend lease was acquired/released; do not claim all admin metadata remained unchanged across that plan.

The approval scope for that proposal was **only this exact two-resource plan**, paid Sentinel activation and **whole-subscription Administrative collection**; the Lead Architect subsequently approved that scope. The setting's lab-oriented name is not a resource-group ingestion filter: Administrative events from any resource group in the subscription can be collected. Existing workspace/inherited query access and possible automatic Defender portal onboarding were material approval considerations; paid Defender plans were excluded. Preparing/reviewing the plan alone did not authorize the later apply, nor any test event, policy remediation, broader connector or automatic response.

After a separately approved apply, future verification must read back actual onboarding and the exact diagnostic category/destination, compare remote state with Terraform pull and a no-op plan, query real `AzureActivity` arrival with an approved observation window, and record delayed scoped costs. An absent/empty query is not ingestion success. Do not invent a synthetic write merely to force arrival; test events need their own authorization. Detection rules, incident/response, full 90-day retention behavior and recovery remain separate gates. The mentor's narrow debrief supports the observed workspace configuration consistency, not unexecuted lab ingestion or restoration. Full Phase 1 remains incomplete.

## Sentinel apply: November 17 UTC / November 16 Chicago

The exact approved two-create plan ran **2026-11-17 03:27:01.343423-03:28:16.522922 UTC** (**November 16, 2026, 9:27:01-9:28:16 p.m. America/Chicago**), **exit 0**, with no repeat apply. Initial ARM GET returned 200 for the expected onboarding resource. Its `properties` was empty and the optional customer-managed-key flag omitted; the reviewed AzureRM 4.81 read/default behavior handles this narrow omission as false. Explicit state consistency and the no-op plan remain pending; an omitted API field alone is not independent proof of an encryption posture.

The actual subscription diagnostic setting has the approved name and **Administrative enabled**, plus seven service-returned categories **disabled**. Those disabled entries are not expanded export. Initial strict schema/key/category-count guards stopped read-back; reviewed read-only handling for the optional boolean and disabled entries was corrected without configuration repair or another apply. Complete destination/state/no-op checks are running. `AzureActivity` KQL has not run, so ingestion is **not yet verified**.

A pre-apply guard also initially treated any Defender `Standard` label as paid. It stopped before apply and was corrected to preserve the actual baseline: existing Standard Foundational CSPM and Discovery shapes, with the other 16 returned entries Free. Microsoft documents [Foundational CSPM as free](https://learn.microsoft.com/en-us/azure/defender-for-cloud/concept-cloud-security-posture-management); Discovery's exact billing mapping remains unverified and is not labeled free. A complete returned month-to-date subscription cost query reported Bandwidth 0, Log Analytics 0 and roughly **0.000231 USD Storage**, with no reported Defender charge. Billing lag means this does not prove Discovery is free or that the invoice is complete. No Defender pricing write was authorized; final unchanged-pricing verification is still pending.

### Completed post-apply checks and first observed AzureActivity arrival

The **2026-11-17 03:49:34.945519 UTC** post summary passed: expected onboarding exists, its omitted optional CMK flag is consistent with explicit false in state and reviewed provider behavior, and only Administrative export is enabled. The remote subscription-security state has **two managed resources, serial 3**, agrees with Terraform pull and is unlocked. Lab/access state and canonical local bootstrap state were unchanged; source/plan hashes matched. The post-apply no-op plan returned **exit 0**. The full returned Defender pricing inventory was unchanged, with no pricing write. The lab inventory contains the workspace and its standard associated SecurityInsights solution, with no unexpected group resource observed.

The first query at **2026-11-17 03:50:03 UTC** succeeded: **11 subscription rows, all Administrative and `_IsBillable = false`**, including **nine project rows** with the same classification; zero observed other-category, billable or unknown-classification rows. Events ranged **03:27:27.2892352-03:37:48.894918 UTC**. The query bounded event time to apply start/cutoff and ingestion time to apply finish/cutoff. Observed maximum and p95 ingestion delay were **504 seconds** for this sample, not an SLO. This verifies real scoped AzureActivity arrival without artificial writes.

Exact optional ARM EventDataId matching found zero matches for two candidates, so that specific source-event correlation is **not verified**. Broad scope/window arrival is not presented as exact request traceability or a tested detection/incident. The delayed hourly `Usage` query returned no rows and does not establish zero usage/cost. The scoped $75 budget still reported **0.000223936 USD**, delayed rather than final billing. Pending/missing-table query paths passed independent Security review but were not exercised as live pending outcomes because the first actual query already had rows.

Earlier pending statements above preserve the execution sequence; these completed checks supersede them. Defender Discovery billing mapping, the prior audit destination-type P2, independent locking/recovery, finalized costs and budget email delivery remain unverified. Phase closure requires the consolidated gate review; no later-phase deployment or response automation follows automatically from this result.

### P1 stop: additional service-created permissions require acceptance

Subsequent read-only review confirmed **two service-generated User Access Administrator assignments** to the same `MTP Unified RBAC` application service principal: one scoped only to `law-sales-lab`, one only to the associated `SecurityInsights(law-sales-lab)` solution. Creation records were `Succeeded` / `Created` at **2026-11-17 03:27:51.9560741 UTC** and **03:27:53.4911319 UTC**, within the Sentinel apply. Neither assignment was an approved Terraform role-assignment resource in the two-create plan.

The principal ownership tenant matched the known Microsoft tenant, but `verifiedPublisher` was null; do not call it a verified publisher. [Microsoft's Unified RBAC guidance](https://learn.microsoft.com/en-us/defender-xdr/manage-rbac) documents MTP receiving workspace-scoped UAA for Sentinel Unified RBAC. The separate **solution-scoped grant is an observed implementation detail**, not claimed documented by that source. This is an approval/security-boundary finding, not evidence of compromise.

UAA includes `Microsoft.Authorization/*`: it can delegate stronger roles within each resource scope even without direct DataActions. Those two scopes alone cannot grant resource-group, subscription or state-container access. The workspace contains the approved whole-subscription Administrative collection, so resource-scoped delegation can still affect access to meaningful collected data. Microsoft ownership does not substitute for the user's acceptance of that permission boundary.

There was no full pre-onboarding RBAC baseline, only the earlier selected CI-role checks. The no-op plan/state agreement and resource inventory therefore do **not** establish a global unchanged-permission result. The actual two assignments and creation records are confirmed privately; no principal/assignment identifiers or full resource URIs are published here.

The user's explicit unexpected-permission stop condition is now active: **no further changes or phase advancement**. The Lead Architect must either explicitly accept retaining **both exact scoped grants** with the documented risk, or authorize a separately reviewed offboarding/removal investigation and plan. No automatic revocation, offboarding, role deletion, configuration repair or reapply is authorized; service dependencies and possible recreation must be reviewed before any removal decision. Deployment and ingestion remain verified, but permission acceptance and phase closure are blocked.

Specific source-event correlation remains unverified: exact EventDataId matching found zero even over the full apply window, an **unexplained mismatch**. The CorrelationId/operation/legacy-ResourceId fallback also found zero; empty legacy `ResourceId` in all 11 rows explains only that fallback limitation, not the EventDataId mismatch. `_ResourceId` was not queried after STOP. Operation aggregates include actual diagnostic/onboarding/solution writes and two role creations, but do not establish a per-row cross-source event-ID join.

## Historical November 14 bootstrap-access plan and GitHub readiness

This section preserves the earlier pre-apply gate. Later verified access deployment, GitHub protections and live OIDC observations supersede its pending/blocked statuses; it is not the current execution instruction.

The authorized **plan-only** operation for `infra/bootstrap-access` completed with exit **2** (successful proposed changes), **10 creates, 0 updates and 0 destroys**, with `applyable = true`, `complete = true` and `errored = false`. It used the already initialized private Entra `admin-state/bootstrap-access.tfstate` backend, initially empty in the default workspace. No bootstrap-access resources were applied. Its ten proposed instances are two resource groups, two user-assigned managed identities, two federated identity credentials and four RBAC assignments. Platform independently reviewed the actual plan's inventory, RBAC, issuer/audience, dependencies and matching source/input/plan/bootstrap-state fingerprints with no blocking finding. Security's actual-plan review remains pending at this recording; deployment remains blocked.

The proposed plan identity has Reader on the lab resource group and Storage Blob Data Contributor on the exact `lab-state` container. The separate deploy identity has Contributor on the lab resource group and the same container-scoped state role. Neither proposal grants CI access to `admin-state` or role-assignment administration. The planning identity can still modify lab state through its data role; this is sensitive state custody, not a read-only data permission. Each identity has a distinct environment subject, GitHub's OIDC issuer and the Azure token-exchange audience. These are proposed resources and trust settings, not working federated authentication.

Read-only GitHub API inspection confirmed the repository/default branch `main`, repository creation on November 13, 2026, **zero environments**, an **unprotected default branch**, **no rulesets**, and no published `.github/workflows` directory (404), despite local workflow files. OIDC settings reported `use_default = true`, immutable subject mode and a verified immutable prefix. The prefix was used privately to derive exact future `lab-plan` and proposed `lab-deploy` environment subjects. Those subjects are **API-derived candidates, not values observed in a live GitHub JWT**. Keep the prefix/identifiers and subject review record private; do not substitute a remembered legacy subject format.

Before any identity/FIC deployment or privileged workflow use, obtain approval for and verify controls on **both** environments: allow only the selected branch `main`; require an eligible independent human reviewer; prevent self-review; and disallow administrative bypass. Confirm these controls are supported for the repository's visibility/account plan before relying on them. Protect `main` with reviewed pull requests and actually published required checks. Publish/review the workflow and pin the trusted commit, constrain token permission to the intended job, and configure reviewed environment-scoped identifiers/variables and state metadata. A confirmation variable or local YAML file is not enforcement evidence. Use trusted default-branch dispatch only; do not expose privileged federation to pull-request code or `pull_request_target` execution of untrusted changes.

`lab-deploy` remains a proposed environment name requiring Lead Architect confirmation. Verify the actual subject/issuer/audience during a separately authorized controlled token run before apply, or obtain an explicit exception approving the unobserved-claim residual risk. That token run, GitHub settings changes, environment/ruleset creation, workflow publication/run, commit/push and identity apply are **not authorized by this planning task**. The missing protections/publication, unobserved actual claim, proposed deploy-environment confirmation and exact-plan apply approval are deployment blockers; a successful plan does not waive them.

An initial private variable-file UTF-8 BOM caused a planning error. The file was rewritten without BOM and the plan succeeded; attempt logs were preserved. Native backend leases were acquired/released during the failed and successful planning attempts. This is observed normal plan locking, not an independent contention, stale-lock recovery or restoration test. Bootstrap's existing local-state hash remained unchanged; no bootstrap migration or reapply occurred.

Microsoft documents [managed identities as available at no extra cost](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview). This plan adds no running compute or workload service. Existing state/audit retention and the planning operations still have cost exposure; no new measured bill or zero-cost platform claim is made. The approved total-project ceiling and later-phase approvals remain unchanged.

## Future read-only post-apply verification

For the authorized post-apply verification, use ARM read APIs only and capture sanitized results. An independent backup is not a prerequisite under the explicit local-state waiver. Use the reviewed private input values; no resource identifiers should be copied into public evidence. Inspect the resource group and tags, storage SKU/location/provisioning state/encryption, `allowSharedKeyAccess = false`, `allowBlobPublicAccess = false`, HTTPS/TLS requirements and public endpoint setting. Inspect each container with `az storage container-rm show` to confirm `publicAccess = None`; this is an ARM management-plane command, not an authenticated Blob data test. Inspect Blob-service versioning/soft-delete properties, the audit workspace's retention/quota/Entra access settings, and the Blob diagnostic target/destination/read-write-delete categories with `az monitor diagnostic-settings show`. Do not list storage keys or test shared-key authentication.

ARM existence/configuration checks do not prove actual Blob read/write/lease access, log arrival, backend migration or restoration. Those data-plane tests require later scoped grants and explicit authorization for writes, even when used only as a test. Do not silently grant Blob data access to complete bootstrap verification. Record partial failures and retained resources, stop before later roots, and ask for a reviewed recovery plan instead of applying an automatic destroy.

The following block is **unexecuted documentation**. It reads private inputs/context and defines its own JSON helper. `az ad signed-in-user show` is an identity read; if directory access is denied, stop rather than bypass the identity gate or grant permissions. All resource inspections below use ARM, including `container-rm`; none performs Blob data operations. Native nonzero exits or missing/mismatched fields fail closed. Raw results remain captured privately; only a sanitized boolean result is emitted.

```powershell
$ErrorActionPreference = 'Stop'
$repositoryRoot = (Resolve-Path '.').Path
$privateRoot = Join-Path $repositoryRoot '.local/phase01-bootstrap'
$inputs = Get-Content -LiteralPath (Join-Path $privateRoot 'bootstrap.tfvars.json') -Raw | ConvertFrom-Json
$context = Get-Content -LiteralPath (Join-Path $privateRoot 'deployment-context.json') -Raw | ConvertFrom-Json
function ReadAzJson {
    param([string[]]$Arguments)
    $raw = @(& az @Arguments --only-show-errors --output json 2>&1)
    $commandExit = $LASTEXITCODE
    if ($commandExit -ne 0) { throw 'Azure read failed; inspect restricted logs without publishing identifiers.' }
    try { return (($raw -join "`n") | ConvertFrom-Json -ErrorAction Stop) }
    catch { throw 'Azure read returned invalid JSON; stop without printing the raw response.' }
}
function RequireExpected {
    param([bool]$Condition, [string]$Check)
    if (-not $Condition) { throw "Verification failed: $Check; inspect private data, no automatic remediation." }
}
$account = ReadAzJson -Arguments @('account', 'show')
$operator = ReadAzJson -Arguments @('ad', 'signed-in-user', 'show')
RequireExpected ($account.id -eq $context.subscription_id -and $account.tenantId -eq $context.tenant_id -and
    $account.state -eq 'Enabled' -and $account.user.type -eq 'user' -and $operator.id -eq $context.operator_object_id) 'approved CLI identity'
RequireExpected ($inputs.location -eq 'eastus2' -and $context.location -eq 'eastus2' -and
    $inputs.resource_group_name -eq $context.resource_group_name -and $inputs.storage_account_name -eq $context.storage_account_name -and
    $inputs.audit_workspace_name -eq $context.audit_workspace_name) 'approved private resource context'
$subscription = $context.subscription_id
$resourceGroup = $context.resource_group_name
$storageName = $context.storage_account_name
$workspaceName = $context.audit_workspace_name
$group = ReadAzJson -Arguments @('group', 'show', '--name', $resourceGroup, '--subscription', $subscription)
RequireExpected ($group.location -eq 'eastus2' -and $group.properties.provisioningState -eq 'Succeeded') 'resource group'
foreach ($tag in $inputs.tags.PSObject.Properties) {
    RequireExpected ($group.tags.($tag.Name) -eq $tag.Value) 'resource group tags'
}
$storage = ReadAzJson -Arguments @('storage', 'account', 'show', '--name', $storageName, '--resource-group', $resourceGroup, '--subscription', $subscription)
RequireExpected ($storage.location -eq 'eastus2' -and $storage.kind -eq 'StorageV2' -and $storage.sku.name -eq 'Standard_LRS' -and
    $storage.provisioningState -eq 'Succeeded' -and $storage.encryption.keySource -eq 'Microsoft.Storage') 'storage profile'
RequireExpected ($storage.allowSharedKeyAccess -eq $false -and $storage.allowBlobPublicAccess -eq $false -and
    $storage.enableHttpsTrafficOnly -eq $true -and $storage.minimumTlsVersion -eq 'TLS1_2' -and
    $storage.publicNetworkAccess -eq 'Enabled' -and $storage.allowCrossTenantReplication -eq $false -and
    $storage.isLocalUserEnabled -eq $false) 'storage authentication and endpoint controls'
foreach ($tag in $inputs.tags.PSObject.Properties) {
    RequireExpected ($storage.tags.($tag.Name) -eq $tag.Value) 'storage billing/ownership tags'
}
RequireExpected (-not [string]::IsNullOrWhiteSpace($storage.id)) 'storage ARM identity'
$blobService = ReadAzJson -Arguments @('storage', 'account', 'blob-service-properties', 'show', '--account-name', $storageName, '--resource-group', $resourceGroup, '--subscription', $subscription)
RequireExpected ($blobService.isVersioningEnabled -eq $true -and $blobService.deleteRetentionPolicy.enabled -eq $true -and
    $blobService.deleteRetentionPolicy.days -eq 30 -and $blobService.containerDeleteRetentionPolicy.enabled -eq $true -and
    $blobService.containerDeleteRetentionPolicy.days -eq 30) 'state history retention'
foreach ($containerName in @('lab-state', 'admin-state')) {
    $container = ReadAzJson -Arguments @('storage', 'container-rm', 'show', '--storage-account', $storageName, '--name', $containerName,
        '--resource-group', $resourceGroup, '--subscription', $subscription)
    RequireExpected ($container.name -eq $containerName -and $container.publicAccess -eq 'None') 'private container configuration'
}
$workspace = ReadAzJson -Arguments @('monitor', 'log-analytics', 'workspace', 'show', '--workspace-name', $workspaceName,
    '--resource-group', $resourceGroup, '--subscription', $subscription)
RequireExpected ($workspace.location -eq 'eastus2' -and $workspace.provisioningState -eq 'Succeeded' -and $workspace.sku.name -eq 'PerGB2018' -and
    $workspace.retentionInDays -eq 90 -and $workspace.workspaceCapping.dailyQuotaGb -eq 0.1 -and
    $workspace.features.disableLocalAuth -eq $true -and $workspace.features.enableLogAccessUsingOnlyResourcePermissions -eq $false) 'audit workspace'
RequireExpected (-not [string]::IsNullOrWhiteSpace($workspace.id)) 'workspace ARM identity'
foreach ($tag in $inputs.tags.PSObject.Properties) {
    RequireExpected ($workspace.tags.($tag.Name) -eq $tag.Value) 'workspace billing/ownership tags'
}
$diagnosticTarget = $storage.id + '/blobServices/default'
$diagnostics = ReadAzJson -Arguments @('monitor', 'diagnostic-settings', 'show', '--name', 'state-blob-audit',
    '--resource', $diagnosticTarget, '--subscription', $subscription)
$enabledCategories = @($diagnostics.logs | Where-Object { $_.enabled -eq $true } | ForEach-Object { $_.category })
RequireExpected ($diagnostics.workspaceId -eq $workspace.id -and $diagnostics.logAnalyticsDestinationType -eq 'Dedicated' -and
    $diagnostics.id -eq ($diagnosticTarget + '/providers/Microsoft.Insights/diagnosticSettings/state-blob-audit') -and
    $enabledCategories.Count -eq 3 -and $enabledCategories -contains 'StorageRead' -and
    $enabledCategories -contains 'StorageWrite' -and $enabledCategories -contains 'StorageDelete') 'Blob audit routing and categories'
Write-Output 'ARM_CONFIGURATION_VERIFIED=True; DATA_PLANE_VERIFIED=False; RECOVERY_TESTED=False'
```

No configuration assertion here is an automatic repair instruction. Missing fields must be investigated against the CLI/API response shape in a restricted session; do not weaken checks or publish the raw response to obtain a pass. The sequence itself has only been syntax-checked locally, not executed against deployed resources.

Budget behavior reference: [Microsoft Cost Management budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets). Local safeguard details: [validation](phase-01-validation.md), [cleanup](phase-01-cleanup.md), and [bootstrap implementation](../../infra/bootstrap-state/README.md).
