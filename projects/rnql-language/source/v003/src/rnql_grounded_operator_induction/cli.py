"""Command line interface for grounded operator induction."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .book_bridge import build_frame_atlas, round_trip
from .canonical import thaw
from .evidence_builder import build_dependency_evidence
from .gate import all_decisions
from .report import build_report


def _write(payload: object, output: str | None) -> None:
    text = json.dumps(thaw(payload), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if output:
        Path(output).parent.mkdir(parents=True, exist_ok=True)
        Path(output).write_text(text, encoding="utf-8")
    else:
        print(text, end="")


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="rnql-ground")
    sub = root.add_subparsers(dest="command", required=True)

    report = sub.add_parser("report", help="emit the canonical v0.3 report")
    report.add_argument("--output")

    gate = sub.add_parser("gate", help="show one candidate sense decision")
    gate.add_argument("sense_id")
    gate.add_argument("--output")

    bridge = sub.add_parser("ask-en", help="compile a controlled English question")
    bridge.add_argument("surface")
    bridge.add_argument("--output")

    atlas = sub.add_parser("books-atlas", help="compile JSONL relation frames from any number of books")
    atlas.add_argument("--input", required=True)
    atlas.add_argument("--output")

    derive = sub.add_parser("derive-evidence", help="rebuild dependency evidence from v0.2.1 artifacts")
    derive.add_argument("--artifacts-zip", required=True)
    derive.add_argument("--result-json")
    derive.add_argument("--output", required=True)
    return root


def main(argv: Sequence[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command == "report":
        _write(build_report(), args.output)
        return 0
    if args.command == "gate":
        matches = [item for item in all_decisions() if item.sense_id == args.sense_id]
        if not matches:
            raise SystemExit(f"unknown sense_id: {args.sense_id}")
        _write(matches[0], args.output)
        return 0
    if args.command == "ask-en":
        _write(round_trip(args.surface), args.output)
        return 0
    if args.command == "books-atlas":
        rows = [json.loads(line) for line in Path(args.input).read_text(encoding="utf-8").splitlines() if line.strip()]
        _write(build_frame_atlas(rows), args.output)
        return 0
    if args.command == "derive-evidence":
        payload = build_dependency_evidence(
            args.artifacts_zip,
            result_json=args.result_json,
        )
        _write(payload, args.output)
        return 0
    raise AssertionError(args.command)
