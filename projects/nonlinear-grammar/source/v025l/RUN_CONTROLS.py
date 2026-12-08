from __future__ import annotations

import json
from pathlib import Path

from audit.operad_controls import run_controls
from mrk_core.operad_experiment import run_protocol

ROOT = Path(__file__).resolve().parent
config = json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))
protocol = run_protocol(config)
result = run_controls(protocol)
out = ROOT / "outputs" / "controls"
out.mkdir(parents=True, exist_ok=True)
(out / "controls.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
raise SystemExit(0 if result["pass"] else 1)
