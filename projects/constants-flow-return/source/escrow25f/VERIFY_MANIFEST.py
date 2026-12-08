from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "MANIFEST_SHA256.csv"
failures: list[str] = []
with MANIFEST.open("r", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle):
        path = ROOT / row["path"]
        if not path.exists():
            failures.append(f"missing:{row['path']}")
            continue
        if path.stat().st_size != int(row["size"]):
            failures.append(f"size:{row['path']}")
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            failures.append(f"hash:{row['path']}")
if failures:
    print("\n".join(failures))
    raise SystemExit("MANIFEST_VERIFICATION_FAILED")
print("PASS_MANIFEST_VERIFICATION")
