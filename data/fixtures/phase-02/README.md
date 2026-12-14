# Phase 2 offline fixtures

All files here are deliberately synthetic local JSON. None are Capture-produced Avro, customer data or evidence of an Azure run.

`baseline-manifest.json` contains seed 7, three events, UTC base time `2026-11-17T00:00:00Z` and the documented synthetic run UUID. `invalid-events.json` contains independently labeled-in-this-document invalid UTC, negative-price and zero-quantity rows. They are not accepted baseline producer output. `duplicate-events.json` contains the three baseline events plus a repeated first event; it must report a duplicate while retaining all four raw rows.

Offline profile: canonical money strings have two decimal places; no refund aggregation or KPI results are claimed. Regenerating the baseline requires explicit review of fixture and contract changes. Do not silently refresh expected fixtures to make a failing test pass.
