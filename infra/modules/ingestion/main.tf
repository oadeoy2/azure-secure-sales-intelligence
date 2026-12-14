terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "= 4.81.0" }
  }
}

variable "resource_group_name" { type = string }
variable "location" { type = string }
variable "namespace_name" { type = string }
variable "storage_account_name" { type = string }
variable "eventhub_name" {
  type    = string
  default = "sales"
}
variable "workspace_id" {
  type = string
  validation {
    condition     = can(regex("^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.OperationalInsights/workspaces/[^/]+$", var.workspace_id))
    error_message = "Use the existing approved Log Analytics workspace ARM ID."
  }
}
variable "tags" { type = map(string) }
variable "approved_client_ipv4_cidrs" {
  type = set(string)
  validation {
    condition = length(var.approved_client_ipv4_cidrs) > 0 && alltrue([
      for cidr in var.approved_client_ipv4_cidrs : can(cidrnetmask(cidr)) && try(contains([24, 25, 26, 27, 28, 29, 30, 32], tonumber(split("/", cidr)[1])), false)
    ])
    error_message = "Supply explicitly approved fixed IPv4 /24-/30 or /32 CIDRs; no wildcard/default route."
  }
}
variable "state_storage_account_name" {
  type        = string
  description = "Existing state-account name used only to reject workload/state reuse."
}
variable "enable_capture" {
  type    = bool
  default = false
}
variable "capture_rbac_verified" {
  type        = bool
  default     = false
  description = "Operator receipt of independently checked writer grant/propagation; not an Azure authorization proof."
}

resource "azurerm_user_assigned_identity" "workload" {
  for_each            = toset(["producer", "capture", "verifier"])
  name                = "${var.namespace_name}-${each.key}"
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}

resource "azurerm_storage_account" "bronze" {
  name                             = var.storage_account_name
  resource_group_name              = var.resource_group_name
  location                         = var.location
  account_tier                     = "Standard"
  account_replication_type         = "LRS"
  account_kind                     = "StorageV2"
  is_hns_enabled                   = true
  https_traffic_only_enabled       = true
  min_tls_version                  = "TLS1_2"
  shared_access_key_enabled        = false
  default_to_oauth_authentication  = true
  allow_nested_items_to_be_public  = false
  cross_tenant_replication_enabled = false
  local_user_enabled               = false
  public_network_access_enabled    = true
  tags                             = var.tags
  network_rules {
    default_action = "Deny"
    bypass         = ["AzureServices"]
    ip_rules       = [for cidr in var.approved_client_ipv4_cidrs : endswith(cidr, "/32") ? cidrhost(cidr, 0) : cidr]
  }
  blob_properties {
    delete_retention_policy { days = 7 }
    container_delete_retention_policy { days = 7 }
  }
  lifecycle {
    precondition {
      condition     = lower(var.storage_account_name) != lower(var.state_storage_account_name)
      error_message = "Bronze must not reuse Terraform state storage."
    }
  }
}

# ARM API path avoids storage data-plane bootstrap/key authentication.
resource "azurerm_storage_container" "bronze" {
  name                  = "bronze"
  storage_account_id    = azurerm_storage_account.bronze.id
  container_access_type = "private"
}

resource "azurerm_eventhub_namespace" "ingestion" {
  name                          = var.namespace_name
  resource_group_name           = var.resource_group_name
  location                      = var.location
  sku                           = "Standard"
  capacity                      = 1
  auto_inflate_enabled          = false
  local_authentication_enabled  = false
  minimum_tls_version           = "1.2"
  public_network_access_enabled = true
  tags                          = var.tags
  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.workload["capture"].id]
  }
  network_rulesets = [{
    default_action                 = "Deny"
    public_network_access_enabled  = true
    trusted_service_access_enabled = false
    ip_rule                        = [for cidr in var.approved_client_ipv4_cidrs : { ip_mask = cidr, action = "Allow" }]
    virtual_network_rule           = []
  }]
}

resource "azurerm_eventhub" "sales" {
  name              = var.eventhub_name
  namespace_id      = azurerm_eventhub_namespace.ingestion.id
  partition_count   = 2
  message_retention = 1
  dynamic "capture_description" {
    for_each = var.enable_capture ? [true] : []
    content {
      enabled             = true
      encoding            = "Avro"
      interval_in_seconds = 300
      size_limit_in_bytes = 10485760
      skip_empty_archives = true
      destination {
        name                        = "EventHubArchive.AzureBlockBlob"
        archive_name_format         = "{Namespace}/{EventHub}/{PartitionId}/{Year}/{Month}/{Day}/{Hour}/{Minute}/{Second}.avro"
        blob_container_name         = azurerm_storage_container.bronze.name
        storage_account_id          = azurerm_storage_account.bronze.id
        storage_authentication_type = "UserAssigned"
        storage_authentication_id   = azurerm_user_assigned_identity.workload["capture"].id
      }
    }
  }
  lifecycle {
    precondition {
      condition     = !var.enable_capture || var.capture_rbac_verified
      error_message = "Enable Capture only after the separate approved IAM stage and read-only propagation verification."
    }
  }
}

resource "azurerm_monitor_diagnostic_setting" "eventhub" {
  name                           = "ingestion-operations"
  target_resource_id             = azurerm_eventhub_namespace.ingestion.id
  log_analytics_workspace_id     = var.workspace_id
  log_analytics_destination_type = "Dedicated"
  enabled_log { category = "OperationalLogs" }
  enabled_metric { category = "AllMetrics" }
}

resource "azurerm_monitor_diagnostic_setting" "bronze" {
  name                           = "bronze-blob-audit"
  target_resource_id             = "${azurerm_storage_account.bronze.id}/blobServices/default"
  log_analytics_workspace_id     = var.workspace_id
  log_analytics_destination_type = "Dedicated"
  enabled_log { category = "StorageRead" }
  enabled_log { category = "StorageWrite" }
  enabled_log { category = "StorageDelete" }
}

output "namespace_fqdn" { value = "${azurerm_eventhub_namespace.ingestion.name}.servicebus.windows.net" }
output "eventhub_name" { value = azurerm_eventhub.sales.name }
output "bronze_url" { value = azurerm_storage_container.bronze.url }
output "access_contract" {
  value = {
    eventhub_id           = azurerm_eventhub.sales.id
    bronze_container_id   = azurerm_storage_container.bronze.id
    producer_principal_id = azurerm_user_assigned_identity.workload["producer"].principal_id
    capture_principal_id  = azurerm_user_assigned_identity.workload["capture"].principal_id
    verifier_principal_id = azurerm_user_assigned_identity.workload["verifier"].principal_id
  }
}
