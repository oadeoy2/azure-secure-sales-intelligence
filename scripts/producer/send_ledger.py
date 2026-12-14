"""Scripted offline transport simulation, not an Azure sending adapter.

Time is virtual and all outcomes are supplied by the test scenario. No network,
credential, callback, sleep or real sending operation exists in this module.
"""

from collections import Counter
from dataclasses import dataclass
import hashlib
import math

from .events import canonical_bytes, payload_hash, replay_manifest


OUTCOMES = {"acknowledged", "not_sent", "rejected", "indeterminate"}


@dataclass(frozen=True)
class FakeStep:
    """One fake batch response; duration consumes virtual deadline time.

    raise_after_send models loss of the entire response after possible send.
    In that case every item is indeterminate, never automatically retryable.
    """

    outcomes: tuple = ()
    duration_seconds: float = 0
    raise_after_send: bool = False


def _bounded_number(value, minimum, maximum, name):
    if (type(value) not in (int, float) or not minimum <= value <= maximum
            or not math.isfinite(value)):
        raise ValueError(f"invalid {name}")


def simulate_batches(manifest, steps, *, batch_size=100, max_attempts=1,
                     deadline_seconds=60):
    """Return a ledger for a bounded fake scenario over the original manifest.

    Only not_sent results prove retry safety in this model. Rejected is a
    definitive failure; indeterminate could have been accepted and is terminal.
    No returned acknowledgement proves delivery to Capture or exactly-once.
    """
    if type(batch_size) is not int or not 1 <= batch_size <= 100:
        raise ValueError("batch_size must be between 1 and 100")
    if type(max_attempts) is not int or not 1 <= max_attempts <= 3:
        raise ValueError("max_attempts must be between 1 and 3")
    _bounded_number(deadline_seconds, 0.001, 300, "deadline_seconds")
    if not isinstance(steps, (list, tuple)) or len(steps) > 3000:
        raise ValueError("steps must be a bounded list or tuple")
    for step in steps:
        if type(step) is not FakeStep or type(step.raise_after_send) is not bool:
            raise ValueError("steps must be FakeStep values")
        _bounded_number(step.duration_seconds, 0, 300, "virtual duration")
        if not isinstance(step.outcomes, tuple) or len(step.outcomes) > batch_size:
            raise ValueError("outcomes must be a bounded tuple")
        if any(type(value) is not str or value not in OUTCOMES for value in step.outcomes):
            raise ValueError("invalid scripted outcome")
        if step.raise_after_send and step.outcomes:
            raise ValueError("lost response cannot also supply known outcomes")
    events = replay_manifest(manifest)
    entries = [{"event_id": event["event_id"], "sha256": payload_hash(event),
                "status": "failed", "attempts": 0, "reason": "not_attempted"}
               for event in events]
    pending = list(range(len(events)))
    attempts, elapsed, step_index = [], 0.0, 0
    while pending:
        if elapsed >= deadline_seconds:
            for index in pending:
                entries[index]["reason"] = "deadline_before_attempt"
            break
        if step_index >= len(steps):
            for index in pending:
                entries[index]["reason"] = "fake_script_exhausted"
            break
        batch, pending = pending[:batch_size], pending[batch_size:]
        step = steps[step_index]
        step_index += 1
        start = elapsed
        elapsed += step.duration_seconds
        # A missing/mis-sized response cannot establish any event's result.
        if step.raise_after_send or len(step.outcomes) != len(batch):
            outcomes = ("indeterminate",) * len(batch)
            response = "lost_response" if step.raise_after_send else "malformed_response"
        else:
            outcomes, response = step.outcomes, "scripted_response"
        attempts.append({"attempt": step_index, "virtual_start_seconds": start,
                         "virtual_end_seconds": elapsed,
                         "completed_after_deadline": elapsed > deadline_seconds,
                         "response": response,
                         "event_ids": [entries[index]["event_id"] for index in batch],
                         "outcomes": list(outcomes)})
        for index, outcome in zip(batch, outcomes):
            entry = entries[index]
            entry["attempts"] += 1
            if outcome == "acknowledged":
                entry.update(status="acknowledged", reason="fake_acknowledgement")
            elif outcome == "indeterminate":
                entry.update(status="indeterminate", reason=response if response != "scripted_response"
                             else "unknown_after_possible_send")
            elif outcome == "rejected":
                entry.update(status="failed", reason="definitive_rejection")
            elif entry["attempts"] >= max_attempts:
                entry.update(status="failed", reason="not_sent_attempt_limit")
            else:
                entry.update(status="failed", reason="definitely_not_sent")
                pending.append(index)
    counts = Counter(entry["status"] for entry in entries)
    return {"ledger_version": "1", "mode": "offline_fake_transport",
            "producer_run_id": manifest["producer_run_id"],
            "manifest_sha256": hashlib.sha256(canonical_bytes(manifest)).hexdigest(),
            "deadline_seconds": deadline_seconds, "virtual_elapsed_seconds": elapsed,
            "batch_size": batch_size, "max_attempts": max_attempts,
            "summary": {state: counts[state] for state in
                        ("acknowledged", "failed", "indeterminate")},
            "entries": entries, "attempts": attempts}
