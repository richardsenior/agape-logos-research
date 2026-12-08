
from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def canonical_sha(value: Any) -> str:
    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()

def file_sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):
            h.update(b)
    return h.hexdigest()

def load_config() -> dict:
    return json.loads((ROOT/"config"/"frozen_protocol.json").read_text(encoding="utf-8"))

def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False)+"\n",encoding="utf-8")

def tracked_code_files() -> list[str]:
    return [
        "VERSION.txt","config/frozen_protocol.json",
        "src/mrk_core.py","src/ring_foliation.py","src/measured_data.py",
        "src/measured_crystallizer.py","src/protocol.py",
        "PREPARE_DATA.py","RUN_FORMAL_CERTIFICATES.py","RUN_MEASURED_AUDIT.py",
        "RUN_CONTROLS.py","RUN_GATE.py","CREATE_REPORT_ASSETS.py",
        "FREEZE_PROTOCOL.py","CHECK_DETERMINISM.py","BUILD_MANIFEST.py",
        "RECOMPUTE_ALL.py","tests/test_v08a.py"
    ]

def tracked_code_manifest() -> dict[str,str]:
    return {n:file_sha256(ROOT/n) for n in tracked_code_files()}
