from __future__ import annotations

import hashlib
import json
from pathlib import Path

from audit.control_suite import run_controls
from audit.named_invariants import audit_protocol
from audit.purity import audit_core_purity
from mrk_core.experiment import run_protocol


ROOT = Path(__file__).resolve().parents[1]


def test_protocol_seal() -> None:
    protocol = ROOT / "config" / "frozen_protocol.json"
    expected = (ROOT / "config" / "frozen_protocol.json.sha256").read_text().split()[0]
    assert hashlib.sha256(protocol.read_bytes()).hexdigest() == expected


def test_kernel_purity() -> None:
    result = audit_core_purity(ROOT / "mrk_core")
    assert result["pass"], result["violations"]


def test_audit_and_controls_pass() -> None:
    config = json.loads((ROOT / "config" / "frozen_protocol.json").read_text())
    protocol = run_protocol(config)
    audit = audit_protocol(protocol)
    controls = run_controls(protocol)
    assert audit["structural_pass"], [key for key, value in audit["checks"].items() if not value]
    assert all(bool(value) for value in controls["checks"].values())
