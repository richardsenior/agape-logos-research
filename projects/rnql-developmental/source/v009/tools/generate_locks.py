from __future__ import annotations

from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT / "sources" / "parent" / "RNQL_DEVELOPMENTAL_MOTOR_TRACE_LEARNER_v0_8.zip"
KERNEL = ROOT / "src" / "relational_kernel"
PARENT_PREFIX = "RNQL_DEVELOPMENTAL_MOTOR_TRACE_LEARNER_v0_8/src/relational_kernel/"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


with zipfile.ZipFile(PARENT) as archive:
    kernel_entries = []
    for path in sorted(KERNEL.glob("*.py")):
        member = PARENT_PREFIX + path.name
        parent_bytes = archive.read(member)
        local_bytes = path.read_bytes()
        kernel_entries.append({
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": len(local_bytes),
            "sha256": hashlib.sha256(local_bytes).hexdigest(),
            "parent_member": member,
            "parent_sha256": hashlib.sha256(parent_bytes).hexdigest(),
            "byte_match": local_bytes == parent_bytes,
        })
parent_lock = {
    "schema": "rnql-parent-kernel-lock/v0.9",
    "parent_artifact": {
        "path": PARENT.relative_to(ROOT).as_posix(),
        "bytes": PARENT.stat().st_size,
        "sha256": sha(PARENT),
    },
    "kernel_files": kernel_entries,
    "kernel_file_count": len(kernel_entries),
    "all_byte_match": all(item["byte_match"] for item in kernel_entries),
}
write(ROOT / "PARENT_KERNEL_LOCK.json", parent_lock)

source_paths = sorted(
    [
        path
        for folder in (ROOT / "src", ROOT / "spec", ROOT / "tests", ROOT / "docs", ROOT / "tools", ROOT / "examples", ROOT / "sources" / "rh_genealogy")
        for path in folder.rglob("*")
        if path.is_file() and path.suffix in {".py", ".md"}
    ]
    + [
        ROOT / "SOURCE_REGISTRY.json",
        ROOT / "README_PL.md",
        ROOT / "CLAIM_LEDGER.md",
    ],
    key=lambda path: path.relative_to(ROOT).as_posix(),
)
source_lock = {
    "schema": "rnql-source-lock/v0.9",
    "files": [
        {
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha(path),
        }
        for path in source_paths
    ],
    "parent_sha256": sha(PARENT),
    "source_registry_sha256": sha(ROOT / "SOURCE_REGISTRY.json"),
    "kernel_lock_sha256": sha(ROOT / "PARENT_KERNEL_LOCK.json"),
}
source_lock["body_sha256"] = hashlib.sha256(
    json.dumps(source_lock["files"], sort_keys=True, separators=(",", ":")).encode("utf-8")
).hexdigest()
write(ROOT / "SOURCE_LOCK.json", source_lock)

protocol_paths = sorted(
    list((ROOT / "spec").glob("*.md"))
    + list((ROOT / "src" / "rnql_developmental_local_zero_fiber_learner").glob("*.py")),
    key=lambda path: path.relative_to(ROOT).as_posix(),
)
protocol = {
    "schema": "rnql-local-zero-fiber-protocol-seal/v0.9",
    "temporal_status": "POST_IMPLEMENTATION_INTEGRITY_SEAL_NOT_A_PROSPECTIVE_PREREGISTRATION",
    "files": [
        {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path)}
        for path in protocol_paths
    ],
    "normative_claims": (
        "NO_SHARED_SPATIAL_REST_POINT",
        "RELATION_LOCAL_ZERO_FROM_TRANSVERSE_ENERGY_CURRENT_REVERSAL",
        "NO_HIDDEN_ACTION_OR_CONTEXT_LABELS_BEFORE_FINGERPRINT",
        "TRAINING_COVERS_54_OF_60_STATES",
        "ONE_COARSE_RELATION_SPLITS_BY_PREDICTIVE_RETURN",
        "OBSERVER_HIERARCHY_FROZEN_AT_PAIRWISE_ORDER",
        "HOLDOUT_SCORED_AFTER_PRE_UNBLIND_FINGERPRINT",
        "REAL_MEASURED_SIGNAL_CLAIM_BLOCKED_WITHOUT_SOURCE_BYTES",
        "NO_RH_PROOF_CLAIM",
    ),
}
protocol["seal_sha256"] = hashlib.sha256(
    json.dumps(protocol["files"], sort_keys=True, separators=(",", ":")).encode("utf-8")
).hexdigest()
write(ROOT / "PROTOCOL_SEAL.json", protocol)
print("generated locks")
