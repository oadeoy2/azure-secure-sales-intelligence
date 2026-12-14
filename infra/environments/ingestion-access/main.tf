terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "= 4.81.0" }
  }
  backend "azurerm" {
    use_azuread_auth = true
    use_cli          = true
    use_oidc         = false
    container_name   = "admin-state"
    key              = "ingestion-access.tfstate"
  }
}

# Privileged prospective planning root. No routine workload role administration.
provider "azurerm" {
  subscription_id                 = var.subscription_id
  resource_provider_registrations = "none"
  features {}
}
variable "subscription_id" { type = string }
variable "state_storage_account_name" { type = string }
variable "eventhub_id" {
  type = string
  validation {
    condition     = can(regex("^/subscriptions/${var.subscription_id}/resourceGroups/[^/]+/providers/Microsoft.EventHub/namespaces/[^/]+/eventhubs/[^/]+$", var.eventhub_id))
    error_message = "Producer permission must be scoped to one Event Hub."
  }
}
variable "bronze_container_id" {
  type = string
  validation {
    condition     = can(regex("^/subscriptions/${var.subscription_id}/resourceGroups/[^/]+/providers/Microsoft.Storage/storageAccounts/[^/]+/blobServices/default/containers/bronze$", var.bronze_container_id)) && !strcontains(lower(var.bronze_container_id), "/storageaccounts/${lower(var.state_storage_account_name)}/")
    error_message = "Capture/verifier permission must be scoped to the Bronze container, never state."
  }
}
variable "producer_principal_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.producer_principal_id))
    error_message = "Use an explicit principal UUID."
  }
}
variable "capture_principal_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.capture_principal_id))
    error_message = "Use an explicit principal UUID."
  }
}
variable "verifier_principal_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.verifier_principal_id)) && length(toset([for id in [var.producer_principal_id, var.capture_principal_id, var.verifier_principal_id] : lower(id)])) == 3
    error_message = "Producer, Capture and verifier identities must be distinct."
  }
}

variable "enable_runtime_federation" {
  type        = bool
  default     = false
  description = "Plan exact GitHub trust only after the workstation-runner/network design is approved; creates no runtime."
}
variable "verified_oidc_subject_prefix" {
  type    = string
  default = ""
  validation {
    condition     = !var.enable_runtime_federation || can(regex("^repo:[A-Za-z0-9_.-]+@[0-9]+/[A-Za-z0-9_.-]+@[0-9]+$", var.verified_oidc_subject_prefix))
    error_message = "Supply the exact privately verified immutable GitHub subject prefix; never infer legacy repo:name format."
  }
}
variable "producer_oidc_subject" {
  type    = string
  default = ""
  validation {
    condition     = !var.enable_runtime_federation || (var.producer_oidc_subject == "${var.verified_oidc_subject_prefix}:environment:lab-deploy" && !strcontains(var.producer_oidc_subject, "*"))
    error_message = "Producer subject must exactly match the verified immutable prefix and lab-deploy environment."
  }
}
variable "verifier_oidc_subject" {
  type    = string
  default = ""
  validation {
    condition     = !var.enable_runtime_federation || (var.verifier_oidc_subject == "${var.verified_oidc_subject_prefix}:environment:lab-plan" && !strcontains(var.verifier_oidc_subject, "*") && var.verifier_oidc_subject != var.producer_oidc_subject)
    error_message = "Verifier subject must exactly match the verified immutable prefix and distinct lab-plan environment."
  }
}
variable "producer_identity_id" {
  type    = string
  default = ""
  validation {
    condition     = !var.enable_runtime_federation || can(regex("^/subscriptions/${var.subscription_id}/resourceGroups/[^/]+/providers/Microsoft.ManagedIdentity/userAssignedIdentities/[^/]+$", var.producer_identity_id))
    error_message = "Supply the exact producer managed-identity ARM ID in this subscription."
  }
}
variable "verifier_identity_id" {
  type    = string
  default = ""
  validation {
    condition     = !var.enable_runtime_federation || (can(regex("^/subscriptions/${var.subscription_id}/resourceGroups/[^/]+/providers/Microsoft.ManagedIdentity/userAssignedIdentities/[^/]+$", var.verifier_identity_id)) && lower(var.verifier_identity_id) != lower(var.producer_identity_id))
    error_message = "Supply a distinct exact verifier managed-identity ARM ID."
  }
}

# Runtime is a separately approved temporary runner on the existing workstation.
# These trust records do not register a runner or configure GitHub environments.
resource "azurerm_federated_identity_credential" "runtime" {
  for_each = var.enable_runtime_federation ? {
    producer = { parent = var.producer_identity_id, subject = var.producer_oidc_subject }
    verifier = { parent = var.verifier_identity_id, subject = var.verifier_oidc_subject }
  } : {}
  name                      = "github-${each.key}"
  user_assigned_identity_id = each.value.parent
  audience                  = ["api://AzureADTokenExchange"]
  issuer                    = "https://token.actions.githubusercontent.com"
  subject                   = each.value.subject
}

resource "azurerm_role_assignment" "producer" {
  scope                = var.eventhub_id
  role_definition_name = "Azure Event Hubs Data Sender"
  principal_id         = var.producer_principal_id
  principal_type       = "ServicePrincipal"
}
resource "azurerm_role_assignment" "capture" {
  scope                = var.bronze_container_id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = var.capture_principal_id
  principal_type       = "ServicePrincipal"
}
resource "azurerm_role_assignment" "verifier" {
  scope                = var.bronze_container_id
  role_definition_name = "Storage Blob Data Reader"
  principal_id         = var.verifier_principal_id
  principal_type       = "ServicePrincipal"
}
