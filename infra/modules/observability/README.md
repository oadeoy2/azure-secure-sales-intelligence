# Observability foundation

Creates one pay-as-you-go Log Analytics workspace. Sentinel onboarding and subscription diagnostic settings are separate Security-owned resources. No application logs, alerts, workbooks or paid data connectors are enabled here.

Workspace access requires workspace RBAC; resource ownership alone does not grant log visibility. Local shared-key authentication is disabled. The approved lab uses public service endpoints with Entra authorization. This module does not claim private network isolation.

Retention defaults to 30 days with an allowed 30-90 day lab range. Review effective table and Sentinel retention separately before deployment. The explicit daily quota is a visibility tradeoff, not a guaranteed cost ceiling. Avoid commitment tiers for this bounded experiment. Review actual usage and finalized charges, including any retained data, after the session.

`workspace_id` is the ARM ID. `workspace_customer_id` is the query GUID. Neither shared keys nor connection strings are exported. Provider-managed state can still contain sensitive computed attributes and requires the same protection as credentials.
