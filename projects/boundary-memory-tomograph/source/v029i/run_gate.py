#!/usr/bin/env python3
"""Reproduce the complete MRK v0.29I boundary-only gate.

The frozen evaluator bundle is hashed before the hidden challenge is generated.
The bundle order is part of the protocol:
    tomograph_core.py || evaluate_blind_challenge.py || boundary_oracle.py
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path


STATIC_RESULTS = {"KEY_EQUATIONS.md", "PROOF_LEDGER.csv"}
STATIC_FIGURES = {"07_BOUNDARY_ONLY_GATE_SCHEMA.svg", "08_MEMORY_RANK_PROFILES.svg"}


def run(cmd: list[str], root: Path) -> None:
    subprocess.run(cmd, cwd=root, check=True)


def evaluator_bundle_hash(root: Path) -> str:
    payload = (
        (root / "tomograph_core.py").read_bytes()
        + (root / "evaluate_blind_challenge.py").read_bytes()
        + (root / "boundary_oracle.py").read_bytes()
    )
    return hashlib.sha256(payload).hexdigest()


def clean_generated(root: Path) -> None:
    shutil.rmtree(root / "__pycache__", ignore_errors=True)
    for name in ("data", "private", "results", "figures"):
        path = root / name
        path.mkdir(exist_ok=True)
        preserve = STATIC_RESULTS if name == "results" else STATIC_FIGURES if name == "figures" else set()
        for child in list(path.iterdir()):
            if child.name in preserve:
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()


def main() -> None:
    root = Path(__file__).resolve().parent
    clean_generated(root)

    bundle_hash = evaluator_bundle_hash(root)
    (root / "data" / "EVALUATOR_BUNDLE.sha256").write_text(bundle_hash + "\n", encoding="utf-8")

    run(
        [
            sys.executable,
            "generate_blind_challenge.py",
            "--root",
            str(root),
            "--evaluator-bundle-hash",
            bundle_hash,
        ],
        root,
    )
    run([sys.executable, "evaluate_blind_challenge.py", "--root", str(root)], root)
    run([sys.executable, "unblind_score.py", "--root", str(root)], root)
    run([sys.executable, "run_additional_audits.py", "--root", str(root)], root)
    print("Gate generation complete. Run seal_package.py to build the manifest and verify it.")


if __name__ == "__main__":
    main()
