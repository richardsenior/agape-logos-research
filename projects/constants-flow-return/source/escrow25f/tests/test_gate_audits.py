from __future__ import annotations

from pathlib import Path

from audit.control_suite import run_controls
from audit.named_invariants import audit_named_invariants
from audit.protocol import audit_protocol
from audit.purity import audit_core_purity


def test_frozen_protocol_passes_all_structural_checks(protocol_result: dict[str, object], config: dict[str, object]) -> None:
    audit = audit_protocol(protocol_result, config)
    assert audit["structural_pass"], audit["failed_checks"]


def test_all_negative_controls_pass(protocol_result: dict[str, object]) -> None:
    assert run_controls(protocol_result)["pass"]


def test_named_invariant_audit_passes(protocol_result: dict[str, object]) -> None:
    assert audit_named_invariants(protocol_result)["pass"]


def test_core_contains_no_named_constant_shortcuts() -> None:
    root = Path(__file__).resolve().parents[1] / "mrk_core"
    result = audit_core_purity(root)
    assert result["pass"], result["violations"]
