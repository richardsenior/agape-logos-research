from __future__ import annotations

import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROTOCOL = ROOT / "config" / "frozen_protocol.json"
SEAL = ROOT / "config" / "frozen_protocol.json.sha256"


def main() -> int:
    digest = hashlib.sha256(PROTOCOL.read_bytes()).hexdigest()
    SEAL.write_text(f"{digest}  frozen_protocol.json\n", encoding="utf-8")
    print(digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
