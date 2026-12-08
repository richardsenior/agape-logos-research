from __future__ import annotations
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agape_chemistry_c9 import load_source, run_frozen_shape_holdout


def test_c9_hbond_shape_transfer_passes():
    source = load_source(ROOT / "data/sources/s66x8_2022_selected_new_molecules.json")
    config = json.loads((ROOT / "configs/k124_c9_s66x8_holdout.json").read_text())
    result = run_frozen_shape_holdout(source, config)
    summary = result["summary"]
    assert summary["hbond_pass_count"] >= 4
    assert summary["hbond_mean_relative_mae"] < 0.04
    assert summary["stress_expected_fail_count"] >= 2
