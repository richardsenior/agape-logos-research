from __future__ import annotations

from pathlib import Path

from audit.purity import audit_core_purity
from audit.sheaf_controls import run_controls
from audit.sheaf_named import audit_named_invariants
from audit.sheaf_protocol import audit_protocol

ROOT = Path(__file__).resolve().parents[1]


def test_structural_audit_passes(sheaf_result, sheaf_config):
    audit = audit_protocol(sheaf_result, sheaf_config, ROOT)
    assert audit["structural_pass"], audit["failed_checks"]
    assert audit["check_count"] == 61


def test_all_structural_checks_are_true(sheaf_result, sheaf_config):
    audit = audit_protocol(sheaf_result, sheaf_config, ROOT)
    assert all(audit["checks"].values())


def test_control_audit_passes(sheaf_result):
    result = run_controls(sheaf_result)
    assert result["pass"], result["failed_checks"]


def test_named_audit_passes(sheaf_result, sheaf_config):
    result = audit_named_invariants(sheaf_result, sheaf_config)
    assert result["pass"], result["failed_checks"]


def test_core_purity_audit_passes():
    result = audit_core_purity(ROOT / "mrk_core")
    assert result["pass"], result["violations"]


def test_v0_25J_regression_anchor_remains_certified(sheaf_result):
    inherited = sheaf_result["v0_25J_anchor"]
    assert inherited["main_decoder_campaign"]["relation_atlas_center_state"] == "OPEN"
    assert inherited["main_decoder_campaign"]["all_pairwise_links_certified"]


def test_three_plus_one_memory_constitution_is_preserved(sheaf_result):
    memory = sheaf_result["memory_constitution"]
    assert set(memory) == {"perspective_plus_one", "own_memory", "relational_memory", "shared_memory"}
    assert "no single global compiler" in memory["shared_memory"]
