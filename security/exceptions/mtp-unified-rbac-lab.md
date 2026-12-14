# Lab exception: Microsoft-managed MTP Unified RBAC grants

**Disposition:** accepted by the Lead Architect for this lab, recorded **2026-11-17 04:23:44 UTC / November 16, 2026, 10:23:44 p.m. America/Chicago**. This is the decision-recording time. Technical verification occurred earlier at **2026-11-17 04:12:54 UTC**. No new cloud query or mutation was performed to record acceptance.

## Scope and ownership

Retain exactly the two verified built-in **User Access Administrator** assignments to the Microsoft-owned **MTP Unified RBAC** application: the lab Log Analytics workspace and its associated SecurityInsights solution. Both exact assignment/principal/role/scope records matched the preserved onboarding baseline, and the live solution's `properties.workspaceResourceId` matched the deployed workspace. Both assignments had no condition. Exact identifiers and resource URIs remain in ignored private evidence, not this register.

These are **Microsoft-managed onboarding side effects**, not Terraform-managed resources. Neither is to be removed, imported or modified under this exception. The complete paginated direct-assignment inventory in the target subscription contained only these two grants. Neither exact grant confers subscription-wide, resource-group-wide or Terraform-state permissions. This does not establish privilege absence through management groups, directory roles, groups, PIM, other subscriptions or external systems.

The Lead Architect owns the exception, continued lab operation, manual review and any future permission decision. Acceptance is limited to the existing verified identity, roles, two resource scopes and lab deployment. It is not production approval, an exception for broader grants or authorization to activate another service.

## Rationale and residual risk

[Microsoft Unified RBAC guidance](https://learn.microsoft.com/en-us/defender-xdr/manage-rbac) explicitly supports the MTP workspace UAA pattern. [Sentinel role guidance](https://learn.microsoft.com/en-us/azure/sentinel/roles) describes paired workspace/solution assignments in the built-in Sentinel-role context, but does not explicitly establish automatic MTP UAA on the solution. That extrapolation remains an inference. The Lead Architect expressly accepted the verified solution-scoped grant as a monitored lab exception despite this documentation gap; acceptance does not turn the inference into vendor documentation.

The live UAA definition included `*/read`, `Microsoft.Authorization/*` and `Microsoft.Support/*`, with empty DataActions, NotActions and NotDataActions. UAA can delegate stronger resource roles within its assigned scope. Empty DataActions do not make it low privilege, and the workspace holds whole-subscription Administrative telemetry. Microsoft ownership and narrow scopes constrain provenance/scope uncertainty without eliminating delegation risk. `verifiedPublisher` was null; no publisher-verification claim is made.

## Manual monitoring and review

Monitoring here is a **manual, read-only review procedure**, not a deployed detection, scheduled job or alert. No automated drift monitor or incident test exists by virtue of this document.

The Lead Architect must arrange a bounded read-only comparison against the preserved private baseline **before the next cloud approval**, before changes to Sentinel/Defender onboarding or unified RBAC, and when an observed permission change or relevant Microsoft documentation change is reported. Reassess at lab phase transitions and before any production proposal. The procedure is:

1. Confirm the expected application's client identity and Microsoft application-owner tenant, not its display name alone. Compare the principal and both assignment IDs with the private baseline.
2. Retrieve the complete paginated target-subscription direct-assignment inventory for that principal. Require the same two exact resource scopes, built-in UAA definition and assignment-condition status. Resolve role definition contents rather than relying on a friendly role name.
3. Confirm one scope is the intended deployed workspace and the solution's `workspaceResourceId` still binds to it. Verify neither scope is a subscription, resource group, state storage account/service/container or another resource.
4. Preserve a timestamped sanitized comparison and any gaps in the evidence manifest; keep raw identity/scope values private. Treat incomplete pagination, failed reads or unresolved identity/scope changes as unverified, not unchanged.
5. Stop new cloud changes and escalate to the Lead Architect on broader scope, additional grants, unexpected principal/role/condition changes, broken solution binding or other unexplained privilege. Do not revoke, import, repair or reapply automatically. Obtain separate approval for investigation beyond read-only scope or any removal/offboarding plan.

Each future run still needs an authorized read-only session and permitted evidence access. It must not generate Azure test events, touch Terraform state, modify grants or enable connectors. The review establishes the inspected direct-assignment boundary only; if evidence suggests another privilege path, report that limitation and seek an appropriately scoped investigation.

## Evidence and lifecycle

See the [Phase 1 acceptance report](../../evidence/phase-01/ACCEPTANCE.md) and [chronological manifest](../../evidence/phase-01/README.md). The private verification helper/report preserve exact identities and baseline comparisons; no new monitoring run is claimed here.

Review this exception before extending the lab's scope or lifetime, changing the two resources/application trust, or adopting the design in production. Retirement or replacement requires an approved service-dependency/offboarding plan; grant deletion is not assumed safe because the service may depend on or recreate the assignments. No expiry date or cleanup completion is invented.
