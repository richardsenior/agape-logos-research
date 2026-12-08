from __future__ import annotations

from pathlib import Path

from audit.multi_center_controls import run_controls
from audit.multi_center_named import audit_named_invariants
from audit.multi_center_protocol import audit_protocol
from audit.purity import audit_core_purity


def test_v025h_structural_audit_passes(multi_result: dict[str, object], config: dict[str, object]) -> None:
    result = audit_protocol(multi_result, config)
    assert result["structural_pass"], result["failed_checks"]


def test_v025h_negative_controls_pass(multi_result: dict[str, object]) -> None:
    result = run_controls(multi_result)
    assert result["pass"], result["checks"]


def test_v025h_named_audit_preserves_inherited_layers(multi_result: dict[str, object]) -> None:
    result = audit_named_invariants(multi_result)
    assert result["pass"], result["checks"]


def test_v025h_core_purity_has_no_named_shortcuts() -> None:
    root = Path(__file__).resolve().parents[1] / "mrk_core"
    result = audit_core_purity(root)
    assert result["pass"], result["violations"]
