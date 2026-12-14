"""Bounded, deterministic sales contract and replay manifest."""

from datetime import datetime, timedelta, timezone
import hashlib
import json
import re
from uuid import UUID, uuid5


MAX_EVENTS = 1000
MAX_BODY_BYTES = 4096
FIELDS = {
    "event_id", "event_time_utc", "channel", "store_id", "region",
    "product_category", "quantity", "unit_price_usd", "order_status",
    "schema_version", "producer_run_id",
}
REGIONS = ("north", "south", "east", "west")
CATEGORIES = ("books", "home", "outdoors")


def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8")


def payload_hash(event):
    return hashlib.sha256(canonical_bytes(event)).hexdigest()


def _uuid(value):
    if not isinstance(value, str) or str(UUID(value)) != value:
        raise ValueError("UUID must use canonical lowercase hyphenated form")
    return value


def _utc(value):
    if not isinstance(value, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("timestamp must be UTC seconds with Z suffix")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def validate_event(event):
    if not isinstance(event, dict) or set(event) != FIELDS:
        raise ValueError("event fields do not match version 1 contract")
    _uuid(event["event_id"])
    _uuid(event["producer_run_id"])
    _utc(event["event_time_utc"])
    for field, allowed in (
            ("channel", ("store", "ecommerce")), ("region", REGIONS),
            ("product_category", CATEGORIES),
            ("order_status", ("completed", "refunded"))):
        if event[field] not in allowed:
            raise ValueError(f"invalid {field}")
    if not isinstance(event["store_id"], str) or not re.fullmatch(
            r"synthetic-store-[0-9]{3}", event["store_id"]):
        raise ValueError("store_id must be synthetic")
    if type(event["quantity"]) is not int or not 1 <= event["quantity"] <= 100:
        raise ValueError("quantity must be an integer between 1 and 100")
    if not isinstance(event["unit_price_usd"], str) or not re.fullmatch(
            r"(?:0|[1-9][0-9]{0,8})\.[0-9]{2}", event["unit_price_usd"]):
        raise ValueError("price must be a nonnegative fixed two-decimal string")
    if event["schema_version"] != "1":
        raise ValueError("unsupported schema_version")
    if len(canonical_bytes(event)) > MAX_BODY_BYTES:
        raise ValueError("event body exceeds offline bound")
    return event


def generate_manifest(*, seed, count, base_time_utc, producer_run_id):
    if type(seed) is not int or not 0 <= seed <= 2**32 - 1:
        raise ValueError("seed must be an unsigned 32-bit integer")
    if type(count) is not int or not 1 <= count <= MAX_EVENTS:
        raise ValueError(f"count must be between 1 and {MAX_EVENTS}")
    _uuid(producer_run_id)
    base = _utc(base_time_utc)
    if base.year < 2000 or base.year > 2100:
        raise ValueError("generator base time must be between years 2000 and 2100")
    records = []
    for index in range(count):
        digest = hashlib.sha256(f"{seed}:{index}".encode("ascii")).digest()
        cents = int.from_bytes(digest[:4], "big") % 100000
        event = {
            "event_id": str(uuid5(UUID(producer_run_id), f"{seed}:{index}")),
            "event_time_utc": (base + timedelta(seconds=index)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "channel": ("store", "ecommerce")[digest[4] % 2],
            "store_id": f"synthetic-store-{digest[5] % 10:03d}",
            "region": REGIONS[digest[6] % len(REGIONS)],
            "product_category": CATEGORIES[digest[7] % len(CATEGORIES)],
            "quantity": digest[8] % 5 + 1,
            "unit_price_usd": f"{cents // 100}.{cents % 100:02d}",
            "order_status": "refunded" if digest[9] % 10 == 0 else "completed",
            "schema_version": "1",
            "producer_run_id": producer_run_id,
        }
        validate_event(event)
        records.append({"event": event, "sha256": payload_hash(event)})
    return {"manifest_version": "1", "mode": "offline", "seed": seed,
            "count": count, "base_time_utc": base_time_utc,
            "producer_run_id": producer_run_id, "records": records}


def replay_manifest(manifest):
    """Validate embedded original events; never regenerate IDs or payloads."""
    keys = {"manifest_version", "mode", "seed", "count", "base_time_utc",
            "producer_run_id", "records"}
    if not isinstance(manifest, dict) or set(manifest) != keys:
        raise ValueError("invalid manifest fields")
    if manifest["manifest_version"] != "1" or manifest["mode"] != "offline":
        raise ValueError("unsupported manifest version or mode")
    if type(manifest["seed"]) is not int or not 0 <= manifest["seed"] <= 2**32 - 1:
        raise ValueError("invalid manifest seed")
    _uuid(manifest["producer_run_id"])
    _utc(manifest["base_time_utc"])
    count = manifest["count"]
    if type(count) is not int or not 1 <= count <= MAX_EVENTS:
        raise ValueError("invalid manifest count")
    if not isinstance(manifest["records"], list) or len(manifest["records"]) != count:
        raise ValueError("manifest count mismatch")
    events, ids = [], set()
    for record in manifest["records"]:
        if not isinstance(record, dict) or set(record) != {"event", "sha256"}:
            raise ValueError("invalid manifest record")
        event = validate_event(record["event"])
        if event["producer_run_id"] != manifest["producer_run_id"]:
            raise ValueError("manifest run mismatch")
        if event["event_id"] in ids:
            raise ValueError("duplicate expected event_id")
        if record["sha256"] != payload_hash(event):
            raise ValueError("manifest payload hash mismatch")
        ids.add(event["event_id"])
        # Return independent values so callers cannot mutate the saved manifest.
        events.append(json.loads(canonical_bytes(event)))
    return events
