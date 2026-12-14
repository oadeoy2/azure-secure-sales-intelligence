# Azure Secure Sales Intelligence Platform

**Azure | Terraform | DevSecOps | Microsoft Sentinel | Observability | Data Engineering | AI**

A reference platform being built to turn synthetic sales events into auditable business reports. The target architecture connects governed ingestion, data-quality controls, lake analytics and SQL serving with infrastructure delivery, security detection and operations.

> **Phase 1: CLOSED for bounded lab acceptance. Phase 2: Implemented / locally tested; not deployed in Azure.** The [Phase 1 acceptance report](evidence/phase-01/ACCEPTANCE.md) records verified foundation, federated access and AzureActivity arrival, with accepted lab exceptions and residual limitations. [Phase 2 evidence](evidence/phase-02/README.md) records local tests and a prospective Capture-off plan. Six unsuppressed Checkov findings keep the security gate **RED**; no Phase 2 workload exceptions have been accepted. Later data/reporting phases remain planned.

## Intended business value

| Need | Platform outcome |
| --- | --- |
| Trustworthy sales reporting | Validated sales KPIs by region, channel, and time window; data quality and freshness are visible |
| Repeatable delivery | Terraform modules and GitHub Actions with OIDC-based Azure authentication |
| Risk reduction | Least-privilege identity, Checkov/Gitleaks, Azure Policy and Defender for Cloud posture checks |
| Security response | Microsoft Sentinel detects controlled configuration changes and supports incident triage and a reviewed correction |
| Reliable operation | Azure Monitor alerts, runbooks, failure drills and measured recovery |
| Clear executive insights | Azure AI-generated summary references real SQL KPI values, timestamps and quality caveats |

## Planned end-to-end architecture

```mermaid
flowchart TD
    P[Python synthetic sales producer] --> EH[Azure Event Hubs + Capture]
    EH --> B[ADLS Gen2 Bronze / Avro]
    B --> ADF[Azure Data Factory + quality validation]
    ADF --> S[ADLS Gen2 Silver / Parquet]
    S --> SYN[Synapse serverless SQL / Gold KPIs]
    SYN --> SQL[Azure SQL / KPI serving]
    SQL --> AI[Grounded AI executive report]
    C[GitHub Actions + OIDC + Terraform] -.-> EH
    C -.-> ADF
    C -.-> SQL
    GOV[Azure Policy + Defender for Cloud] -.-> C
    MON[Azure Monitor + Log Analytics] -.-> EH
    MON -.-> ADF
    MON -.-> SQL
    MON --> SIEM[Microsoft Sentinel + response workflow]
    AKS[Short-lived AKS Job + Workload Identity] -.-> EH
```

The design uses **Event Hubs Capture** for raw ingestion, **ADF** for controlled data transformation, **Synapse serverless SQL** for lake queries, **Azure SQL** for application-ready KPI serving, **Azure Monitor** for reliability signals, and **Microsoft Sentinel** for security analytics. A later AKS producer exercise will use the same synthetic event contract. See the [integrated architecture decision](docs/decisions/0001-integrated-platform.md) and [Phase 1 foundation decision](docs/decisions/0002-phase-01-foundation.md).

Capture, ADF and downstream reporting introduce staged latency. Later verification must measure and expose report freshness.

## Delivery roadmap

| Phase | Demonstrable milestone | Status |
| --- | --- | --- |
| 1 | Terraform baseline, CI security gates and Sentinel activity ingestion | Closed for bounded lab acceptance; residual limitations recorded |
| 2 | Bounded event batch successfully captured as Bronze Avro; AKS producer exercise | Implemented / locally tested; Azure deployment and Capture unverified; security RED |
| 3 | Auditable data-quality pipeline to Silver Parquet | Planned |
| 4 | Verified Gold-to-Azure-SQL KPI serving and Azure governance | Planned |
| 5 | Executive AI brief grounded in a verified SQL snapshot | Planned |
| 6 | Operational workbook, actual Sentinel test incident, response and end-to-end demo | Planned |

Milestones become **Verified** only when reproducible commands, sanitized evidence and measured cloud outcomes support the claim. Progress and known limitations are tracked in [PLANS.md](PLANS.md) and [evidence/](evidence/README.md).

## Explore the engineering work

- [System architecture and data flow](docs/architecture/OVERVIEW.md)
- [Event, KPI and provenance contracts](docs/architecture/DATA_CONTRACT.md)
- [Architecture decision records](docs/decisions/0001-integrated-platform.md)
- [Technical project walkthrough](docs/PROJECT_WALKTHROUGH.md)
- [Phase 1 setup, trust boundaries and approval gates](docs/PHASE_01.md)
- [Current cross-device handoff](HANDOFF.md) and [Codex Cloud development](docs/development/CODEX_CLOUD.md)
- [Dependency integrity review and execution limits](docs/security/DEPENDENCY_INTEGRITY.md)
- [Runbooks](docs/runbooks/) and [phase evidence](evidence/README.md) as they are added

## Reproducing the implementation

Start with the [handoff](HANDOFF.md) for current scope and the [development guide](docs/development/CODEX_CLOUD.md) for local checks. [Phase 1](docs/PHASE_01.md) describes root ownership and approval gates; its [acceptance report](evidence/phase-01/ACCEPTANCE.md) supersedes older pending status text. The initial lab uses GitHub-hosted runners and an authenticated public Azure Blob state endpoint, with Entra/OIDC, disabled shared-key and anonymous access, scoped RBAC, blob versioning and soft delete. This accepts public network reachability to keep runner operations small; it does not provide private network isolation. Production alternatives require a separately designed controlled-runner and private-endpoint topology.

State bootstrap defaults to LRS and Microsoft-managed encryption, with Blob auditing in a separate administrative workspace. LRS keeps the initial lab less costly but provides no zone or regional resilience. ZRS or GZRS redundancy and customer-managed encryption are independent opt-in choices with additional approval, cost and recovery requirements. Retained state, versions and audit logs still incur costs; see the [bootstrap profiles and limitations](infra/bootstrap-state/README.md).

Local code and passing local tests do not authorize cloud writes. Deployment, subscription diagnostics, Sentinel activation, GitHub settings, live tests, cleanup and publication each retain separate human approval gates. Manual [plan](.github/workflows/terraform-plan.yml) and [apply](.github/workflows/terraform-apply.yml) workflows exist; their production enable flags remained false at the last recorded verification. No production Terraform plan/apply through OIDC is claimed. Draft publication does not authorize merge or Phase 2 deployment.
