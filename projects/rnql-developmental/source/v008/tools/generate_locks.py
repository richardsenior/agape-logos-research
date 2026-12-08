from __future__ import annotations

from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
KERNEL = ROOT / "src" / "relational_kernel"
PARENT = ROOT / "sources" / "parent" / "RNQL_DEVELOPMENTAL_ACTION_ALGEBRA_LEARNER_v0_7.zip"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


kernel_files = tuple(sorted(KERNEL.glob("*.py")))
parent_lock = {
    "schema": "rnql-parent-kernel-lock/v0.8",
    "parent_artifact": {
        "path": PARENT.relative_to(ROOT).as_posix(),
        "bytes": PARENT.stat().st_size,
        "sha256": sha(PARENT),
    },
    "kernel_files": [
        {
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha(path),
        }
        for path in kernel_files
    ],
    "kernel_file_count": len(kernel_files),
    "claim": "BYTE_IDENTITY_OF_THE_FROZEN_RELATIONAL_KERNEL_COPY",
}
write(ROOT / "PARENT_KERNEL_LOCK.json", parent_lock)

source_paths = sorted(
    [
        path
        for folder in (ROOT / "src", ROOT / "spec", ROOT / "tests")
        for path in folder.rglob("*")
        if path.is_file() and path.suffix in {".py", ".md"}
    ],
    key=lambda path: path.relative_to(ROOT).as_posix(),
)
source_lock = {
    "schema": "rnql-source-lock/v0.8",
    "files": [
        {
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha(path),
        }
        for path in source_paths
    ],
    "parent_sha256": sha(PARENT),
    "kernel_lock_sha256": sha(ROOT / "PARENT_KERNEL_LOCK.json"),
}
source_lock["body_sha256"] = hashlib.sha256(
    json.dumps(source_lock["files"], sort_keys=True, separators=(",", ":")).encode("utf-8")
).hexdigest()
write(ROOT / "SOURCE_LOCK.json", source_lock)

protocol_paths = sorted(
    list((ROOT / "spec").glob("*.md"))
    + list((ROOT / "src" / "rnql_developmental_motor_trace_learner").glob("*.py")),
    key=lambda path: path.relative_to(ROOT).as_posix(),
)
protocol = {
    "schema": "rnql-protocol-integrity-seal/v0.8",
    "temporal_status": "POST_IMPLEMENTATION_INTEGRITY_SEAL_NOT_A_PREREGISTRATION",
    "files": [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path)}
        for path in protocol_paths
    ],
    "normative_claims": [
        "NO_INPUT_ACTION_IDS",
        "CONTINUOUS_PIECEWISE_LINEAR_MOTOR_TRACE",
        "IDENTITY_FROM_EFFECT_BAND",
        "P5_IS_FIRST_COMMUTATOR",
        "P7_IS_NESTED_COMMUTATOR",
        "PRIME_RELABELING_IS_GAUGE",
        "HOLDOUT_WORDS_ARE_SCORED_AFTER_MODEL_FINGERPRINT",
    ],
}
protocol["seal_sha256"] = hashlib.sha256(
    json.dumps(protocol["files"], sort_keys=True, separators=(",", ":")).encode("utf-8")
).hexdigest()
write(ROOT / "PROTOCOL_SEAL.json", protocol)
print("generated locks")
