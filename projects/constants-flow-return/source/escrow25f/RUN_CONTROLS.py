from __future__ import annotations

import json
from pathlib import Path

from audit.control_suite import run_controls
from mrk_core.finite_experiment import run_protocol

ROOT = Path(__file__).resolve().parent
config = json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))
result = run_controls(run_protocol(config))
path = ROOT / "outputs" / "controls" / "controls.json"
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(result, indent=2, ensure_ascii=False))
if not result["pass"]:
    raise SystemExit(1)
