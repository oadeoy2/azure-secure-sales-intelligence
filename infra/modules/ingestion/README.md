# Identity-based ingestion module

Status: implemented and locally tested; not deployed or verified in Azure. AzureRM is pinned to 4.81.0. This module creates a fixed one-throughput-unit Standard namespace, two-partition/one-day-retention Event Hub, separate LRS ADLS Gen2 storage and private Bronze container, three user-assigned identities, and scoped diagnostic routes to the existing lab workspace. It creates no role assignments, keys, connection-string outputs, private endpoints, AKS, Defender plans or Sentinel changes.

The default is **Capture OFF**. That prerequisite stage creates the destination, identities and hub before the privileged access root grants roles. After separate approval and propagation verification, `enable_capture=true` plus `capture_rbac_verified=true` enables genuine service-managed Avro Capture using the namespace-attached Capture identity. The boolean is an operator receipt, not a permission probe or human approval mechanism. Do not apply with Capture enabled until the grant actually exists and is verified.

The proposed capture window is 300 seconds or 10 MiB, whichever fills first, with empty archives skipped. Blob naming includes namespace, hub, partition and UTC time. These configuration values are not a measured delivery/freshness promise. Capture is a paid Standard feature; namespace capacity incurs cost even before events or Capture activation. No automatic teardown or hard budget stop is supplied.

## Identity and network boundaries

The Capture identity is attached to the namespace. Producer and verifier identities are deliberately distinct but **not attached to a runtime and have no federated credentials yet**. Supplying their client IDs on a workstation cannot authenticate as them. A later reviewed managed-runtime attachment or exact OIDC federation is required before a live send/verifier run; an administrator Azure CLI fallback is not an equivalent identity test.

The lab profile is an explicitly reachable public service endpoint with default-deny firewalls and fixed approved IPv4 /24-/30 or single-host /32 rules. Storage encodes /32 as a bare IPv4 to satisfy the provider API. Storage allows the documented AzureServices trusted-service exception for Event Hubs Capture, while Entra RBAC is still required. Namespace trusted-service bypass is disabled. These are not private endpoints. Same-region Azure traffic may not be permitted by public IP rules; the selected runtime/egress path and Capture trusted-service behavior require bounded live verification. No rule widening is authorized by an access failure.

HNS storage is separate from state storage. Container creation uses its ARM storage-account ID to avoid data-plane/shared-key bootstrapping. Existing-container access-level changes have provider authentication limitations; do not repair by enabling shared keys. HNS does not provide Blob versioning, so this workload uses seven-day Blob/container soft-delete safeguards rather than copying the state account's versioning profile. These are configuration safeguards, not tested recovery.

## Observability and validation

Namespace OperationalLogs and exportable AllMetrics route to the existing lab workspace; Bronze Blob read/write/delete logs use resource-specific tables. These can add billable ingestion even while the existing workspace has a daily cap. Native metrics including IncomingMessages, CapturedMessages, CapturedBytes, CaptureBacklog and errors must also be inspected directly: Capture metrics are not all exportable through diagnostic settings. No alert delivery, Capture rows, latency or operational response has been verified by local Terraform tests.

Mocked provider tests use `command=plan` only. They verify bounded capacity, separate identity objects, authentication/network controls, Avro identity settings, the Capture prerequisite gate, state-account exclusion and invalid firewall input. They do not query Azure or prove role propagation, data arrival, network connectivity, billing or recoverability.

References: [pinned Event Hub schema](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/eventhub.html.markdown), [Capture identities](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-capture-managed-identity), [trusted Azure services](https://learn.microsoft.com/en-us/azure/storage/common/storage-network-security-trusted-azure-services), [monitoring reference](https://learn.microsoft.com/en-us/azure/event-hubs/monitor-event-hubs-reference).
