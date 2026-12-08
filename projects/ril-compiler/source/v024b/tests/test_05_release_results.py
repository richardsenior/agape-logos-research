from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from src.io_utils import sha256_file


def read_csv(root: Path, relative: str):
    with (root / relative).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_gate_summary(results):
    summary = results["gate_summary"]
    assert summary == {"pass": True, "passed": 49, "total": 49, "verdict": results["summary"]["verdict"]}


def test_control_summary(results):
    assert results["control_summary"] == {"pass": True, "passed": 19, "total": 19}


def test_obligation_summary(results):
    assert results["obligation_summary"] == {"pass": True, "passed": 36, "total": 36}


@pytest.mark.parametrize("index", range(49))
def test_every_gate_row_passes(root, index):
    row = read_csv(root, "results/gate_matrix.csv")[index]
    assert row["pass"] == "True"
    assert row["observed"] == row["expected"]


@pytest.mark.parametrize("index", range(19))
def test_every_control_row_passes(root, index):
    row = read_csv(root, "results/control_matrix.csv")[index]
    assert row["pass"] == "True"


@pytest.mark.parametrize("index", range(36))
def test_every_adapter_obligation_passes(root, index):
    row = read_csv(root, "results/obligation_matrix.csv")[index]
    assert row["pass"] == "True"


def test_protocol_seal_verifies(results):
    protocol = results["protocol_verification"]
    assert protocol["pass"] is True
    assert protocol["actual_protocol_seal"] == protocol["expected_protocol_seal"]
    assert protocol["unblind_key_excluded"] is True
    assert all(row["pass"] for row in protocol["rows"])


def test_formal_blind_decision(results):
    formal = results["formal_blind_audit"]
    assert formal["pass"] is True
    assert formal["pre_unblind"]["exact"]["pass"] is True
    assert formal["pre_unblind"]["near_miss"]["pass"] is False
    assert formal["unblind"]["pass"] is True
    assert formal["unblind"]["performed_after_pre_unblind_result"] is True


def test_runtime_zero_violations(results):
    runtime = results["runtime_conformance"]
    assert runtime["total_violations"] == 0
    assert all(item["pass"] for item in runtime["adapters"].values())


@pytest.mark.parametrize("name,expected", [
    ("eeg_development_positive_control", "BLIND_OPERATOR_BISIMULATION_CERTIFIED"),
    ("eeg_chronological_holdout", "BLIND_OPERATOR_TRANSFER_NOT_CERTIFIED"),
    ("protein_group_holdout", "STABLE_TARGET_OPERATOR_MISMATCH"),
    ("water_R_OO_extrapolation_holdout", "BLIND_OPERATOR_TRANSFER_NOT_CERTIFIED"),
])
def test_empirical_classifications(results, name, expected):
    item = results["empirical_transfer"]["results"][name]
    assert item["classification"] == expected


def test_only_development_positive_control_certifies(results):
    empirical = results["empirical_transfer"]["results"]
    passed = [name for name, item in empirical.items() if item["mechanism_transfer_pass"]]
    assert passed == ["eeg_development_positive_control"]


def test_common_mechanism_is_not_certified(results):
    summary = results["summary"]
    assert summary["gate_pass"] is True
    assert summary["common_mechanism_certified"] is False
    assert summary["mechanism_verdict"] == "COMMON_MECHANISM_NOT_CERTIFIED"


def test_schema_bisimulation_has_claim_boundary(results):
    schema = results["schema_bisimulation"]
    assert schema["pass"] is True
    assert schema["claim_boundary_enforced"] is True
    for row in schema["rows"]:
        assert row["classification"] == "EXACT_ROOTED_BLIND_BISIMULATION"
        assert row["evidence_boundary"] == "SCHEMA_BISIMULATION_ONLY_COMPILER_INDUCED_NOT_MECHANISM_EVIDENCE"


def test_external_coordinate_attempt_is_excluded_from_final_protocol(root):
    archived = root / "docs/archived_protocol_attempt/README_PL.md"
    assert archived.exists()
    text = archived.read_text(encoding="utf-8")
    assert "niewykonan" in text.lower()
    protocol = json.loads((root / "config/protocol_seal.json").read_text(encoding="utf-8"))
    sealed_paths = set(protocol["sealed_paths"])
    assert all(not path.startswith("data/external_holdout") for path in sealed_paths)
    assert all(not path.startswith("docs/archived_protocol_attempt") for path in sealed_paths)


def test_final_verdict_file_matches_summary(root, results):
    assert (root / "results/final_verdict.txt").read_text(encoding="utf-8").strip() == results["summary"]["verdict"]


def test_manifest_file_enumerator_excludes_cache_directories(root):
    from src.io_utils import relative_files
    files = relative_files(root, exclude_dirs={"__pycache__", ".pytest_cache", "manifests"})
    assert files
    assert all("__pycache__" not in path.parts for path in files)
    assert all(".pytest_cache" not in path.parts for path in files)
    assert all("manifests" not in path.parts for path in files)
