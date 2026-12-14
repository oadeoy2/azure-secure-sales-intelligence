terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
  backend "azurerm" {
    use_azuread_auth = true
    use_oidc         = false
  }
}

provider "azurerm" {
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  storage_use_azuread             = true
  features {
    resource_group { prevent_deletion_if_contains_resources = true }
  }
}

variable "subscription_id" { type = string }
variable "log_analytics_workspace_id" { type = string }
variable "resource_group_id" { type = string }
variable "enable_sentinel" {
  type    = bool
  default = false
}
variable "enable_activity_export" {
  type    = bool
  default = false
}
variable "enable_policy_assignments" {
  type    = bool
  default = false
}

module "sentinel" {
  source                 = "../../modules/sentinel"
  subscription_id        = var.subscription_id
  workspace_id           = var.log_analytics_workspace_id
  enable_sentinel        = var.enable_sentinel
  enable_activity_export = var.enable_activity_export
}

module "policy" {
  source             = "../../modules/policy"
  resource_group_id  = var.resource_group_id
  enable_assignments = var.enable_policy_assignments
}

output "activity_diagnostic_setting_id" { value = module.sentinel.activity_diagnostic_setting_id }
output "sentinel_onboarding_id" { value = module.sentinel.sentinel_onboarding_id }
output "policy_assignment_id" { value = module.policy.assignment_id }
