"""Offline reconciliation of already-decoded Capture envelope Body bytes."""

from collections import Counter
import json

from .events import MAX_BODY_BYTES, payload_hash, replay_manifest, validate_event


def _strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reconcile_envelopes(manifest, envelopes):
    expected = {event["event_id"]: payload_hash(event)
                for event in replay_manifest(manifest)}
    seen = Counter()
    mismatches, unexpected = set(), set()
    malformed, wrong_run, raw_rows = 0, 0, 0
    for envelope in envelopes:
        raw_rows += 1
        if raw_rows > 10000:
            raise ValueError("offline reconciliation exceeds 10000-row bound")
        try:
            body = envelope["Body"]
            if not isinstance(body, bytes) or len(body) > MAX_BODY_BYTES:
                raise ValueError("invalid Body bytes")
            event = json.loads(body.decode("utf-8"), object_pairs_hook=_strict_object)
            validate_event(event)
        except (KeyError, TypeError, ValueError, UnicodeError):
            malformed += 1
            continue
        if event["producer_run_id"] != manifest["producer_run_id"]:
            wrong_run += 1
            continue
        event_id = event["event_id"]
        seen[event_id] += 1
        if event_id not in expected:
            unexpected.add(event_id)
        elif payload_hash(event) != expected[event_id]:
            mismatches.add(event_id)
    missing = sorted(set(expected) - set(seen))
    duplicates = {event_id: count for event_id, count in sorted(seen.items()) if count > 1}
    return {
        "status": "matched" if not (missing or duplicates or mismatches or unexpected
                                     or malformed or wrong_run) else "mismatch",
        "raw_rows": raw_rows, "unique_target_run_ids": len(seen),
        "missing_event_ids": missing, "duplicate_event_ids": duplicates,
        "unexpected_event_ids": sorted(unexpected),
        "hash_mismatch_event_ids": sorted(mismatches),
        "malformed_rows": malformed, "other_run_rows": wrong_run,
    }
