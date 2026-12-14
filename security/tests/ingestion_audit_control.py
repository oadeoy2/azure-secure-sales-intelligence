"""Parsed-HCL Bronze audit regression guard. Does not suppress Checkov findings."""
from copy import deepcopy
from pathlib import Path

from blob_audit_control import resources, scalar

ACCOUNT = "azurerm_storage_account.bronze"
CONTAINER = "azurerm_storage_container.bronze"
AUDIT = "azurerm_monitor_diagnostic_setting.bronze"


def check_bronze_audit(items):
    for address in (ACCOUNT, CONTAINER, AUDIT):
        if address not in items:
            raise ValueError("Missing Bronze audit resource")
        if any(key in items[address] for key in ("count", "for_each", "dynamic")):
            raise ValueError("Bronze audit resources must be unconditional")
    account, container, audit = (items[key] for key in (ACCOUNT, CONTAINER, AUDIT))
    expected = {
        "target_resource_id": "${azurerm_storage_account.bronze.id}/blobServices/default",
        "log_analytics_workspace_id": "${var.workspace_id}",
        "log_analytics_destination_type": "Dedicated",
    }
    if any(scalar(audit.get(key)) != value for key, value in expected.items()):
        raise ValueError("Audit must bind the Bronze Blob service to the selected workspace")
    logs = audit.get("enabled_log", [])
    if len(logs) != 3 or {scalar(log.get("category")) for log in logs} != {
            "StorageRead", "StorageWrite", "StorageDelete"}:
        raise ValueError("Audit must enable exactly read/write/delete")
    if (scalar(container.get("storage_account_id")) != "${azurerm_storage_account.bronze.id}"
            or scalar(container.get("name")) != "bronze"
            or scalar(container.get("container_access_type")) != "private"):
        raise ValueError("Private Bronze container must use the audited account")
    for key in ("shared_access_key_enabled", "allow_nested_items_to_be_public", "local_user_enabled"):
        if scalar(account.get(key)) is not False:
            raise ValueError("Bronze must explicitly disable alternate/public access")
    if scalar(account.get("default_to_oauth_authentication")) is not True:
        raise ValueError("Bronze must default to Entra authorization")


def validate_with_mutations(directory):
    actual = resources(Path(directory))
    check_bronze_audit(actual)
    mutations = []
    for address in (ACCOUNT, CONTAINER, AUDIT):
        changed = deepcopy(actual)
        del changed[address]
        mutations.append(changed)
        for key, value in (("count", 0), ("for_each", {}), ("dynamic", [{}])):
            changed = deepcopy(actual)
            changed[address][key] = value
            mutations.append(changed)
    for category in ("StorageRead", "StorageWrite", "StorageDelete"):
        changed = deepcopy(actual)
        changed[AUDIT]["enabled_log"] = [log for log in changed[AUDIT]["enabled_log"]
                                           if scalar(log.get("category")) != category]
        mutations.append(changed)
    for address, key, value in (
            (AUDIT, "target_resource_id", "wrong-service"),
            (AUDIT, "log_analytics_workspace_id", "wrong-workspace"),
            (AUDIT, "log_analytics_destination_type", "AzureDiagnostics"),
            (CONTAINER, "storage_account_id", "wrong-account"),
            (CONTAINER, "name", "other-container"),
            (CONTAINER, "container_access_type", "blob"),
            (ACCOUNT, "shared_access_key_enabled", True),
            (ACCOUNT, "allow_nested_items_to_be_public", True),
            (ACCOUNT, "local_user_enabled", True),
            (ACCOUNT, "default_to_oauth_authentication", False)):
        changed = deepcopy(actual)
        changed[address][key] = value
        mutations.append(changed)
    for changed in mutations:
        try:
            check_bronze_audit(changed)
        except ValueError:
            continue
        raise AssertionError("Broken Bronze audit configuration passed")
    return len(mutations)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    count = validate_with_mutations(root / "infra/modules/ingestion")
    print(f"PASS: Bronze audit source guard; {count} broken mutations rejected; no scanner suppression")
