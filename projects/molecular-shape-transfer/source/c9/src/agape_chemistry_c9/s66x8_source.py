from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict


def load_source(path: str | Path) -> Dict[str, Any]:
    path = Path(path)
    if path.suffix.lower() == ".csv":
        raise ValueError("K124.C9 runtime source must be JSON, not legacy CSV")
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if "systems" not in data or "r_factors" not in data:
        raise ValueError("Invalid S66x8 source: missing systems/r_factors")
    return data
