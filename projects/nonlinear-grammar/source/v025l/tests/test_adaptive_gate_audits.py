from __future__ import annotations

from pathlib import Path

from audit.adaptive_controls import run_controls
from audit.adaptive_named import audit_named_invariants
from audit.adaptive_protocol import audit_protocol
from audit.purity import audit_core_purity


def test_v025g_structural_audit_passes(adaptive_result: dict[str, object], config: dict[str, object]) -> None:
    result = audit_protocol(adaptive_result, config)
    assert result["structural_pass"], result["failed_checks"]


def test_v025g_negative_controls_pass(adaptive_result: dict[str, object]) -> None:
    result = run_controls(adaptive_result)
    assert result["pass"], result["checks"]


def test_v025g_named_audit_preserves_inherited_layer(adaptive_result: dict[str, object]) -> None:
    result = audit_named_invariants(adaptive_result)
    assert result["pass"], result["checks"]


def test_v025g_core_purity_has_no_named_constant_shortcuts() -> None:
    root = Path(__file__).resolve().parents[1] / "mrk_core"
    result = audit_core_purity(root)
    assert result["pass"], result["violations"]
