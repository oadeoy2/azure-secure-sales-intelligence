"""Opt-in bounded READ-ONLY Capture listing/download; never writes to Azure."""

from datetime import datetime, timezone
from pathlib import Path
import re
import tempfile
import time

from .avro_capture import MAX_FILE_BYTES, MAX_TOTAL_BYTES, reconcile_local_avro
from .events import _utc, replay_manifest
from .send_ledger import _bounded_number
from .transport import create_checked_credential


class VerificationLimit(ValueError):
    pass


def create_blob_reader(account, container, connection, timeout):
    from azure.storage.blob import ContainerClient
    credential = create_checked_credential(connection, timeout)
    try:
        client = ContainerClient(
            account_url=f"https://{account}.blob.core.windows.net", container_name=container,
            credential=credential, retry_total=0, logging_enable=False,
            connection_timeout=min(timeout, 10), read_timeout=min(timeout, 10),
            max_single_get_size=1024 * 1024, max_chunk_get_size=1024 * 1024)
    except BaseException:
        credential.close()
        raise
    return client, credential


def verify_capture(manifest, *, account, connection, prefix, window_start_utc, window_end_utc,
                   container="bronze", live_read_enabled=False, max_files=16,
                   max_rows=10000, deadline_seconds=60, poll_seconds=5, max_polls=3,
                   client_factory=create_blob_reader, clock=time.monotonic, sleep=time.sleep):
    """Modification-window filtering is client-side after prefix-limited listing.

    SDK calls can overrun the cooperative deadline. A finite poll/page/scan and
    cumulative download budget bounds work independently of elapsed time.
    """
    replay_manifest(manifest)
    connection.validate()
    if type(live_read_enabled) is not bool:
        raise ValueError("explicit live-read flag must be boolean")
    if not re.fullmatch(r"[a-z0-9]{3,24}", account) or container != "bronze":
        raise ValueError("select exact storage account and Bronze container")
    required_prefix = connection.namespace.split(".")[0] + "/" + connection.hub + "/"
    if (not isinstance(prefix, str) or not prefix.startswith(required_prefix)
            or len(prefix) > 256 or not re.fullmatch(r"[A-Za-z0-9/_-]+", prefix)
            or "//" in prefix):
        raise ValueError("select exact namespace/hub Capture prefix")
    start, end = _utc(window_start_utc), _utc(window_end_utc)
    if not 0 < (end - start).total_seconds() <= 3600:
        raise ValueError("modification window must be positive and at most one hour")
    if type(max_files) is not int or not 1 <= max_files <= 32:
        raise ValueError("max_files must be 1..32")
    if type(max_rows) is not int or not 1 <= max_rows <= 10000:
        raise ValueError("max_rows must be 1..10000")
    if type(max_polls) is not int or not 1 <= max_polls <= 10:
        raise ValueError("max_polls must be 1..10")
    _bounded_number(deadline_seconds, 1, 300, "deadline")
    _bounded_number(poll_seconds, 1, 30, "poll interval")
    if not live_read_enabled:
        return {"mode": "dry_run_read", "event_count": manifest["count"]}
    from azure.core import MatchConditions
    deadline = clock() + deadline_seconds
    client = credential = None
    scanned = downloaded = polls = 0
    last = {"status": "missing_capture"}
    try:
        client, credential = client_factory(account, container, connection, deadline_seconds)
        for _ in range(max_polls):
            if clock() >= deadline:
                break
            polls += 1
            selected, names = [], set()
            pages = client.list_blobs(name_starts_with=prefix, results_per_page=max_files,
                                      timeout=max(1, int(deadline - clock()))).by_page()
            for page_number, page in enumerate(pages, 1):
                if page_number > 16:
                    raise VerificationLimit("page cap")
                for blob in page:
                    scanned += 1
                    if scanned > 256:
                        raise VerificationLimit("listing scan cap")
                    if clock() >= deadline:
                        break
                    if not blob.name.startswith(prefix) or blob.name in names:
                        raise ValueError("unexpected listing name")
                    names.add(blob.name)
                    # HNS directory markers and unrelated files are not Avro
                    # archives; count them toward the scan cap, then skip.
                    if not blob.name.endswith(".avro"):
                        continue
                    modified = blob.last_modified
                    if not isinstance(modified, datetime) or modified.utcoffset() is None:
                        raise ValueError("missing UTC modification metadata")
                    if not start <= modified <= end:
                        continue
                    if len(selected) >= max_files:
                        raise VerificationLimit("file cap")
                    if type(blob.size) is not int or not 0 <= blob.size <= MAX_FILE_BYTES:
                        raise VerificationLimit("file byte cap")
                    if not isinstance(blob.etag, str) or not blob.etag or blob.etag == "*":
                        raise ValueError("missing exact ETag")
                    selected.append(blob)
                if clock() >= deadline:
                    break
            if clock() >= deadline:
                break
            if selected:
                with tempfile.TemporaryDirectory(prefix="capture-verify-") as directory:
                    paths = []
                    for index, blob in enumerate(selected):
                        if clock() >= deadline:
                            break
                        download = client.get_blob_client(blob.name).download_blob(
                            etag=blob.etag, match_condition=MatchConditions.IfNotModified,
                            max_concurrency=1, timeout=max(1, int(deadline - clock())))
                        path = Path(directory) / f"{index}.avro"
                        size = 0
                        with path.open("xb") as output:
                            for chunk in download.chunks():
                                size += len(chunk)
                                downloaded += len(chunk)
                                if size > blob.size or downloaded > MAX_TOTAL_BYTES:
                                    raise VerificationLimit("download byte cap")
                                output.write(chunk)
                                if clock() >= deadline:
                                    raise TimeoutError("cooperative download deadline")
                        if size != blob.size:
                            raise ValueError("download length changed")
                        paths.append(path)
                    if len(paths) != len(selected):
                        break
                    try:
                        last = reconcile_local_avro(manifest, paths, max_rows=max_rows)
                    except Exception:
                        return {"mode": "capture_read", "status": "malformed_capture",
                                "polls": polls, "downloaded_bytes": downloaded}
                last["observed_at_utc"] = datetime.now(timezone.utc).isoformat()
                if last["status"] == "matched":
                    break
            if polls < max_polls and clock() < deadline:
                sleep(min(poll_seconds, max(0, deadline - clock())))
    except VerificationLimit:
        last = {"status": "bounded_limit"}
    except TimeoutError:
        last = {"status": "deadline_exceeded"}
    except Exception as error:
        last = {"status": "permission_error" if getattr(error, "status_code", None) in (401, 403)
                else "read_error"}
    finally:
        try:
            if client is not None:
                client.close()
        finally:
            if credential is not None:
                credential.close()
    if last["status"] == "missing_capture" or (last.get("missing_event_ids") and
            not (last.get("malformed_rows") or last.get("duplicate_event_ids") or
                 last.get("hash_mismatch_event_ids") or last.get("unexpected_event_ids") or
                 last.get("other_run_rows"))):
        last["status"] = "missing_capture"
    last.update(mode="capture_read", polls=polls, scanned_entries=scanned,
                downloaded_bytes=downloaded, window_start_utc=window_start_utc,
                window_end_utc=window_end_utc)
    return last
