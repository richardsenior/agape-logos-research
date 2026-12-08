#!/usr/bin/env python3
"""Unblind scoring after v0.29I predictions are committed."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def norm_sets(items: list[list[str]]) -> list[tuple[str, ...]]:
    return sorted(tuple(sorted(x)) for x in items)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    root = args.root

    protocol = json.loads((root / "data" / "BLIND_PROTOCOL.json").read_text(encoding="utf-8"))
    truth_bytes = (root / "private" / "TRUTH.json").read_bytes()
    pred_bytes = (root / "results" / "PREDICTIONS.json").read_bytes()
    if hashlib.sha256(truth_bytes).hexdigest() != protocol["truth_commitment"]:
        raise RuntimeError("Truth commitment mismatch")

    truth = json.loads(truth_bytes)
    pred = json.loads(pred_bytes)
    truth_world = {x["world_id"]: x for x in truth["worlds"]}
    pred_world = {x["world_id"]: x for x in pred["worlds"]}

    world_rows: list[dict[str, Any]] = []
    order_correct = 0
    profile_correct = 0
    for world_id, t in truth_world.items():
        p = pred_world[world_id]
        order_ok = int(p["final_memory_order"] == t["hidden_order"])
        profile_ok = int(p["memory_order_profile"] == t["memory_order_profile"])
        order_correct += order_ok
        profile_correct += profile_ok
        world_rows.append(
            {
                "world_id": world_id,
                "truth_order": t["hidden_order"],
                "predicted_order": p["final_memory_order"],
                "order_correct": order_ok,
                "truth_profile": json.dumps(t["memory_order_profile"]),
                "predicted_profile": json.dumps(p["memory_order_profile"]),
                "profile_correct": profile_ok,
            }
        )

    truth_group = {tuple(sorted(x["world_ids"])): x for x in truth["groups"]}
    pred_group = {tuple(sorted(x["world_ids"])): x for x in pred["groups"]}
    group_rows: list[dict[str, Any]] = []
    class_correct = 0
    intervention_correct = 0
    for key, t in truth_group.items():
        p = pred_group[key]
        class_ok = int(p["predicted_class"] == t["truth_class"])
        int_ok = int(norm_sets(p["minimal_intervention_sets"]) == norm_sets(t["minimal_intervention_sets"]))
        class_correct += class_ok
        intervention_correct += int_ok
        group_rows.append(
            {
                "group_token": t["group_token"],
                "truth_class": t["truth_class"],
                "predicted_class": p["predicted_class"],
                "class_correct": class_ok,
                "truth_minimal_interventions": json.dumps(t["minimal_intervention_sets"], ensure_ascii=False),
                "predicted_minimal_interventions": json.dumps(p["minimal_intervention_sets"], ensure_ascii=False),
                "intervention_sets_correct": int_ok,
                "unresolved_pairs_after_all": p["unresolved_pairs_after_all"],
            }
        )

    selected = set(pred["probe_design"]["selected_probe_ids"])
    expected_probes = {"P_CA", "P_DA", "P_CB", "P_DB"}
    score = {
        "world_count": len(truth_world),
        "endpoint_group_count": len(truth_group),
        "memory_order_correct": order_correct,
        "memory_order_accuracy": order_correct / len(truth_world),
        "memory_profile_correct": profile_correct,
        "memory_profile_accuracy": profile_correct / len(truth_world),
        "group_class_correct": class_correct,
        "group_class_accuracy": class_correct / len(truth_group),
        "minimal_intervention_sets_correct": intervention_correct,
        "minimal_intervention_sets_accuracy": intervention_correct / len(truth_group),
        "identity_aware_probe_set_exact": selected == expected_probes,
        "prediction_commitment": hashlib.sha256(pred_bytes).hexdigest(),
        "truth_commitment_verified": True,
        "all_blind_targets_exact": (
            order_correct == len(truth_world)
            and profile_correct == len(truth_world)
            and class_correct == len(truth_group)
            and intervention_correct == len(truth_group)
            and selected == expected_probes
        ),
    }
    (root / "results" / "UNBLIND_SCORE.json").write_bytes(canonical_json(score))
    with (root / "results" / "UNBLIND_WORLD_SCORE.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(world_rows[0].keys()))
        writer.writeheader()
        writer.writerows(world_rows)
    with (root / "results" / "UNBLIND_GROUP_SCORE.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(group_rows[0].keys()))
        writer.writeheader()
        writer.writerows(group_rows)
    print(json.dumps(score, indent=2))


if __name__ == "__main__":
    main()
