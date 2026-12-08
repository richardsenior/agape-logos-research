from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROTOCOL = ROOT / "config" / "frozen_protocol.json"
SEAL = ROOT / "config" / "frozen_protocol.json.sha256"
hash_value = hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
SEAL.write_text(f"{hash_value}  {PROTOCOL.name}\n", encoding="utf-8")
print(hash_value)
