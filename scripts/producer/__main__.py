"""Dry-run default CLI; explicit live enablement is separately authorized."""

import argparse
import json
from pathlib import Path
import sys

from .events import canonical_bytes, generate_manifest, replay_manifest
from .reconcile import _strict_object


def main(argv=None):
    parser = argparse.ArgumentParser(description="Synthetic sales producer; send defaults to dry-run")
    commands = parser.add_subparsers(dest="command", required=True)
    generate = commands.add_parser("generate", help="offline dry-run generation only")
    generate.add_argument("--seed", type=int, required=True)
    generate.add_argument("--count", type=int, required=True)
    generate.add_argument("--base-time-utc", required=True)
    generate.add_argument("--run-id", required=True)
    replay = commands.add_parser("replay", help="validate and emit original saved manifest")
    replay.add_argument("manifest", type=Path)
    send = commands.add_parser("send", help="dry-run unless --enable-live is explicitly supplied")
    send.add_argument("manifest", type=Path)
    send.add_argument("--enable-live", action="store_true")
    send.add_argument("--namespace")
    send.add_argument("--hub")
    send.add_argument("--credential-mode", choices=("managed-identity", "azure-cli"))
    send.add_argument("--client-id", default="")
    send.add_argument("--tenant-id", default="")
    send.add_argument("--subscription-id", default="")
    send.add_argument("--expected-principal-id", default="")
    send.add_argument("--journal", type=Path)
    send.add_argument("--batch-size", type=int, default=10)
    send.add_argument("--max-events", type=int, default=100)
    send.add_argument("--deadline-seconds", type=float, default=60)
    avro = commands.add_parser("verify-local-avro", help="read explicit local Avro files only")
    avro.add_argument("manifest", type=Path)
    avro.add_argument("files", nargs="+", type=Path)
    avro.add_argument("--max-rows", type=int, default=10000)
    capture = commands.add_parser("verify-capture", help="dry-run unless --enable-live-read supplied")
    capture.add_argument("manifest", type=Path)
    capture.add_argument("--enable-live-read", action="store_true")
    capture.add_argument("--account", required=True)
    capture.add_argument("--namespace", required=True)
    capture.add_argument("--hub", required=True)
    capture.add_argument("--prefix", required=True)
    capture.add_argument("--window-start-utc", required=True)
    capture.add_argument("--window-end-utc", required=True)
    capture.add_argument("--credential-mode", required=True, choices=("managed-identity", "azure-cli"))
    capture.add_argument("--client-id", default="")
    capture.add_argument("--tenant-id", default="")
    capture.add_argument("--subscription-id", default="")
    capture.add_argument("--expected-principal-id", required=True)
    capture.add_argument("--max-files", type=int, default=16)
    capture.add_argument("--max-rows", type=int, default=10000)
    capture.add_argument("--max-polls", type=int, default=3)
    capture.add_argument("--deadline-seconds", type=float, default=60)
    args = parser.parse_args(argv)
    try:
        if args.command == "generate":
            manifest = generate_manifest(seed=args.seed, count=args.count,
                                         base_time_utc=args.base_time_utc,
                                         producer_run_id=args.run_id)
        else:
            with args.manifest.open("rb") as source:
                raw = source.read(8 * 1024 * 1024 + 1)
            if len(raw) > 8 * 1024 * 1024:
                raise ValueError("manifest exceeds 8 MiB bound")
            manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=_strict_object)
            replay_manifest(manifest)
            if args.command == "send":
                from .send import send_manifest
                from .transport import Connection
                connection = None
                if args.enable_live:
                    connection = Connection(args.namespace or "", args.hub or "",
                                            args.credential_mode or "", args.client_id,
                                            args.tenant_id, args.subscription_id,
                                            args.expected_principal_id)
                manifest = send_manifest(
                    manifest, live_enabled=args.enable_live, connection=connection,
                    journal_path=args.journal, batch_size=args.batch_size,
                    max_events=args.max_events, deadline_seconds=args.deadline_seconds)
            elif args.command == "verify-local-avro":
                from .avro_capture import reconcile_local_avro
                manifest = reconcile_local_avro(manifest, args.files, max_rows=args.max_rows)
            elif args.command == "verify-capture":
                from .transport import Connection
                from .verify_capture import verify_capture
                connection = Connection(args.namespace, args.hub, args.credential_mode,
                                        args.client_id, args.tenant_id, args.subscription_id,
                                        args.expected_principal_id)
                manifest = verify_capture(
                    manifest, account=args.account, connection=connection, prefix=args.prefix,
                    window_start_utc=args.window_start_utc, window_end_utc=args.window_end_utc,
                    live_read_enabled=args.enable_live_read, max_files=args.max_files,
                    max_rows=args.max_rows, max_polls=args.max_polls,
                    deadline_seconds=args.deadline_seconds)
        sys.stdout.buffer.write(canonical_bytes(manifest) + b"\n")
        if ((manifest.get("mode") in ("local_avro_only", "capture_read") and
             manifest.get("status") != "matched") or
                (manifest.get("mode") == "live" and any(
                    entry["status"] != "acknowledged" for entry in manifest["entries"]))):
            return 3
    except Exception as error:
        # Do not echo input values or payloads on failure.
        print(f"operation failed ({type(error).__name__})", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
