"""Command-line interface for Obsidian File Intelligence."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from ofi.scanner import ScanError, scan_directory


def _scan_command(root: str) -> int:
    try:
        result = scan_directory(root)
    except (OSError, ScanError) as exc:
        print(json.dumps({"completed": False, "error": str(exc)}, indent=2))
        return 2

    payload = {
        "root": str(result.root),
        "completed": result.completed,
        "files_scanned": result.files_scanned,
        "files": [asdict(record) for record in result.files],
        "skipped_symlinks": list(result.skipped_symlinks),
        "errors": [asdict(issue) for issue in result.errors],
    }
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if result.completed else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ofi", description="Local-first file intelligence.")
    commands = parser.add_subparsers(dest="command", required=True)
    scan_parser = commands.add_parser("scan", help="inventory files without modifying them")
    scan_parser.add_argument("root", type=Path, help="directory to inventory")
    arguments = parser.parse_args(argv)

    if arguments.command == "scan":
        return _scan_command(str(arguments.root))
    parser.error("unsupported command")
    return 2
