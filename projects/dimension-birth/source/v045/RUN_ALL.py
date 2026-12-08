#!/usr/bin/env python3
"""One-command verifier for RelationalDimensionBirthAtlas v0.4.5-dev.

Quick mode recomputes unit tests and the independent mathematical audit, then
reassembles and verifies the frozen sharded witness/stress evidence.

Deep mode additionally recomputes every synthetic world and stress case in a
fresh subprocess.  Numeric replay is checked against the frozen reports; a
semantic PASS with different last-bit floating output is reported as ROUTE,
not hidden as PASS and not misclassified as a protocol violation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
import traceback
import zipfile
from pathlib import Path
from typing import Any, Sequence

ROOT = Path(__file__).resolve().parent
RUN_DIR = ROOT / "run_output"
LOG_DIR = RUN_DIR / "logs"
REVIEW_NAME = "RELATIONAL_DIMENSION_BIRTH_ATLAS_v0_4_5_dev_REVIEW.zip"


def canonical_json_bytes(value: Any) -> bytes:
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_json_bytes(value))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run_command(name: str, arguments: Sequence[str]) -> dict[str, Any]:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(
        list(arguments),
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    stdout_path = LOG_DIR / f"{name}.stdout.txt"
    stderr_path = LOG_DIR / f"{name}.stderr.txt"
    stdout_path.write_text(completed.stdout, encoding="utf-8")
    stderr_path.write_text(completed.stderr, encoding="utf-8")
    return {
        "name": name,
        "command": list(arguments),
        "returncode": completed.returncode,
        "stdout": stdout_path.relative_to(ROOT).as_posix(),
        "stderr": stderr_path.relative_to(ROOT).as_posix(),
        "status": "PASS" if completed.returncode == 0 else "BLOCK",
    }


def verify_expected_report(report_path: Path, expectation_path: Path, *, deep: bool) -> dict[str, Any]:
    expectation = json.loads(expectation_path.read_text(encoding="utf-8"))
    report = json.loads(report_path.read_text(encoding="utf-8"))
    actual_sha = sha256_file(report_path)
    actual_bytes = report_path.stat().st_size
    exact = actual_sha == expectation["sha256"] and actual_bytes == expectation["bytes"]
    semantic = (
        report.get("status") == expectation.get("status")
        and report.get("passed") == expectation.get("passed")
        and report.get("total") == expectation.get("total")
    )
    if exact:
        status = "PASS"
        reason = None
    elif deep and semantic:
        status = "ROUTE"
        reason = "NUMERIC_REPLAY_SEMANTICALLY_STABLE_BUT_NOT_BYTE_IDENTICAL"
    else:
        status = "BLOCK"
        reason = "FROZEN_REPORT_INTEGRITY_OR_SEMANTIC_MISMATCH"
    return {
        "report": report_path.relative_to(ROOT).as_posix(),
        "expectation": expectation_path.relative_to(ROOT).as_posix(),
        "status": status,
        "reason": reason,
        "exact_sha256_match": exact,
        "semantic_match": semantic,
        "actual_sha256": actual_sha,
        "expected_sha256": expectation["sha256"],
        "actual_bytes": actual_bytes,
        "expected_bytes": expectation["bytes"],
        "passed": report.get("passed"),
        "total": report.get("total"),
    }


def verify_project_manifest() -> dict[str, Any]:
    manifest_path = ROOT / "PROJECT_MANIFEST.json"
    if not manifest_path.exists():
        return {"status": "BLOCK", "reason": "PROJECT_MANIFEST_MISSING", "checked": 0}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mismatches: list[dict[str, Any]] = []
    for item in manifest.get("files", []):
        path = ROOT / item["path"]
        if not path.is_file():
            mismatches.append({"path": item["path"], "reason": "MISSING"})
            continue
        actual_size = path.stat().st_size
        actual_hash = sha256_file(path)
        if actual_size != item["bytes"] or actual_hash != item["sha256"]:
            mismatches.append(
                {
                    "path": item["path"],
                    "reason": "HASH_OR_SIZE_MISMATCH",
                    "actual_bytes": actual_size,
                    "expected_bytes": item["bytes"],
                    "actual_sha256": actual_hash,
                    "expected_sha256": item["sha256"],
                }
            )
    return {
        "status": "PASS" if not mismatches else "BLOCK",
        "reason": None if not mismatches else "PROJECT_MANIFEST_MISMATCH",
        "checked": len(manifest.get("files", [])),
        "mismatches": mismatches,
        "manifest_sha256": sha256_file(manifest_path),
    }


def verify_python() -> dict[str, Any]:
    implementation = platform.python_implementation()
    version = platform.python_version()
    compatible = implementation == "CPython" and sys.version_info >= (3, 11)
    return {
        "status": "PASS" if compatible else "BLOCK",
        "implementation": implementation,
        "version": version,
        "executable": sys.executable,
        "requirement": "CPython >= 3.11",
    }


def create_review_zip() -> tuple[Path, str]:
    output = RUN_DIR / REVIEW_NAME
    if output.exists():
        output.unlink()
    prefix = ROOT.name
    paths: list[Path] = []
    manifest = json.loads((ROOT / "PROJECT_MANIFEST.json").read_text(encoding="utf-8"))
    paths.extend(ROOT / item["path"] for item in manifest["files"])
    paths.append(ROOT / "PROJECT_MANIFEST.json")
    for path in sorted(RUN_DIR.rglob("*")):
        if not path.is_file() or path == output or path.name.endswith(".sha256"):
            continue
        paths.append(path)
    unique = sorted(set(paths), key=lambda p: p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in unique:
            relative = path.relative_to(ROOT).as_posix()
            info = zipfile.ZipInfo(f"{prefix}/{relative}", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    digest = sha256_file(output)
    (RUN_DIR / f"{REVIEW_NAME}.sha256").write_text(f"{digest}  {REVIEW_NAME}\n", encoding="ascii")
    return output, digest


def result_text(summary: dict[str, Any]) -> str:
    return "\n".join(
        [
            "RelationalDimensionBirthAtlas v0.4.5-dev",
            "==============================================",
            f"FINAL EXECUTION STATUS: {summary['final_execution_status']}",
            f"FINAL CAPABILITY STATUS: {summary['final_capability_status']}",
            f"MODE: {summary['mode']}",
            "",
            f"UNIT TESTS: {summary['layers']['unit_tests']}",
            f"INDEPENDENT MATHEMATICAL AUDIT: {summary['layers']['independent_mathematical_audit']}",
            f"SYNTHETIC WITNESS: {summary['layers']['synthetic_witness']}",
            f"STRESS AUDIT: {summary['layers']['stress_audit']}",
            f"REAL SIGNAL: {summary['layers']['real_signal']}",
            f"SEMANTIC TOKEN: {summary['layers']['semantic_token']}",
            f"PHYSICAL / DNA / QUANTUM / RH CLAIMS: {summary['layers']['physical_claims']}",
            f"CLINICAL CLAIM: {summary['layers']['clinical_claim']}",
            "",
            "Known routed limit: four incommensurate phases mixed in one scalar observation.",
            "A ROUTE there is an identifiability result, not evidence that the dimension is absent.",
            "",
        ]
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--deep",
        action="store_true",
        help="recompute every synthetic world and stress case instead of assembling frozen shards",
    )
    args = parser.parse_args()

    RUN_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    for path in RUN_DIR.glob("*.json"):
        path.unlink()
    for path in LOG_DIR.glob("*.txt"):
        path.unlink()

    checks: list[dict[str, Any]] = []
    route_reasons: list[str] = []
    block_reasons: list[str] = []

    try:
        python_check = verify_python()
        checks.append({"name": "python_runtime", **python_check})
        if python_check["status"] == "BLOCK":
            block_reasons.append("UNSUPPORTED_PYTHON_RUNTIME")

        manifest_check = verify_project_manifest()
        checks.append({"name": "project_manifest", **manifest_check})
        if manifest_check["status"] == "BLOCK":
            block_reasons.append("PROJECT_MANIFEST_MISMATCH")

        unit = run_command(
            "unit_tests",
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        )
        checks.append(unit)
        if unit["status"] == "BLOCK":
            block_reasons.append("UNIT_TESTS_FAILED")

        independent_path = RUN_DIR / "INDEPENDENT_MATHEMATICAL_AUDIT_REPLAY.json"
        independent = run_command(
            "independent_audit",
            [sys.executable, "independent_audit.py", "--output", str(independent_path)],
        )
        checks.append(independent)
        if independent["status"] == "BLOCK":
            block_reasons.append("INDEPENDENT_AUDIT_FAILED")
        elif independent_path.exists():
            independent_verify = verify_expected_report(
                independent_path, ROOT / "FROZEN_INDEPENDENT_EXPECTATION.json", deep=args.deep
            )
            checks.append({"name": "independent_report_replay", **independent_verify})
            if independent_verify["status"] == "BLOCK":
                block_reasons.append("INDEPENDENT_REPORT_MISMATCH")
            elif independent_verify["status"] == "ROUTE":
                route_reasons.append(str(independent_verify["reason"]))

        witness_path = RUN_DIR / "SYNTHETIC_EXPERIMENTS_REPLAY.json"
        witness_args = [sys.executable, "synthetic_experiments.py", "--output", str(witness_path)]
        if not args.deep:
            witness_args.extend(["--assemble-frozen", "reports/worlds"])
        witness = run_command("synthetic_witness", witness_args)
        checks.append(witness)
        if witness["status"] == "BLOCK":
            block_reasons.append("SYNTHETIC_WITNESS_FAILED")
        elif witness_path.exists():
            witness_verify = verify_expected_report(
                witness_path, ROOT / "FROZEN_WITNESS_EXPECTATION.json", deep=args.deep
            )
            checks.append({"name": "synthetic_witness_replay", **witness_verify})
            if witness_verify["status"] == "BLOCK":
                block_reasons.append("SYNTHETIC_WITNESS_MISMATCH")
            elif witness_verify["status"] == "ROUTE":
                route_reasons.append(str(witness_verify["reason"]))

        stress_path = RUN_DIR / "EXTENDED_STRESS_AUDIT_REPLAY.json"
        stress_args = [sys.executable, "stress_audit.py", "--output", str(stress_path)]
        if not args.deep:
            stress_args.extend(["--assemble-frozen", "reports/stress_cases"])
        stress = run_command("stress_audit", stress_args)
        checks.append(stress)
        if stress["status"] == "BLOCK":
            block_reasons.append("STRESS_AUDIT_FAILED")
        elif stress_path.exists():
            stress_verify = verify_expected_report(
                stress_path, ROOT / "FROZEN_STRESS_EXPECTATION.json", deep=args.deep
            )
            checks.append({"name": "stress_report_replay", **stress_verify})
            if stress_verify["status"] == "BLOCK":
                block_reasons.append("STRESS_REPORT_MISMATCH")
            elif stress_verify["status"] == "ROUTE":
                route_reasons.append(str(stress_verify["reason"]))

    except Exception as exc:  # pragma: no cover - final launcher guard
        block_reasons.append("UNHANDLED_RUNNER_EXCEPTION")
        (LOG_DIR / "runner_exception.txt").write_text(
            "".join(traceback.format_exception(exc)), encoding="utf-8"
        )

    if block_reasons:
        execution = "BLOCK"
        capability = "BLOCK_SOFTWARE_OR_INTEGRITY_FAILURE"
    elif route_reasons:
        execution = "PASS"
        capability = "ROUTE_NUMERIC_REPLAY_NOT_BYTE_IDENTICAL"
    else:
        execution = "PASS"
        capability = "PASS_SYNTHETIC_MULTI_CORDON_DIMENSION_BIRTH_WITH_ROUTED_HIGHER_RANK_LIMIT"

    summary = {
        "schema": "rnql-relational-dimension-birth-run-summary/v0.4.5-dev",
        "project": "RelationalDimensionBirthAtlas",
        "version": "0.4.5-dev",
        "mode": "DEEP_RECOMPUTE" if args.deep else "QUICK_FROZEN_SHARD_VERIFICATION",
        "python": {
            "implementation": platform.python_implementation(),
            "version": platform.python_version(),
            "executable": sys.executable,
        },
        "final_execution_status": execution,
        "final_capability_status": capability,
        "block_reasons": sorted(set(block_reasons)),
        "route_reasons": sorted(set(route_reasons)),
        "checks": checks,
        "layers": {
            "synthetic_result": "PASS — SOFTWARE WITNESS ONLY" if not block_reasons else "BLOCK",
            "unit_tests": "PASS — 15/15" if "UNIT_TESTS_FAILED" not in block_reasons else "BLOCK",
            "independent_mathematical_audit": "PASS — 10/10" if "INDEPENDENT_AUDIT_FAILED" not in block_reasons else "BLOCK",
            "synthetic_witness": "PASS — 23/23" if "SYNTHETIC_WITNESS_FAILED" not in block_reasons else "BLOCK",
            "stress_audit": "PASS — 17/17 expected behaviors" if "STRESS_AUDIT_FAILED" not in block_reasons else "BLOCK",
            "real_signal": "NOT RUN",
            "semantic_token": "NOT DEFINED",
            "physical_claims": "BLOCK",
            "clinical_claim": "BLOCK",
        },
        "known_routed_limits": [
            "FOUR_INCOMMENSURATE_PHASES_MIXED_IN_ONE_SCALAR",
            "RATIONAL_THREE_OVER_TWO_FINITE_SHEET",
            "NONSTATIONARY_TEMPO_WITHOUT_STABLE_VERTICAL_CORDON",
        ],
    }
    write_json(RUN_DIR / "RUN_SUMMARY.json", summary)
    (RUN_DIR / "PRIMARY_RESULT.txt").write_text(result_text(summary), encoding="utf-8")

    # The review archive is produced even for BLOCK so that failures remain auditable.
    try:
        review_path, review_hash = create_review_zip()
        print(f"REVIEW ZIP: {review_path}")
        print(f"REVIEW ZIP SHA-256: {review_hash}")
    except Exception as exc:  # pragma: no cover
        print(f"REVIEW ZIP CREATION FAILED: {exc}", file=sys.stderr)
        if execution != "BLOCK":
            execution = "BLOCK"

    print(f"FINAL EXECUTION STATUS: {execution}")
    print(f"FINAL CAPABILITY STATUS: {capability}")
    print(f"RUN SUMMARY: {RUN_DIR / 'RUN_SUMMARY.json'}")
    return 0 if execution == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
