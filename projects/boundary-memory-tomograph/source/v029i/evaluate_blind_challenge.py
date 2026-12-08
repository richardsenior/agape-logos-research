#!/usr/bin/env python3
"""Frozen boundary-only evaluator for MRK v0.29I.

The evaluator never loads private B/H arrays.  Every datum used below is
returned by BoundaryOracle.impulse or BoundaryOracle.flash.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from boundary_oracle import BoundaryOracle
from tomograph_core import (
    Thresholds,
    canonical_cluster_id,
    cluster_endpoint_matrices,
    essential_labels,
    estimate_memory_order,
    exact_minimal_experiment_sets,
    fingerprint_from_markov,
    greedy_experiment_design,
    minimal_cover_subsets,
    pair_list,
    pairwise_separable_count,
    project_markov,
    reconstruct_markov,
    relative_distance,
    response_coverage_mask,
    select_identity_aware_probes,
    union_mask,
    view_embeddings,
)


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def reconstruct_flash(responses: list[np.ndarray], probe_matrix: np.ndarray) -> np.ndarray:
    y = np.column_stack(responses)
    return y @ np.linalg.inv(probe_matrix)


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def evaluate(root: Path) -> dict[str, Any]:
    metadata = json.loads((root / "data" / "PUBLIC_METADATA.json").read_text(encoding="utf-8"))
    probe_data = json.loads((root / "data" / "PROBE_LIBRARY.json").read_text(encoding="utf-8"))
    probe_vectors = {
        x["probe_id"]: np.asarray(x["vector"], dtype=float)
        for x in probe_data["probes"]
    }
    thresholds = Thresholds()
    design = select_identity_aware_probes(probe_vectors, 4, thresholds)
    selected_ids: list[str] = list(design["selected_probe_ids"])
    selected_matrix = np.asarray(design["probe_matrix"], dtype=float)
    interventions = [x["intervention_id"] for x in metadata["interventions"]]
    intervention_cost = {x["intervention_id"]: float(x["cost"]) for x in metadata["interventions"]}
    world_ids = list(metadata["world_ids"])
    scales = int(metadata["scale_count"])
    horizon = int(metadata["impulse_horizon"])

    oracle = BoundaryOracle(root)
    query_rows: list[dict[str, Any]] = []

    # Endpoint flash: exact DC boundary response, never hidden matrices.
    endpoint_matrices: dict[str, np.ndarray] = {}
    for world_id in world_ids:
        vectors: list[np.ndarray] = []
        for probe_id in selected_ids:
            vectors.append(oracle.flash(world_id, scales, probe_id, "NONE"))
            query_rows.append(
                {
                    "query_index": len(query_rows) + 1,
                    "world_id": world_id,
                    "query_type": "FLASH",
                    "intervention_id": "NONE",
                    "scale": scales,
                    "probe_id": probe_id,
                }
            )
        endpoint_matrices[world_id] = reconstruct_flash(vectors, selected_matrix)

    clusters = cluster_endpoint_matrices(endpoint_matrices, thresholds.endpoint_cluster)

    # Full impulse-response tensor obtained only through selected public probes.
    responses: dict[tuple[str, str, int, str], np.ndarray] = {}
    all_interventions = ["NONE"] + interventions
    for world_id in world_ids:
        for intervention_id in all_interventions:
            for scale in range(1, scales + 1):
                for probe_id in selected_ids:
                    key = (world_id, intervention_id, scale, probe_id)
                    responses[key] = oracle.impulse(
                        world_id,
                        scale,
                        probe_id,
                        intervention_id,
                        horizon,
                    )
                    query_rows.append(
                        {
                            "query_index": len(query_rows) + 1,
                            "world_id": world_id,
                            "query_type": "IMPULSE",
                            "intervention_id": intervention_id,
                            "scale": scale,
                            "probe_id": probe_id,
                        }
                    )

    markov: dict[tuple[str, str, int], np.ndarray] = {}
    for world_id in world_ids:
        for intervention_id in all_interventions:
            for scale in range(1, scales + 1):
                markov[(world_id, intervention_id, scale)] = reconstruct_markov(
                    [responses[(world_id, intervention_id, scale, pid)] for pid in selected_ids],
                    selected_matrix,
                )

    # Minimal boundary memory and the role-resolved memory seen from C/D views.
    memory_rows: list[dict[str, Any]] = []
    world_predictions: list[dict[str, Any]] = []
    embeddings = view_embeddings()
    for world_id in world_ids:
        profile: list[int] = []
        final_view_orders: dict[str, int] = {}
        for scale in range(1, scales + 1):
            m = markov[(world_id, "NONE", scale)]
            full = estimate_memory_order(m, thresholds)
            profile.append(int(full["order"]))
            row: dict[str, Any] = {
                "world_id": world_id,
                "scale": scale,
                "full_memory_order": int(full["order"]),
                "hankel_cutoff": full["cutoff"],
                "leading_singular_value": full["singular_values"][0] if full["singular_values"] else 0.0,
                "smallest_retained_singular_value": (
                    full["singular_values"][int(full["order"]) - 1] if int(full["order"]) else 0.0
                ),
            }
            for view_name, embedding in embeddings.items():
                order = int(estimate_memory_order(project_markov(m, embedding), thresholds)["order"])
                row[f"order_{view_name}"] = order
                if scale == scales:
                    final_view_orders[view_name] = order
            memory_rows.append(row)
        world_predictions.append(
            {
                "world_id": world_id,
                "memory_order_profile": profile,
                "final_memory_order": profile[-1],
                "final_view_orders": final_view_orders,
            }
        )

    group_predictions: list[dict[str, Any]] = []
    experiment_rows: list[dict[str, Any]] = []
    cd_rows: list[dict[str, Any]] = []

    for members in clusters:
        cluster_id = canonical_cluster_id(members)
        pairs = pair_list(len(members))
        universe = (1 << len(pairs)) - 1

        # Reconstructed full baseline fingerprints and role-ablated fingerprints.
        view_fingerprints: dict[str, list[np.ndarray]] = {}
        for view_name, embedding in embeddings.items():
            view_fingerprints[view_name] = [
                fingerprint_from_markov(
                    [markov[(world_id, "NONE", s)] for s in range(1, scales + 1)],
                    embedding,
                )
                for world_id in members
            ]
        view_counts = {
            name: pairwise_separable_count(fps, thresholds.response_separation)
            for name, fps in view_fingerprints.items()
        }

        final_fingerprints = [
            fingerprint_from_markov([markov[(world_id, "NONE", scales)]])
            for world_id in members
        ]
        final_count = pairwise_separable_count(final_fingerprints, thresholds.response_separation)

        # Every candidate boundary experiment receives a pair-separation mask.
        experiments: list[dict[str, Any]] = []
        coverage_by_intervention = {name: 0 for name in interventions}
        baseline_coverage = 0
        for intervention_id in all_interventions:
            for scale in range(1, scales + 1):
                for probe_id in selected_ids:
                    r = [responses[(wid, intervention_id, scale, probe_id)] for wid in members]
                    mask = response_coverage_mask(r, thresholds.response_separation)
                    experiment_id = f"{intervention_id}|S{scale}|{probe_id}"
                    record = {
                        "experiment_id": experiment_id,
                        "cluster_id": cluster_id,
                        "intervention_id": intervention_id,
                        "scale": scale,
                        "probe_id": probe_id,
                        "coverage_mask": mask,
                        "covered_pair_count": int(mask.bit_count()),
                        "cost": 1.0 if intervention_id == "NONE" else intervention_cost[intervention_id],
                    }
                    experiments.append(record)
                    experiment_rows.append(record)
                    if intervention_id == "NONE":
                        baseline_coverage |= mask
                    else:
                        coverage_by_intervention[intervention_id] |= mask

        unresolved_after_baseline = universe & ~baseline_coverage
        cover_remaining = {
            name: mask & unresolved_after_baseline
            for name, mask in coverage_by_intervention.items()
        }
        minimal_intervention_sets = minimal_cover_subsets(unresolved_after_baseline, cover_remaining)
        essential_interventions = essential_labels(minimal_intervention_sets)
        all_coverage = baseline_coverage | union_mask(coverage_by_intervention.values())
        unresolved_after_all = universe & ~all_coverage

        baseline_experiments = [e for e in experiments if e["intervention_id"] == "NONE"]
        exact_baseline_sets = exact_minimal_experiment_sets(universe, baseline_experiments, max_size=6)
        greedy_baseline = greedy_experiment_design(universe, baseline_experiments)
        exact_experiment_sets = exact_minimal_experiment_sets(universe, experiments, max_size=6)
        greedy_experiments = greedy_experiment_design(universe, experiments)

        full_count = view_counts["FULL_COMMON_AND_DIFFERENCE"]
        common_count = view_counts["COMMON_ONLY"]
        difference_count = view_counts["DIFFERENCE_ONLY"]
        pair_total = len(pairs)

        if full_count == pair_total:
            if common_count < pair_total and difference_count == pair_total:
                predicted_class = "DIFFERENCE_MEMORY_REQUIRED"
            elif difference_count < pair_total and common_count == pair_total:
                predicted_class = "COMMON_MEMORY_REQUIRED"
            elif final_count == pair_total:
                predicted_class = "FINAL_DYNAMIC_MEMORY_RESOLVED"
            else:
                predicted_class = "MULTISCALE_HISTORY_RESOLVED"
        elif unresolved_after_all == 0 and minimal_intervention_sets:
            min_count = len(minimal_intervention_sets[0])
            if min_count == 1:
                predicted_class = "ONE_INTERVENTION_REQUIRED"
            elif set(essential_interventions) == {
                "J1_A_DIFFERENCE_PULSE",
                "J2_B_DIFFERENCE_PULSE",
            }:
                predicted_class = "TWO_DIFFERENCE_INTERVENTIONS_REQUIRED"
            else:
                predicted_class = "MULTIPLE_INTERVENTIONS_REQUIRED"
        else:
            predicted_class = "OBSERVATIONAL_EQUIVALENCE"

        group_predictions.append(
            {
                "cluster_id": cluster_id,
                "world_ids": sorted(members),
                "predicted_class": predicted_class,
                "pair_count": pair_total,
                "endpoint_separable_pairs": 0,
                "final_dynamic_separable_pairs": final_count,
                "baseline_multiscale_separable_pairs": int(baseline_coverage.bit_count()),
                "all_interventions_separable_pairs": int(all_coverage.bit_count()),
                "unresolved_pairs_after_all": int(unresolved_after_all.bit_count()),
                "view_separable_pairs": view_counts,
                "minimal_intervention_sets": [list(x) for x in minimal_intervention_sets],
                "essential_interventions": essential_interventions,
                "exact_minimal_baseline_experiment_sets": [list(x) for x in exact_baseline_sets],
                "greedy_baseline_experiments": greedy_baseline,
                "exact_minimal_experiment_sets": [list(x) for x in exact_experiment_sets],
                "greedy_active_experiments": greedy_experiments,
                "greedy_matches_minimum_count": bool(
                    exact_experiment_sets and len(greedy_experiments) == len(exact_experiment_sets[0])
                ),
            }
        )

        for view_name, count in view_counts.items():
            cd_rows.append(
                {
                    "cluster_id": cluster_id,
                    "view": view_name,
                    "separable_pairs": count,
                    "pair_count": pair_total,
                    "fraction": count / pair_total if pair_total else 1.0,
                }
            )

    result = {
        "schema": "MRK_BOUNDARY_ONLY_ACTIVE_MEMORY_PREDICTIONS_v1",
        "thresholds": thresholds.__dict__,
        "probe_design": {
            "selected_probe_ids": selected_ids,
            "condition_number": design["condition_number"],
            "role_exposure": np.asarray(design["role_exposure"]).tolist(),
            "trace": design["trace"],
        },
        "endpoint_cluster_count": len(clusters),
        "worlds": world_predictions,
        "groups": group_predictions,
        "oracle_query_count": oracle.query_count,
    }

    results = root / "results"
    results.mkdir(parents=True, exist_ok=True)
    pred_bytes = canonical_json(result)
    (results / "PREDICTIONS.json").write_bytes(pred_bytes)
    (results / "PREDICTIONS.sha256").write_text(
        hashlib.sha256(pred_bytes).hexdigest() + "  PREDICTIONS.json\n",
        encoding="utf-8",
    )
    write_csv(results / "WORLD_MEMORY_ORDERS.csv", memory_rows)
    write_csv(results / "ACTIVE_EXPERIMENTS.csv", experiment_rows)
    write_csv(results / "COMMON_DIFFERENCE_AUDIT.csv", cd_rows)
    write_csv(results / "QUERY_LOG.csv", query_rows)
    (results / "ENDPOINT_GROUPS.json").write_bytes(canonical_json({"groups": group_predictions}))
    print(
        json.dumps(
            {
                "worlds": len(world_ids),
                "endpoint_clusters": len(clusters),
                "selected_probes": selected_ids,
                "oracle_queries": oracle.query_count,
            },
            indent=2,
        )
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    evaluate(args.root)


if __name__ == "__main__":
    main()
