from __future__ import annotations

from pathlib import Path
import json
import subprocess
import sys
import zipfile

from src.io_utils import read_json, sha256_file, write_json

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
archive = PARENT / f"{ROOT.name}.zip"
sha_path = PARENT / f"{ROOT.name}.zip.sha256"

# Recompute all evidence before the final package unless the caller has
# already executed and verified the individual stages.  The explicit flag is
# useful in constrained runners with a short per-command wall-clock limit.
skip_recompute = "--skip-recompute" in sys.argv[1:]
if not skip_recompute:
    completed = subprocess.run([sys.executable, "RECOMPUTE_ALL.py"], cwd=ROOT)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)

release_summary = {
    "version": "v0.24B",
    "archive_name": archive.name,
    "verdict": read_json(ROOT / "results/summary.json")["verdict"],
    "gate": read_json(ROOT / "results/gate_summary.json"),
    "controls": read_json(ROOT / "results/control_summary.json"),
    "obligations": read_json(ROOT / "results/obligation_summary.json"),
    "tests": read_json(ROOT / "results/test_summary.json"),
    "determinism": read_json(ROOT / "results/determinism_certificate.json"),
    "protocol_seal": read_json(ROOT / "results/summary.json")["protocol_seal"],
}
write_json(ROOT / "results/release_summary.json", release_summary)

# release_summary changes package contents: rebuild and verify manifest once.
for step in ("BUILD_FILE_TREE.py", "BUILD_MANIFEST.py", "VERIFY_MANIFEST.py"):
    completed = subprocess.run([sys.executable, step], cwd=ROOT)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)

if archive.exists():
    archive.unlink()
fixed_time = (2026, 8, 11, 0, 0, 0)
with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as handle:
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(PARENT)
        if not path.is_file() or any(part in {"__pycache__", ".pytest_cache"} for part in path.relative_to(ROOT).parts):
            continue
        info = zipfile.ZipInfo(str(relative).replace("\\", "/"), date_time=fixed_time)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        handle.writestr(info, path.read_bytes())

digest = sha256_file(archive)
sha_path.write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
print(archive)
print(digest)
