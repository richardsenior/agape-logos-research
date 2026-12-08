#!/usr/bin/env python3
"""Krótki test zależności v0.29E od etykiet, kolejności i parowania bitu.

python audit_controls.py --source source_snapshot --output controls.json
Zależności: numpy, scipy, networkx. Źródła projektu pozostają niezmienione.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import sys
from pathlib import Path


def summarize(result):
    return {
        "overall": result["overall_verdict"],
        "node_count": result["observed_state_count"],
        "local_sessions": len(result["session_classification"]["local_indices"]),
        "loop_sessions": len(result["session_classification"]["loop_indices"]),
        "bed": result["relational_bed"].get("verdict"),
        "geometry": {k: result["geometry"].get(k) for k in ("sealed", "d", "q")},
        "loop": result["loop"].get("verdict"),
        "fiber": result["fiber"].get("verdict"),
        "new_axis_required": result["fiber"].get("new_axis_required"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parent / "source_snapshot")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "controls.json")
    args = parser.parse_args()
    source = args.source.resolve()
    sys.path.insert(0, str(source))
    from src.core import evaluate_world
    from src.generation import make_world

    seed = 20261116
    base, _ = make_world("audit29e", random.Random(seed), cocycle_kind="long")
    variants = {"original": base}
    tokens = sorted({x for s in base["sessions"] for x in s["states"]})
    rng = random.Random(seed + 1)
    labels = rng.sample(range(2_000_000, 3_000_000), len(tokens))
    mapping = dict(zip(tokens, labels))
    renamed = copy.deepcopy(base)
    for s in renamed["sessions"]:
        s["states"] = [mapping[x] for x in s["states"]]
    variants["global_bijective_relabel"] = renamed

    shuffled = copy.deepcopy(base)
    rng = random.Random(seed + 2)
    for s in shuffled["sessions"]:
        order = list(range(len(s["states"])))
        rng.shuffle(order)
        s["states"] = [s["states"][i] for i in order]
        if s["fiber"] is not None:
            s["fiber"] = [s["fiber"][i] for i in order]
    variants["paired_time_shuffle_per_session"] = shuffled

    shuffled_fiber = copy.deepcopy(base)
    rng = random.Random(seed + 3)
    for s in shuffled_fiber["sessions"]:
        if s["fiber"] is not None:
            rng.shuffle(s["fiber"])
    variants["fiber_time_shuffle_only"] = shuffled_fiber

    renamed_per_session = copy.deepcopy(base)
    rng = random.Random(seed + 4)
    for s in renamed_per_session["sessions"]:
        values = tokens.copy()
        rng.shuffle(values)
        mapping = dict(zip(tokens, values))
        s["states"] = [mapping[x] for x in s["states"]]
    variants["independent_relabel_per_session"] = renamed_per_session

    results = {name: summarize(evaluate_world(world)) for name, world in variants.items()}
    out = {
        "audit_date": "2026-11-16",
        "seed": seed,
        "scope": "One newly generated target world; four interventions; not a statistical campaign.",
        "source_sha256": {name: hashlib.sha256((source / "src" / name).read_bytes()).hexdigest()
                          for name in ("core.py", "generation.py", "__init__.py")},
        "results": results,
        "checks": {
            "original_detects_holonomy": results["original"]["overall"] == "HOLONOMY_EXTEND_Z2",
            "global_rename_preserves_verdicts": results["original"] == results["global_bijective_relabel"],
            "paired_time_shuffle_breaks_bed": results["paired_time_shuffle_per_session"]["overall"] == "INSUFFICIENT_RELATIONAL_BED",
            "fiber_shuffle_preserves_geometry": results["fiber_time_shuffle_only"]["geometry"] == results["original"]["geometry"],
            "fiber_shuffle_breaks_holonomy_certification": results["fiber_time_shuffle_only"]["overall"] != "HOLONOMY_EXTEND_Z2",
            "independent_session_names_break_cross_session_bed": results["independent_relabel_per_session"]["overall"] == "INSUFFICIENT_RELATIONAL_BED",
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
