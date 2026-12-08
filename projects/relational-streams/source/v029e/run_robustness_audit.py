#!/usr/bin/env python3
from __future__ import annotations

import csv
import random
from collections import Counter
from pathlib import Path
from typing import Any

from src.core import evaluate_world, write_json
from src.generation import make_world


def sweep(name: str, values: list[float], parameter: str, expected: str, reps: int = 12) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for value in values:
        outcomes: Counter[str] = Counter()
        bed_outcomes: Counter[str] = Counter()
        loop_outcomes: Counter[str] = Counter()
        for rep in range(reps):
            kwargs: dict[str, Any] = {"cocycle_kind": "long"}
            kwargs[parameter] = value
            world, _ = make_world(
                f"{name}_{value}_{rep}",
                random.Random(900000 + rep * 1009 + int(value * 100000) + sum(map(ord, name))),
                **kwargs,
            )
            result = evaluate_world(world)
            outcomes[result["overall_verdict"]] += 1
            bed_outcomes[result["relational_bed"]["verdict"]] += 1
            loop_outcomes[result["loop"]["verdict"]] += 1
        rows.append({
            "sweep": name,
            "parameter": parameter,
            "value": value,
            "repetitions": reps,
            "expected": expected,
            "correct": outcomes[expected],
            "accuracy": outcomes[expected] / reps,
            "outcomes": dict(outcomes),
            "bed_outcomes": dict(bed_outcomes),
            "loop_outcomes": dict(loop_outcomes),
        })
    return rows


def main() -> None:
    rows: list[dict[str, Any]] = []
    rows += sweep("state_observation_noise", [0, .01, .03, .05, .08, .10, .12], "state_observation_noise", "HOLONOMY_EXTEND_Z2")
    rows += sweep("background_jump_noise", [0, .05, .10, .18, .25, .35], "local_jump_probability", "HOLONOMY_EXTEND_Z2")
    rows += sweep("fiber_observation_noise", [0, .05, .10, .15, .20, .25], "fiber_noise", "HOLONOMY_EXTEND_Z2")
    rows += sweep("loop_restart_context", [0, .01, .02, .05, .10, .18, .30], "loop_restart_probability", "HOLONOMY_EXTEND_Z2")
    output = {"rows": rows, "row_count": len(rows)}
    write_json(Path("results/ROBUSTNESS_AUDIT.json"), output)
    with Path("results/ROBUSTNESS_AUDIT.csv").open("w", newline="", encoding="utf-8") as fh:
        fields = ["sweep", "parameter", "value", "repetitions", "expected", "correct", "accuracy", "outcomes", "bed_outcomes", "loop_outcomes"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "outcomes": str(row["outcomes"]), "bed_outcomes": str(row["bed_outcomes"]), "loop_outcomes": str(row["loop_outcomes"])})
    for row in rows:
        print(row["sweep"], row["value"], row["accuracy"], row["outcomes"])


if __name__ == "__main__":
    main()
