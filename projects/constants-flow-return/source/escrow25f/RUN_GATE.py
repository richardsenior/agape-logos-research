from __future__ import annotations

import hashlib
import json
from pathlib import Path

from audit.control_suite import run_controls
from audit.named_invariants import audit_named_invariants
from audit.protocol import audit_protocol
from audit.purity import audit_core_purity
from audit.reporting import make_figures, save_outputs
from mrk_core.finite_experiment import run_protocol

ROOT = Path(__file__).resolve().parent
PROTOCOL = ROOT / "config" / "frozen_protocol.json"
SEAL = ROOT / "config" / "frozen_protocol.json.sha256"

expected = SEAL.read_text(encoding="utf-8").split()[0]
actual = hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
if actual != expected:
    raise SystemExit("PROTOCOL_SEAL_MISMATCH")

config = json.loads(PROTOCOL.read_text(encoding="utf-8"))
protocol = run_protocol(config)
audit = audit_protocol(protocol, config)
controls = run_controls(protocol)
named = audit_named_invariants(protocol)
purity = audit_core_purity(ROOT / "mrk_core")

if not audit["structural_pass"]:
    raise SystemExit(f"STRUCTURAL_GATE_FAILED: {audit['failed_checks']}")
if not controls["pass"]:
    raise SystemExit(f"CONTROL_GATE_FAILED: {controls['checks']}")
if not named["pass"]:
    raise SystemExit(f"NAMED_AUDIT_FAILED: {named['checks']}")
if not purity["pass"]:
    raise SystemExit(f"PURITY_GATE_FAILED: {purity['violations']}")

make_figures(protocol, audit, ROOT)
save_outputs(ROOT, protocol, audit, controls, named, purity)
print((ROOT / "outputs" / "current_run" / "FINAL_VERDICT.txt").read_text(encoding="utf-8"), end="")
