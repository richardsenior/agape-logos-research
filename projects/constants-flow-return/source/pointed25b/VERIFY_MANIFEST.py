from __future__ import annotations

import csv
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "MANIFEST_SHA256.csv"


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            value.update(chunk)
    return value.hexdigest()


def main() -> int:
    if not MANIFEST.exists():
        print("manifest missing")
        return 2
    failures = []
    with MANIFEST.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            path = ROOT / row["path"]
            if not path.exists():
                failures.append(f"MISSING {row['path']}")
                continue
            actual_size = path.stat().st_size
            actual_digest = digest(path)
            if actual_size != int(row["bytes"]):
                failures.append(f"SIZE {row['path']} {actual_size} != {row['bytes']}")
            if actual_digest != row["sha256"]:
                failures.append(f"SHA256 {row['path']}")
    if failures:
        print("\n".join(failures))
        return 1
    print("MANIFEST_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
