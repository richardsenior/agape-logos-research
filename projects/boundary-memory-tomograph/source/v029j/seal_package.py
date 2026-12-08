#!/usr/bin/env python3
"""Create payload manifest and deterministic ZIP for MRK v0.29J."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / f"{ROOT.name}.zip"
SHA = ROOT.parent / f"{ROOT.name}.zip.sha256"
EXCLUDE = {"MANIFEST_SHA256.json", "WERYFIKACJA_PAKIETU.txt"}


def payload_files() -> list[Path]:
    out = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if "__pycache__" in rel.parts or path.suffix == ".pyc" or rel.as_posix() in EXCLUDE:
            continue
        out.append(path)
    return sorted(out, key=lambda p: p.relative_to(ROOT).as_posix())


def main() -> None:
    files = payload_files()
    manifest = {
        "schema": "MRK_PACKAGE_MANIFEST_v1",
        "root": ROOT.name,
        "excluded_self_referential_files": sorted(EXCLUDE),
        "file_count": len(files),
        "files": [
            {
                "path": p.relative_to(ROOT).as_posix(),
                "size": p.stat().st_size,
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            }
            for p in files
        ],
    }
    (ROOT / "MANIFEST_SHA256.json").write_text(
        json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False), encoding="utf-8"
    )
    subprocess.run([sys.executable, "verify_package.py"], cwd=ROOT, check=True)

    if OUT.exists():
        OUT.unlink()
    all_zip_files = [p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in sorted(all_zip_files, key=lambda x: x.relative_to(ROOT).as_posix()):
            arc = f"{ROOT.name}/{p.relative_to(ROOT).as_posix()}"
            info = zipfile.ZipInfo.from_file(p, arcname=arc)
            info.date_time = (2026, 8, 29, 0, 0, 0)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            zf.writestr(info, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    SHA.write_text(f"{digest}  {OUT.name}\n", encoding="utf-8")
    print(f"Sealed {OUT.name}: {digest}")


if __name__ == "__main__":
    main()
