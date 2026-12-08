from __future__ import annotations

from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
STEPS = [
    "RUN_ANALYSIS.py",
    "RUN_TESTS.py",
    "CHECK_DETERMINISM.py",
    "GENERATE_REPORTS.py",
    "CREATE_REPORT_ASSETS.py",
    "BUILD_FILE_TREE.py",
    "BUILD_MANIFEST.py",
    "VERIFY_MANIFEST.py",
]

for step in STEPS:
    print(f"\n=== {step} ===", flush=True)
    completed = subprocess.run([sys.executable, str(ROOT / step)], cwd=ROOT)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)

print("\nRECOMPUTE_ALL: PASS")
