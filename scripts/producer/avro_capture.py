"""Read bounded local uncompressed Avro containers; no Azure listing/download."""

import io
import json
from pathlib import Path

from .reconcile import reconcile_envelopes


MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_TOTAL_BYTES = 32 * 1024 * 1024
MAX_ROWS = 10000


def _long(stream):
    value = 0
    for shift in range(0, 70, 7):
        byte = stream.read(1)
        if not byte:
            raise ValueError("truncated Avro integer")
        value |= (byte[0] & 127) << shift
        if not byte[0] & 128:
            return (value >> 1) ^ -(value & 1)
    raise ValueError("oversized Avro integer")


def _bytes(stream, cap):
    length = _long(stream)
    if not 0 <= length <= cap:
        raise ValueError("Avro byte length exceeds cap")
    value = stream.read(length)
    if len(value) != length:
        raise ValueError("truncated Avro bytes")
    return value


def _preflight(raw, row_cap):
    """Bound framing before invoking fastavro; compressed codecs fail closed."""
    stream = io.BytesIO(raw)
    if stream.read(4) != b"Obj\x01":
        raise ValueError("not Avro object container")
    metadata = {}
    count = _long(stream)
    while count:
        block_end = None
        if count < 0:
            count = -count
            size = _long(stream)
            if not 0 <= size <= 16384:
                raise ValueError("metadata block exceeds cap")
            block_end = stream.tell() + size
        if not 0 < count <= 32 or len(metadata) + count > 32:
            raise ValueError("metadata entry cap")
        for _ in range(count):
            key = _bytes(stream, 128)
            if key in metadata:
                raise ValueError("duplicate Avro metadata")
            metadata[key] = _bytes(stream, 8192)
        if block_end is not None and stream.tell() != block_end:
            raise ValueError("metadata size mismatch")
        count = _long(stream)
    if metadata.get(b"avro.codec", b"null") != b"null":
        raise ValueError("only uncompressed Avro supported; compressed input rejected")
    schema = json.loads(metadata[b"avro.schema"])
    fields = {field["name"]: field["type"] for field in schema.get("fields", [])}
    if fields.get("Body") not in ("bytes", ["null", "bytes"], ["bytes", "null"]):
        raise ValueError("Capture schema requires nullable bytes Body")
    sync = stream.read(16)
    if len(sync) != 16:
        raise ValueError("truncated Avro sync")
    rows = 0
    while stream.tell() < len(raw):
        count = _long(stream)
        size = _long(stream)
        rows += count
        if count <= 0 or rows > row_cap or not 0 <= size <= MAX_FILE_BYTES:
            raise ValueError("Avro block/row cap")
        if len(stream.read(size)) != size or stream.read(16) != sync:
            raise ValueError("truncated Avro block or sync mismatch")
    return rows


def reconcile_local_avro(manifest, paths, *, max_rows=MAX_ROWS):
    if type(max_rows) is not int or not 1 <= max_rows <= MAX_ROWS:
        raise ValueError("max_rows must be 1..10000")
    if not isinstance(paths, (list, tuple)) or not 1 <= len(paths) <= 32:
        raise ValueError("select 1..32 explicit local files")
    from fastavro import reader
    envelopes, files, total_bytes, declared_rows = [], [], 0, 0
    for path in paths:
        local = Path(path)
        if local.is_symlink() or not local.is_file():
            raise ValueError("input must be a regular local file")
        with local.open("rb") as source:
            raw = source.read(MAX_FILE_BYTES + 1)
        total_bytes += len(raw)
        if len(raw) > MAX_FILE_BYTES or total_bytes > MAX_TOTAL_BYTES:
            raise ValueError("Avro input byte cap")
        declared_rows += _preflight(raw, max_rows - declared_rows)
        before = len(envelopes)
        for envelope in reader(io.BytesIO(raw)):
            if len(envelopes) >= max_rows:
                raise ValueError("Avro decoded row cap")
            envelopes.append(envelope)
        files.append({"bytes": len(raw), "rows": len(envelopes) - before})
    result = reconcile_envelopes(manifest, envelopes)
    result.update(mode="local_avro_only", files=files, total_bytes=total_bytes)
    return result
