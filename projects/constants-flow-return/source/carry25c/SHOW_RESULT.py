from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def main() -> int:
    summary = json.loads(
        (ROOT / "outputs" / "current_run" / "summary.json").read_text(encoding="utf-8")
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"\nRaport: {ROOT / 'REPORT_PL.md'}")
    print(f"Wykresy: {ROOT / 'figures'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
