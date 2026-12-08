"""Deterministic, atomic exports for scientific run artifacts.

The exports are deliberately separate from the main summary report.  They may
contain corpus-derived lexical material and therefore inherit the source
corpora's licensing obligations.  No raw CoNLL-U bytes are copied.
"""
from __future__ import annotations

import gzip
import json
import shutil
import tempfile
from pathlib import Path
from typing import Any, Mapping, Sequence

from .exact import canonical_json_bytes, sha256_file
from .factorization import FeaturePrimeCodebook
from .model import DependencyProfile, LexemeKey


PROFILE_SPLIT_ORDER = ("train", "pdb_test", "pud_holdout")


def _atomic_json(path: Path, payload: object) -> None:
    path.write_bytes(canonical_json_bytes(payload) + b"\n")


def _profile_payload(split: str, profile: DependencyProfile) -> dict[str, Any]:
    return {
        "schema": "rnql-dependency-lexeme-profile/v0.2.1",
        "split": split,
        "key": profile.key.canonical,
        "lemma": profile.key.lemma,
        "upos": profile.key.upos,
        "occurrences": profile.occurrences,
        "channels": {
            "structural": [list(item) for item in profile.structural],
            "lexical_roles": [list(item) for item in profile.lexical_roles],
            "adjacency": [list(item) for item in profile.adjacency],
            "morphology": [list(item) for item in profile.morphology],
        },
    }


def _write_profiles_gzip(
    path: Path,
    split_profiles: Mapping[str, Mapping[LexemeKey, DependencyProfile]],
) -> int:
    unknown = set(split_profiles) - set(PROFILE_SPLIT_ORDER)
    if unknown:
        raise ValueError(f"unknown profile splits: {sorted(unknown)!r}")
    records = 0
    with path.open("wb") as raw:
        # Empty filename plus mtime=0 makes the gzip stream reproducible.
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as stream:
            for split in PROFILE_SPLIT_ORDER:
                profiles = split_profiles.get(split, {})
                for key in sorted(profiles):
                    stream.write(canonical_json_bytes(_profile_payload(split, profiles[key])) + b"\n")
                    records += 1
    return records


def _file_record(path: Path, *, records: int | None = None) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "filename": path.name,
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
    }
    if records is not None:
        payload["records"] = records
    return payload


def export_scientific_artifacts(
    target_dir: str | Path,
    *,
    codebook: FeaturePrimeCodebook,
    split_profiles: Mapping[str, Mapping[LexemeKey, DependencyProfile]],
    anchor_diagnostics: Sequence[Mapping[str, Any]],
    source_manifest_sha256: str | None,
    replace: bool = False,
) -> dict[str, Any]:
    """Write all full-run maps atomically and return their manifest.

    The final directory appears only after every file and its manifest have
    been written.  Existing output is never overwritten unless ``replace`` is
    explicit.
    """
    target = Path(target_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    target_exists = target.exists()
    if target_exists and not replace:
        raise FileExistsError(f"artifact directory already exists: {target}")

    temporary = Path(tempfile.mkdtemp(prefix=f".{target.name}.tmp-", dir=target.parent))
    try:
        codebook_path = temporary / "feature_prime_codebook.json"
        codebook_payload = {
            "schema": "rnql-dependency-feature-prime-codebook/v0.2.1",
            "namespace": codebook.namespace,
            "codebook_id": codebook.codebook_id,
            "assignment_rule": "canonical Unicode order of frozen training structural feature ids",
            "feature_count": len(codebook.feature_to_prime),
            "feature_to_prime": [
                {"feature": feature, "prime": prime}
                for feature, prime in codebook.feature_to_prime
            ],
            "formal_operator_namespace_separate": True,
        }
        _atomic_json(codebook_path, codebook_payload)

        profiles_path = temporary / "lexeme_profiles.jsonl.gz"
        profile_records = _write_profiles_gzip(profiles_path, split_profiles)

        anchors_path = temporary / "anchor_orientation_diagnostics.json"
        anchors_payload = {
            "schema": "rnql-dependency-anchor-orientation-diagnostics/v0.2.1",
            "promotion_policy": "ROUTE_ONLY__NO_CORPUS_ONLY_SEMANTIC_PROMOTION",
            "records": list(anchor_diagnostics),
        }
        _atomic_json(anchors_path, anchors_payload)

        files = {
            codebook_path.name: _file_record(
                codebook_path,
                records=len(codebook.feature_to_prime),
            ),
            profiles_path.name: _file_record(profiles_path, records=profile_records),
            anchors_path.name: _file_record(anchors_path, records=len(anchor_diagnostics)),
        }
        manifest = {
            "schema": "rnql-dependency-scientific-artifact-manifest/v0.2.1",
            "source_acquisition_manifest_sha256": source_manifest_sha256,
            "raw_conllu_bytes_bundled": False,
            "license_note": (
                "lexeme_profiles.jsonl.gz is corpus-derived and inherits the applicable "
                "PDB/PUD source-license obligations; it is not part of the MIT release bundle"
            ),
            "files": files,
        }
        manifest_path = temporary / "artifact_manifest.json"
        _atomic_json(manifest_path, manifest)
        manifest_record = _file_record(manifest_path, records=len(files))

        backup: Path | None = None
        if target_exists:
            backup = target.with_name(f".{target.name}.previous")
            if backup.exists():
                raise FileExistsError(f"stale artifact backup exists: {backup}")
            target.rename(backup)
        try:
            temporary.rename(target)
        except Exception:
            if backup is not None and backup.exists() and not target.exists():
                backup.rename(target)
            raise
        else:
            if backup is not None:
                shutil.rmtree(backup)
        return {
            "status": "PASS",
            "directory": str(target),
            "manifest": manifest_record,
            "files": files,
        }
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
