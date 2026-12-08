from __future__ import annotations

import json
from pathlib import Path

from audit.control_suite import run_controls
from mrk_core.experiment import run_protocol


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "controls"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    config = json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))
    protocol = run_protocol(config)
    result = run_controls(protocol)
    (OUT / "controls.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result["checks"], ensure_ascii=False, indent=2))
    return 0 if all(bool(value) for value in result["checks"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
