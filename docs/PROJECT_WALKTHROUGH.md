# Project walkthrough: Azure Secure Sales Intelligence Platform

**Current state:** Phase 1 is closed for bounded lab acceptance, with residual limitations. Phase 2 is implemented and locally tested; Azure resources, live sending and managed Capture remain unverified. Six unsuppressed Checkov findings keep the security gate RED, with no Phase 2 workload exceptions accepted. The end-to-end sales workload remains planned. Start with the [cross-device handoff](../HANDOFF.md) and [development guide](development/CODEX_CLOUD.md); [dependency integrity limits](security/DEPENDENCY_INTEGRITY.md) remain explicit.

## Problem and expected outcome

A sales analytics workload needs reliable data freshness, accurate rollups and trustworthy executive reporting. Security teams need deployment controls and a way to investigate configuration changes. Platform operations needs actionable signals for pipeline health and restoration.

## Architecture and ownership

Phase 1 deployed the bounded Terraform foundation and verified federated identity access and real Administrative AzureActivity arrival. Bootstrap authority, routine deployment access and subscription security administration have separate roots and state boundaries. GitHub-hosted runners reach an authenticated public Blob endpoint; Entra/OIDC replaces shared keys and long-lived deployment credentials. This keeps the lab small while accepting public endpoint exposure. The [acceptance report](../evidence/phase-01/ACCEPTANCE.md) records the exact two Microsoft-generated MTP grants accepted for this lab, including the monitored solution-scope exception. Manual drift review is required before the next cloud approval; no automated exception monitoring is deployed.

The default state profile uses LRS and Microsoft-managed encryption plus an audit workspace retained independently of disposable lab telemetry. This reduces initial cost and key-management work while accepting the absence of zone and regional resilience. ZRS/GZRS redundancy and customer-managed encryption are separate optional choices. State and audit retention still cost money. Sample Blob audit arrival and practical lab recovery-readiness checks passed; failover, key rotation, independent backup and actual restoration remain untested. The audit destination-type P2 remains recorded.

Phase 2 adds the local synthetic producer, Avro capture verification/reconciliation code and ingestion/access Terraform. Recorded checks passed 30 producer and 22 capture tests plus Terraform validation and mocked plans. The prospective prerequisite plan has nine creates with Capture OFF; no Phase 2 apply, live event or managed Capture result exists. Passing local tests does not clear the six unsuppressed scanner findings or authorize cloud work.

The later workload will publish synthetic events to Event Hubs, capture Bronze Avro in ADLS, validate Silver Parquet with ADF, query Gold KPIs through Synapse and serve checked SQL snapshots for AI reporting. None of those data outcomes has been observed. See the [planned architecture](architecture/OVERVIEW.md).

## Evidence-linked demonstrations

| Demo | What it proves | Evidence status |
| --- | --- | --- |
| Secure pull-request gate | Phase 1 security/validation checks executed; current Phase 2 findings block a clean gate | Phase 1 evidence recorded; current security RED |
| Foundation and security telemetry | Scoped federation, state access and real Administrative AzureActivity arrival | Verified in Azure within bounded Phase 1 acceptance |
| Traceable business data | Producer run maps into Bronze, Silver, Gold and SQL KPI rows | Planned |
| Governing access and posture | Scoped RBAC reviewed; full Policy/Defender demonstration remains later work | Scoped Phase 1 access verified; broader governance planned |
| Security detection + response | Real AzureActivity event triggers Sentinel rule and incident | Planned |
| Reliability restoration | A pipeline issue is detected, diagnosed and recovered | Planned |
| Grounded reporting | AI brief values reconcile with current SQL snapshot | Planned |

Once measured, record exact commands, queries, test run IDs and redacted proof under `evidence/`, then update this page with observed results and realistic business impact. No customer or payment data is used.

## Phase 1 evidence boundary

The [acceptance report](../evidence/phase-01/ACCEPTANCE.md) consolidates bounded Phase 1 closure; the [chronological manifest](../evidence/phase-01/README.md) preserves historical results and superseded pending statements. Scoped AzureActivity correlation, OIDC access/subject isolation, state access, effective retention and practical recovery-readiness were verified. This is not production readiness, a tested restore, finalized billing or full teardown. Wrong-branch federation rejection and OIDC Terraform plan/apply remain untested. Manual plan/apply workflows exist, with production flags false at the last recorded verification. A tested Sentinel incident remains a Phase 6 gate. [Phase 2 evidence](../evidence/phase-02/README.md) supports local implementation only; draft publication does not authorize merge, workflow enablement or deployment.
