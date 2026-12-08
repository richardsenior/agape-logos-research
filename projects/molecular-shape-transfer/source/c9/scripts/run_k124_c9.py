#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agape_chemistry_c9 import load_source, run_frozen_shape_holdout


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--source", default=str(ROOT / "data/sources/s66x8_2022_selected_new_molecules.json"))
    p.add_argument("--config", default=str(ROOT / "configs/k124_c9_s66x8_holdout.json"))
    p.add_argument("--output", default=str(ROOT / "data/outputs/k124_c9_strict"))
    args = p.parse_args()
    source = load_source(args.source)
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    result = run_frozen_shape_holdout(source, config, args.output)
    print(json.dumps(result["summary"], indent=2))

if __name__ == "__main__":
    main()
