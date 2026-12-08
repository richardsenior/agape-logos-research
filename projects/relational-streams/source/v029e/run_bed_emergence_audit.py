#!/usr/bin/env python3
from __future__ import annotations

import csv
import random
from collections import Counter
from pathlib import Path
from typing import Any

from src.core import evaluate_world, write_json
from src.generation import make_world

BUDGETS = [128, 192, 256, 384, 512, 768, 1024, 1280, 1536, 2048, 3072, 5000]


def truncate_world(world: dict[str, Any], length: int) -> dict[str, Any]:
    sessions = []
    for session in world["sessions"]:
        sessions.append({
            "session_id": session["session_id"],
            "states": session["states"][:length],
            "fiber": None if session.get("fiber") is None else session["fiber"][:length],
        })
    return {"schema": world["schema"], "world_id": world["world_id"], "sessions": sessions}


def main() -> None:
    rows: list[dict[str, Any]] = []
    first_seals: list[int | None] = []
    reps = 24
    for rep in range(reps):
        world, _ = make_world(
            f"BED{rep:03d}", random.Random(1200000 + rep * 7919),
            cocycle_kind="long", local_length=5000, loop_length=5000, noise_length=5000,
        )
        first: int | None = None
        for budget in BUDGETS:
            result = evaluate_world(truncate_world(world, budget))
            sealed = result["overall_verdict"] == "HOLONOMY_EXTEND_Z2"
            if sealed and first is None:
                first = budget
            rows.append({
                "replicate": rep,
                "budget_per_session": budget,
                "overall_verdict": result["overall_verdict"],
                "bed_verdict": result["relational_bed"]["verdict"],
                "temporal_retention_75pct": result["relational_bed"].get("temporal_retention_at_75pct"),
                "geometry_sealed": bool(result["geometry"].get("sealed")),
                "d": result["geometry"].get("d"),
                "q": result["geometry"].get("q"),
                "loop_verdict": result["loop"]["verdict"],
                "fiber_verdict": result["fiber"]["verdict"],
                "full_code_sealed": sealed,
            })
        first_seals.append(first)
    by_budget: list[dict[str, Any]] = []
    for budget in BUDGETS:
        subset = [row for row in rows if row["budget_per_session"] == budget]
        outcomes = Counter(row["overall_verdict"] for row in subset)
        by_budget.append({
            "budget_per_session": budget,
            "full_code_sealed": sum(row["full_code_sealed"] for row in subset),
            "replicates": len(subset),
            "seal_rate": sum(row["full_code_sealed"] for row in subset) / len(subset),
            "outcomes": dict(outcomes),
        })
    finite = [x for x in first_seals if x is not None]
    summary = {
        "replicates": reps,
        "budgets": BUDGETS,
        "first_seal_budgets": first_seals,
        "minimum_first_seal": min(finite) if finite else None,
        "median_first_seal": float(__import__('numpy').median(finite)) if finite else None,
        "maximum_first_seal": max(finite) if finite else None,
        "never_sealed": sum(x is None for x in first_seals),
        "by_budget": by_budget,
        "rows": rows,
    }
    write_json(Path("results/RELATIONAL_BED_EMERGENCE.json"), summary)
    with Path("results/RELATIONAL_BED_EMERGENCE.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = list(rows[0])
        writer = csv.DictWriter(fh, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    print({k: summary[k] for k in ["minimum_first_seal", "median_first_seal", "maximum_first_seal", "never_sealed"]})
    for row in by_budget:
        print(row)


if __name__ == "__main__":
    main()
