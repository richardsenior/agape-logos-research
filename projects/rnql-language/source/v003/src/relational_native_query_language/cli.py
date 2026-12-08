"""Command-line interface for parsing, asking, reporting and a small REPL."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from relational_kernel.canonical import canonical_data

from .language import parse_surface
from .renderer_pl import render_answer
from .report import write_report
from .runtime import NativeRuntime


def _emit(answer, output_format: str) -> None:
    if output_format == "pl" and hasattr(answer, "certificate"):
        print(render_answer(answer))
    else:
        print(json.dumps(canonical_data(answer), ensure_ascii=False, indent=2, sort_keys=True))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rnql")
    sub = parser.add_subparsers(dest="command", required=True)
    ask = sub.add_parser("ask", help="evaluate a Polish or canonical query")
    ask.add_argument("query")
    ask.add_argument("--language", choices=("auto", "pl", "rnql"), default="auto")
    ask.add_argument("--format", choices=("json", "pl"), default="pl")
    repl = sub.add_parser("repl", help="interactive Polish/canonical query loop")
    repl.add_argument("--format", choices=("json", "pl"), default="pl")
    report = sub.add_parser("report", help="write deterministic witness report")
    report.add_argument("output", type=Path)
    args = parser.parse_args(argv)

    if args.command == "report":
        payload = write_report(args.output)
        print(json.dumps({"decision": "PASS", "report_id": payload["report_id"], "path": str(args.output)}, ensure_ascii=False, sort_keys=True))
        return 0

    runtime = NativeRuntime()

    def run_one(source: str, language: str = "auto") -> int:
        parsed = parse_surface(source, language)
        if parsed.query is None:
            _emit(parsed, args.format)
            return 2 if parsed.decision.value == "BLOCK" else 1
        answer = runtime.evaluate(parsed.query)
        _emit(answer, args.format)
        return 0 if answer.decision.value == "PASS" else (1 if answer.decision.value == "ROUTE" else 2)

    if args.command == "ask":
        return run_one(args.query, args.language)

    print("RNQL v0.1. Wpisz pytanie po polsku albo S-expression; :q kończy.")
    while True:
        try:
            source = input("rnql> ").strip()
        except EOFError:
            print()
            return 0
        if source in (":q", ":quit", "quit", "exit"):
            return 0
        if not source:
            continue
        run_one(source)
        print()
