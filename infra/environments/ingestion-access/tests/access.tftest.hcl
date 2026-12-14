mock_provider "azurerm" { override_during = plan }
variables {
  subscription_id            = "00000000-0000-0000-0000-000000000000"
  state_storage_account_name = "statetest001"
  eventhub_id                = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.EventHub/namespaces/eh-test/eventhubs/sales"
  bronze_container_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Storage/storageAccounts/bronzetest001/blobServices/default/containers/bronze"
  producer_principal_id      = "00000000-0000-0000-0000-000000000001"
  capture_principal_id       = "00000000-0000-0000-0000-000000000002"
  verifier_principal_id      = "00000000-0000-0000-0000-000000000003"
}
run "narrow_roles" {
  command = plan
  assert {
    condition     = azurerm_role_assignment.producer.scope == var.eventhub_id && azurerm_role_assignment.capture.scope == var.bronze_container_id && azurerm_role_assignment.verifier.role_definition_name == "Storage Blob Data Reader"
    error_message = "Producer hub scope and Capture/verifier container isolation required."
  }
  assert {
    condition     = length(azurerm_federated_identity_credential.runtime) == 0
    error_message = "Default role stage must not create unapproved runtime trust."
  }
}
run "reject_subscription_scope" {
  command = plan
  variables { eventhub_id = "/subscriptions/00000000-0000-0000-0000-000000000000" }
  expect_failures = [var.eventhub_id]
}
run "reject_state_container" {
  command = plan
  variables { bronze_container_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Storage/storageAccounts/statetest001/blobServices/default/containers/admin-state" }
  expect_failures = [var.bronze_container_id]
}
run "reject_identity_reuse" {
  command = plan
  variables { verifier_principal_id = "00000000-0000-0000-0000-000000000002" }
  expect_failures = [var.verifier_principal_id]
}
run "reject_state_account_with_bronze_container" {
  command = plan
  variables { bronze_container_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Storage/storageAccounts/statetest001/blobServices/default/containers/bronze" }
  expect_failures = [var.bronze_container_id]
}
run "reject_wrong_subscription" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000099" }
  expect_failures = [var.eventhub_id, var.bronze_container_id]
}
run "exact_runtime_trust" {
  command = plan
  variables {
    enable_runtime_federation    = true
    verified_oidc_subject_prefix = "repo:example-owner@101/example-project@202"
    producer_oidc_subject        = "repo:example-owner@101/example-project@202:environment:lab-deploy"
    verifier_oidc_subject        = "repo:example-owner@101/example-project@202:environment:lab-plan"
    producer_identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.ManagedIdentity/userAssignedIdentities/producer"
    verifier_identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.ManagedIdentity/userAssignedIdentities/verifier"
  }
  assert {
    condition     = length(azurerm_federated_identity_credential.runtime) == 2 && azurerm_federated_identity_credential.runtime["producer"].subject == "repo:example-owner@101/example-project@202:environment:lab-deploy" && azurerm_federated_identity_credential.runtime["verifier"].subject == "repo:example-owner@101/example-project@202:environment:lab-plan" && azurerm_federated_identity_credential.runtime["producer"].issuer == "https://token.actions.githubusercontent.com" && toset(azurerm_federated_identity_credential.runtime["producer"].audience) == toset(["api://AzureADTokenExchange"])
    error_message = "Runtime federation requires exact distinct protected-environment subjects and audience/issuer."
  }
}
run "reject_legacy_runtime_subject" {
  command = plan
  variables {
    enable_runtime_federation    = true
    verified_oidc_subject_prefix = "repo:example-owner@101/example-project@202"
    producer_oidc_subject        = "repo:example-owner/example-project:environment:lab-deploy"
    verifier_oidc_subject        = "repo:example-owner@101/example-project@202:environment:lab-plan"
    producer_identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.ManagedIdentity/userAssignedIdentities/producer"
    verifier_identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.ManagedIdentity/userAssignedIdentities/verifier"
  }
  expect_failures = [var.producer_oidc_subject]
}
