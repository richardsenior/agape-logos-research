#!/usr/bin/env python3
"""Unblind and score the committed MRK v0.29J predictions."""
from __future__ import annotations

import argparse
import csv
import json
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(key)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def group_key(group_index: int, prediction: dict[str, Any]) -> Any:
    if group_index == 0:
        return tuple(tuple(x) for x in prediction["matching"])
    if group_index == 1:
        return tuple(tuple(x) for x in prediction["macro_groups"])
    if group_index == 2:
        return (
            round(float(prediction["derivative"]["phase_abs"]), 2),
            round(float(prediction["derivative"]["radius"]), 2),
        )
    if group_index == 3:
        return tuple(prediction["memory_order_profile_246"])
    if group_index == 4:
        return (
            tuple(tuple(x) for x in prediction["matching"]),
            tuple(tuple(x) for x in prediction["macro_groups"]),
        )
    if group_index == 5:
        # Numerical nuisance parameters are not private genealogy.
        return (
            prediction["predicted_class"],
            tuple(tuple(x) for x in prediction["matching"]),
            tuple(tuple(x) for x in prediction["macro_groups"]),
        )
    if group_index == 6:
        return prediction["predicted_class"]
    return prediction["predicted_class"]


def score(root: Path) -> dict[str, Any]:
    truth = json.loads((root / "private" / "TRUTH.json").read_text(encoding="utf-8"))
    predictions = json.loads((root / "results" / "PREDICTIONS.json").read_text(encoding="utf-8"))
    pred = {x["world_id"]: x for x in predictions["worlds"]}

    rows: list[dict[str, Any]] = []
    class_ok = 0
    pair_ok = 0
    pair_total = 0
    macro_ok = 0
    macro_total = 0
    memory_point_world_ok = 0
    memory_interval_world_ok = 0
    memory_element_ok = 0
    memory_interval_element_ok = 0
    memory_element_total = 0
    phase_errors: list[float] = []
    radius_errors: list[float] = []

    for t in truth["worlds"]:
        p = pred[t["world_id"]]
        c_ok = p["predicted_class"] == t["truth_class"]
        class_ok += int(c_ok)
        this_pair = None
        this_macro = None
        if t["matching"] is not None:
            pair_total += 1
            this_pair = p["matching"] == t["matching"]
            pair_ok += int(this_pair)
        if t["macro_groups"] is not None:
            macro_total += 1
            this_macro = p["macro_groups"] == t["macro_groups"]
            macro_ok += int(this_macro)

        truth_memory = list(t["operational_memory_order_profile_246"])
        point_memory = list(p["memory_order_profile_246"])
        intervals = list(p["memory_order_interval_246"])
        point_world = truth_memory == point_memory
        interval_world = all(lo <= target <= hi for target, (lo, hi) in zip(truth_memory, intervals))
        memory_point_world_ok += int(point_world)
        memory_interval_world_ok += int(interval_world)
        for target, point, interval in zip(truth_memory, point_memory, intervals):
            memory_element_total += 1
            memory_element_ok += int(target == point)
            memory_interval_element_ok += int(interval[0] <= target <= interval[1])

        if "derivative_phase" in t:
            phase_errors.append(abs(float(p["derivative"]["phase_abs"]) - abs(float(t["derivative_phase"]))))
        if "derivative_radius" in t:
            radius_errors.append(abs(float(p["derivative"]["radius"]) - float(t["derivative_radius"])))

        rows.append(
            {
                "world_id": t["world_id"],
                "group_index": t["group_index"],
                "truth_class": t["truth_class"],
                "predicted_class": p["predicted_class"],
                "class_ok": c_ok,
                "matching_ok": "" if this_pair is None else this_pair,
                "macro_groups_ok": "" if this_macro is None else this_macro,
                "truth_operational_memory_246": json.dumps(truth_memory),
                "predicted_memory_246": json.dumps(point_memory),
                "memory_interval_246": json.dumps(intervals),
                "memory_point_world_ok": point_world,
                "memory_interval_world_ok": interval_world,
                "query_count": p["query_count"],
            }
        )

    group_rows: list[dict[str, Any]] = []
    group_pass = 0
    for group in truth["groups"]:
        gi = int(group["group_index"])
        members = group["world_ids"]
        keys = [group_key(gi, pred[x]) for x in members]
        unique_count = len(set(keys))
        expected_unique = 1 if group["truth_group_class"] in {"OBSERVATIONAL_EQUIVALENCE", "NO_STABLE_DOMAIN_TREE"} else len(members)
        ok = unique_count == expected_unique
        group_pass += int(ok)
        group_rows.append(
            {
                "group_index": gi,
                "truth_group_class": group["truth_group_class"],
                "world_count": len(members),
                "predicted_public_class_count": unique_count,
                "expected_public_class_count": expected_unique,
                "group_ok": ok,
            }
        )

    intervention_worlds = [t for t in truth["worlds"] if t["truth_class"] == "INTERVENTION_SELECTED_DOMAIN_TREE"]
    intervention_exact = sum(
        int(pred[t["world_id"]]["pair_clamp_count"] == int(t["minimal_pair_clamps"]) and pred[t["world_id"]]["macro_clamp"] is not None)
        for t in intervention_worlds
    )

    result = {
        "schema": "MRK_UNKNOWN_FAMILY_DERIVATIVE_DOMAIN_UNBLIND_SCORE_v1",
        "world_count": len(truth["worlds"]),
        "class_exact": class_ok,
        "class_total": len(truth["worlds"]),
        "matching_exact": pair_ok,
        "matching_total": pair_total,
        "macro_exact": macro_ok,
        "macro_total": macro_total,
        "operational_memory_point_world_exact": memory_point_world_ok,
        "operational_memory_interval_world_covered": memory_interval_world_ok,
        "operational_memory_world_total": len(truth["worlds"]),
        "operational_memory_point_elements_exact": memory_element_ok,
        "operational_memory_interval_elements_covered": memory_interval_element_ok,
        "operational_memory_element_total": memory_element_total,
        "endpoint_genealogy_groups_exact": group_pass,
        "endpoint_genealogy_group_total": len(truth["groups"]),
        "intervention_selected_hierarchy_exact": intervention_exact,
        "intervention_selected_hierarchy_total": len(intervention_worlds),
        "max_derivative_phase_abs_error": max(phase_errors) if phase_errors else None,
        "max_derivative_radius_abs_error": max(radius_errors) if radius_errors else None,
        "mean_queries_per_world": predictions["mean_queries_per_world"],
        "max_queries_per_world": predictions["max_queries_per_world"],
        "all_within_budget": predictions["all_within_budget"],
        "rh_proved": False,
    }
    (root / "results" / "UNBLIND_SCORE.json").write_bytes(canonical_json(result))
    write_csv(root / "results" / "UNBLIND_WORLD_SCORE.csv", rows)
    write_csv(root / "results" / "UNBLIND_GROUP_SCORE.csv", group_rows)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    args = parser.parse_args()
    score(Path(args.root))


if __name__ == "__main__":
    main()
