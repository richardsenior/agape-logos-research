from __future__ import annotations
import csv, hashlib
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = root / "MANIFEST_SHA256.csv"
rows=[]
for path in sorted(root.rglob("*")):
    if not path.is_file() or path == manifest:
        continue
    rel=path.relative_to(root).as_posix()
    if rel.startswith(".pytest_cache/") or "__pycache__" in rel:
        continue
    rows.append((rel, hashlib.sha256(path.read_bytes()).hexdigest(), path.stat().st_size))
with manifest.open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["path","sha256","bytes"]); w.writerows(rows)
print(f"manifest: {len(rows)} files")
