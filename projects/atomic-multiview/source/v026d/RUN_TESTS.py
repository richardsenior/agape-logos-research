from __future__ import annotations
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
raise SystemExit(subprocess.call([sys.executable, "-m", "pytest", "-q", str(root / "tests")], cwd=root))
