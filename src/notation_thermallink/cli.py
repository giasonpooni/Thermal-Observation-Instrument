"""Create-only CLI for recorded thermal files."""
from __future__ import annotations

import argparse
import sys

from notation_link.io import MAX_JSON_BYTES, json_bytes, parse_json, read_file, save_new
from notation_link.net import retain_capture

from .adapter import ingest_manifest, validate_thermal_capture


def _load(path):
    return validate_thermal_capture(parse_json(read_file(path, maximum=MAX_JSON_BYTES)))


def main(argv=None):
    parser = argparse.ArgumentParser(description="ThermalLink v0: offline recorded files, physical hardware unverified")
    commands = parser.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest", help="Retain a strict JSON manifest and its local sources")
    ingest.add_argument("manifest")
    ingest.add_argument("--output", required=True)
    inspect = commands.add_parser("inspect", help="Validate and summarize an existing capture")
    inspect.add_argument("capture")
    export = commands.add_parser("net-export", aliases=["export-net"], help="Ask optional installed NET APIs to retain a validated capture")
    export.add_argument("capture")
    export.add_argument("--output", required=True)
    export.add_argument("--dataset-id", required=True)
    export.add_argument("--recorded-at", required=True)
    export.add_argument("--revision", type=int, default=1)
    export.add_argument("--parent-source-id")
    args = parser.parse_args(argv)
    try:
        if args.command == "ingest":
            capture = ingest_manifest(args.manifest)
            save_new(args.output, capture)
        elif args.command in {"net-export", "export-net"}:
            capture = _load(args.capture)
            native = retain_capture(capture, dataset_id=args.dataset_id, recorded_at=args.recorded_at,
                                    revision=args.revision, parent_source_id=args.parent_source_id)
            save_new(args.output, native)
        else:
            capture = _load(args.capture)
            summary = {"product": capture["product"], "capture_id": capture["capture_id"],
                       "source_kind": capture["context"]["source_kind"],
                       "sources": len(capture["sources"]), "observations": len(capture["observations"]),
                       "states": capture["states"], "authority": capture["authority"]}
            print(json_bytes(summary).decode("utf-8"), end="")
    except (ValueError, OSError, TypeError, OverflowError) as exc:
        print("thermallink: " + str(exc), file=sys.stderr)
        return 2
    return 0
