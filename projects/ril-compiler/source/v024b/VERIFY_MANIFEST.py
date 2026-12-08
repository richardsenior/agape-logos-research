from pathlib import Path
from src.io_utils import read_json, sha256_file, write_json

ROOT = Path(__file__).resolve().parent
manifest = read_json(ROOT / "manifests/package_manifest.json")
rows = []
for item in manifest["files"]:
    path = ROOT / item["path"]
    actual = sha256_file(path) if path.exists() else None
    rows.append({"path": item["path"], "exists": path.exists(), "expected": item["sha256"], "actual": actual, "pass": actual == item["sha256"]})
verification = {"pass": all(row["pass"] for row in rows), "verified": sum(row["pass"] for row in rows), "total": len(rows), "rows": rows}
write_json(ROOT / "manifests/verification.json", verification)
print(f"verified={verification['verified']}/{verification['total']}")
raise SystemExit(0 if verification["pass"] else 1)
