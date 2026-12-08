"""Command-line interface."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .experiment import (
    anchor_files,
    build_release_report,
    compare_files,
    inspect_profile,
    run_full_experiment,
    run_synthetic_witness,
    write_report,
)
from .legacy import audit_blocked_report
from .sources import acquire_sources, preflight, write_acquisition_manifest


def _json(value: object) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rnql-dep")
    sub = parser.add_subparsers(dest="command", required=True)

    pre = sub.add_parser("preflight", help="verify pinned UD 2.18 input files")
    pre.add_argument("--data-dir", type=Path)

    fetch = sub.add_parser("fetch", help="download pinned UD 2.18 files atomically")
    fetch.add_argument("--data-dir", type=Path)

    lock = sub.add_parser("lock", help="freeze SHA-256 for already supplied UD files")
    lock.add_argument("--data-dir", type=Path, required=True)
    lock.add_argument("--force", action="store_true")

    run = sub.add_parser("run", help="execute the preregistered full experiment")
    run.add_argument("--data-dir", type=Path, required=True)
    run.add_argument("--output", type=Path)
    run.add_argument(
        "--artifacts-dir",
        type=Path,
        help=(
            "directory for feature_prime_codebook.json, lexeme_profiles.jsonl.gz "
            "and anchor_orientation_diagnostics.json; defaults next to --output"
        ),
    )
    run.add_argument(
        "--force-artifacts",
        action="store_true",
        help="explicitly replace an existing scientific-artifact directory",
    )

    syn = sub.add_parser("synthetic", help="run the non-scientific mechanical witness")

    compare = sub.add_parser("compare", help="compare two arbitrary CoNLL-U corpora")
    compare.add_argument("--train", type=Path, required=True)
    compare.add_argument("--holdout", type=Path, required=True)
    compare.add_argument(
        "--channel",
        choices=("structural", "lexical_roles", "adjacency", "morphology"),
        default="structural",
    )

    profile = sub.add_parser("profile", help="inspect one induced lexeme profile")
    profile.add_argument("--input", type=Path, required=True)
    profile.add_argument("--lemma", required=True)
    profile.add_argument("--upos", required=True)

    anchors = sub.add_parser("anchors", help="run frozen operator-anchor diagnostics")
    anchors.add_argument("--train", type=Path, required=True)
    anchors.add_argument("--holdout", type=Path, required=True)
    anchors.add_argument(
        "--channel",
        choices=("structural", "lexical_roles", "adjacency", "morphology"),
        default="lexical_roles",
    )

    legacy = sub.add_parser(
        "audit-v02-report",
        help="classify the false-positive leakage findings from a v0.2 blocked report",
    )
    legacy.add_argument("--input", type=Path, required=True)
    legacy.add_argument("--output", type=Path)

    rel = sub.add_parser("release-report", help="emit current release report")
    rel.add_argument("--data-dir", type=Path)
    rel.add_argument("--output", type=Path)

    args = parser.parse_args(argv)
    if args.command == "preflight":
        checks = preflight(args.data_dir)
        _json([check.__dict__ for check in checks])
        return 0 if all(check.status == "PASS" for check in checks) else 2
    if args.command == "fetch":
        checks = acquire_sources(args.data_dir)
        _json([check.__dict__ for check in checks])
        return 0 if all(check.status == "PASS" for check in checks) else 2
    if args.command == "lock":
        result = write_acquisition_manifest(args.data_dir, force=args.force)
        _json(result.__dict__)
        return 0 if result.status == "PASS" else 2
    if args.command == "run":
        artifacts_dir = args.artifacts_dir
        if artifacts_dir is None and args.output is not None:
            artifacts_dir = args.output.parent / f"{args.output.stem}_artifacts"
        report = run_full_experiment(
            args.data_dir,
            artifact_dir=artifacts_dir,
            replace_artifacts=args.force_artifacts,
        )
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        _json(report)
        return 0 if report["status"] == "PASS" else 2
    if args.command == "synthetic":
        report = run_synthetic_witness()
        _json(report)
        return 0 if report["status"] == "PASS" else 2
    if args.command == "compare":
        report = compare_files(args.train, args.holdout, channel=args.channel)
        _json(report)
        return 0 if report["status"] != "BLOCK" else 2
    if args.command == "profile":
        report = inspect_profile(args.input, lemma=args.lemma, upos=args.upos)
        _json(report)
        return 0 if report["status"] == "PASS" else 2
    if args.command == "anchors":
        report = anchor_files(args.train, args.holdout, channel=args.channel)
        _json(report)
        return 0
    if args.command == "audit-v02-report":
        report = audit_blocked_report(args.input)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(
                json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        _json(report)
        return 0 if report["all_reported_findings_are_prefix_collisions"] else 2
    if args.command == "release-report":
        if args.output:
            report = write_report(args.output, args.data_dir)
        else:
            report = build_release_report(args.data_dir)
        _json(report)
        return 0
    raise AssertionError("unreachable")
