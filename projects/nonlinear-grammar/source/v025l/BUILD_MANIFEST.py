from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "MANIFEST_SHA256.csv"
EXCLUDED_NAMES = {"MANIFEST_SHA256.csv"}
EXCLUDED_PARTS = {".pytest_cache", "__pycache__"}
rows: list[tuple[str, int, str]] = []
for path in sorted(ROOT.rglob("*")):
    if not path.is_file() or path.name in EXCLUDED_NAMES:
        continue
    relative_path = path.relative_to(ROOT)
    if any(part in EXCLUDED_PARTS for part in relative_path.parts):
        continue
    if path.suffix == ".pyc":
        continue
    relative = relative_path.as_posix()
    if relative.startswith("logs/"):
        continue
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    rows.append((relative, path.stat().st_size, digest))
with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["path", "size", "sha256"])
    writer.writerows(rows)
print(f"MANIFEST_FILES={len(rows)}")
