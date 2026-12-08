from __future__ import annotations

from pathlib import Path
import hashlib
import zipfile

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / f"{ROOT.name}.zip"
SHA = ROOT.parent / f"{ROOT.name}.zip.sha256"
EXCLUDED_PARTS = {"__pycache__", ".pytest_cache"}
FIXED_TIME = (2026, 8, 11, 12, 0, 0)

files = []
for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDED_PARTS for part in relative.parts):
        continue
    files.append(path)

with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for path in sorted(files, key=lambda item: str(item.relative_to(ROOT))):
        relative = Path(ROOT.name) / path.relative_to(ROOT)
        info = zipfile.ZipInfo(str(relative).replace("\\", "/"), FIXED_TIME)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

value = hashlib.sha256(OUT.read_bytes()).hexdigest()
SHA.write_text(f"{value}  {OUT.name}\n", encoding="utf-8")
print(f"release={OUT}")
print(f"files={len(files)}")
print(f"sha256={value}")
