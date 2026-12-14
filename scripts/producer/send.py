"""Bounded sender with write-ahead acknowledgement journal; dry-run by default."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time

from .events import canonical_bytes, payload_hash, replay_manifest
from .send_ledger import _bounded_number
from .transport import create_sdk_client, sdk_event


def _utc_now():
    return datetime.now(timezone.utc).isoformat()


def _record(stream, value):
    stream.write(canonical_bytes(dict(value, recorded_at_utc=_utc_now())) + b"\n")
    stream.flush()
    os.fsync(stream.fileno())


def send_manifest(manifest, *, live_enabled=False, connection=None, journal_path=None,
                  batch_size=10, max_events=100, deadline_seconds=60,
                  client_factory=create_sdk_client, event_factory=sdk_event, clock=time.monotonic):
    """No send unless explicitly enabled. Existing journals always refuse reuse.

    A started record is fsynced before each SDK send. If completion is absent,
    recovery must treat the batch as indeterminate, never automatically resend.
    There are no application retries of possible sends, nor SDK retries.
    """
    if type(live_enabled) is not bool:
        raise ValueError("live_enabled must be boolean")
    if type(batch_size) is not int or not 1 <= batch_size <= 100:
        raise ValueError("batch_size must be 1..100")
    if type(max_events) is not int or not 1 <= max_events <= 1000:
        raise ValueError("max_events must be 1..1000")
    _bounded_number(deadline_seconds, 1, 300, "deadline_seconds")
    events = replay_manifest(manifest)
    if len(events) > max_events:
        raise ValueError("manifest exceeds explicitly bounded event count")
    binding = hashlib.sha256(canonical_bytes(manifest)).hexdigest()
    if not live_enabled:
        return {"mode": "dry_run", "manifest_sha256": binding, "event_count": len(events)}
    if connection is None or journal_path is None:
        raise ValueError("live operation requires connection and new journal path")
    connection.validate()
    deadline = clock() + deadline_seconds
    entries = [{"event_id": event["event_id"], "sha256": payload_hash(event),
                "status": "failed", "reason": "not_attempted"} for event in events]
    client = credential = None
    # Exclusive creation prevents concurrent/restarted use of the same journal.
    descriptor = os.open(Path(journal_path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as journal:
        _record(journal, {"kind": "session", "manifest_sha256": binding,
                          "producer_run_id": manifest["producer_run_id"], "entries": entries,
                          "max_events": max_events, "batch_size": batch_size,
                          "deadline_seconds": deadline_seconds})
        try:
            remaining = deadline - clock()
            if remaining <= 0:
                return {"mode": "live", "entries": entries}
            client, credential = client_factory(connection, remaining)
            for start in range(0, len(events), batch_size):
                selected = entries[start:start + batch_size]
                remaining = deadline - clock()
                if remaining <= 0:
                    break
                try:
                    batch = client.create_batch()
                    for event in events[start:start + batch_size]:
                        batch.add(event_factory(event, canonical_bytes(event)))
                except Exception:
                    for entry in selected:
                        entry["reason"] = "prepare_failed_definitely_not_sent"
                    _record(journal, {"kind": "not_sent", "entries": selected})
                    break
                remaining = deadline - clock()
                if remaining <= 0:
                    break
                _record(journal, {"kind": "started", "entries": selected})
                try:
                    client.send_batch(batch, timeout=remaining)
                except BaseException as error:
                    for entry in selected:
                        entry.update(status="indeterminate", reason="possible_send_no_ack")
                    _record(journal, {"kind": "completion", "entries": selected})
                    if not isinstance(error, Exception):
                        raise
                    break
                else:
                    for entry in selected:
                        entry.update(status="acknowledged", reason="sdk_unbuffered_ack")
                    _record(journal, {"kind": "completion", "entries": selected,
                                      "completed_after_deadline": clock() > deadline})
        except Exception:
            # No exception text, endpoints, tokens or SDK traces in the journal.
            _record(journal, {"kind": "session_error", "reason": "setup_or_journal_error"})
            raise
        finally:
            try:
                if client is not None:
                    client.close()
            finally:
                if credential is not None:
                    credential.close()
        _record(journal, {"kind": "finished", "entries": entries})
    return {"mode": "live", "manifest_sha256": binding, "entries": entries}


def read_journal(path):
    """Conservative crash recovery view only; no resend/resume feature."""
    with Path(path).open("rb") as source:
        raw = source.read(8 * 1024 * 1024 + 1)
    if len(raw) > 8 * 1024 * 1024:
        raise ValueError("journal exceeds bound")
    lines = raw.splitlines()
    if not lines:
        raise ValueError("empty journal")
    session = json.loads(lines[0])
    if session.get("kind") != "session":
        raise ValueError("missing journal session")
    entries = {entry["event_id"]: entry for entry in session["entries"]}
    truncated = False
    for index, line in enumerate(lines[1:], 1):
        try:
            record = json.loads(line)
        except ValueError:
            if index != len(lines) - 1:
                raise ValueError("corrupt journal") from None
            truncated = True
            break
        if record.get("kind") == "started":
            for item in record["entries"]:
                entries[item["event_id"]].update(status="indeterminate", reason="started_without_completion")
        elif record.get("kind") in ("completion", "not_sent", "finished"):
            for item in record["entries"]:
                entries[item["event_id"]] = item
    return {"manifest_sha256": session["manifest_sha256"], "entries": list(entries.values()),
            "truncated_final_record": truncated}
