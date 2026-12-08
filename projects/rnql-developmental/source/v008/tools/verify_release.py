from __future__ import annotations

from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


manifest = json.loads((ROOT / "RELEASE_MANIFEST.json").read_text(encoding="utf-8"))
errors = []
for entry in manifest["files"]:
    path = ROOT / entry["path"]
    if not path.is_file():
        errors.append(f"missing:{entry['path']}")
        continue
    if path.stat().st_size != entry["bytes"]:
        errors.append(f"bytes:{entry['path']}")
    if sha(path) != entry["sha256"]:
        errors.append(f"sha256:{entry['path']}")
body = hashlib.sha256(
    json.dumps(manifest["files"], sort_keys=True, separators=(",", ":")).encode("utf-8")
).hexdigest()
if body != manifest["manifest_body_sha256"]:
    errors.append("manifest_body_sha256")
print(json.dumps({"status": "PASS" if not errors else "BLOCK", "files": len(manifest["files"]), "errors": errors}, indent=2))
raise SystemExit(1 if errors else 0)
