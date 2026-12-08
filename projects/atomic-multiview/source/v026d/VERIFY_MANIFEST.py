from __future__ import annotations
import csv
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = root / "MANIFEST_SHA256.csv"
failures = []
with manifest.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        path = root / row["path"]
        if not path.is_file():
            failures.append(f"MISSING {row['path']}")
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != row["sha256"]:
            failures.append(f"HASH {row['path']}")
if failures:
    print("\n".join(failures))
    raise SystemExit(1)
print("PASS_MANIFEST_VERIFICATION")
