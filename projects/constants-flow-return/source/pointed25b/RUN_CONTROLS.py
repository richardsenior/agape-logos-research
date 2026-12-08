from __future__ import annotations

import json
from pathlib import Path

from audit.control_suite import run_controls


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "controls"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    result = run_controls()
    (OUT / "controls.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({key: value for key, value in result.items() if key != "continuous_equal_parameter_budget"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
