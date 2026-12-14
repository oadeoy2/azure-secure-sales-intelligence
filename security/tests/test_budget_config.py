"""Offline tests for the scoped initial budget body. Never calls Azure."""
from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "security/budgets/bootstrap-budget.example.json"
APPROVED_GROUPS = ["rg-sales-state-lab"]
PLACEHOLDER = "<LEAD_ARCHITECT_EMAIL>"


def validate_config(document: dict, groups: list[str] = APPROVED_GROUPS) -> None:
    if set(document) != {"properties"}:
        raise ValueError("Request body must not embed a subscription, resource identity or existing eTag")
    properties = document["properties"]
    if properties.get("category") != "Cost" or properties.get("amount") != 75 or properties.get("timeGrain") != "Monthly":
        raise ValueError("Expected the approved 75 monthly cost-budget proposal")
    if properties.get("timePeriod") != {"startDate": "2026-11-01T00:00:00Z", "endDate": "2026-12-01T00:00:00Z"}:
        raise ValueError("Initial November 2026 budget period changed; obtain renewed date approval")
    expected_filter = {"dimensions": {"name": "ResourceGroupName", "operator": "In", "values": groups}}
    if not groups or properties.get("filter") != expected_filter:
        raise ValueError("Filter must contain exactly the approved nonempty resource-group inventory")
    notifications = properties.get("notifications", {})
    if len(notifications) != 4:
        raise ValueError("Exactly four notifications are required")
    expected = {("Actual", 50), ("Actual", 80), ("Actual", 100), ("Forecasted", 100)}
    actual = set()
    recipients = None
    for notification in notifications.values():
        if notification.get("enabled") is not True or notification.get("operator") != "GreaterThanOrEqualTo":
            raise ValueError("Budget notifications must be enabled with the reviewed inclusive comparison")
        if notification.get("contactRoles") or notification.get("contactGroups"):
            raise ValueError("No role-wide or action-group notification recipients are approved")
        emails = notification.get("contactEmails")
        if not isinstance(emails, list) or len(emails) != 1 or not isinstance(emails[0], str) or not emails[0].strip():
            raise ValueError("Each alert must target one explicitly reviewed Lead Architect email")
        if emails[0] != PLACEHOLDER and ("@" not in emails[0] or any(char in emails[0] for char in "<>\r\n")):
            raise ValueError("Private recipient must be a concrete email value, not another placeholder")
        if recipients is not None and emails != recipients:
            raise ValueError("All notifications must use the same approved recipient")
        recipients = emails
        actual.add((notification.get("thresholdType"), notification.get("threshold")))
    if actual != expected:
        raise ValueError("Expected actual 50/80/100 and forecasted 100 percent alerts")


def verify_plan_scope(document: dict, plan_path: Path) -> None:
    plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
    changes = plan.get("resource_changes", [])
    groups = [change["change"]["after"]["name"] for change in changes
              if change.get("type") == "azurerm_resource_group"]
    if len(changes) != 6 or len(groups) != 1 or any(change.get("change", {}).get("actions") != ["create"] for change in changes):
        raise ValueError("Private plan no longer matches the reviewed six-create bootstrap")
    validate_config(document, groups)


class BudgetConfigTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads(SAMPLE.read_text(encoding="utf-8"))

    def test_approved_example(self):
        validate_config(self.document)

    def test_reject_subscription_wide_filter(self):
        del self.document["properties"]["filter"]
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_unrelated_resource_group(self):
        self.document["properties"]["filter"]["dimensions"]["values"].append("unrelated-workload")
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_empty_inventory(self):
        self.document["properties"]["filter"]["dimensions"]["values"] = []
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_tag_conjunction(self):
        dimensions = self.document["properties"]["filter"]
        self.document["properties"]["filter"] = {"and": [dimensions, {"tags": {"name": "project", "operator": "In", "values": ["sales"]}}]}
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_wrong_ceiling(self):
        self.document["properties"]["amount"] = 750
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_unreviewed_renewal(self):
        self.document["properties"]["timePeriod"]["endDate"] = "2027-01-01T00:00:00Z"
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_missing_forecast(self):
        del self.document["properties"]["notifications"]["Forecast_100_Percent"]
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_role_broadcast(self):
        self.document["properties"]["notifications"]["Actual_50_Percent"]["contactRoles"] = ["Owner"]
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_disabled_notification(self):
        self.document["properties"]["notifications"]["Actual_80_Percent"]["enabled"] = False
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_reject_mixed_recipients(self):
        self.document["properties"]["notifications"]["Actual_50_Percent"]["contactEmails"] = ["different@example.invalid"]
        with self.assertRaises(ValueError): validate_config(self.document)

    def test_private_recipient_substitution(self):
        for notification in self.document["properties"]["notifications"].values():
            notification["contactEmails"] = ["architect@example.invalid"]
        validate_config(self.document)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-json", type=Path, help="Optional private saved-plan JSON; no identifiers are printed")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(BudgetConfigTests)
    result = unittest.TextTestRunner().run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    if args.plan_json:
        verify_plan_scope(json.loads(SAMPLE.read_text(encoding="utf-8")), args.plan_json)
        print("PASS: budget filter matches the reviewed single-group six-create bootstrap plan")
