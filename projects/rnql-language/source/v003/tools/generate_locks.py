#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT.parent / "_work_v03" / "RNQL_DEPENDENCY_INDUCTION_v0_2_1"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parent_files = {}
    for package in ("relational_kernel", "relational_native_query_language", "rnql_dependency_induction"):
        for source in sorted((PARENT / "src" / package).rglob("*")):
            if not source.is_file() or "__pycache__" in source.parts:
                continue
            rel = source.relative_to(PARENT)
            child = ROOT / rel
            parent_files[str(rel)] = {
                "parent_sha256": digest(source),
                "child_sha256": digest(child),
                "byte_match": source.read_bytes() == child.read_bytes(),
            }
    write(
        ROOT / "PARENT_SOURCE_LOCK.json",
        {
            "schema": "rnql-grounded-parent-source-lock/v0.3",
            "parent": "RNQL_DEPENDENCY_INDUCTION_v0_2_1",
            "all_byte_match": all(row["byte_match"] for row in parent_files.values()),
            "files": parent_files,
        },
    )

    source_registry = json.loads((ROOT / "SOURCE_REGISTRY.json").read_text(encoding="utf-8"))
    source_files = {}
    for item in source_registry["sources"]:
        if not item.get("bundled"):
            continue
        rel = item["path"]
        source_files[rel] = digest(ROOT / rel)
    for rel in (
        "data/GROUNDING_PROTOCOL.json",
        "data/DEPENDENCY_EVIDENCE.json",
        "data/ENGLISH_MICRO_BOOKS.jsonl",
        "src/rnql_grounded_operator_induction/data/grounding_protocol.json",
        "src/rnql_grounded_operator_induction/data/dependency_evidence.json",
        "src/rnql_grounded_operator_induction/data/english_micro_books.jsonl",
        "src/relational_native_query_language/data/formal_operator_registry.json",
    ):
        source_files[rel] = digest(ROOT / rel)
    write(
        ROOT / "SOURCE_LOCK.json",
        {
            "schema": "rnql-grounded-source-lock/v0.3",
            "files": dict(sorted(source_files.items())),
        },
    )

    normative = {}
    for base in (ROOT / "src" / "rnql_grounded_operator_induction", ROOT / "spec"):
        for path in sorted(base.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                normative[str(path.relative_to(ROOT))] = digest(path)
    normative["data/GROUNDING_PROTOCOL.json"] = digest(ROOT / "data/GROUNDING_PROTOCOL.json")
    normative["data/DEPENDENCY_EVIDENCE.json"] = digest(ROOT / "data/DEPENDENCY_EVIDENCE.json")
    write(
        ROOT / "PROTOCOL_SEAL.json",
        {
            "schema": "rnql-grounded-local-protocol-seal/v0.3",
            "status": "LOCAL_HASH_SEAL__NOT_EXTERNALLY_TIMESTAMPED__RETROSPECTIVE",
            "files": dict(sorted(normative.items())),
        },
    )


if __name__ == "__main__":
    main()
