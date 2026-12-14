terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
}

variable "subscription_id" { type = string }
variable "workspace_id" { type = string }
variable "enable_sentinel" {
  type    = bool
  default = false
}
variable "enable_activity_export" {
  type    = bool
  default = false
}

resource "azurerm_sentinel_log_analytics_workspace_onboarding" "this" {
  count                        = var.enable_sentinel ? 1 : 0
  workspace_id                 = var.workspace_id
  customer_managed_key_enabled = false
}

# Subscription-level setting, deliberately absent from routine lab state.
# Administrative includes resource configuration and role-assignment writes.
resource "azurerm_monitor_diagnostic_setting" "activity" {
  count                      = var.enable_activity_export ? 1 : 0
  name                       = "sales-lab-administrative-activity"
  target_resource_id         = "/subscriptions/${var.subscription_id}"
  log_analytics_workspace_id = var.workspace_id
  enabled_log {
    category = "Administrative"
  }
}

output "activity_diagnostic_setting_id" {
  value = try(azurerm_monitor_diagnostic_setting.activity[0].id, null)
}
output "sentinel_onboarding_id" {
  value = try(azurerm_sentinel_log_analytics_workspace_onboarding.this[0].id, null)
}
