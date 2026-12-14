from io import BytesIO
from pathlib import Path
import tempfile
import unittest

from fastavro import writer

from scripts.producer.avro_capture import reconcile_local_avro, _preflight, MAX_FILE_BYTES
from scripts.producer.events import canonical_bytes, generate_manifest


# Synthetic instances of Microsoft's documented Capture envelope:
# https://learn.microsoft.com/en-us/azure/event-hubs/explore-captured-avro-files
# Attribution: Microsoft Learn schema; these generated files are not cloud evidence.
SCHEMA = {"type": "record", "name": "EventData", "namespace": "Microsoft.ServiceBus.Messaging", "fields": [
    {"name": "SequenceNumber", "type": "long"}, {"name": "Offset", "type": "string"},
    {"name": "EnqueuedTimeUtc", "type": "string"},
    {"name": "SystemProperties", "type": {"type": "map", "values": ["long", "double", "string", "bytes"]}},
    {"name": "Properties", "type": {"type": "map", "values": ["long", "double", "string", "bytes"]}},
    {"name": "Body", "type": ["null", "bytes"]}]}


def manifest():
    return generate_manifest(seed=7, count=3, base_time_utc="2026-11-17T00:00:00Z",
                             producer_run_id="11111111-1111-4111-8111-111111111111")


def avro_bytes(events, codec="null"):
    data = [{"SequenceNumber": i, "Offset": str(i), "EnqueuedTimeUtc": "2026-11-17T00:00:00Z",
             "SystemProperties": {"sample-long": i, "sample-bytes": b"synthetic"},
             "Properties": {"sample-double": 1.5, "sample-string": "synthetic"},
             "Body": canonical_bytes(event) if event is not None else None}
            for i, event in enumerate(events)]
    buffer = BytesIO()
    writer(buffer, SCHEMA, data, codec=codec, sync_marker=b"synthetic-marker")
    return buffer.getvalue()


class LocalAvroTests(unittest.TestCase):
    def test_real_synthetic_avro_multiple_files_reconciles(self):
        source = manifest()
        events = [row["event"] for row in source["records"]]
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / "partition0.avro", Path(directory) / "partition1.avro"]
            paths[0].write_bytes(avro_bytes(events[:2]))
            paths[1].write_bytes(avro_bytes(events[2:]))
            result = reconcile_local_avro(source, paths)
        self.assertEqual(result["status"], "matched")
        self.assertEqual([row["rows"] for row in result["files"]], [2, 1])
        self.assertEqual(result["mode"], "local_avro_only")

    def test_duplicate_missing_and_invalid_body_not_hidden(self):
        source = manifest()
        first = source["records"][0]["event"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.avro"
            path.write_bytes(avro_bytes([first, first, dict(first, quantity=0)]))
            result = reconcile_local_avro(source, [path])
        self.assertEqual(result["status"], "mismatch")
        self.assertEqual(result["malformed_rows"], 1)
        self.assertEqual(len(result["missing_event_ids"]), 2)
        self.assertEqual(result["duplicate_event_ids"], {first["event_id"]: 2})

    def test_row_and_file_caps(self):
        events = [row["event"] for row in manifest()["records"]]
        raw = avro_bytes(events)
        with self.assertRaises(ValueError):
            _preflight(raw, 2)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "huge.avro"
            with path.open("wb") as stream:
                stream.truncate(MAX_FILE_BYTES + 1)
            with self.assertRaises(ValueError):
                reconcile_local_avro(manifest(), [path])
        with self.assertRaises(ValueError):
            reconcile_local_avro(manifest(), [])

    def test_compressed_corrupt_and_truncated_files_fail_closed(self):
        events = [row["event"] for row in manifest()["records"]]
        valid = avro_bytes(events)
        for raw in (b"not-avro", valid[:-1], avro_bytes(events, "deflate"),
                    valid[:-16] + b"invalid-sync-end"):
            with self.subTest(length=len(raw)), self.assertRaises(ValueError):
                _preflight(raw, 10000)

    def test_empty_archive_is_missing_data_not_success(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.avro"
            path.write_bytes(avro_bytes([]))
            result = reconcile_local_avro(manifest(), [path])
        self.assertEqual(result["raw_rows"], 0)
        self.assertEqual(result["status"], "mismatch")

    def test_documented_nullable_body_counts_null_as_malformed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "null-body.avro"
            path.write_bytes(avro_bytes([None]))
            result = reconcile_local_avro(manifest(), [path])
        self.assertEqual(result["malformed_rows"], 1)
        self.assertEqual(result["status"], "mismatch")


if __name__ == "__main__":
    unittest.main()
