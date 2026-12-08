from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROTOCOL = ROOT / "config" / "frozen_protocol.json"
SEAL = ROOT / "config" / "frozen_protocol.json.sha256"
expected = SEAL.read_text(encoding="utf-8").split()[0]
actual = hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
print(f"expected={expected}")
print(f"actual={actual}")
if actual != expected:
    raise SystemExit("PROTOCOL_SEAL_MISMATCH")
print("PASS_PROTOCOL_SEAL")
