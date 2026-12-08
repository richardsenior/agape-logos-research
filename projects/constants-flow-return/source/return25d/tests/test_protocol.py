from __future__ import annotations

import hashlib

from audit.control_suite import run_controls
from audit.named_invariants import audit_named_invariants
from audit.protocol import audit_protocol
from audit.purity import audit_core_purity


def test_protocol_seal(root) -> None:
    protocol = root / "config" / "frozen_protocol.json"
    expected = (root / "config" / "frozen_protocol.json.sha256").read_text(encoding="utf-8").split()[0]
    assert hashlib.sha256(protocol.read_bytes()).hexdigest() == expected


def test_kernel_purity(root) -> None:
    result = audit_core_purity(root / "mrk_core")
    assert result["pass"], result["violations"]


def test_protocol_audit_controls_and_named_invariants_pass(config, protocol_result) -> None:
    audit = audit_protocol(protocol_result, config)
    controls = run_controls(protocol_result)
    named = audit_named_invariants(protocol_result)
    assert audit["structural_pass"], audit["failed_checks"]
    assert controls["pass"], controls["checks"]
    assert named["pass"], named["checks"]
