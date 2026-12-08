from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
output = ROOT / "outputs" / "TEST_RESULTS.txt"
output.parent.mkdir(parents=True, exist_ok=True)
with output.open("w", encoding="utf-8") as handle:
    result = subprocess.run(
        [sys.executable, "-m", "pytest"],
        cwd=ROOT,
        text=True,
        stdout=handle,
        stderr=subprocess.STDOUT,
        check=False,
    )
text = output.read_text(encoding="utf-8")
print(text, end="")
raise SystemExit(result.returncode)
