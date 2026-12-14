terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
}

variable "resource_group_id" { type = string }
variable "enable_assignments" {
  type    = bool
  default = false
}

# Built-in: Storage accounts should prevent shared key access (Audit effect).
# Audit has no remediation identity and never changes resource configuration.
resource "azurerm_resource_group_policy_assignment" "storage_shared_key" {
  count                = var.enable_assignments ? 1 : 0
  name                 = "audit-storage-shared-key"
  display_name         = "Audit storage shared key access in the lab"
  resource_group_id    = var.resource_group_id
  policy_definition_id = "/providers/Microsoft.Authorization/policyDefinitions/8c6a50c6-9ffd-4ae7-986f-5fa6111f9a54"
  parameters           = jsonencode({ effect = { value = "Audit" } })
}

output "assignment_id" {
  value = try(azurerm_resource_group_policy_assignment.storage_shared_key[0].id, null)
}
