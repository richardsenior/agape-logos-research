#!/usr/bin/env python3
"""Create the package SHA-256 manifest and run v0.29I verification."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    root = Path(__file__).resolve().parent
    shutil.rmtree(root / "__pycache__", ignore_errors=True)
    for path in root.rglob("*.pyc"):
        path.unlink()
    for path in (root / "figures").glob("*.png"):
        path.unlink()
    for name in ("run_additional_audits.py.tmp", "PARENT_LINEAGE_PREV.json"):
        (root / name).unlink(missing_ok=True)

    excluded = {"MANIFEST_SHA256.json", "WERYFIKACJA_PAKIETU.txt"}
    files: list[dict[str, object]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name in excluded or "__pycache__" in path.parts:
            continue
        files.append(
            {
                "path": path.relative_to(root).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": sha(path),
            }
        )
    manifest = {"schema": "MRK_PACKAGE_MANIFEST_v1", "file_count": len(files), "files": files}
    (root / "MANIFEST_SHA256.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    subprocess.run([sys.executable, str(root / "verify_package.py")], check=True, cwd=root)
    print(f"sealed {len(files)} files")


if __name__ == "__main__":
    main()
