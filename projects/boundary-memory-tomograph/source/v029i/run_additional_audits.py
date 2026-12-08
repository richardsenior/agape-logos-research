#!/usr/bin/env python3
"""Post-unblind audits and figures for MRK v0.29I.

These audits do not alter the committed blind prediction.  They quantify probe
optimality, the observability ladder, common/difference information loss, and
robustness to noisy boundary responses.
"""
from __future__ import annotations

import argparse
import csv
from itertools import combinations
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np

from boundary_oracle import BoundaryOracle
from tomograph_core import (
    Thresholds,
    block_hankel,
    common_difference_basis,
    pair_list,
    pairwise_separable_count,
    project_markov,
    reconstruct_markov,
    relative_distance,
    response_coverage_mask,
    view_embeddings,
)


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def final_probe_objective(ids: tuple[str, ...], probes: dict[str, np.ndarray], thresholds: Thresholds) -> float:
    roles = list(common_difference_basis().values())
    gram = thresholds.probe_regularizer * np.eye(4)
    exposure = np.full(4, thresholds.probe_regularizer)
    purity = 0.0
    for pid in ids:
        u = probes[pid] / np.linalg.norm(probes[pid])
        powers = np.asarray([abs(float(np.dot(r, u))) ** 2 for r in roles])
        gram += np.outer(u, u)
        exposure += powers
        purity += float(np.sum(powers**2))
    return float(
        np.linalg.slogdet(gram)[1]
        + thresholds.probe_role_balance * np.sum(np.log(exposure))
        + thresholds.probe_role_purity * purity
    )


def reconstruct_from_noisy(
    exact: np.ndarray,
    probe_matrix: np.ndarray,
    sigma: float,
    replicates: int,
    rng: np.random.Generator,
) -> tuple[np.ndarray, float]:
    """exact shape probe x horizon x output."""
    dyn_scale = max(float(np.sqrt(np.mean(exact[:, 1:, :] ** 2))), 1.0e-14)
    mean = np.zeros_like(exact)
    for _ in range(replicates):
        noisy = exact.copy()
        if sigma:
            noisy[:, 1:, :] += rng.normal(scale=sigma * dyn_scale, size=noisy[:, 1:, :].shape)
        mean += noisy
    mean /= replicates
    return reconstruct_markov(list(mean), probe_matrix), dyn_scale


def classify_noisy_group(
    members: list[str],
    noisy_response: dict[tuple[str, str, int, str], np.ndarray],
    noisy_markov: dict[tuple[str, int], np.ndarray],
    selected_ids: list[str],
    interventions: list[str],
    scales: int,
    separation: float,
) -> str:
    pairs = pair_list(len(members))
    universe = (1 << len(pairs)) - 1
    embeddings = view_embeddings()
    view_counts: dict[str, int] = {}
    for name, embedding in embeddings.items():
        fps = [
            np.concatenate([
                project_markov(noisy_markov[(wid, s)], embedding).ravel()
                for s in range(1, scales + 1)
            ])
            for wid in members
        ]
        view_counts[name] = pairwise_separable_count(fps, separation)
    final_fps = [noisy_markov[(wid, scales)].ravel() for wid in members]
    final_count = pairwise_separable_count(final_fps, separation)

    baseline = 0
    intervention_masks = {x: 0 for x in interventions}
    for intervention_id in ["NONE"] + interventions:
        for scale in range(1, scales + 1):
            for pid in selected_ids:
                responses = [noisy_response[(wid, intervention_id, scale, pid)] for wid in members]
                mask = response_coverage_mask(responses, separation)
                if intervention_id == "NONE":
                    baseline |= mask
                else:
                    intervention_masks[intervention_id] |= mask
    all_mask = baseline
    for mask in intervention_masks.values():
        all_mask |= mask

    full_count = view_counts["FULL_COMMON_AND_DIFFERENCE"]
    common_count = view_counts["COMMON_ONLY"]
    difference_count = view_counts["DIFFERENCE_ONLY"]
    pair_total = len(pairs)
    if full_count == pair_total:
        if common_count < pair_total and difference_count == pair_total:
            return "DIFFERENCE_MEMORY_REQUIRED"
        if difference_count < pair_total and common_count == pair_total:
            return "COMMON_MEMORY_REQUIRED"
        if final_count == pair_total:
            return "FINAL_DYNAMIC_MEMORY_RESOLVED"
        return "MULTISCALE_HISTORY_RESOLVED"
    if all_mask == universe:
        # Determine whether one intervention suffices.
        one = [x for x, mask in intervention_masks.items() if (baseline | mask) == universe]
        if one:
            return "ONE_INTERVENTION_REQUIRED"
        pair_ids = {"J1_A_DIFFERENCE_PULSE", "J2_B_DIFFERENCE_PULSE"}
        if all(x in intervention_masks for x in pair_ids):
            mask = baseline
            for x in pair_ids:
                mask |= intervention_masks[x]
            if mask == universe:
                return "TWO_DIFFERENCE_INTERVENTIONS_REQUIRED"
        return "MULTIPLE_INTERVENTIONS_REQUIRED"
    return "OBSERVATIONAL_EQUIVALENCE"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    root = args.root
    results = root / "results"
    figures = root / "figures"
    figures.mkdir(exist_ok=True)

    thresholds = Thresholds()
    metadata = json.loads((root / "data" / "PUBLIC_METADATA.json").read_text())
    probe_data = json.loads((root / "data" / "PROBE_LIBRARY.json").read_text())
    probes = {x["probe_id"]: np.asarray(x["vector"], dtype=float) for x in probe_data["probes"]}
    predictions = json.loads((results / "PREDICTIONS.json").read_text())
    truth = json.loads((root / "private" / "TRUTH.json").read_text())
    blind_score = json.loads((results / "UNBLIND_SCORE.json").read_text())
    selected = list(predictions["probe_design"]["selected_probe_ids"])
    selected_matrix = np.column_stack([probes[x] for x in selected])
    interventions = [x["intervention_id"] for x in metadata["interventions"]]
    scales = int(metadata["scale_count"])

    # Probe design optimality over all C(14,4)=1001 candidate quartets.
    probe_rows: list[dict[str, Any]] = []
    for ids in combinations(probes, 4):
        probe_rows.append({"probe_set": "|".join(ids), "objective": final_probe_objective(ids, probes, thresholds)})
    probe_rows.sort(key=lambda x: float(x["objective"]), reverse=True)
    selected_key = "|".join(selected)
    selected_obj = final_probe_objective(tuple(selected), probes, thresholds)
    selected_rank = 1 + sum(float(x["objective"]) > selected_obj + 1.0e-12 for x in probe_rows)
    probe_audit = {
        "candidate_quartet_count": len(probe_rows),
        "selected_probe_ids": selected,
        "selected_objective": selected_obj,
        "global_rank": selected_rank,
        "global_maximum": float(probe_rows[0]["objective"]),
        "condition_number": predictions["probe_design"]["condition_number"],
        "role_exposure": predictions["probe_design"]["role_exposure"],
    }
    (results / "PROBE_DESIGN_AUDIT.json").write_bytes(canonical_json(probe_audit))
    write_csv(results / "PROBE_SET_OBJECTIVES.csv", probe_rows)

    # Identifiability ladder and exact role-ablation counts.
    total_pairs = sum(int(g["pair_count"]) for g in predictions["groups"])
    ladder = [
        {"stage": "ENDPOINT_FLASH", "separable_pairs": 0, "total_pairs": total_pairs},
        {
            "stage": "FINAL_DYNAMIC_RESPONSE",
            "separable_pairs": sum(int(g["final_dynamic_separable_pairs"]) for g in predictions["groups"]),
            "total_pairs": total_pairs,
        },
        {
            "stage": "MULTISCALE_BASELINE",
            "separable_pairs": sum(int(g["baseline_multiscale_separable_pairs"]) for g in predictions["groups"]),
            "total_pairs": total_pairs,
        },
        {
            "stage": "ALL_ADMISSIBLE_INTERVENTIONS",
            "separable_pairs": sum(int(g["all_interventions_separable_pairs"]) for g in predictions["groups"]),
            "total_pairs": total_pairs,
        },
    ]
    write_csv(results / "IDENTIFIABILITY_LADDER.csv", ladder)

    # Re-query exact boundary responses for post-unblind role ablations.
    oracle = BoundaryOracle(root)
    exact_response: dict[tuple[str, str, int, str], np.ndarray] = {}
    exact_markov: dict[tuple[str, str, int], np.ndarray] = {}
    for wid in metadata["world_ids"]:
        for intervention in ["NONE"] + interventions:
            for scale in range(1, scales + 1):
                rs = []
                for pid in selected:
                    y = oracle.impulse(wid, scale, pid, intervention)
                    exact_response[(wid, intervention, scale, pid)] = y
                    rs.append(y)
                exact_markov[(wid, intervention, scale)] = reconstruct_markov(rs, selected_matrix)

    truth_groups = [list(x["world_ids"]) for x in truth["groups"]]
    role_rows: list[dict[str, Any]] = []
    for include_interventions in (False, True):
        intervention_list = ["NONE"] + (interventions if include_interventions else [])
        for view_name, embedding in view_embeddings().items():
            separated = 0
            total = 0
            for members in truth_groups:
                fps: list[np.ndarray] = []
                for wid in members:
                    chunks: list[np.ndarray] = []
                    for intervention in intervention_list:
                        for scale in range(1, scales + 1):
                            chunks.append(project_markov(exact_markov[(wid, intervention, scale)], embedding).ravel())
                    fps.append(np.concatenate(chunks))
                separated += pairwise_separable_count(fps, thresholds.response_separation)
                total += len(pair_list(len(members)))
            role_rows.append(
                {
                    "protocol": "BASELINE" if not include_interventions else "WITH_INTERVENTIONS",
                    "view": view_name,
                    "separable_pairs": separated,
                    "total_pairs": total,
                    "fraction": separated / total,
                }
            )
    write_csv(results / "ROLE_MEMORY_ABLATION.csv", role_rows)

    # Mean/min/max final memory order seen through each role view.
    memory_rows = list(csv.DictReader((results / "WORLD_MEMORY_ORDERS.csv").open()))
    final_rows = [x for x in memory_rows if int(x["scale"]) == scales]
    order_summary: list[dict[str, Any]] = []
    for view_name in view_embeddings():
        values = np.asarray([int(x[f"order_{view_name}"]) for x in final_rows], dtype=float)
        order_summary.append(
            {
                "view": view_name,
                "mean_order": float(np.mean(values)),
                "minimum_order": int(np.min(values)),
                "maximum_order": int(np.max(values)),
            }
        )
    write_csv(results / "MEMORY_ORDER_BY_VIEW.csv", order_summary)

    # Noise audit: repeated boundary measurements, never hidden matrices.
    exact_by_world: dict[str, np.ndarray] = {}
    for wid in metadata["world_ids"]:
        exact_by_world[wid] = np.asarray([
            exact_response[(wid, "NONE", scales, pid)] for pid in selected
        ])
    truth_world = {x["world_id"]: x for x in truth["worlds"]}
    truth_class = {tuple(sorted(x["world_ids"])): x["truth_class"] for x in truth["groups"]}
    noise_levels = [0.0, 1.0e-8, 1.0e-6, 1.0e-5, 1.0e-4, 3.0e-4, 1.0e-3, 3.0e-3]
    noise_rows: list[dict[str, Any]] = []
    replicates = 8
    trials = 12
    for sigma in noise_levels:
        order_accuracies: list[float] = []
        class_accuracies: list[float] = []
        false_equivalence_splits: list[int] = []
        for trial in range(trials):
            rng = np.random.default_rng(90210 + trial + int(round(sigma * 1.0e12)))
            noisy_response: dict[tuple[str, str, int, str], np.ndarray] = {}
            noisy_markov: dict[tuple[str, int], np.ndarray] = {}
            # Noise all experiment responses as replicate means.
            for key, exact in exact_response.items():
                dyn_scale = max(float(np.sqrt(np.mean(exact[1:, :] ** 2))), 1.0e-14)
                sample = exact.copy()
                if sigma:
                    sample[1:, :] += rng.normal(
                        scale=sigma * dyn_scale / np.sqrt(replicates),
                        size=sample[1:, :].shape,
                    )
                noisy_response[key] = sample
            order_ok = 0
            for wid in metadata["world_ids"]:
                rs = [noisy_response[(wid, "NONE", scales, pid)] for pid in selected]
                m = reconstruct_markov(rs, selected_matrix)
                noisy_markov[(wid, scales)] = m
                h = block_hankel(m)
                singular = np.linalg.svd(h, compute_uv=False)
                dyn_scale = max(float(np.sqrt(np.mean(np.asarray(rs)[:, 1:, :] ** 2))), 1.0e-14)
                sd = sigma * dyn_scale / np.sqrt(replicates)
                cutoff = max(1.0e-10, 1.0e-8 * singular[0], 10.0 * sd * np.sqrt(h.shape[0]))
                order = int(np.sum(singular > cutoff))
                order_ok += int(order == int(truth_world[wid]["hidden_order"]))
                # Remaining scales for noisy group classification.
                for scale in range(1, scales):
                    rs2 = [noisy_response[(wid, "NONE", scale, pid)] for pid in selected]
                    noisy_markov[(wid, scale)] = reconstruct_markov(rs2, selected_matrix)
            separation = max(1.0e-8, 8.0 * sigma / np.sqrt(replicates))
            class_ok = 0
            gauge_split = 0
            for members in truth_groups:
                predicted_class = classify_noisy_group(
                    members,
                    noisy_response,
                    noisy_markov,
                    selected,
                    interventions,
                    scales,
                    separation,
                )
                key = tuple(sorted(members))
                class_ok += int(predicted_class == truth_class[key])
                if truth_class[key] == "OBSERVATIONAL_EQUIVALENCE" and predicted_class != "OBSERVATIONAL_EQUIVALENCE":
                    gauge_split += 1
            order_accuracies.append(order_ok / len(metadata["world_ids"]))
            class_accuracies.append(class_ok / len(truth_groups))
            false_equivalence_splits.append(gauge_split)
        noise_rows.append(
            {
                "relative_noise": sigma,
                "replicates": replicates,
                "trials": trials,
                "mean_memory_order_accuracy": float(np.mean(order_accuracies)),
                "minimum_memory_order_accuracy": float(np.min(order_accuracies)),
                "mean_group_class_accuracy": float(np.mean(class_accuracies)),
                "minimum_group_class_accuracy": float(np.min(class_accuracies)),
                "false_splits_of_equivalence_class": int(np.sum(false_equivalence_splits)),
            }
        )
    write_csv(results / "ROBUSTNESS_AUDIT.csv", noise_rows)
    (results / "ROBUSTNESS_AUDIT.json").write_bytes(canonical_json({"rows": noise_rows}))

    group_classes = {x["predicted_class"]: x for x in predictions["groups"]}
    summary = {
        "schema": "MRK_BOUNDARY_ONLY_ACTIVE_MEMORY_SUMMARY_v1",
        "blind_score": blind_score,
        "probe_design_global_rank": selected_rank,
        "probe_candidate_quartets": len(probe_rows),
        "selected_probes": selected,
        "endpoint_alias_pairs": total_pairs,
        "pairs_resolved_by_final_dynamics": ladder[1]["separable_pairs"],
        "pairs_resolved_by_multiscale_baseline": ladder[2]["separable_pairs"],
        "pairs_resolved_after_interventions": ladder[3]["separable_pairs"],
        "irreducible_equivalence_pairs": total_pairs - ladder[3]["separable_pairs"],
        "one_intervention_set": group_classes["ONE_INTERVENTION_REQUIRED"]["minimal_intervention_sets"],
        "two_intervention_set": group_classes["TWO_DIFFERENCE_INTERVENTIONS_REQUIRED"]["minimal_intervention_sets"],
        "all_distinguishable_groups_greedy_query_count_optimal": all(
            g["greedy_matches_minimum_count"]
            for g in predictions["groups"]
            if g["predicted_class"] != "OBSERVATIONAL_EQUIVALENCE"
        ),
        "mean_full_memory_order": next(x["mean_order"] for x in order_summary if x["view"] == "FULL_COMMON_AND_DIFFERENCE"),
        "mean_common_only_order": next(x["mean_order"] for x in order_summary if x["view"] == "COMMON_ONLY"),
        "mean_difference_only_order": next(x["mean_order"] for x in order_summary if x["view"] == "DIFFERENCE_ONLY"),
        "oracle_queries_in_blind_evaluation": predictions["oracle_query_count"],
        "RH_proved": False,
    }
    (results / "SUMMARY.json").write_bytes(canonical_json(summary))

    # Reproducible machine-readable certificates used by the report.
    intervention_certificates = {
        "groups": [
            {
                "cluster_id": g["cluster_id"],
                "world_ids": g["world_ids"],
                "predicted_class": g["predicted_class"],
                "minimal_intervention_sets": g["minimal_intervention_sets"],
                "essential_interventions": g["essential_interventions"],
                "exact_minimal_baseline_experiment_sets": g["exact_minimal_baseline_experiment_sets"],
                "exact_minimal_experiment_sets": g["exact_minimal_experiment_sets"],
                "greedy_active_experiments": g["greedy_active_experiments"],
                "unresolved_pairs_after_all": g["unresolved_pairs_after_all"],
            }
            for g in predictions["groups"]
        ]
    }
    (results / "INTERVENTION_CERTIFICATES.json").write_bytes(canonical_json(intervention_certificates))

    equivalence_group = group_classes["OBSERVATIONAL_EQUIVALENCE"]
    equivalence_certificate = {
        "cluster_id": equivalence_group["cluster_id"],
        "world_ids": equivalence_group["world_ids"],
        "endpoint_alias_pairs": equivalence_group["pair_count"],
        "baseline_separable_pairs": equivalence_group["baseline_multiscale_separable_pairs"],
        "all_interventions_separable_pairs": equivalence_group["all_interventions_separable_pairs"],
        "unresolved_pairs": equivalence_group["unresolved_pairs_after_all"],
        "statement": (
            "No admissible boundary query distinguishes the hidden permutations; "
            "only the interventional equivalence class is identifiable."
        ),
    }
    (results / "OBSERVATIONAL_EQUIVALENCE_CERTIFICATE.json").write_bytes(
        canonical_json(equivalence_certificate)
    )

    method_schema = {
        "schema": "MRK_BOUNDARY_ONLY_METHOD_v1",
        "input": [
            "boundary flash responses",
            "multiscale boundary impulse responses",
            "public family pairing",
            "candidate boundary probes",
            "admissible interventions",
        ],
        "forbidden_input": [
            "hidden B",
            "hidden H or R",
            "hidden branch labels",
            "birth scales",
            "endpoint group labels",
            "truth class",
        ],
        "stages": [
            {"stage": 1, "name": "ROLE_DECOMPOSITION", "output": "common/difference eigenspaces of each family swap"},
            {"stage": 2, "name": "IDENTITY_AWARE_D_OPTIMAL_PROBES", "output": "smallest full-rank balanced probe quartet"},
            {"stage": 3, "name": "MARKOV_RECONSTRUCTION", "equation": "Y_k=M_k U"},
            {"stage": 4, "name": "MINIMAL_MEMORY", "equation": "r=rank Hankel(M_1,M_2,...)"},
            {"stage": 5, "name": "ENDPOINT_EQUIVALENCE_CLUSTERING", "output": "worlds with the same DC flash"},
            {"stage": 6, "name": "MULTISCALE_GENEALOGY", "output": "rank-growth profile r_1,...,r_S"},
            {"stage": 7, "name": "COMMON_DIFFERENCE_ABLATION", "output": "which public roles carry distinguishing memory"},
            {"stage": 8, "name": "INTERVENTION_SET_COVER", "output": "all minimal and essential intervention sets"},
            {"stage": 9, "name": "PUBLIC_QUOTIENT", "output": "distinguished genealogy or irreducible observational equivalence class"},
        ],
        "epistemic_boundary": (
            "The hidden realization is recoverable only up to the equivalence induced "
            "by all admitted boundary probes and interventions."
        ),
    }
    (results / "METHOD_SCHEMA.json").write_bytes(canonical_json(method_schema))

    # Figures.
    plt.figure(figsize=(8.5, 4.8))
    x = np.arange(len(ladder))
    vals = [r["separable_pairs"] for r in ladder]
    plt.bar(x, vals)
    plt.axhline(total_pairs, linestyle="--", linewidth=1)
    plt.xticks(x, ["błysk", "dynamika", "wiele skal", "interwencje"])
    plt.ylabel("rozróżnione pary genealogii")
    plt.title("Drabina identyfikowalności odpowiedzi brzegowej")
    for i, v in enumerate(vals):
        plt.text(i, v + 0.8, f"{v}/{total_pairs}", ha="center")
    plt.tight_layout()
    plt.savefig(figures / "01_IDENTIFIABILITY_LADDER.svg")
    plt.close()

    plt.figure(figsize=(8.5, 4.8))
    names = ["pełna C+D", "tylko wspólna", "tylko różnica", "bez tożsamości rodzin"]
    keys = ["FULL_COMMON_AND_DIFFERENCE", "COMMON_ONLY", "DIFFERENCE_ONLY", "FAMILY_IDENTITY_FORGOTTEN"]
    baseline_vals = [next(r["separable_pairs"] for r in role_rows if r["protocol"] == "BASELINE" and r["view"] == k) for k in keys]
    interv_vals = [next(r["separable_pairs"] for r in role_rows if r["protocol"] == "WITH_INTERVENTIONS" and r["view"] == k) for k in keys]
    ix = np.arange(len(keys)); width = 0.36
    plt.bar(ix - width / 2, baseline_vals, width, label="bez interwencji")
    plt.bar(ix + width / 2, interv_vals, width, label="z interwencjami")
    plt.xticks(ix, names, rotation=12)
    plt.ylabel("rozróżnione pary z 42")
    plt.title("Pamięć części wspólnej i różnicy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "02_COMMON_DIFFERENCE_SEPARABILITY.svg")
    plt.close()

    plt.figure(figsize=(8.5, 4.8))
    objective_values = [float(x["objective"]) for x in probe_rows]
    plt.hist(objective_values, bins=40)
    plt.axvline(selected_obj, linestyle="--", linewidth=1.5)
    plt.xlabel("zamrożony cel projektowania sond")
    plt.ylabel("liczba kwartetów")
    plt.title("Wybrany kwartet jest maksimum spośród 1001 możliwości")
    plt.tight_layout()
    plt.savefig(figures / "03_PROBE_DESIGN_OPTIMALITY.svg")
    plt.close()

    plt.figure(figsize=(8.5, 4.8))
    order_keys = ["FULL_COMMON_AND_DIFFERENCE", "COMMON_ONLY", "DIFFERENCE_ONLY"]
    means = [next(x["mean_order"] for x in order_summary if x["view"] == k) for k in order_keys]
    mins = [next(x["minimum_order"] for x in order_summary if x["view"] == k) for k in order_keys]
    maxs = [next(x["maximum_order"] for x in order_summary if x["view"] == k) for k in order_keys]
    error = np.asarray([np.asarray(means) - np.asarray(mins), np.asarray(maxs) - np.asarray(means)])
    plt.bar(np.arange(3), means, yerr=error, capsize=5)
    plt.xticks(np.arange(3), ["pełna", "wspólna", "różnica"])
    plt.ylabel("średni minimalny rząd pamięci")
    plt.title("Zwinięcie jednej roli zaniża wymiar pamięci")
    plt.tight_layout()
    plt.savefig(figures / "04_MEMORY_ORDER_BY_VIEW.svg")
    plt.close()

    plt.figure(figsize=(8.5, 4.8))
    sigmas = [float(x["relative_noise"]) for x in noise_rows]
    order_acc = [float(x["mean_memory_order_accuracy"]) for x in noise_rows]
    class_acc = [float(x["mean_group_class_accuracy"]) for x in noise_rows]
    xplot = [max(x, 1.0e-9) for x in sigmas]
    plt.semilogx(xplot, order_acc, marker="o", label="rząd pamięci")
    plt.semilogx(xplot, class_acc, marker="s", label="klasa genealogii")
    plt.ylim(-0.02, 1.03)
    plt.xlabel("względny szum odpowiedzi dynamicznej")
    plt.ylabel("trafność")
    plt.title("Odporność tomografii brzegowej, 8 powtórzeń")
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "05_ROBUSTNESS_FRONTIER.svg")
    plt.close()

    # Intervention counts by class (infinite/nonidentifiable shown above scale).
    classes = [
        "FINAL_DYNAMIC_MEMORY_RESOLVED",
        "MULTISCALE_HISTORY_RESOLVED",
        "DIFFERENCE_MEMORY_REQUIRED",
        "COMMON_MEMORY_REQUIRED",
        "ONE_INTERVENTION_REQUIRED",
        "TWO_DIFFERENCE_INTERVENTIONS_REQUIRED",
        "OBSERVATIONAL_EQUIVALENCE",
    ]
    values = []
    labels = []
    for cls in classes:
        g = group_classes[cls]
        labels.append(cls.replace("_", "\n"))
        if cls == "OBSERVATIONAL_EQUIVALENCE":
            values.append(3.0)
        else:
            values.append(float(len(g["minimal_intervention_sets"][0])))
    plt.figure(figsize=(10.0, 5.2))
    plt.bar(np.arange(len(values)), values)
    plt.xticks(np.arange(len(values)), labels, fontsize=7)
    plt.yticks([0, 1, 2, 3], ["0", "1", "2", "nierozróżnialne"])
    plt.ylabel("minimalna liczba interwencji")
    plt.title("Interwencje potrzebne ponad odpowiedź bierną")
    plt.tight_layout()
    plt.savefig(figures / "06_MINIMAL_INTERVENTIONS.svg")
    plt.close()

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
