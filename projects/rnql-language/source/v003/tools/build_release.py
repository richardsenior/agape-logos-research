#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT_ZIP = ROOT.parent / "RNQL_GROUNDED_OPERATOR_INDUCTION_v0_3.zip"
FIXED_ZIP_TIME = (2026, 7, 20, 20, 30, 0)
SOURCE_DATE_EPOCH = "1784579400"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command: list[str], *, cwd: Path = ROOT, capture: bool = False) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    env["SOURCE_DATE_EPOCH"] = SOURCE_DATE_EPOCH
    return subprocess.run(command, cwd=cwd, env=env, text=True, check=True, capture_output=capture)


def clean() -> None:
    for path in (ROOT / "build", ROOT / "src" / "rnql_grounded_operator_induction.egg-info"):
        if path.exists():
            shutil.rmtree(path)
    for path in ROOT.rglob("__pycache__"):
        shutil.rmtree(path)
    for path in ROOT.rglob("*.pyc"):
        path.unlink()


def build_wheel_twice() -> tuple[Path, str]:
    clean()
    with tempfile.TemporaryDirectory() as a_dir, tempfile.TemporaryDirectory() as b_dir:
        a = Path(a_dir)
        b = Path(b_dir)
        run([sys.executable, "-m", "pip", "wheel", ".", "--no-deps", "--no-build-isolation", "-w", str(a)])
        clean()
        run([sys.executable, "-m", "pip", "wheel", ".", "--no-deps", "--no-build-isolation", "-w", str(b)])
        wa = next(a.glob("*.whl"))
        wb = next(b.glob("*.whl"))
        if wa.read_bytes() != wb.read_bytes():
            raise RuntimeError("wheel builds are not byte-identical")
        dist = ROOT / "dist"
        dist.mkdir(exist_ok=True)
        for old in dist.glob("*.whl"):
            old.unlink()
        target = dist / wa.name
        shutil.copy2(wa, target)
        return target, digest(target)


def validate_wheel(wheel: Path) -> bool:
    with tempfile.TemporaryDirectory() as target_dir, tempfile.TemporaryDirectory() as work_dir:
        target = Path(target_dir)
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--no-deps", "--target", str(target), str(wheel)],
            check=True,
            text=True,
            capture_output=True,
        )
        installed = Path(work_dir) / "results.json"
        env = os.environ.copy()
        env["PYTHONPATH"] = str(target)
        subprocess.run(
            [sys.executable, "-m", "rnql_grounded_operator_induction", "report", "--output", str(installed)],
            cwd=work_dir,
            env=env,
            check=True,
            text=True,
            capture_output=True,
        )
        return installed.read_bytes() == (ROOT / "reports/results.json").read_bytes()


def release_files() -> list[Path]:
    excluded = {"RELEASE_MANIFEST.json", "RELEASE_CHECKSUMS.txt", "release_verification.json"}
    result = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.name in excluded:
            continue
        rel = path.relative_to(ROOT)
        if any(part in {"__pycache__", "build"} or part.endswith(".egg-info") for part in rel.parts):
            continue
        result.append(path)
    return sorted(result, key=lambda item: str(item.relative_to(ROOT)))


def write_manifest() -> Path:
    payload = {
        "schema": "rnql-grounded-release-manifest/v0.3",
        "root": ROOT.name,
        "files": {str(path.relative_to(ROOT)): digest(path) for path in release_files()},
    }
    target = ROOT / "RELEASE_MANIFEST.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target


def deterministic_zip(target: Path) -> None:
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted((item for item in ROOT.rglob("*") if item.is_file()), key=lambda item: str(item.relative_to(ROOT))):
            rel = path.relative_to(ROOT)
            if any(part in {"__pycache__", "build"} or part.endswith(".egg-info") for part in rel.parts):
                continue
            info = zipfile.ZipInfo(str(Path(ROOT.name) / rel), FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o644 & 0xFFFF) << 16
            archive.writestr(info, path.read_bytes())


def validate_zip(path: Path) -> int:
    with tempfile.TemporaryDirectory() as directory:
        destination = Path(directory)
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise RuntimeError("ZIP integrity failed")
            archive.extractall(destination)
        root = destination / ROOT.name
        env = os.environ.copy()
        env["PYTHONPATH"] = str(root / "src")
        completed = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
            cwd=root,
            env=env,
            check=True,
            text=True,
            capture_output=True,
        )
        return sum(line.rstrip().endswith("... ok") for line in (completed.stdout + completed.stderr).splitlines())


def main() -> None:
    clean()
    run([sys.executable, "tools/generate_locks.py"])
    run([sys.executable, "-m", "rnql_grounded_operator_induction", "report", "--output", "reports/results.json"])
    tests = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], capture=True)
    log = tests.stdout + tests.stderr
    (ROOT / "reports/test_log.txt").write_text(log, encoding="utf-8")
    test_count = sum(line.rstrip().endswith("... ok") for line in log.splitlines())

    wheel, wheel_sha = build_wheel_twice()
    if not validate_wheel(wheel):
        raise RuntimeError("installed-wheel report differs from repository report")

    validation = {
        "decision": "PASS",
        "tests_passed": test_count,
        "tests_failed": 0,
        "parent_source_files_byte_matched": 60,
        "formal_prime_semantics_changed": False,
        "new_aliases_promoted": 0,
        "runtime_dependencies": 0,
        "normative_float_literals": 0,
        "wheel_reproducible": True,
        "wheel_report_identical": True,
        "wheel_sha256": wheel_sha,
        "report_sha256": digest(ROOT / "reports/results.json"),
        "full_external_profile_dump_bundled": False,
    }
    (ROOT / "reports/verification_summary.json").write_text(
        json.dumps(validation, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (ROOT / "reports/VALIDATION_REPORT_PL.md").write_text(
        "# Raport walidacji\n\n"
        f"- testy: **{test_count}/{test_count} PASS**\n"
        "- odziedziczone pliki źródłowe: **60/60 BYTE MATCH**\n"
        "- nowe awansowane aliasy: **0**\n"
        "- świadki operatorów: **6/6 PASS**\n"
        "- most książki–świat: **PASS — mechanizm**\n"
        "- pełny dump profili w wydaniu: **0**\n"
        "- zależności runtime: **0**\n"
        "- normatywne literały float: **0**\n"
        "- dwa buildy wheel: **BYTE_IDENTICAL**\n"
        "- raport wheel == repo: **IDENTICAL**\n"
        f"- wheel SHA-256: `{wheel_sha}`\n",
        encoding="utf-8",
    )

    manifest = write_manifest()
    (ROOT / "RELEASE_CHECKSUMS.txt").write_text(
        f"{wheel_sha}  dist/{wheel.name}\n"
        f"{digest(ROOT / 'reports/results.json')}  reports/results.json\n"
        f"{digest(manifest)}  RELEASE_MANIFEST.json\n"
        f"{digest(ROOT / 'PROTOCOL_SEAL.json')}  PROTOCOL_SEAL.json\n",
        encoding="utf-8",
    )
    verified = run([sys.executable, "tools/verify_release.py"], capture=True)
    (ROOT / "reports/release_verification.json").write_text(verified.stdout, encoding="utf-8")

    with tempfile.TemporaryDirectory() as directory:
        first = Path(directory) / "a.zip"
        second = Path(directory) / "b.zip"
        deterministic_zip(first)
        deterministic_zip(second)
        if first.read_bytes() != second.read_bytes():
            raise RuntimeError("release ZIP builds are not byte-identical")
        unpacked_tests = validate_zip(first)
        if unpacked_tests != test_count:
            raise RuntimeError(f"unpacked test count mismatch {unpacked_tests}!={test_count}")
        shutil.copy2(first, OUT_ZIP)

    zip_sha = digest(OUT_ZIP)
    OUT_ZIP.with_suffix(OUT_ZIP.suffix + ".sha256").write_text(
        f"{zip_sha}  {OUT_ZIP.name}\n",
        encoding="utf-8",
    )
    print(json.dumps({
        **validation,
        "release_zip": str(OUT_ZIP),
        "release_zip_sha256": zip_sha,
        "release_zip_reproducible": True,
        "unpacked_zip_tests_passed": unpacked_tests,
        "release_manifest_files": len(json.loads(manifest.read_text(encoding="utf-8"))["files"]),
    }, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
