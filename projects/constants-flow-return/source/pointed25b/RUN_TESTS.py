from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def main() -> int:
    result = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, text=True)
    return int(result.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
