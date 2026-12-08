#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
import subprocess
import sys
root = Path(__file__).resolve().parent
commands = [
    [sys.executable, str(root / "VERIFY_MANIFEST.py")],
    [sys.executable, str(root / "MINIMAL_CAUSAL_PROOF.py")],
    [sys.executable, "-m", "unittest", "discover", "-s", str(root / "tests"), "-p", "test_*.py", "-q"],
]
for command in commands:
    subprocess.run(command, cwd=root, check=True)
print("PASS_RUN_PROOF")
