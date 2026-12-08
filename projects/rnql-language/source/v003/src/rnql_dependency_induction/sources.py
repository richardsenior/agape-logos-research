"""Pinned source registry, acquisition and byte-lock verification."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from .conllu import corpus_stats, parse_conllu_file
from .exact import canonical_json_bytes, sha256_bytes, sha256_file
from .model import Status


@dataclass(frozen=True)
class SourceSpec:
    source_id: str
    treebank: str
    tag: str
    filename: str
    url: str
    license: str
    expected_sentences: int
    expected_syntactic_words: int


@dataclass(frozen=True)
class SourceCheck:
    source_id: str
    path: str
    status: Status
    reason: str
    sha256: str | None
    sentences: int | None
    syntactic_words: int | None


@dataclass(frozen=True)
class AcquisitionLockCheck:
    status: Status
    reason: str
    manifest_path: str
    manifest_sha256: str | None
    registry_digest: str
    files: tuple[tuple[str, str], ...]


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def registry_path() -> Path:
    root = project_root()
    candidate = root / "SOURCE_REGISTRY.json"
    if candidate.exists():
        return candidate
    # Installed wheel stores a package copy.
    return Path(__file__).with_name("data") / "source_registry.json"


def load_registry(path: str | Path | None = None) -> tuple[SourceSpec, ...]:
    raw = json.loads(Path(path or registry_path()).read_text(encoding="utf-8"))
    return tuple(
        SourceSpec(
            source_id=item["source_id"],
            treebank=item["treebank"],
            tag=item["tag"],
            filename=item["filename"],
            url=item["url"],
            license=item["license"],
            expected_sentences=int(item["expected_sentences"]),
            expected_syntactic_words=int(item["expected_syntactic_words"]),
        )
        for item in raw["sources"]
    )


def registry_digest(registry: tuple[SourceSpec, ...] | None = None) -> str:
    specs = registry or load_registry()
    payload = [
        {
            "source_id": spec.source_id,
            "treebank": spec.treebank,
            "tag": spec.tag,
            "filename": spec.filename,
            "url": spec.url,
            "license": spec.license,
            "expected_sentences": spec.expected_sentences,
            "expected_syntactic_words": spec.expected_syntactic_words,
        }
        for spec in specs
    ]
    return sha256_bytes(canonical_json_bytes(payload))


def default_data_dir() -> Path:
    return project_root() / "data" / "external" / "ud-2.18"


def acquisition_manifest_path(data_dir: str | Path | None = None) -> Path:
    return Path(data_dir or default_data_dir()) / "ACQUISITION_MANIFEST.json"


def preflight(
    data_dir: str | Path | None = None,
    *,
    registry: tuple[SourceSpec, ...] | None = None,
) -> tuple[SourceCheck, ...]:
    base = Path(data_dir or default_data_dir())
    checks: list[SourceCheck] = []
    for spec in registry or load_registry():
        path = base / spec.filename
        if not path.exists():
            checks.append(SourceCheck(
                source_id=spec.source_id,
                path=str(path),
                status=Status.BLOCK,
                reason="MISSING_EXTERNAL_SOURCE_BYTES",
                sha256=None,
                sentences=None,
                syntactic_words=None,
            ))
            continue
        try:
            sentences = parse_conllu_file(path)
            stats = corpus_stats(sentences)
        except Exception as exc:  # preflight must convert parser errors to BLOCK
            checks.append(SourceCheck(
                source_id=spec.source_id,
                path=str(path),
                status=Status.BLOCK,
                reason=f"CONLLU_VALIDATION_FAILED:{type(exc).__name__}:{exc}",
                sha256=sha256_file(path),
                sentences=None,
                syntactic_words=None,
            ))
            continue
        if stats.sentences != spec.expected_sentences:
            status = Status.BLOCK
            reason = f"SENTENCE_COUNT_MISMATCH:{stats.sentences}!={spec.expected_sentences}"
        elif stats.syntactic_words != spec.expected_syntactic_words:
            status = Status.BLOCK
            reason = (
                f"SYNTACTIC_WORD_COUNT_MISMATCH:{stats.syntactic_words}!="
                f"{spec.expected_syntactic_words}"
            )
        else:
            status = Status.PASS
            reason = "LOCATOR_TAG_AND_STRUCTURAL_COUNTS_MATCH"
        checks.append(SourceCheck(
            source_id=spec.source_id,
            path=str(path),
            status=status,
            reason=reason,
            sha256=sha256_file(path),
            sentences=stats.sentences,
            syntactic_words=stats.syntactic_words,
        ))
    return tuple(checks)


def _manifest_payload(
    checks: tuple[SourceCheck, ...],
    *,
    registry: tuple[SourceSpec, ...] | None = None,
) -> dict[str, object]:
    specs = registry or load_registry()
    filenames = {spec.source_id: spec.filename for spec in specs}
    return {
        "schema": "rnql-dependency-acquisition-manifest/v0.2",
        "registry_digest": registry_digest(specs),
        "files": [
            {
                "source_id": check.source_id,
                "filename": filenames[check.source_id],
                "sha256": check.sha256,
                "sentences": check.sentences,
                "syntactic_words": check.syntactic_words,
            }
            for check in checks
        ],
    }


def write_acquisition_manifest(
    data_dir: str | Path | None = None,
    *,
    registry: tuple[SourceSpec, ...] | None = None,
    force: bool = False,
) -> AcquisitionLockCheck:
    """Freeze local source bytes after strict structural validation.

    This operation is explicit.  A scientific run is prohibited until the
    resulting byte manifest exists and is verified again at run time.
    """
    base = Path(data_dir or default_data_dir())
    specs = registry or load_registry()
    checks = preflight(base, registry=specs)
    manifest_path = acquisition_manifest_path(base)
    if not all(check.status == Status.PASS for check in checks):
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason="SOURCE_PREFLIGHT_FAILED__MANIFEST_NOT_WRITTEN",
            manifest_path=str(manifest_path),
            manifest_sha256=None,
            registry_digest=registry_digest(specs),
            files=tuple(
                (check.source_id, check.sha256 or "")
                for check in checks
            ),
        )
    if manifest_path.exists() and not force:
        current = verify_acquisition_manifest(base, registry=specs)
        if current.status == Status.PASS:
            return current
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason="EXISTING_ACQUISITION_MANIFEST_CONFLICT__USE_FORCE_EXPLICITLY",
            manifest_path=str(manifest_path),
            manifest_sha256=sha256_file(manifest_path),
            registry_digest=registry_digest(specs),
            files=tuple((check.source_id, check.sha256 or "") for check in checks),
        )
    payload = _manifest_payload(checks, registry=specs)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_bytes(canonical_json_bytes(payload) + b"\n")
    return verify_acquisition_manifest(base, registry=specs)


def verify_acquisition_manifest(
    data_dir: str | Path | None = None,
    *,
    registry: tuple[SourceSpec, ...] | None = None,
) -> AcquisitionLockCheck:
    """Verify the local byte lock and structural obligations."""
    base = Path(data_dir or default_data_dir())
    specs = registry or load_registry()
    expected_registry_digest = registry_digest(specs)
    manifest_path = acquisition_manifest_path(base)
    if not manifest_path.exists():
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason="ACQUISITION_MANIFEST_MISSING",
            manifest_path=str(manifest_path),
            manifest_sha256=None,
            registry_digest=expected_registry_digest,
            files=(),
        )
    try:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason=f"ACQUISITION_MANIFEST_INVALID:{type(exc).__name__}:{exc}",
            manifest_path=str(manifest_path),
            manifest_sha256=sha256_file(manifest_path),
            registry_digest=expected_registry_digest,
            files=(),
        )
    if raw.get("schema") != "rnql-dependency-acquisition-manifest/v0.2":
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason="ACQUISITION_MANIFEST_SCHEMA_MISMATCH",
            manifest_path=str(manifest_path),
            manifest_sha256=sha256_file(manifest_path),
            registry_digest=expected_registry_digest,
            files=(),
        )
    if raw.get("registry_digest") != expected_registry_digest:
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason="ACQUISITION_MANIFEST_REGISTRY_MISMATCH",
            manifest_path=str(manifest_path),
            manifest_sha256=sha256_file(manifest_path),
            registry_digest=expected_registry_digest,
            files=(),
        )
    entries = raw.get("files")
    if not isinstance(entries, list):
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason="ACQUISITION_MANIFEST_FILES_INVALID",
            manifest_path=str(manifest_path),
            manifest_sha256=sha256_file(manifest_path),
            registry_digest=expected_registry_digest,
            files=(),
        )
    source_ids: list[str] = []
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("source_id"), str):
            return AcquisitionLockCheck(
                status=Status.BLOCK,
                reason="ACQUISITION_MANIFEST_FILES_INVALID",
                manifest_path=str(manifest_path),
                manifest_sha256=sha256_file(manifest_path),
                registry_digest=expected_registry_digest,
                files=(),
            )
        source_ids.append(entry["source_id"])
    if len(entries) != len(specs) or len(set(source_ids)) != len(source_ids):
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason="ACQUISITION_MANIFEST_HAS_EXTRA_OR_DUPLICATE_SOURCE_IDS",
            manifest_path=str(manifest_path),
            manifest_sha256=sha256_file(manifest_path),
            registry_digest=expected_registry_digest,
            files=(),
        )
    by_id = {entry["source_id"]: entry for entry in entries}
    checks = preflight(base, registry=specs)
    observed: list[tuple[str, str]] = []
    for spec, check in zip(specs, checks, strict=True):
        if check.status != Status.PASS:
            return AcquisitionLockCheck(
                status=Status.BLOCK,
                reason=f"LOCKED_SOURCE_PREFLIGHT_FAILED:{spec.source_id}:{check.reason}",
                manifest_path=str(manifest_path),
                manifest_sha256=sha256_file(manifest_path),
                registry_digest=expected_registry_digest,
                files=tuple(observed),
            )
        entry = by_id.get(spec.source_id)
        if entry is None:
            return AcquisitionLockCheck(
                status=Status.BLOCK,
                reason=f"LOCKED_SOURCE_ENTRY_MISSING:{spec.source_id}",
                manifest_path=str(manifest_path),
                manifest_sha256=sha256_file(manifest_path),
                registry_digest=expected_registry_digest,
                files=tuple(observed),
            )
        expected = (
            entry.get("filename"),
            entry.get("sha256"),
            entry.get("sentences"),
            entry.get("syntactic_words"),
        )
        actual = (
            spec.filename,
            check.sha256,
            check.sentences,
            check.syntactic_words,
        )
        if expected != actual:
            return AcquisitionLockCheck(
                status=Status.BLOCK,
                reason=f"LOCKED_SOURCE_BYTES_OR_STATS_MISMATCH:{spec.source_id}",
                manifest_path=str(manifest_path),
                manifest_sha256=sha256_file(manifest_path),
                registry_digest=expected_registry_digest,
                files=tuple(observed + [(spec.source_id, check.sha256 or "")]),
            )
        observed.append((spec.source_id, check.sha256 or ""))
    if set(by_id) != {spec.source_id for spec in specs}:
        return AcquisitionLockCheck(
            status=Status.BLOCK,
            reason="ACQUISITION_MANIFEST_HAS_EXTRA_OR_DUPLICATE_SOURCE_IDS",
            manifest_path=str(manifest_path),
            manifest_sha256=sha256_file(manifest_path),
            registry_digest=expected_registry_digest,
            files=tuple(observed),
        )
    return AcquisitionLockCheck(
        status=Status.PASS,
        reason="SOURCE_BYTES_AND_STRUCTURAL_COUNTS_MATCH_ACQUISITION_MANIFEST",
        manifest_path=str(manifest_path),
        manifest_sha256=sha256_file(manifest_path),
        registry_digest=expected_registry_digest,
        files=tuple(observed),
    )


def acquire_sources(
    destination: str | Path | None = None,
    *,
    timeout_seconds: int = 120,
) -> tuple[SourceCheck, ...]:
    """Download pinned files atomically and freeze their local SHA-256 values."""
    base = Path(destination or default_data_dir())
    base.mkdir(parents=True, exist_ok=True)
    for spec in load_registry():
        target = base / spec.filename
        fd, raw_temp = tempfile.mkstemp(prefix=spec.filename + ".", dir=base)
        os.close(fd)
        temporary = Path(raw_temp)
        try:
            with urllib.request.urlopen(spec.url, timeout=timeout_seconds) as response, temporary.open("wb") as out:
                shutil.copyfileobj(response, out)
            temporary.replace(target)
        finally:
            if temporary.exists():
                temporary.unlink()
    checks = preflight(base)
    if all(check.status == Status.PASS for check in checks):
        lock = write_acquisition_manifest(base, force=True)
        if lock.status != Status.PASS:
            raise RuntimeError(lock.reason)
    return checks
