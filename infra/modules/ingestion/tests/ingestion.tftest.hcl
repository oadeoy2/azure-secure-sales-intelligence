mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_storage_account" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Storage/storageAccounts/bronzetest001" }
  }
  mock_resource "azurerm_eventhub_namespace" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.EventHub/namespaces/eh-test" }
  }
  mock_resource "azurerm_user_assigned_identity" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.ManagedIdentity/userAssignedIdentities/capture-test" }
  }
}

variables {
  resource_group_name        = "rg-test"
  location                   = "eastus2"
  namespace_name             = "eh-test"
  storage_account_name       = "bronzetest001"
  state_storage_account_name = "statetest001"
  workspace_id               = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.OperationalInsights/workspaces/law-test"
  approved_client_ipv4_cidrs = ["203.0.113.7/32"]
  tags                       = { environment = "test" }
}

run "bounded_prerequisites" {
  command = plan
  assert {
    condition     = azurerm_eventhub_namespace.ingestion.sku == "Standard" && azurerm_eventhub_namespace.ingestion.capacity == 1 && !azurerm_eventhub_namespace.ingestion.auto_inflate_enabled && !azurerm_eventhub_namespace.ingestion.local_authentication_enabled
    error_message = "Use fixed one-TU Standard identity-only namespace."
  }
  assert {
    condition     = azurerm_storage_account.bronze.is_hns_enabled && !azurerm_storage_account.bronze.shared_access_key_enabled && !azurerm_storage_account.bronze.allow_nested_items_to_be_public && azurerm_storage_container.bronze.container_access_type == "private"
    error_message = "Bronze must be private, HNS and identity-only."
  }
  assert {
    condition     = azurerm_storage_account.bronze.network_rules[0].default_action == "Deny" && azurerm_eventhub_namespace.ingestion.network_rulesets[0].default_action == "Deny" && length(azurerm_eventhub.sales.capture_description) == 0
    error_message = "Firewall deny and Capture-off first stage required."
  }
  assert {
    condition     = length(azurerm_user_assigned_identity.workload) == 3 && azurerm_monitor_diagnostic_setting.bronze.log_analytics_workspace_id == var.workspace_id
    error_message = "Separate identities and approved workspace routing required."
  }
  assert {
    condition = (
      azurerm_monitor_diagnostic_setting.bronze.target_resource_id == "${azurerm_storage_account.bronze.id}/blobServices/default" &&
      azurerm_monitor_diagnostic_setting.bronze.log_analytics_destination_type == "Dedicated" &&
      toset([for log in azurerm_monitor_diagnostic_setting.bronze.enabled_log : log.category]) == toset(["StorageRead", "StorageWrite", "StorageDelete"]) &&
      azurerm_storage_container.bronze.storage_account_id == azurerm_storage_account.bronze.id
    )
    error_message = "Bronze audit must cover exactly read/write/delete on the container's Blob service with a Dedicated destination."
  }
  assert {
    condition = (
      azurerm_monitor_diagnostic_setting.eventhub.target_resource_id == azurerm_eventhub_namespace.ingestion.id &&
      azurerm_monitor_diagnostic_setting.eventhub.log_analytics_workspace_id == var.workspace_id &&
      azurerm_monitor_diagnostic_setting.eventhub.log_analytics_destination_type == "Dedicated" &&
      toset([for log in azurerm_monitor_diagnostic_setting.eventhub.enabled_log : log.category]) == toset(["OperationalLogs"]) &&
      toset([for metric in azurerm_monitor_diagnostic_setting.eventhub.enabled_metric : metric.category]) == toset(["AllMetrics"])
    )
    error_message = "Namespace diagnostics must route OperationalLogs and exportable AllMetrics to the approved workspace."
  }
}

run "capture_after_rbac" {
  command = plan
  variables {
    enable_capture        = true
    capture_rbac_verified = true
  }
  assert {
    condition     = azurerm_eventhub.sales.capture_description[0].destination[0].storage_authentication_type == "UserAssigned" && azurerm_eventhub.sales.capture_description[0].encoding == "Avro" && azurerm_eventhub.sales.capture_description[0].skip_empty_archives
    error_message = "Capture must use UAMI and actual Avro without empty files."
  }
}

run "reject_premature_capture" {
  command = plan
  variables { enable_capture = true }
  expect_failures = [azurerm_eventhub.sales]
}
run "reject_state_reuse" {
  command = plan
  variables { storage_account_name = "statetest001" }
  expect_failures = [azurerm_storage_account.bronze]
}
run "reject_open_firewall" {
  command = plan
  variables { approved_client_ipv4_cidrs = ["0.0.0.0/0"] }
  expect_failures = [var.approved_client_ipv4_cidrs]
}
run "reject_missing_allowlist" {
  command = plan
  variables { approved_client_ipv4_cidrs = [] }
  expect_failures = [var.approved_client_ipv4_cidrs]
}
