from pathlib import Path
from src.io_utils import relative_files, sha256_file, write_csv, write_json

ROOT = Path(__file__).resolve().parent
excluded_dirs = {"__pycache__", ".pytest_cache", "manifests"}
files = relative_files(ROOT, exclude_dirs=excluded_dirs)
rows = [{"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": sha256_file(path)} for path in files]
write_json(ROOT / "manifests/package_manifest.json", {"algorithm": "SHA-256", "file_count": len(rows), "files": rows})
write_csv(ROOT / "manifests/package_sha256.csv", rows, ["path", "bytes", "sha256"])
write_json(ROOT / "manifests/package_summary.json", {"file_count": len(rows), "total_bytes": sum(row["bytes"] for row in rows)})
print(f"manifest_files={len(rows)}")
