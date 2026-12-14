import copy
import unittest

from scripts.producer.events import canonical_bytes, generate_manifest
from scripts.producer.send_ledger import FakeStep, simulate_batches


def manifest(count=3):
    return generate_manifest(seed=7, count=count, base_time_utc="2026-11-17T00:00:00Z",
                             producer_run_id="11111111-1111-4111-8111-111111111111")


class SendLedgerTests(unittest.TestCase):
    def test_complete_acknowledgements_preserve_original_ids_hashes(self):
        source = manifest()
        before = canonical_bytes(source)
        ledger = simulate_batches(source, [FakeStep(("acknowledged",) * 2),
                                           FakeStep(("acknowledged",))], batch_size=2)
        self.assertEqual(ledger["mode"], "offline_fake_transport")
        self.assertEqual(ledger["summary"], {"acknowledged": 3, "failed": 0, "indeterminate": 0})
        self.assertEqual(canonical_bytes(source), before)
        self.assertEqual([(row["event_id"], row["sha256"]) for row in ledger["entries"]],
                         [(row["event"]["event_id"], row["sha256"]) for row in source["records"]])

    def test_partial_failure_only_definitely_not_sent_is_retried(self):
        source = manifest(4)
        ledger = simulate_batches(source, [
            FakeStep(("acknowledged", "not_sent", "rejected", "indeterminate")),
            FakeStep(("acknowledged",)),
        ], max_attempts=3)
        self.assertEqual(ledger["summary"], {"acknowledged": 2, "failed": 1, "indeterminate": 1})
        self.assertEqual(ledger["attempts"][1]["event_ids"], [source["records"][1]["event"]["event_id"]])
        self.assertEqual([entry["attempts"] for entry in ledger["entries"]], [1, 2, 1, 1])

    def test_response_lost_after_possible_send_is_not_retried(self):
        ledger = simulate_batches(manifest(), [FakeStep(raise_after_send=True),
                                               FakeStep(("acknowledged",) * 3)], max_attempts=3)
        self.assertEqual(ledger["summary"]["indeterminate"], 3)
        self.assertEqual(len(ledger["attempts"]), 1)
        self.assertTrue(all(entry["reason"] == "lost_response" for entry in ledger["entries"]))

    def test_malformed_partial_response_is_all_indeterminate(self):
        ledger = simulate_batches(manifest(), [FakeStep(("acknowledged",))], max_attempts=3)
        self.assertEqual(ledger["summary"], {"acknowledged": 0, "failed": 0, "indeterminate": 3})
        self.assertTrue(all(entry["reason"] == "malformed_response" for entry in ledger["entries"]))

    def test_deadline_stops_new_attempts_keeps_known_late_ack(self):
        ledger = simulate_batches(manifest(), [FakeStep(("acknowledged",), duration_seconds=2)],
                                  batch_size=1, deadline_seconds=1)
        self.assertEqual(ledger["summary"], {"acknowledged": 1, "failed": 2, "indeterminate": 0})
        self.assertTrue(ledger["attempts"][0]["completed_after_deadline"])
        self.assertEqual([entry["attempts"] for entry in ledger["entries"]], [1, 0, 0])
        self.assertEqual(ledger["entries"][1]["reason"], "deadline_before_attempt")

    def test_deadline_stops_known_not_sent_retry(self):
        ledger = simulate_batches(manifest(1), [FakeStep(("not_sent",), duration_seconds=1),
                                                FakeStep(("acknowledged",))],
                                  deadline_seconds=1, max_attempts=3)
        self.assertEqual(ledger["summary"]["failed"], 1)
        self.assertEqual(ledger["entries"][0]["attempts"], 1)
        self.assertEqual(ledger["entries"][0]["reason"], "deadline_before_attempt")

    def test_retry_limit_and_no_script_do_not_claim_acknowledgement(self):
        ledger = simulate_batches(manifest(1), [FakeStep(("not_sent",))] * 3, max_attempts=3)
        self.assertEqual(ledger["entries"][0]["reason"], "not_sent_attempt_limit")
        self.assertEqual(ledger["entries"][0]["attempts"], 3)
        empty = simulate_batches(manifest(), [])
        self.assertEqual(empty["summary"]["failed"], 3)
        self.assertTrue(all(entry["attempts"] == 0 for entry in empty["entries"]))

    def test_invalid_bounds_scripts_and_tampered_manifest_rejected(self):
        for kwargs in ({"batch_size": True}, {"batch_size": 101}, {"max_attempts": 4},
                       {"deadline_seconds": 0}, {"deadline_seconds": float("nan")},
                       {"deadline_seconds": float("inf")}, {"deadline_seconds": 301},
                       {"deadline_seconds": 10**1000}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_batches(manifest(), [], **kwargs)
        for steps in ([FakeStep(("unknown",))], [FakeStep(duration_seconds=-1)],
                      [FakeStep(("acknowledged",), raise_after_send=True)], [object()],
                      [FakeStep()] * 3001):
            with self.subTest(steps=steps[:1]), self.assertRaises(ValueError):
                simulate_batches(manifest(), steps)
        tampered = copy.deepcopy(manifest())
        tampered["records"][0]["event"]["quantity"] = 99
        with self.assertRaises(ValueError):
            simulate_batches(tampered, [])


if __name__ == "__main__":
    unittest.main()
