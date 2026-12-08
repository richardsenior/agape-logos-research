#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path

EXCLUDE = {"MANIFEST_SHA256.json", "MANIFEST_SHA256.txt", "WERYFIKACJA_PAKIETU.txt"}


def main() -> None:
    root = Path(__file__).resolve().parent
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        if path.name in EXCLUDE or "/__pycache__/" in f"/{rel}/" or rel.endswith(".pyc"):
            continue
        data = path.read_bytes()
        rows.append({"path": rel, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
    (root / "MANIFEST_SHA256.json").write_text(json.dumps({"files": rows}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (root / "MANIFEST_SHA256.txt").write_text("".join(f"{row['sha256']}  {row['path']}\n" for row in rows), encoding="utf-8")
    print(f"manifest files: {len(rows)}")


if __name__ == "__main__":
    main()
