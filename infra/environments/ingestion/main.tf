terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "= 4.81.0" }
  }
  backend "azurerm" {
    use_azuread_auth = true
    use_cli          = true
    use_oidc         = false
    container_name   = "lab-state"
    key              = "ingestion.tfstate"
  }
}

# Reuse secure state storage, never an existing root's state object. New key
# initialization is a separately approved state write, not ordinary validation.
provider "azurerm" {
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  storage_use_azuread             = true
  features {}
}

variable "subscription_id" { type = string }
variable "resource_group_name" { type = string }
variable "namespace_name" { type = string }
variable "storage_account_name" { type = string }
variable "state_storage_account_name" { type = string }
variable "workspace_id" { type = string }
variable "tags" { type = map(string) }
variable "approved_client_ipv4_cidrs" { type = set(string) }
variable "enable_capture" {
  type    = bool
  default = false
}
variable "capture_rbac_verified" {
  type    = bool
  default = false
}

data "azurerm_resource_group" "lab" { name = var.resource_group_name }

module "ingestion" {
  source                     = "../../modules/ingestion"
  resource_group_name        = data.azurerm_resource_group.lab.name
  location                   = data.azurerm_resource_group.lab.location
  namespace_name             = var.namespace_name
  storage_account_name       = var.storage_account_name
  state_storage_account_name = var.state_storage_account_name
  workspace_id               = var.workspace_id
  approved_client_ipv4_cidrs = var.approved_client_ipv4_cidrs
  tags                       = var.tags
  enable_capture             = var.enable_capture
  capture_rbac_verified      = var.capture_rbac_verified
}

output "access_contract" { value = module.ingestion.access_contract }
output "namespace_fqdn" { value = module.ingestion.namespace_fqdn }
output "eventhub_name" { value = module.ingestion.eventhub_name }
output "bronze_url" { value = module.ingestion.bronze_url }
