from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def run(*args: str) -> None:
    print("$", " ".join(args), flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def main() -> int:
    run(sys.executable, "VERIFY_MANIFEST.py")
    run(sys.executable, "MINIMAL_CAUSAL_PROOF.py")
    run(sys.executable, "-m", "pytest", "-q")
    print("PASS_RUN_PROOF")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
