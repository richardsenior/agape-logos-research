#!/usr/bin/env python3
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from src.core import canonical_json, read_json, sha256_bytes, write_json


def main() -> None:
    truth = read_json(Path("private/TRUTH.json"))
    commitment = read_json(Path("public/TRUTH_COMMITMENT.json"))
    actual_hash = sha256_bytes(canonical_json(truth).encode("utf-8"))
    if actual_hash != commitment["truth_canonical_sha256"]:
        raise RuntimeError("truth commitment mismatch")
    predictions = read_json(Path("results/PREDICTIONS.json"))
    pred_by_id = {row["world_id"]: row for row in predictions["predictions"]}
    rows: list[dict[str, Any]] = []
    axes = ["overall", "bed", "geometry", "loop", "fiber"]
    totals = {axis: 0 for axis in axes}
    correct = {axis: 0 for axis in axes}
    exact = 0
    false_axis_birth = 0
    for truth_row in truth["worlds"]:
        wid = truth_row["world_id"]
        exp = truth_row["expected"]
        pred = pred_by_id[wid]
        geometry_ok = bool(pred["geometry"].get("sealed")) == bool(exp["geometry_sealed"])
        if exp["geometry_sealed"]:
            geometry_ok = geometry_ok and pred["geometry"].get("d") == exp["d"] and pred["geometry"].get("q") == exp["q"]
        checks: dict[str, bool | None] = {
            "overall": pred["overall_verdict"] == exp["overall_verdict"],
            "bed": pred["relational_bed"]["verdict"] == exp["bed_verdict"],
            "geometry": geometry_ok,
            "loop": None if exp["loop_verdict"] == "SKIP" else pred["loop"]["verdict"] == exp["loop_verdict"],
            "fiber": None if exp["fiber_verdict"] == "SKIP" else pred["fiber"]["verdict"] == exp["fiber_verdict"],
        }
        active = [value for value in checks.values() if value is not None]
        world_exact = all(active)
        exact += int(world_exact)
        for axis, value in checks.items():
            if value is not None:
                totals[axis] += 1
                correct[axis] += int(value)
        expected_birth = exp["overall_verdict"] in {"HOLONOMY_EXTEND_Z2", "TRANSFORM_EXTEND_C4"}
        predicted_birth = pred["overall_verdict"] in {"HOLONOMY_EXTEND_Z2", "TRANSFORM_EXTEND_C4"}
        if predicted_birth and not expected_birth:
            false_axis_birth += 1
        rows.append({
            "world_id": wid,
            "private_tag": truth_row["private_tag"],
            "expected_overall": exp["overall_verdict"],
            "predicted_overall": pred["overall_verdict"],
            "expected_bed": exp["bed_verdict"],
            "predicted_bed": pred["relational_bed"]["verdict"],
            "expected_geometry": None if not exp["geometry_sealed"] else f"{exp['d']}x{exp['q']}",
            "predicted_geometry": None if not pred["geometry"].get("sealed") else f"{pred['geometry'].get('d')}x{pred['geometry'].get('q')}",
            "expected_loop": exp["loop_verdict"],
            "predicted_loop": pred["loop"]["verdict"],
            "expected_fiber": exp["fiber_verdict"],
            "predicted_fiber": pred["fiber"]["verdict"],
            "overall_ok": checks["overall"],
            "bed_ok": checks["bed"],
            "geometry_ok": checks["geometry"],
            "loop_ok": checks["loop"],
            "fiber_ok": checks["fiber"],
            "world_exact": world_exact,
        })
    output = {
        "truth_commitment_verified": True,
        "world_count": len(rows),
        "exact_worlds": exact,
        "exact_world_accuracy": exact / len(rows),
        "axis_scores": {
            axis: {"correct": correct[axis], "total": totals[axis], "accuracy": correct[axis] / totals[axis] if totals[axis] else None}
            for axis in axes
        },
        "false_axis_birth": false_axis_birth,
        "rows": rows,
    }
    write_json(Path("results/UNBLIND_SCORE.json"), output)
    with Path("results/UNBLIND_SCORE.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    print(f"exact {exact}/{len(rows)}; false axis birth {false_axis_birth}")


if __name__ == "__main__":
    main()
