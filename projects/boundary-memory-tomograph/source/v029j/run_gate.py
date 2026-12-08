#!/usr/bin/env python3
"""Reproduce MRK v0.29J from the frozen evaluator contract."""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable


def run(*args: str) -> None:
    subprocess.run([PYTHON, *args], cwd=ROOT, check=True)


def main() -> None:
    # Remove only generated payloads. Source, reports and tests remain.
    for folder in (ROOT / "private", ROOT / "results", ROOT / "figures"):
        folder.mkdir(exist_ok=True)
        for path in folder.iterdir():
            if path.is_file():
                path.unlink()
    for name in ("PUBLIC_METADATA.json", "BLIND_PROTOCOL.json", "EVALUATOR_BUNDLE.sha256"):
        path = ROOT / "data" / name
        if path.exists():
            path.unlink()
    for name in ("MANIFEST_SHA256.json", "WERYFIKACJA_PAKIETU.txt"):
        path = ROOT / name
        if path.exists():
            path.unlink()

    bundle = b"".join((ROOT / name).read_bytes() for name in (
        "tomograph_core.py", "evaluate_blind_challenge.py", "boundary_oracle.py"
    ))
    bundle_hash = hashlib.sha256(bundle).hexdigest()
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "EVALUATOR_BUNDLE.sha256").write_text(bundle_hash + "\n", encoding="utf-8")

    run("generate_blind_challenge.py", "--root", str(ROOT), "--evaluator-bundle-hash", bundle_hash)
    run("evaluate_blind_challenge.py", "--root", str(ROOT))
    run("unblind_score.py", "--root", str(ROOT))
    run("run_additional_audits.py", "--root", str(ROOT))
    run("build_reports.py")
    run("make_conceptual_figures.py")
    subprocess.run([PYTHON, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT, check=True)
    print(f"Reproduced {ROOT.name}; evaluator bundle {bundle_hash}")


if __name__ == "__main__":
    main()
