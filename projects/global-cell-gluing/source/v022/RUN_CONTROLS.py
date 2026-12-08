import json
from pathlib import Path

root = Path(__file__).resolve().parent
summary = json.loads((root / "outputs/default_run/summary.json").read_text(encoding="utf-8"))
print(json.dumps(summary["controls"], indent=2, ensure_ascii=False))
