from __future__ import annotations

import hashlib
import json
from pathlib import Path

from audit.named_invariants import audit_protocol
from audit.purity import audit_core_purity
from mrk_core.experiment import run_protocol


ROOT = Path(__file__).resolve().parents[1]


def test_kernel_purity() -> None:
    result = audit_core_purity(ROOT / "mrk_core")
    assert result["pass"], result["violations"]


def test_full_protocol_statuses() -> None:
    config = json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))
    result = run_protocol(config)
    audit = audit_protocol(result)
    assert "PASS_COMMON_3PLUS1_KERNEL" in audit["statuses"]
    assert "PASS_FLOW_RETURN_COUPLING" in audit["statuses"]
    assert "PASS_ENDOGENOUS_GOLDEN_LIFT" in audit["statuses"]
    assert "NO_PHYSICAL_CLAIM" in audit["statuses"]


def test_protocol_seal() -> None:
    protocol = ROOT / "config" / "frozen_protocol.json"
    seal = ROOT / "config" / "frozen_protocol.json.sha256"
    expected = seal.read_text(encoding="utf-8").split()[0]
    actual = hashlib.sha256(protocol.read_bytes()).hexdigest()
    assert actual == expected
