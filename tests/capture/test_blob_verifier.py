from datetime import datetime, timezone
from io import BytesIO
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from fastavro import writer

from scripts.producer.events import canonical_bytes, generate_manifest
from scripts.producer.transport import Connection
from scripts.producer.verify_capture import verify_capture


IDENTITY = "11111111-1111-4111-8111-111111111111"
CONNECTION = Connection("generic-events.servicebus.windows.net", "sales", "managed-identity",
                        IDENTITY, expected_principal_id=IDENTITY)
PREFIX = "generic-events/sales/"


def manifest():
    return generate_manifest(seed=7, count=1, base_time_utc="2026-11-17T00:00:00Z",
                             producer_run_id=IDENTITY)


def fixture():
    buffer = BytesIO()
    writer(buffer, {"type": "record", "name": "Synthetic", "fields": [
        {"name": "Body", "type": ["null", "bytes"]}]},
        [{"Body": canonical_bytes(manifest()["records"][0]["event"])}])
    return buffer.getvalue()


def blob(name, raw, hour=0):
    return SimpleNamespace(name=PREFIX + name + ".avro", size=len(raw), etag='"synthetic-etag"',
                           last_modified=datetime(2026, 11, 17, hour, 0, 1, tzinfo=timezone.utc))


class FakeContainer:
    def __init__(self, pages, data):
        self.pages, self.data = pages, data
        self.downloaded, self.listed = [], []

    def list_blobs(self, **kwargs):
        self.listed.append(kwargs)
        return SimpleNamespace(by_page=lambda: iter(self.pages))

    def get_blob_client(self, name):
        def download(**kwargs):
            self.downloaded.append((name, kwargs))
            return SimpleNamespace(chunks=lambda: iter([self.data[name]]))
        return SimpleNamespace(download_blob=download)

    def close(self):
        pass


class BlobVerifierTests(unittest.TestCase):
    def verify(self, client, **kwargs):
        options = dict(account="genericcapture", connection=CONNECTION, prefix=PREFIX,
                       window_start_utc="2026-11-17T00:00:00Z", window_end_utc="2026-11-17T00:10:00Z",
                       live_read_enabled=True, max_polls=1, sleep=lambda _: None,
                       client_factory=lambda *_: (client, Mock()))
        options.update(kwargs)
        return verify_capture(manifest(), **options)

    def test_dryrun_never_constructs_blob_client(self):
        factory = Mock(side_effect=AssertionError("must not construct client"))
        result = self.verify(None, live_read_enabled=False, client_factory=factory)
        self.assertEqual(result["mode"], "dry_run_read")
        factory.assert_not_called()

    def test_pagination_filtering_etag_and_actual_avro_reconciliation(self):
        raw = fixture()
        excluded, included = blob("outside-window", raw, hour=1), blob("in-window", raw)
        directory = SimpleNamespace(name=PREFIX + "0/2026/11/17/", size=0)
        client = FakeContainer([[directory, excluded], [included]], {included.name: raw})
        result = self.verify(client)
        self.assertEqual(result["status"], "matched")
        self.assertEqual(len(client.downloaded), 1)
        self.assertEqual(client.downloaded[0][0], included.name)
        self.assertEqual(client.downloaded[0][1]["etag"], included.etag)
        self.assertEqual(client.listed[0]["name_starts_with"], PREFIX)

    def test_bounded_polling_finds_later_capture_without_sending_events(self):
        raw = fixture()
        item = blob("later", raw)
        client = FakeContainer([[item]], {item.name: raw})
        original = client.list_blobs
        client.list_blobs = Mock(side_effect=[SimpleNamespace(by_page=lambda: iter([[]])),
                                             original(name_starts_with=PREFIX)])
        result = self.verify(client, max_polls=2)
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["polls"], 2)

    def test_permission_errors_distinct_from_missing_and_malformed(self):
        missing = self.verify(FakeContainer([[]], {}))
        self.assertEqual(missing["status"], "missing_capture")
        error = RuntimeError("private SDK detail")
        error.status_code = 403
        denied = Mock()
        denied.list_blobs.side_effect = error
        self.assertEqual(self.verify(denied)["status"], "permission_error")
        bad = blob("malformed", b"not-avro")
        self.assertEqual(self.verify(FakeContainer([[bad]], {bad.name: b"not-avro"}))["status"],
                         "malformed_capture")

    def test_file_scan_and_page_limits_fail_closed(self):
        raw = fixture()
        files = [blob(str(index), raw) for index in range(2)]
        client = FakeContainer([files], {})
        self.assertEqual(self.verify(client, max_files=1)["status"], "bounded_limit")
        self.assertEqual(client.downloaded, [])
        client = FakeContainer([[]] * 17, {})
        self.assertEqual(self.verify(client)["status"], "bounded_limit")

    def test_deadline_stops_polling_and_missing_is_not_success(self):
        ticks = iter((0, 0, 0, 2, 2, 2, 2))
        client = FakeContainer([[]], {})
        result = self.verify(client, deadline_seconds=1, max_polls=3,
                             clock=lambda: next(ticks))
        self.assertEqual(result["status"], "missing_capture")
        self.assertEqual(result["polls"], 1)

    def test_oversize_or_changed_body_stops_before_decode(self):
        raw = fixture()
        item = blob("changed", raw)
        client = FakeContainer([[item]], {item.name: raw + b"extra"})
        self.assertEqual(self.verify(client)["status"], "bounded_limit")

    def test_exact_scope_and_small_utc_window_required(self):
        for kwargs in ({"container": "lab-state"}, {"prefix": "different/sales/"},
                       {"window_end_utc": "2026-11-18T00:00:00Z"}, {"max_polls": 11},
                       {"account": "https://unexpected.example"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.verify(None, **kwargs)


if __name__ == "__main__":
    unittest.main()
