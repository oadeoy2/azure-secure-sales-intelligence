# Prepared initial project budget

Status: local request-body example and offline checks only. No budget, alert,
recipient or Azure resource has been created or updated.

`bootstrap-budget.example.json` prepares a subscription-scoped Cost budget of
75 in the subscription's billing currency, Monthly, for the initial
November 1 to December 1, 2026 UTC period. Confirm USD billing before using it
for the approved $75 USD ceiling. Expiry/renewal and any period change need
fresh review; a monthly reset never authorizes another $75 of total-project spend.

The single `ResourceGroupName In` filter is exactly `rg-sales-state-lab`, the
only resource group in the current six-create bootstrap plan. It includes
untagged charges attributed to that group. No tag conjunction, subscription-wide
fallback, role-wide recipient or unrelated existing resource group is included.
This is an initial bootstrap filter, **not complete six-phase coverage**. Before
later phase charges, approve an inventory of the identity, lab and any AKS-managed
resource groups and other project charges, update the budget scope deliberately,
and reconcile charges without resource-group attribution in the project ledger.
Do not assume project tags cover every charge or inherit onto every resource.

Actual notifications are 50/80/100 percent ($37.50/$60/$75 if USD); forecasted
notification is 100 percent ($75). The API supports `GreaterThanOrEqualTo`.
All four notifications require the same specific Lead Architect email,
represented by `<LEAD_ARCHITECT_EMAIL>`. Confirm it privately and place the
filled request body in an ignored private path; never commit the real address.
No Owner-role broadcast or action group is configured. Projected total cost
reaching $50 remains a separate human-review gate, not a fifth API notification.

Run the nonmutating offline tests from the repository root:

```text
python security/tests/test_budget_config.py
python security/tests/test_budget_config.py --plan-json .local/phase01-bootstrap/bootstrap-plan.json
```

These validate the local proposal, not Azure acceptance, billing attribution or
email delivery. Budgets can lag cost accrual and do not stop services or charges.
The example is outside every Terraform root and does not change the reviewed
bootstrap source, lock, inputs or saved-plan hash.

## Separate future approval before any write

The endpoint would be
`https://management.azure.com/subscriptions/<private-subscription-id>/providers/Microsoft.Consumption/budgets/<approved-budget-name>?api-version=2024-08-01`.
No executable PUT helper is supplied: PUT is **create or update**, so blindly
issuing it could overwrite an existing budget.

Before requesting a future creation operation, confirm the exact subscription,
billing currency, budget name, period, resource-group inventory, filled recipient,
request-body hash and approved operator. Preview that concrete scope privately.
Perform an explicitly approved read-only GET for that exact budget name. Only a
confirmed 404 means absent; authentication/network/permission errors do not.
If a budget exists, stop creation, preserve its eTag and reviewed configuration
privately, and obtain separate update approval. Updates require the current eTag
from GET; do not use a wildcard or silently replace another budget.

The API documents eTag concurrency control but does not document a create-only
`If-None-Match: *` guarantee on this operation. Do not invent that guarantee.
If strict atomic absence enforcement cannot be established with the approved API
client, stop rather than issuing an unattended PUT. Rechecking absence is not
atomic concurrency protection. No existing budget is authorized for replacement
by this preparation task. Verify any later approved creation response and
notification configuration before claiming coverage or delivery.

Official contract: [Budgets Create or Update, API 2024-08-01](https://learn.microsoft.com/en-us/rest/api/consumption/budgets/create-or-update?view=rest-consumption-2024-08-01).
