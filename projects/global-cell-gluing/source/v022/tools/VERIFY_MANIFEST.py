from __future__ import annotations
import csv, hashlib
from pathlib import Path

root=Path(__file__).resolve().parents[1]
manifest=root/"MANIFEST_SHA256.csv"
failed=[]
with manifest.open(encoding="utf-8") as f:
    for row in csv.DictReader(f):
        p=root/row["path"]
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=row["sha256"]:
            failed.append(row["path"])
if failed:
    raise SystemExit("MANIFEST FAIL: "+", ".join(failed))
print("MANIFEST PASS")
