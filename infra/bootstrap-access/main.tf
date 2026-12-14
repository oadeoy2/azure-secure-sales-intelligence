terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
  backend "azurerm" { use_azuread_auth = true }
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
variable "location" { type = string }
variable "lab_resource_group_name" { type = string }
variable "identity_resource_group_name" { type = string }
variable "lab_state_container_id" {
  type        = string
  description = "ARM ID of lab-state container; never the admin-state container."
  validation {
    condition     = endswith(var.lab_state_container_id, "/blobServices/default/containers/lab-state")
    error_message = "Use the dedicated lab-state container ARM ID."
  }
}
variable "tags" { type = map(string) }
variable "plan_oidc_subject" { type = string }
variable "deploy_oidc_subject" {
  type = string
  validation {
    condition     = var.plan_oidc_subject != var.deploy_oidc_subject
    error_message = "Plan and deploy require distinct protected-environment subjects."
  }
}

module "lab_foundation" {
  source              = "../modules/foundation"
  resource_group_name = var.lab_resource_group_name
  location            = var.location
  tags                = var.tags
}

resource "azurerm_resource_group" "identity" {
  name     = var.identity_resource_group_name
  location = var.location
  tags     = var.tags
}

module "identity" {
  for_each = {
    plan   = var.plan_oidc_subject
    deploy = var.deploy_oidc_subject
  }
  source              = "../modules/iam"
  name                = "sales-lab-${each.key}"
  resource_group_name = azurerm_resource_group.identity.name
  location            = var.location
  tags                = var.tags
  oidc_subject        = each.value
}

resource "azurerm_role_assignment" "plan_reader" {
  scope                = module.lab_foundation.resource_group_id
  role_definition_name = "Reader"
  principal_id         = module.identity["plan"].principal_id
}

resource "azurerm_role_assignment" "deploy_contributor" {
  scope                = module.lab_foundation.resource_group_id
  role_definition_name = "Contributor"
  principal_id         = module.identity["deploy"].principal_id
}

resource "azurerm_role_assignment" "lab_state" {
  for_each             = module.identity
  scope                = var.lab_state_container_id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = each.value.principal_id
}

output "resource_group_id" { value = module.lab_foundation.resource_group_id }
output "plan_client_id" { value = module.identity["plan"].client_id }
output "deploy_client_id" { value = module.identity["deploy"].client_id }
