# Phase 2 staged lab cost estimate

**Status: researched retail estimate, not measured spend or deployment approval.** Public USD Consumption prices were retrieved **2026-12-01 05:28:18-05:30:37 UTC**, which is **November 30, 2026, 11:28:18-11:30:37 p.m. America/Chicago**. Regional meters below are **East US 2**; Private Link, NAT and DNS use the explicitly identified global meters. No authenticated Azure query, resource write, live event, service activation or billing query was performed for this estimate.

The existing **75 USD total-project ceiling** includes earlier phases and retained resources. This document estimates incremental Phase 2 exposure; it does not reset that ceiling or reconcile the actual ledger. Retail rates exclude tax, negotiated discounts and currency conversion. Recheck prices and actual accumulated spend immediately before any live approval. No trial, free account credit or unused allowance is assumed.

## Rate provenance and selection

The [Azure Retail Prices API](https://prices.azure.com/api/retail/prices) was queried with `currencyCode=USD`, `priceType eq 'Consumption'` and `armRegionName eq 'eastus2'` for regional products. All returned pagination was followed: Storage returned **1516 items across two pages**; the regional Event Hubs query returned **11 items on one page**. Selection uses exact product, SKU, meter, region and tier minimum rather than the first similarly named result. The saved private snapshot contains raw pages, query URLs, retrieval timestamps, meter IDs, unit prices, effective dates and reproducible Decimal calculations under `.private/phase-02-readiness-costs/`. That directory is Git-ignored; public documents do not depend on access to its raw artifacts.

The API initially throttled some queries with HTTP 429; completed snapshots replaced those attempts. Empty queries under the service name `Azure Private Link` were not interpreted as free pricing: the actual product is `Virtual Network Private Link` under service `Virtual Network`, with global meters. DNS also has global and sovereign-zone variants; this estimate selects the commercial global entries.

## Event Hubs stages and minimum time exposure

Exact East US 2 product **Event Hubs**, SKU **Standard**, tier minimum 0:

- Meter **Standard Throughput Unit**, unit `1 Hour`: **0.03 USD per TU-hour**, effective **2014-12-01**.
- Meter **Standard Capture**, unit `1 Hour`: **0.10 USD per purchased TU-hour**, effective **2017-09-19**.
- Meter **Standard Ingress Events**, unit `1M`: **0.028 USD per million ingress events**, effective **2014-12-01**.

These are the retrieved retail values, not a claim that the historic effective dates are retrieval dates. [Microsoft explains TU and Capture billing](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-faq); [the pricing page](https://azure.microsoft.com/en-us/pricing/details/event-hubs/) specifies whole-hour Capture accounting. Each message up to 64 KB is one ingress event; larger messages count in 64 KB increments. With the producer's bounded 4 KiB sales body, assume one billing event per message, subject to actual serialized-message size verification. One hundred events cost **0.0000028 USD**; one thousand cost **0.000028 USD**. Retries/duplicates increase actual event counts. Two partitions do not mean two TUs.

**Stage 1, Capture OFF:** the proposed namespace still has one fixed Standard TU and no auto-inflate. Its capacity meter is **0.03 USD/hour**, **0.06 USD for two billable hours**, or **0.72 USD for 24 billable hours**, before logs/storage/runtime. Disabling Capture or sending no events does not stop namespace capacity billing.

**Stage 2, separately approved IAM:** role assignments and managed identities are not additional Event Hubs capacity. Namespace billing continues while role propagation/runtime decisions are pending. This stage creates no entitlement to send events and does not pause cost.

**Stage 3, Capture ON:** enabling Capture adds **0.10 USD/hour**, **0.20 USD for two billable hours**, or **2.40 USD for 24 billable hours**. Combined namespace plus Capture is **0.13 USD/hour**, **0.26 USD for two billable hours**, or **3.12 USD for 24 billable hours**, plus event/storage/log/runtime charges. A two-hour staged example with one billed hour OFF and one ON is **0.16 USD capacity plus Capture**, before those other charges. Capture charges track purchased capacity, not the tiny sales payload volume; empty archives skipped by configuration do not waive the Capture feature charge.

These are **billable-hour examples**, not hard wall-clock caps. A two-hour experiment can straddle additional hourly billing intervals; reserve an extra **0.13 USD** for one additional ON hour, and price any prolonged IAM/debugging wait separately. Stopping a script does not delete the namespace or disable Capture. No automatic teardown or spending stop is implemented. [Current ingestion configuration](../../infra/modules/ingestion/main.tf) defaults Capture off and requires a separate RBAC receipt before it can be enabled; that receipt is neither a billing cap nor human approval.

## Bronze storage, requests and retention tail

Exact product **Azure Data Lake Storage Gen2 Hierarchical Namespace**, SKU **Hot LRS**, tier minimum 0, effective **2019-04-01**:

- **Hot LRS Data Stored**, unit `1 GB/Month`: **0.0184 USD**.
- **Hot Write Operations**, unit `10K`: **0.065 USD**.
- **Hot Read Operations** and **Hot Other Operations**, unit `10K`: **0.0052 USD each**.
- **Hot Iterative Write Operations**, unit `100`: **0.065 USD**; **Hot Iterative Read Operations**, unit `10K`: **0.065 USD**.

The API's storage `GB` is binary for ADLS, equivalent to GiB, unlike Log Analytics' decimal ingestion GB. [Microsoft's ADLS pricing explanation](https://azure.microsoft.com/en-us/pricing/details/storage/data-lake/) also identifies directory metadata and operation costs. Transactions may be billed per 4 MB chunk and operation type; an SDK call, event and billable transaction are not interchangeable units. Do not use flat-namespace request prices for this HNS account.

For illustration, **100 write + 100 read + 100 other billable operations** cost **0.000754 USD**. This assumes no separately metered iterative operations; ten iterative writes would add **0.0065 USD**. These counts are explicit hypothetical transaction budgets, not measured Capture/SDK behavior or guaranteed request totals. Repeated polling, directory traversal and soft-delete cleanup can add operations.

Use **8 MiB of actual stored Avro plus metadata as a planning allowance** for a bounded thousand-event experiment, not an observed artifact size. At LRS, retaining that volume for seven days costs approximately **0.00003354 USD** for capacity alone using a 30-day-month approximation. A more conservative **1 GiB retained for seven days** costs **0.004293 USD**; one GiB for 24 hours costs **0.0006133 USD**. HNS metadata, retained/deleted copies and request charges are additional. Storage is usage-based: a 1 GiB allowance is not preallocated capacity.

The proposed seven-day Blob/container soft-delete settings retain billable data after ordinary deletion; exact behavior and recovery remain untested. Namespace teardown does not remove retained Bronze or Phase 1 state/audit costs. Observe actual retained bytes and deletion/retention status, then reconcile the delayed invoice before calling cleanup complete.

## Existing Log Analytics and Sentinel workspace

Exact East US 2 retail meters:

- Product **Log Analytics**, SKU **Analytics Logs**, meter **Analytics Logs Data Ingestion**, unit `1 GB`: **2.76 USD**, effective **2018-02-01**, tier minimum **5**. The separate tier-minimum-0 row is zero; it represents an allowance, not universally free ingestion.
- Same product/SKU, meter **Analytics Logs Data Retention**, unit `1 GB/Month`: **0.12 USD**, effective **2018-02-01**, tier minimum 0, when billable retention applies.
- Product **Sentinel**, SKU **Pay-as-you-go**, meter **Pay-as-you-go Analysis**, unit `1 GB`: **4.76 USD**, effective **2023-07-01**, tier minimum 0.

The recorded Phase 1 workspace has Sentinel enabled. Under **simplified Sentinel pricing**, Analytics ingestion is billed through the Sentinel meter; **do not add 2.76 and 4.76 for the same GB**. The estimate uses **4.76 USD/decimal GB** for additional billable namespace/storage diagnostic logs in that workspace. Confirm the actual workspace/table billing plan at live preflight; historical onboarding evidence is not a present-time commercial-plan read-back. [Microsoft Monitor pricing](https://azure.microsoft.com/en-us/pricing/details/monitor/) and [Sentinel billing](https://learn.microsoft.com/en-us/azure/sentinel/billing) explain the combined meter and free-source distinctions.

The previously observed Administrative AzureActivity rows were nonbillable. That does not make Event Hubs OperationalLogs, Blob resource logs, other sources, retention or the platform free. No trial or unused first-5-GB allowance is deducted here. The configured 30-day lab retention does not prove all Sentinel retention/features or billable-table behavior; additional billable retention requires its own volume/day calculation. The administrative audit workspace is separate and retains its own cost exposure.

One **MiB** of additional billable telemetry is **0.001048576 decimal GB**, approximately **0.004991 USD** at the simplified Sentinel rate. An illustrative **0.1 GB/day** is **0.476 USD/day**, or **14.28 USD per 30 days**, before other costs. The existing daily quota is not a hard billing/spend cap; ingestion can overrun it, some categories may be excluded, and delayed data/charges remain. Alert delivery and actual table-level charges require verification. Diagnostic categories and exported metrics must be reconciled to the actual meters, not assumed free from a local Terraform plan.

## Six scanner findings: cost of remediation choices

These are options for architecture approval, not newly activated services or approved exceptions. See the [scanner exception register](../../security/SCANNER_EXCEPTIONS.md) for the exact residual risks and required replacement controls.

**Public-network/private-endpoint findings (`CKV_AZURE_59`, `CKV2_AZURE_33`).** The proposed fixed-IP, default-deny public profile adds no private-endpoint/DNS resources. This is a smaller resource bill, not private isolation. The runtime still needs a reviewed identity and usable egress; a workstation does not automatically run as the unattached producer/verifier identities. No runtime cost is silently assumed free.

For a private alternative, the global **Virtual Network Private Link / Standard Private Endpoint** meter is **0.01 USD/endpoint-hour**, effective **2020-02-01**. Its **Standard Data Processed - Ingress/Egress** meters are **0.01 USD/GB per direction** in the initial band, effective **2021-11-01**. A storage HNS profile may need both **blob and dfs** endpoints, plus Event Hubs: **three endpoints = 0.03 USD/hour**, **0.06 USD/two billable hours**, **0.72 USD/day** before DNS, transfer and runtime. A Key Vault private endpoint would be another resource/cost, not included in those three. [Private Link cost guidance](https://learn.microsoft.com/en-us/azure/private-link/private-link-cost-optimization) describes per-endpoint and per-GB components.

Global **Azure DNS / Private / Private Zone** is **0.50 USD/zone-month**, API unit `1`, and **Private Queries** is **0.40 USD/million**, unit `1M`, both effective **2019-12-01** in the initial bands. Three zones are **1.50 USD/month**, approximately **0.05 USD/day** using 30 days. Zone charges are calculated daily, so a two-hour experiment can still incur a day's zone fraction. No paid DNS Private Resolver is assumed; adding its endpoint service is a separate design and bill. [DNS pricing](https://azure.microsoft.com/en-us/pricing/details/dns/) explains daily zone calculation.

An illustrative connected runner, rather than an assumed free connected machine: East US 2 **Virtual Machines BS Series / B2s / B2s** Linux Consumption is **0.0416 USD/hour**, effective **2025-10-01**. **Standard SSD Managed Disks / E4 LRS / E4 LRS Disk** is **2.40 USD/month**, unit `1/Month`, effective **2019-01-01**. A 730-hour approximation is **0.003288 USD/hour** for its OS disk. Add global **NAT Gateway / Standard / Standard Gateway**, **0.045 USD/hour**, and **Standard Data Processed**, **0.045 USD/GB**, effective **2020-06-01**, if choosing NAT for explicit outbound access. East US 2 **IP Addresses / Standard / Standard IPv4 Static Public IP** is **0.005 USD/hour**, effective **2018-06-01**. This is one illustrative egress design, not a mandatory minimum or an approved runner topology.

Three private endpoints + that runner + its disk + NAT + its public IP total approximately **0.124888 USD/hour**, before DNS and traffic. Adding one 30-day-equivalent zone day gives about **0.30 USD for two hours** or **3.05 USD for 24 hours**, additional to Event Hubs/Capture/storage/logs. Excludes runner image/startup, disk transactions, CPU-credit overages where applicable, maintenance, licensing/GitHub charges, egress, extra endpoints and monitoring. Existing connected infrastructure could reduce incremental cash spend, but its availability is not established. A smaller endpoint-only number is not the complete cost of private connectivity. No such resources are provisioned by this estimate.

**Replication finding (`CKV_AZURE_206`).** HNS **Hot GRS Data Stored** is **0.0368 USD/GiB-month**, effective **2019-04-01**; **Hot GZRS Data Stored** is **0.0414 USD/GiB-month**, effective **2020-07-01**. At a tiny **1 GiB**, capacity premiums over LRS are **0.0184 USD/month for GRS** or **0.0230 USD/month for GZRS**. That small capacity difference is not the complete replication price: write/iterative-operation prices differ, geo-replication transfer can apply, and regional support, data residency, failover/RPO and recovery still require design approval. GRS/GZRS do not fix identity, networking or disaster-recovery procedures. Workload LRS acceptance remains separate from state-storage LRS acceptance.

**Customer-managed-key finding (`CKV2_AZURE_1`).** Exact **Key Vault / Standard / Operations**, unit `10K`, is **0.03 USD/10000 operations**, effective **2015-08-01**. **Advanced Key Operations** is **0.15 USD/10000**, effective **2017-07-01**; **Automated Key Rotation** is **1.00 USD/rotation**, effective **2022-03-01**. Software RSA-2048 uses the ordinary operation schedule; RSA-3072/4096 and ECC use advanced operations. One thousand ordinary operations are **0.003 USD**, or **0.015 USD** for advanced operations, plus a rotation if it occurs. Software-key pricing does not have the HSM per-key-month charge. These are operation examples, not a tested Storage encryption-call frequency or full CMK bill. Vault logs, optional private networking, key retention/rotation and operational recovery add dependencies/cost. No HSM pool is proposed. [Key Vault pricing](https://azure.microsoft.com/en-us/pricing/details/key-vault/) distinguishes these schedules.

**Queue logging finding (`CKV_AZURE_33`).** No queue workload exists in this HNS/Blob pipeline. Enabling legacy Queue Storage logging solely to satisfy that rule would introduce unused configuration, log storage/operations and potential authentication conflict, not a useful zero-cost fix. Keep shared-key authorization disabled. Reassess queue-specific diagnostics and their cost if an actual queue is introduced; do not weaken authentication for scanner recognition. [Storage Analytics logging](https://learn.microsoft.com/en-us/azure/storage/common/storage-analytics-logging) describes billable log storage and writes.

**Legacy Blob logging graph finding (`CKV2_AZURE_21`).** Preserve modern Blob read/write/delete diagnostics and the mandatory semantic/mutation replacement control. The runtime expense is billed telemetry/retention, quantified above, not a per-scanner-check fee. A compatibility exception is not permission to remove logs or enable shared keys. Source tests run locally; CI runner minutes, if later used, follow the repository's separate plan/allowances and are not quoted as free here.

Managed identities themselves have [documented no-extra-cost use](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview); their host/runtime, networking and logs still cost money. No separate retail FIC meter was established by this review. Adding a trust credential is not equivalent to buying a compute resource, but a blanket free claim for all Entra workload-identity licensing/features is not made. Exact federation/runtime and any licensing requirements remain a pre-live design check.

## Approval and cleanup checklist

Before a paid stage, approve its exact Terraform plan and residual scanner profile, current actual project spend, maximum lifetime, event count, telemetry assumptions and cleanup owner. Treat **0.26 USD/2 billable hours** and **3.12 USD/24 billable hours** as the core one-TU Capture-on exposure, then add the explicit selected storage/log/runtime/network quantities. They are not all-in quotes or hard limits. An experiment left enabled for a week is approximately **21.84 USD for namespace plus Capture alone**, regardless of a tiny event batch.

After bounded validation, explicitly approve and verify disabling/destroying billable resources as appropriate; capture retained storage, soft-delete tail, logs and delayed meter charges. Keep Phase 1 state/audit resources and the accepted Microsoft-managed onboarding grants outside this cleanup scope. A stopped Job, empty Capture interval, quota, budget notification or saved teardown plan is not observed resource cleanup.
