from __future__ import annotations

from pathlib import Path

from audit.operad_controls import run_controls
from audit.operad_named import audit_named_invariants
from audit.operad_protocol import audit_protocol
from audit.purity import audit_core_purity

ROOT = Path(__file__).resolve().parents[1]


def test_structural_audit_passes(operad_result, operad_config):
    audit = audit_protocol(operad_result, operad_config, ROOT)
    assert audit["structural_pass"]
    assert audit["check_count"] >= 60
    assert not audit["failed_checks"]


def test_all_negative_controls_pass(operad_result):
    controls = run_controls(operad_result)
    assert controls["pass"]
    assert len(controls["checks"]) == 9


def test_named_external_audit_passes(operad_result, operad_config):
    named = audit_named_invariants(operad_result, operad_config)
    assert named["pass"]
    assert not named["failed_checks"]


def test_core_purity_passes():
    purity = audit_core_purity(ROOT / "mrk_core")
    assert purity["pass"]
    assert purity["violation_count"] == 0


def test_v0_25K_anchor_still_passes(operad_result, operad_config):
    audit = audit_protocol(operad_result, operad_config, ROOT)
    assert audit["v0_25K_anchor_audit"]["structural_pass"]


def test_memory_constitution_remains_three_plus_one(operad_result):
    memory = operad_result["memory_constitution"]
    assert set(memory) == {"perspective_plus_one", "own_memory", "relational_memory", "shared_memory"}
    assert "operadic" in memory["relational_memory"].lower()
    assert "no global compiler" in memory["shared_memory"].lower()


def test_noncomposable_control_births_new_primitive(operad_result):
    control = operad_result["operad_controls"]["new_primitive"]
    assert control["status"] == "CERTIFIED"
    assert control["origins"][-1] == "PRIMITIVE_BORN"


def test_ambiguous_support_control_refuses_arbitrary_choice(operad_result):
    control = operad_result["operad_controls"]["ambiguous_support"]
    assert control["status"] == "AMBIGUOUS_MINIMAL_GRAMMAR"
    assert control["minimal_candidate_count"] >= 2
