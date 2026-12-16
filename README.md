# Azure Secure Sales Intelligence Platform

**Azure · Terraform · Cloud Networking · Identity · DevSecOps · Microsoft Sentinel · Observability · Data Engineering**

An Azure cloud platform for governed sales intelligence, secure infrastructure delivery, operational monitoring, and security response. The system carries synthetic sales events through controlled ingestion, data-quality processing, lake analytics, SQL serving, and evidence-grounded reporting.

Infrastructure, network boundaries, identity, policy, detection, observability, and data services are managed as one platform rather than as disconnected components.

## Platform outcomes

| Operational need | Platform capability |
| --- | --- |
| Repeatable infrastructure delivery | Terraform modules, remote state, protected environments, reviewed plans, and GitHub Actions with OIDC |
| Network and identity control | Private connectivity, managed identities, Entra ID, scoped RBAC, Key Vault, and workload identity |
| Trustworthy sales reporting | Traceable Bronze, Silver, Gold, and Azure SQL data layers with quality and freshness controls |
| Security posture and response | Azure Policy, Defender for Cloud posture checks, Sentinel analytics, incident triage, and reviewed correction |
| Reliable operation | Azure Monitor, Log Analytics, workbooks, alerts, runbooks, failure recovery, and cost controls |
| Governed executive insight | AI-generated summaries grounded in current SQL KPI values, timestamps, and quality disclosures |

## Architecture

```mermaid
flowchart TD
    P[Python sales-event producer] --> EH[Azure Event Hubs and Capture]
    EH --> B[ADLS Gen2 Bronze]
    B --> ADF[Azure Data Factory and quality controls]
    ADF --> S[ADLS Gen2 Silver]
    S --> SYN[Synapse serverless SQL and Gold KPIs]
    SYN --> SQL[Azure SQL KPI serving]
    SQL --> AI[Grounded executive reporting]
    CICD[GitHub Actions, OIDC, and Terraform] -.-> EH
    CICD -.-> ADF
    CICD -.-> SQL
    GOV[Entra ID, Policy, and Defender] -.-> CICD
    MON[Azure Monitor and Log Analytics] -.-> EH
    MON -.-> ADF
    MON -.-> SQL
    MON --> SIEM[Microsoft Sentinel]
    AKS[AKS workload identity] -.-> EH
```

The platform uses Event Hubs Capture for durable ingestion, ADF for controlled transformation, Synapse serverless SQL for analytical queries, Azure SQL for application-ready KPI serving, Azure Monitor for operational signals, and Microsoft Sentinel for security analytics. AKS supplies a containerized producer path using workload identity and the same governed event contract.

## Engineering domains

- **Cloud infrastructure:** resource groups, remote state, Terraform composition, naming, tagging, budgets, and lifecycle controls
- **Networking:** private endpoints, service connectivity, controlled public access, DNS, and environment boundaries
- **Identity and security:** Entra ID, managed identity, OIDC federation, RBAC, Key Vault, policy, posture management, and security analytics
- **Data platform:** Event Hubs, ADLS, ADF, Synapse serverless SQL, Azure SQL, contracts, lineage, and data-quality controls
- **Operations:** Azure Monitor, Log Analytics, workbooks, alerts, runbooks, failure drills, recovery, and measured cost
- **Container integration:** short-lived AKS workloads using federated workload identity

## Delivery state

| Capability | State |
| --- | --- |
| Secure Terraform state foundation and retention profiles | Implemented in code; controlled Azure validation governs completion |
| GitHub OIDC plan and apply boundaries | Implemented with security tests and protected-environment controls |
| Security and policy validation harness | Implemented locally with secure and intentionally insecure fixtures |
| Azure Monitor and Log Analytics module | Implemented in Terraform |
| Event ingestion and Bronze capture | Planned delivery stage |
| Data-quality processing and Silver layer | Planned delivery stage |
| Gold analytics and Azure SQL serving | Planned delivery stage |
| Sentinel incident workflow and executive reporting | Planned delivery stage |

A capability is marked verified only when reproducible commands, sanitized Azure evidence, observed timestamps, measured cost, and cleanup status support the claim.

## Engineering documentation

- [System architecture and data flow](docs/architecture/OVERVIEW.md)
- [Event, KPI, and provenance contracts](docs/architecture/DATA_CONTRACT.md)
- [Architecture decision records](docs/decisions/0001-integrated-platform.md)
- [Platform capability and evidence record](docs/PLATFORM_CAPABILITIES.md)
- [Delivery roadmap](PLANS.md)
- [Runbooks](docs/runbooks/)
- [Verification evidence](evidence/README.md)

## Deployment and control boundary

Terraform planning and apply are separated through protected environments, distinct identities, reviewed artifacts, and short-lived OIDC authentication. Cloud writes remain approval-gated. Deployment sessions are bounded by cost controls, verification criteria, and teardown requirements.

Synthetic data is used throughout. No customer, payment, or production business data is stored in the repository.
