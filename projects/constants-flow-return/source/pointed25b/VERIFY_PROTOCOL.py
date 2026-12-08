from __future__ import annotations

import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROTOCOL = ROOT / "config" / "frozen_protocol.json"
SEAL = ROOT / "config" / "frozen_protocol.json.sha256"


def main() -> int:
    expected = SEAL.read_text(encoding="utf-8").split()[0]
    actual = hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
    if actual != expected:
        print(f"PROTOCOL_MISMATCH expected={expected} actual={actual}")
        return 1
    print("PROTOCOL_SEAL_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
