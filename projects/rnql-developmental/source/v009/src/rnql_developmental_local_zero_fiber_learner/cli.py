"""Command-line interface."""
from __future__ import annotations

import argparse
from pathlib import Path

from .report import write_reports
from .serialization import write_json
from .signal_probe import diagnose_wav


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rnql-local-zero")
    sub = parser.add_subparsers(dest="command", required=True)
    witness = sub.add_parser("witness", help="run the frozen synthetic gate")
    witness.add_argument("--root", type=Path, default=Path.cwd())
    probe = sub.add_parser("probe-wav", help="run a non-scientific curvature diagnostic on PCM16 WAV")
    probe.add_argument("path", type=Path)
    probe.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "witness":
        report = write_reports(args.root)
        print(report["status"].value)
        return 0 if report["status"].value == "PASS" else 1
    diagnostic = diagnose_wav(args.path, source_id=args.path.name, source_kind="USER_SUPPLIED_WAV")
    write_json(args.output, diagnostic)
    print(diagnostic.status.value)
    return 0


__all__ = ["main"]
