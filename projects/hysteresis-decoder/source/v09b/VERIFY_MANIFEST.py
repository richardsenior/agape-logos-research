#!/usr/bin/env python3
from __future__ import annotations
import hashlib
from pathlib import Path
import sys
root = Path(__file__).resolve().parent
manifest = root / "MANIFEST_SHA256.txt"
if not manifest.exists():
    print("Brak MANIFEST_SHA256.txt")
    raise SystemExit(2)
errors = []
count = 0
for line in manifest.read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    digest, relative = line.split("  ", 1)
    path = root / relative
    if not path.exists():
        errors.append(f"MISSING {relative}")
        continue
    current = hashlib.sha256(path.read_bytes()).hexdigest()
    count += 1
    if current != digest:
        errors.append(f"MISMATCH {relative}")
if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print(f"PASS_MANIFEST {count}/{count}")
