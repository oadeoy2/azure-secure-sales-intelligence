import copy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from uuid import UUID, uuid5

from scripts.producer.events import (
    canonical_bytes, generate_manifest, replay_manifest, validate_event,
)


ROOT = Path(__file__).resolve().parents[2]
RUN_ID = "11111111-1111-4111-8111-111111111111"


def sample(count=3):
    return generate_manifest(seed=7, count=count, base_time_utc="2026-11-17T00:00:00Z",
                             producer_run_id=RUN_ID)


class EventTests(unittest.TestCase):
    def test_determinism_and_independent_expected_id_hash(self):
        manifest = sample()
        self.assertEqual(manifest, sample())
        event = manifest["records"][0]["event"]
        self.assertEqual(event["event_id"], str(uuid5(UUID(RUN_ID), "7:0")))
        encoded = json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
        self.assertEqual(manifest["records"][0]["sha256"], hashlib.sha256(encoded).hexdigest())
        self.assertEqual(manifest["records"][2]["event"]["event_time_utc"], "2026-11-17T00:00:02Z")

    def test_new_run_changes_ids(self):
        other = generate_manifest(seed=7, count=3, base_time_utc="2026-11-17T00:00:00Z",
                                  producer_run_id="22222222-2222-4222-8222-222222222222")
        self.assertNotEqual(sample()["records"][0]["event"]["event_id"],
                            other["records"][0]["event"]["event_id"])

    def test_generation_bounds(self):
        for count in (0, 1001, True, 1.5):
            with self.subTest(count=count), self.assertRaises(ValueError):
                sample(count)
        for seed in (-1, 2**32, True):
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                generate_manifest(seed=seed, count=1, base_time_utc="2026-11-17T00:00:00Z",
                                  producer_run_id=RUN_ID)

    def test_invalid_utc(self):
        event = sample()["records"][0]["event"]
        for value in ("2026-11-17T00:00:00", "2026-11-17T00:00:00+00:00",
                      "2026-02-30T00:00:00Z", "2026-11-17T00:00:00.123Z"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_event(dict(event, event_time_utc=value))

    def test_invalid_money_and_valid_edges(self):
        event = sample()["records"][0]["event"]
        for value in (1.23, 1, "-1.00", "1.2", "01.00", "1e2", "NaN", "1000000000.00"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_event(dict(event, unit_price_usd=value))
        for value in ("0.00", "999999999.99"):
            validate_event(dict(event, unit_price_usd=value))

    def test_strict_fields_enums_uuid_quantity(self):
        event = sample()["records"][0]["event"]
        mutations = ({"extra": "field"}, {"quantity": True}, {"quantity": 0},
                     {"order_status": "cancelled"}, {"event_id": "invalid"},
                     {"store_id": "real-store"}, {"schema_version": 1})
        for mutation in mutations:
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                validate_event(dict(event, **mutation))

    def test_replay_preserves_bytes_and_does_not_alias(self):
        manifest = sample()
        before = canonical_bytes(manifest)
        events = replay_manifest(json.loads(before))
        self.assertEqual(events, [record["event"] for record in manifest["records"]])
        events[0]["quantity"] = 99
        self.assertEqual(canonical_bytes(manifest), before)

    def test_replay_rejects_tampering_count_run_and_duplicates(self):
        variants = []
        altered = sample()
        altered["records"][0]["event"]["quantity"] = 99
        variants.append(altered)
        altered = sample()
        altered["count"] = 2
        variants.append(altered)
        altered = sample()
        altered["producer_run_id"] = "22222222-2222-4222-8222-222222222222"
        variants.append(altered)
        altered = sample()
        altered["records"][1] = copy.deepcopy(altered["records"][0])
        variants.append(altered)
        for variant in variants:
            with self.subTest(variant=variant), self.assertRaises(ValueError):
                replay_manifest(variant)

    def test_schema_profile_matches_valid_and_invalid_money(self):
        schema = json.loads((ROOT / "data/contracts/sales-event.schema.json").read_text())
        event = sample()["records"][0]["event"]
        self.assertEqual(set(schema["required"]), set(event))
        self.assertFalse(schema["additionalProperties"])
        for field, definition in schema["properties"].items():
            if "pattern" in definition:
                self.assertIsNotNone(re.fullmatch(definition["pattern"], event[field]), field)
            if "enum" in definition:
                self.assertIn(event[field], definition["enum"])
        money = schema["properties"]["unit_price_usd"]["pattern"]
        self.assertIsNone(re.fullmatch(money, "1x00"))

    def test_saved_fixture_has_independent_expected_payload(self):
        manifest = json.loads((ROOT / "data/fixtures/phase-02/baseline-manifest.json").read_text())
        self.assertEqual(manifest, sample())
        first = replay_manifest(manifest)[0]
        # Independently calculated from SHA-256(b"7:0"): cents modulo
        # 100000 is 54647; byte 8 modulo 5 plus one is 4.
        self.assertEqual(first["unit_price_usd"], "546.47")
        self.assertEqual(first["quantity"], 4)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "scripts.producer", *args],
                              cwd=ROOT, capture_output=True, check=False)

    def test_generate_and_replay_cli_same_bytes(self):
        generated = self.run_cli("generate", "--seed", "7", "--count", "3",
                                 "--base-time-utc", "2026-11-17T00:00:00Z", "--run-id", RUN_ID)
        replayed = self.run_cli("replay", "data/fixtures/phase-02/baseline-manifest.json")
        self.assertEqual(generated.returncode, 0, generated.stderr)
        self.assertEqual(replayed.returncode, 0, replayed.stderr)
        self.assertEqual(generated.stdout, replayed.stdout)

    def test_no_send_mode_and_bounded_input(self):
        self.assertEqual(self.run_cli("send").returncode, 2)
        failure = self.run_cli("generate", "--seed", "7", "--count", "1001",
                               "--base-time-utc", "2026-11-17T00:00:00Z", "--run-id", RUN_ID)
        self.assertEqual(failure.returncode, 2)
        self.assertEqual(failure.stdout, b"")


if __name__ == "__main__":
    unittest.main()
