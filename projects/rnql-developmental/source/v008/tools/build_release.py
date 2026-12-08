from __future__ import annotations

from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT.parent / f"{ROOT.name}.zip"
EXCLUDE_PARTS = {"__pycache__", ".pytest_cache", "build", ".git", ".venv"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}
EXCLUDE_NAMES = {"RELEASE_MANIFEST.json", "RELEASE_CHECKSUMS.txt"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def release_files() -> list[Path]:
    output: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if any(part in EXCLUDE_PARTS or part.endswith(".egg-info") for part in relative.parts):
            continue
        if path.suffix in EXCLUDE_SUFFIXES or path.name in EXCLUDE_NAMES:
            continue
        output.append(path)
    return sorted(output, key=lambda item: item.relative_to(ROOT).as_posix())


files = release_files()
manifest = {
    "schema": "rnql-release-manifest/v0.8",
    "project": ROOT.name,
    "files": [
        {
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha(path),
        }
        for path in files
    ],
}
manifest["manifest_body_sha256"] = hashlib.sha256(
    json.dumps(manifest["files"], sort_keys=True, separators=(",", ":")).encode("utf-8")
).hexdigest()
(ROOT / "RELEASE_MANIFEST.json").write_text(
    json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
    encoding="utf-8",
)
key_paths = [
    ROOT / "reports" / "results.json",
    ROOT / "PARENT_KERNEL_LOCK.json",
    ROOT / "SOURCE_LOCK.json",
    ROOT / "PROTOCOL_SEAL.json",
] + sorted((ROOT / "dist").glob("*.whl"))
(ROOT / "RELEASE_CHECKSUMS.txt").write_text(
    "".join(f"{sha(path)}  {path.relative_to(ROOT).as_posix()}\n" for path in key_paths),
    encoding="utf-8",
)
files = release_files() + [ROOT / "RELEASE_MANIFEST.json", ROOT / "RELEASE_CHECKSUMS.txt"]
files = sorted(set(files), key=lambda item: item.relative_to(ROOT).as_posix())
if OUTPUT.exists():
    OUTPUT.unlink()
with zipfile.ZipFile(OUTPUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for path in files:
        arcname = f"{ROOT.name}/{path.relative_to(ROOT).as_posix()}"
        info = zipfile.ZipInfo(arcname, date_time=(1980, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
print(OUTPUT)
print(hashlib.sha256(OUTPUT.read_bytes()).hexdigest())
