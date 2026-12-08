from __future__ import annotations

from pathlib import Path

from audit.p2p_controls import run_controls
from audit.p2p_named import audit_named_invariants
from audit.p2p_protocol import audit_protocol
from audit.purity import audit_core_purity


def test_v025i_structural_audit_passes(p2p_result: dict[str, object], config: dict[str, object]) -> None:
    root = Path(__file__).resolve().parents[1]
    result = audit_protocol(p2p_result, config, root)
    assert result["structural_pass"], result["failed_checks"]
    assert result["v0_25H_anchor_audit"]["structural_pass"]


def test_v025i_negative_controls_pass(p2p_result: dict[str, object]) -> None:
    result = run_controls(p2p_result)
    assert result["pass"], result["checks"]
    assert result["v0_25H_controls"]["pass"]


def test_v025i_named_audit_preserves_inherited_layers(p2p_result: dict[str, object], config: dict[str, object]) -> None:
    result = audit_named_invariants(p2p_result, config)
    assert result["pass"], result["checks"]
    assert result["v0_25H_named"]["pass"]


def test_v025i_core_purity_has_no_named_shortcuts() -> None:
    root = Path(__file__).resolve().parents[1] / "mrk_core"
    result = audit_core_purity(root)
    assert result["pass"], result["violations"]
