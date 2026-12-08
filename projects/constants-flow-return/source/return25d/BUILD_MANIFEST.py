from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "MANIFEST_SHA256.csv"
EXCLUDED = {"MANIFEST_SHA256.csv"}
rows: list[tuple[str, int, str]] = []
for path in sorted(ROOT.rglob("*")):
    if not path.is_file() or path.name in EXCLUDED:
        continue
    relative = path.relative_to(ROOT).as_posix()
    if relative.startswith("logs/"):
        continue
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    rows.append((relative, path.stat().st_size, digest))
with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["path", "size", "sha256"])
    writer.writerows(rows)
print(f"MANIFEST_FILES={len(rows)}")
