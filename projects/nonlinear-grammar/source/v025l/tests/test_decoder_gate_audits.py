from __future__ import annotations

from pathlib import Path

from audit.decoder_controls import run_controls
from audit.decoder_named import audit_named_invariants
from audit.decoder_protocol import audit_protocol
from audit.purity import audit_core_purity


def test_decoder_structural_gate_passes(decoder_result: dict[str, object], config: dict[str, object]) -> None:
    root = Path(__file__).resolve().parents[1]
    audit = audit_protocol(decoder_result, config, root)
    assert audit["structural_pass"], audit["failed_checks"]
    assert audit["check_count"] >= 50


def test_decoder_named_invariants_pass(decoder_result: dict[str, object], config: dict[str, object]) -> None:
    result = audit_named_invariants(decoder_result, config)
    assert result["pass"], [name for name, passed in result["checks"].items() if not passed]


def test_decoder_negative_controls_pass(decoder_result: dict[str, object]) -> None:
    result = run_controls(decoder_result)
    assert result["pass"], [name for name, passed in result["checks"].items() if not passed]


def test_decoder_core_purity_passes() -> None:
    root = Path(__file__).resolve().parents[1]
    result = audit_core_purity(root / "mrk_core")
    assert result["pass"], result["violations"]
