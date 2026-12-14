import json
import base64
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from scripts.producer.events import canonical_bytes, generate_manifest
from scripts.producer.send import read_journal, send_manifest
from scripts.producer.transport import Connection, PrincipalCheckedCredential, create_sdk_client, sdk_event


IDENTITY = "11111111-1111-4111-8111-111111111111"
CONNECTION = Connection("generic-events.servicebus.windows.net", "sales", "managed-identity", IDENTITY,
                        expected_principal_id=IDENTITY)


def manifest(count=3):
    return generate_manifest(seed=7, count=count, base_time_utc="2026-11-17T00:00:00Z",
                             producer_run_id=IDENTITY)


class Batch:
    def __init__(self):
        self.events = []

    def add(self, event):
        self.events.append(event)


class FakeSdk:
    def __init__(self, fail_at=None, prepare_failure=False):
        self.sent, self.closed = [], False
        self.fail_at, self.prepare_failure = fail_at, prepare_failure

    def create_batch(self):
        if self.prepare_failure:
            raise RuntimeError("private details must never be journaled")
        return Batch()

    def send_batch(self, batch, *, timeout):
        self.sent.append(batch.events)
        if len(self.sent) == self.fail_at:
            raise TimeoutError("possible send accepted before response loss")

    def close(self):
        self.closed = True


class SdkSendTests(unittest.TestCase):
    def test_dry_run_never_constructs_sdk_credentials_or_journal(self):
        factory = Mock(side_effect=AssertionError("SDK must not be constructed"))
        result = send_manifest(manifest(), client_factory=factory)
        self.assertEqual(result["mode"], "dry_run")
        factory.assert_not_called()
        result = subprocess.run([sys.executable, "-m", "scripts.producer", "send",
                                 "data/fixtures/phase-02/baseline-manifest.json"],
                                capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["mode"], "dry_run")

    def test_acknowledged_batch_then_uncertain_batch_no_resend(self):
        source, sdk, credential = manifest(5), FakeSdk(fail_at=2), Mock()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "journal.jsonl"
            result = send_manifest(source, live_enabled=True, connection=CONNECTION,
                                   journal_path=path, batch_size=2,
                                   client_factory=lambda *_: (sdk, credential),
                                   event_factory=lambda event, body: body)
            self.assertEqual([row["status"] for row in result["entries"]],
                             ["acknowledged", "acknowledged", "indeterminate", "indeterminate", "failed"])
            self.assertEqual(sdk.sent, [[canonical_bytes(row["event"]) for row in source["records"][:2]],
                                       [canonical_bytes(row["event"]) for row in source["records"][2:4]]])
            self.assertEqual(read_journal(path)["entries"], result["entries"])
            with self.assertRaises(FileExistsError):
                send_manifest(source, live_enabled=True, connection=CONNECTION, journal_path=path,
                              client_factory=Mock(side_effect=AssertionError("no repeat send")))
            self.assertTrue(sdk.closed)
            credential.close.assert_called_once()

    def test_started_fsynced_before_transport_and_crash_recovery(self):
        sdk = FakeSdk()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "journal.jsonl"
            def observe(batch, *, timeout):
                current = read_journal(path)
                self.assertEqual(current["entries"][0]["status"], "indeterminate")
                self.assertEqual(current["entries"][0]["reason"], "started_without_completion")
                raise KeyboardInterrupt()
            sdk.send_batch = observe
            with self.assertRaises(KeyboardInterrupt):
                send_manifest(manifest(1), live_enabled=True, connection=CONNECTION,
                              journal_path=path, client_factory=lambda *_: (sdk, Mock()),
                              event_factory=lambda *_: object())
            lines = path.read_bytes().splitlines()
            # Model process termination after the durable started record and
            # a partial completion write; never classify it as safely not-sent.
            path.write_bytes(b"\n".join(lines[:2]) + b'\n{"kind":')
            recovered = read_journal(path)
            self.assertTrue(recovered["truncated_final_record"])
            self.assertEqual(recovered["entries"][0]["status"], "indeterminate")

    def test_preparation_failure_definitely_unsent_no_transport_retry(self):
        sdk = FakeSdk(prepare_failure=True)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "journal.jsonl"
            result = send_manifest(manifest(), live_enabled=True, connection=CONNECTION,
                                   journal_path=path, client_factory=lambda *_: (sdk, Mock()))
            self.assertEqual(sdk.sent, [])
            self.assertTrue(all(row["status"] == "failed" for row in result["entries"]))
            self.assertNotIn(b"private details", path.read_bytes())

    def test_expiry_prevents_dispatch_after_batch_preparation(self):
        sdk = FakeSdk()
        ticks = iter((0, 0, 0, 2))
        with tempfile.TemporaryDirectory() as directory:
            result = send_manifest(manifest(), live_enabled=True, connection=CONNECTION,
                                   journal_path=Path(directory) / "journal", deadline_seconds=1,
                                   client_factory=lambda *_: (sdk, Mock()),
                                   event_factory=lambda *_: object(), clock=lambda: next(ticks))
        self.assertEqual(sdk.sent, [])
        self.assertTrue(all(row["status"] == "failed" for row in result["entries"]))

    def test_journal_failure_before_started_prevents_dispatch(self):
        sdk = FakeSdk()
        with tempfile.TemporaryDirectory() as directory:
            with patch("scripts.producer.send.os.fsync", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    send_manifest(manifest(), live_enabled=True, connection=CONNECTION,
                                  journal_path=Path(directory) / "journal",
                                  client_factory=lambda *_: (sdk, Mock()))
        self.assertEqual(sdk.sent, [])

    def test_explicit_identity_modes_and_sdk_retry_controls(self):
        with patch("azure.identity.ManagedIdentityCredential") as managed, \
                patch("azure.identity.AzureCliCredential") as cli, \
                patch("azure.eventhub.EventHubProducerClient") as producer:
            create_sdk_client(CONNECTION, 10)
            self.assertEqual(managed.call_args.kwargs["client_id"], IDENTITY)
            cli.assert_not_called()
            self.assertEqual(producer.call_args.kwargs["retry_total"], 0)
            self.assertFalse(producer.call_args.kwargs["buffered_mode"])
            connection = Connection(CONNECTION.namespace, "sales", "azure-cli",
                                    tenant_id=IDENTITY, subscription_id=IDENTITY,
                                    expected_principal_id=IDENTITY)
            create_sdk_client(connection, 10)
            self.assertEqual(cli.call_args.kwargs["subscription"], IDENTITY)
        with self.assertRaises(ValueError):
            Connection(CONNECTION.namespace, "sales", "default").validate()
        with self.assertRaises(ValueError):
            Connection(CONNECTION.namespace, "sales", "managed-identity").validate()

    def test_selected_principal_guard_rejects_cli_identity_mismatch(self):
        raw = Mock()
        payload = base64.urlsafe_b64encode(json.dumps({"oid": IDENTITY}).encode()).decode().rstrip("=")
        raw.get_token.return_value.token = "header." + payload + ".signature"
        checked = PrincipalCheckedCredential(raw, CONNECTION)
        self.assertIs(checked.get_token("scope"), raw.get_token.return_value)
        empty_claims = base64.urlsafe_b64encode(json.dumps({}).encode()).decode().rstrip("=")
        raw.get_token.return_value.token = ".".join(("header", empty_claims, "signature"))
        with self.assertRaises(ValueError):
            checked.get_token("scope")

    def test_real_eventdata_body_preserves_manifest_canonical_bytes(self):
        event = manifest(1)["records"][0]["event"]
        encoded = canonical_bytes(event)
        result = sdk_event(event, encoded)
        self.assertEqual(b"".join(result.body), encoded)
        self.assertEqual(result.properties["event_id"], event["event_id"])

    def test_bounds_fail_before_any_sdk_calls(self):
        for kwargs in ({"max_events": 2}, {"batch_size": 101}, {"deadline_seconds": 0},
                       {"live_enabled": "true"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                send_manifest(manifest(), **kwargs)


if __name__ == "__main__":
    unittest.main()
