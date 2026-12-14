# Delivery workflow

1. **Scope:** inspect current branch, code and evidence, identify one concrete deliverable, dependencies, acceptance tests and cloud-cost exposure.
2. **Design:** capture material security, operations, reliability and cost rationale in an ADR; request human architecture approval.
3. **Implement:** delegate bounded, nonoverlapping local code tasks; run local format, validation, lint, secrets scan and functional tests as available.
4. **Cross-review:** independent author/reviewer checks correctness, identity, networking, billing, reliability, reproducibility and evidence quality.
5. **Approval:** human explicitly authorizes Azure operations and budget. Preview and review Terraform plans before approved changes.
6. **Verify:** time-box the live validation, collect redacted screenshots/query results and measured cost, and capture cleanup/retention state.
7. **Teach in parallel:** `architecture_mentor` examines completed code, decisions and verified evidence while engineers continue approved implementation. Produce milestone lessons asynchronously under the learning contract below; owner participation is optional and deferred.
8. **Publish:** `technical_publisher` reconciles verified evidence to README, architecture decisions, walkthrough and case-study claims; human reviews the public diff.
9. **Close:** update phase status and stop before the next scope begins.

## GitHub controls

Configure default branch rulesets with required pull requests and passing security/test checks when those checks actually exist. A separate eligible human reviewer is needed if enabling required GitHub human approvals; an AI review alone does not satisfy a GitHub approval policy. Review `CODEOWNERS`, repository secrets/variables, OIDC federation subjects and branch settings before cloud CI runs.

## Parallel learning contract

Teach progressively in short standalone lessons: everyday-English explanation and definitions first, ordered execution and safe navigation next, optional advanced/AWS/production reasoning last. Use native expandable sections where supported. An authorized private Notion hub may hold the lessons with ignored local source copies. Check the destination before writes, reuse existing pages, verify saved content/links/diagram attachments, and distinguish attachment verification from manual visual confirmation. Provide rendered diagrams rather than Mermaid source alone. Do not pause implementation for routine lessons.

Assign engineers nonoverlapping implementation paths and the existing `architecture_mentor` the ignored `.private/learning/` directory. Lessons use completed code and explicit evidence snapshots, not files actively being rewritten. Learning does not block approved engineering work or require immediate participation. Interrupt for material architecture decisions, security risks, cost exposure or deployment approval; preserve independent reviews, phase/scope gates and all existing permission stops. This workflow grants no cloud or publication authority.

Each major component or workflow lesson explains its requirement, internal fundamentals, component relationships, selected design and rejected alternatives. Cover security, RBAC, networking, reliability, scalability, operations and cost, including short-lived lab versus enterprise production configurations. Teach both Azure and AWS implementations and the limits of each comparison.

Walk Terraform, GitHub Actions, data pipelines, Kubernetes and security automation stage by stage: inputs, outputs, dependencies, identity, failure modes and validation. For CI/CD cover triggers, permissions, OIDC, initialization, validation, planning, approval, application, state locking, verification and failure handling. Label absent or planned stages explicitly. Inspect current source and evidence to distinguish stage availability, enablement, enforcement and execution; a workflow filename proves none of these alone.

Every lesson includes a **Where to Look** section with actual repository paths and, when verified, GitHub Actions workflow/run/job/step and Azure Portal resource/settings/IAM/diagnostics/metrics/log navigation. Include Entra federation/role navigation and sanitized KQL where relevant. Explain expected observations, why they matter and correctness checks. Mark unverified navigation and missing run/resource names explicitly. Use verified resource names only when sanitized and safe; never expose secrets, tokens or sensitive state. Exercises must be read-only and within current authorization.

Use maintainable Mermaid diagrams where useful for the platform flow, state, identity trust boundaries, networking, CI/CD execution, lineage, security telemetry and observability. Label planned, locally implemented and Azure-verified components separately and connect diagrams to implementation paths and evidence. Do not invent deployment outcomes, business metrics, cost savings or reliability improvements.

Maintain `.private/learning/README.md` as a phase/topic/component index with lesson status, evidence references and glossary navigation. Keep a concise business/architecture/outcome story and an end-to-end technical troubleshooting story connected across all six phases. Explain decisions a Staff/Principal engineer must defend, alternatives and operational consequences. No scored mock interviews. Public documentation remains professional and evidence-based; personal lessons stay ignored. An agent other than the author reviews every change, including lessons.

### First walkthrough dependency

After the current Sentinel task completes, delegate the Phase 1 walkthrough to `architecture_mentor`: bootstrap Terraform and Blob remote state; Entra identities/RBAC/OIDC; GitHub Actions stage by stage; Azure Monitor/Log Analytics; verified Sentinel/AzureActivity results; and their combined secure-foundation role. Include exact verified navigation, diagrams, AWS implementations, tradeoffs and both platform stories. Until the permission-acceptance stop recorded in `evidence/phase-01/README.md` is resolved and task completion is recorded, keep this deliverable queued. Do not treat ingestion as a tested detection or incident. Return a brief summary and private material location.
