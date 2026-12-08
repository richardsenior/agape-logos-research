#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    errors: list[str] = []
    checked = 0

    parent = json.loads((ROOT / "PARENT_SOURCE_LOCK.json").read_text(encoding="utf-8"))
    if not parent.get("all_byte_match"):
        errors.append("parent_declared_mismatch")
    for rel, row in parent["files"].items():
        checked += 1
        path = ROOT / rel
        if not path.exists() or digest(path) != row["child_sha256"] or not row["byte_match"]:
            errors.append(f"parent:{rel}")

    for lock_name in ("SOURCE_LOCK.json", "PROTOCOL_SEAL.json"):
        lock = json.loads((ROOT / lock_name).read_text(encoding="utf-8"))
        for rel, expected in lock["files"].items():
            checked += 1
            path = ROOT / rel
            if not path.exists() or digest(path) != expected:
                errors.append(f"{lock_name}:{rel}")

    registry = json.loads((ROOT / "SOURCE_REGISTRY.json").read_text(encoding="utf-8"))
    for item in registry["sources"]:
        if not item.get("bundled"):
            continue
        checked += 1
        path = ROOT / item["path"]
        if not path.exists() or digest(path) != item["sha256"]:
            errors.append(f"source_registry:{item['source_id']}")

    report = json.loads((ROOT / "reports/results.json").read_text(encoding="utf-8"))
    expected = {
        ("decision",): "PASS",
        ("version",): "0.3.0",
        ("candidate_summary", "pass"): 0,
        ("candidate_summary", "route"): 7,
        ("candidate_summary", "block"): 5,
        ("candidate_summary", "promoted_sense_rules"): 0,
        ("book_world_bridge", "status"): "PASS",
        ("semantic_codec", "difference_without_context", "status"): "ROUTE",
        ("semantic_codec", "difference_hydrogen_context", "status"): "PASS",
        ("semantic_codec", "difference_bad_context", "status"): "BLOCK",
        ("kernel_bridge", "history_count"): 2,
        ("kernel_bridge", "token_count"): 1,
    }
    for path, wanted in expected.items():
        value = report
        for key in path:
            value = value[key]
        if value != wanted:
            errors.append(f"report:{'.'.join(path)}:{value!r}!={wanted!r}")

    reproduction = json.loads((ROOT / "reports/dependency_evidence_reproduction.json").read_text(encoding="utf-8"))
    if reproduction.get("status") != "PASS":
        errors.append("evidence_reproduction")

    manifest_checked = 0
    manifest_path = ROOT / "RELEASE_MANIFEST.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for rel, expected in manifest["files"].items():
            manifest_checked += 1
            path = ROOT / rel
            if not path.exists() or digest(path) != expected:
                errors.append(f"manifest:{rel}")

    payload = {
        "decision": "PASS" if not errors else "BLOCK",
        "locked_files_checked": checked,
        "release_manifest_files_checked": manifest_checked,
        "errors": errors,
        "report_sha256": digest(ROOT / "reports/results.json"),
        "protocol_seal_sha256": digest(ROOT / "PROTOCOL_SEAL.json"),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
