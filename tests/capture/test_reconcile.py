import copy
import json
from pathlib import Path
import unittest

from scripts.producer.events import canonical_bytes, generate_manifest
from scripts.producer.reconcile import reconcile_envelopes


RUN_ID = "11111111-1111-4111-8111-111111111111"


def manifest():
    return generate_manifest(seed=7, count=3, base_time_utc="2026-11-17T00:00:00Z",
                             producer_run_id=RUN_ID)


def envelopes(batch):
    return [{"Body": canonical_bytes(record["event"])} for record in batch["records"]]


class ReconciliationTests(unittest.TestCase):
    def test_all_match_independent_reordered_json(self):
        batch = manifest()
        rows = [{"Body": json.dumps(record["event"], indent=2).encode()}
                for record in reversed(batch["records"])]
        result = reconcile_envelopes(batch, rows)
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["raw_rows"], 3)
        self.assertEqual(result["unique_target_run_ids"], 3)

    def test_missing_and_duplicate_accounting(self):
        batch = manifest()
        rows = envelopes(batch)
        result = reconcile_envelopes(batch, [rows[0], rows[0], rows[1]])
        self.assertEqual(result["status"], "mismatch")
        self.assertEqual(result["missing_event_ids"], [batch["records"][2]["event"]["event_id"]])
        self.assertEqual(result["duplicate_event_ids"], {batch["records"][0]["event"]["event_id"]: 2})

    def test_valid_payload_hash_mismatch(self):
        batch = manifest()
        altered = copy.deepcopy(batch)
        altered["records"][0]["event"]["quantity"] = 99
        result = reconcile_envelopes(batch, envelopes(altered))
        self.assertEqual(result["hash_mismatch_event_ids"], [batch["records"][0]["event"]["event_id"]])
        self.assertEqual(result["status"], "mismatch")

    def test_unexpected_and_other_run_separate(self):
        batch = manifest()
        extra = copy.deepcopy(batch["records"][0]["event"])
        extra["event_id"] = "33333333-3333-4333-8333-333333333333"
        other = dict(extra, producer_run_id="22222222-2222-4222-8222-222222222222")
        result = reconcile_envelopes(batch, envelopes(batch) + [
            {"Body": canonical_bytes(extra)}, {"Body": canonical_bytes(other)}])
        self.assertEqual(result["unexpected_event_ids"], [extra["event_id"]])
        self.assertEqual(result["other_run_rows"], 1)
        self.assertEqual(result["raw_rows"], 5)

    def test_malformed_json_types_utf8_and_duplicate_keys(self):
        rows = [{}, None, {"Body": "text"}, {"Body": b"\xff"},
                {"Body": b"[]"}, {"Body": b'{"quantity":1,"quantity":2}'},
                {"Body": b"x" * 4097}]
        result = reconcile_envelopes(manifest(), rows)
        self.assertEqual(result["malformed_rows"], 7)
        self.assertEqual(result["status"], "mismatch")

    def test_empty_input_not_success(self):
        result = reconcile_envelopes(manifest(), [])
        self.assertEqual(len(result["missing_event_ids"]), 3)
        self.assertEqual(result["status"], "mismatch")

    def test_total_rows_bounded(self):
        with self.assertRaises(ValueError):
            reconcile_envelopes(manifest(), ({} for _ in range(10001)))

    def test_invalid_and_duplicate_fixtures(self):
        root = Path(__file__).resolve().parents[2] / "data/fixtures/phase-02"
        invalid = json.loads((root / "invalid-events.json").read_text())
        result = reconcile_envelopes(manifest(), [{"Body": canonical_bytes(row)} for row in invalid])
        self.assertEqual(result["malformed_rows"], len(invalid))
        duplicates = json.loads((root / "duplicate-events.json").read_text())
        result = reconcile_envelopes(manifest(), [{"Body": canonical_bytes(row)} for row in duplicates])
        self.assertEqual(result["raw_rows"], 4)
        self.assertEqual(sum(result["duplicate_event_ids"].values()), 2)


if __name__ == "__main__":
    unittest.main()
