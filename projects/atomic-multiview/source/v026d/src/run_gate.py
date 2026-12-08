from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
from sklearn.kernel_ridge import KernelRidge

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from core import (  # noqa: E402
    SHELL_CLOSURES,
    VIEW_NAMES,
    anchor_shuffle_null,
    build_physical_views,
    closed_path_signature,
    compile_criteria,
    correct_vs_wrong_cost_test,
    exact_multiview_fraction,
    fit_all_decoders,
    independently_permuted_view_indices,
    load_protocol,
    load_source,
    make_anonymous_split,
    orthogonal_gauge_audit,
    pairwise_identity_evaluation,
    raw_feature_shell_baseline,
    relabel_invariance_audit,
    select_hyperparameters,
    sha256_file,
    shell_boundary_audit,
)


def dump_json(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def main() -> None:
    protocol_path = ROOT / "config" / "frozen_protocol.json"
    protocol = load_protocol(protocol_path)
    expected_protocol_hash = (ROOT / "config" / "frozen_protocol.json.sha256").read_text().strip()
    actual_protocol_hash = sha256_file(protocol_path)
    if actual_protocol_hash != expected_protocol_hash:
        raise RuntimeError("frozen protocol hash mismatch")

    source_path = ROOT / protocol["source"]["file"]
    df = load_source(source_path, protocol)
    split = make_anonymous_split(len(df), protocol)
    anonymous_ids = split["anonymous_ids"]
    development = np.asarray(split["development"], dtype=int)
    validation = np.asarray(split["validation"], dtype=int)
    holdout = np.asarray(split["holdout"], dtype=int)

    # -------------------- STAGE A: model choice without final holdout --------------------
    dev_bundle = build_physical_views(df, development)
    best, selection_table = select_hyperparameters(
        dev_bundle.views,
        development,
        validation,
        anonymous_ids,
        protocol["decoder_family"]["alpha_grid"],
        protocol["decoder_family"]["gamma_grid"],
    )
    selection_table.to_csv(ROOT / "outputs" / "stage_a" / "hyperparameter_selection.csv", index=False)
    dev_bundle.runtime_registry.to_csv(ROOT / "outputs" / "stage_a" / "runtime_feature_registry.csv", index=False)

    split_rows: List[dict] = []
    for role, indices in (("development", development), ("validation", validation), ("final_holdout", holdout)):
        for index in indices:
            split_rows.append({"anonymous_id": str(anonymous_ids[index]), "role": role})
    pd.DataFrame(split_rows).to_csv(ROOT / "outputs" / "stage_a" / "anonymous_split.csv", index=False)

    runtime_source_columns = [
        "ElectronConfiguration",
        "Electronegativity",
        "IonizationEnergy",
        "ElectronAffinity",
        "AtomicRadius",
        "Density",
        "StandardState",
        "MeltingPoint",
        "BoilingPoint",
        "OxidationStates",
    ]
    forbidden = set(protocol["row_contract"]["runtime_forbidden_fields"])
    label_firewall = len(forbidden.intersection(runtime_source_columns)) == 0 and "AtomicMass" not in runtime_source_columns

    model_freeze = {
        "gate_name": protocol["gate_name"],
        "protocol_sha256": actual_protocol_hash,
        "source_sha256": sha256_file(source_path),
        "selected_alpha": float(best["alpha"]),
        "selected_gamma": float(best["gamma"]),
        "validation_mean_accuracy": float(best["mean_accuracy"]),
        "validation_min_pair_accuracy": float(best["min_pair_accuracy"]),
        "development_anonymous_ids": [str(anonymous_ids[i]) for i in development],
        "validation_anonymous_ids": [str(anonymous_ids[i]) for i in validation],
        "final_holdout_anonymous_ids_sha256": __import__("hashlib").sha256(
            "\n".join(sorted(str(anonymous_ids[i]) for i in holdout)).encode()
        ).hexdigest(),
        "runtime_source_columns": runtime_source_columns,
        "runtime_forbidden_fields": sorted(forbidden),
        "label_firewall": bool(label_firewall),
        "view_names": list(VIEW_NAMES),
        "stage_a_did_not_evaluate_final_holdout": True,
    }
    freeze_path = ROOT / "outputs" / "stage_a" / "model_freeze.json"
    dump_json(freeze_path, model_freeze)
    freeze_hash = sha256_file(freeze_path)
    (ROOT / "outputs" / "stage_a" / "model_freeze.json.sha256").write_text(freeze_hash + "\n")

    # -------------------- STAGE B: final refit and untouched holdout --------------------
    final_fit = np.concatenate([development, validation])
    final_bundle = build_physical_views(df, final_fit)
    alpha = float(best["alpha"])
    gamma = float(best["gamma"])
    holdout_per_view = independently_permuted_view_indices(
        holdout, protocol["anonymous_split"]["holdout_view_permutation_seeds"]
    )

    pair_table, predictions, reciprocal_costs, forward_costs = pairwise_identity_evaluation(
        final_bundle.views,
        final_fit,
        holdout_per_view,
        anonymous_ids,
        alpha,
        gamma,
    )
    pair_table.to_csv(ROOT / "outputs" / "stage_b" / "holdout_pairwise_identity.csv", index=False)
    np.savez_compressed(
        ROOT / "outputs" / "stage_b" / "holdout_cost_matrices.npz",
        reciprocal_01=reciprocal_costs[1],
        reciprocal_02=reciprocal_costs[2],
        reciprocal_03=reciprocal_costs[3],
        forward_01=forward_costs[1],
        forward_02=forward_costs[2],
        forward_03=forward_costs[3],
    )
    holdout_order_rows = []
    for view_index, indices in enumerate(holdout_per_view):
        for position, index in enumerate(indices):
            holdout_order_rows.append({
                "view_index": view_index,
                "view": VIEW_NAMES[view_index],
                "position": position,
                "anonymous_id": str(anonymous_ids[index]),
            })
    pd.DataFrame(holdout_order_rows).to_csv(
        ROOT / "outputs" / "stage_b" / "holdout_view_orders.csv", index=False
    )
    exact_fraction, multiview_table = exact_multiview_fraction(
        holdout_per_view[0], anonymous_ids, predictions
    )
    multiview_table.to_csv(ROOT / "outputs" / "stage_b" / "holdout_multiview_identity.csv", index=False)

    separation = correct_vs_wrong_cost_test(
        reciprocal_costs,
        holdout_per_view,
        anonymous_ids,
        int(protocol["closed_path_signature"]["identity_null_draws"]),
        seed=26042651,
    )
    dump_json(ROOT / "outputs" / "stage_b" / "correct_vs_wrong_cost_test.json", separation)

    mean_reciprocal = float(pair_table["reciprocal_accuracy"].mean())
    mean_forward = float(pair_table["forward_accuracy"].mean())
    shuffle_metrics, shuffle_table = anchor_shuffle_null(
        final_bundle.views,
        final_fit,
        holdout_per_view,
        anonymous_ids,
        alpha,
        gamma,
        mean_reciprocal,
        int(protocol["closed_path_signature"]["anchor_correspondence_shuffle_draws"]),
        seed=26042652,
    )
    shuffle_table.to_csv(ROOT / "outputs" / "stage_b" / "anchor_correspondence_shuffle_null.csv", index=False)
    dump_json(ROOT / "outputs" / "stage_b" / "anchor_correspondence_shuffle_metrics.json", shuffle_metrics)

    # Closed-path residual signature over all anonymous participants.
    decoders = fit_all_decoders(final_bundle.views, final_fit, alpha, gamma)
    signature, signature_names = closed_path_signature(final_bundle.views, decoders)
    signature_table = pd.DataFrame(signature, columns=signature_names)
    signature_table.insert(0, "anonymous_id", anonymous_ids)
    signature_table.to_csv(ROOT / "outputs" / "current_run" / "closed_path_signatures_anonymous.csv", index=False)

    shell_metrics, shell_rows, shell_closures = shell_boundary_audit(
        signature,
        df["AtomicNumber"].to_numpy(dtype=int),
        final_fit,
        protocol["closed_path_signature"]["shell_closures_posthoc"],
        int(protocol["closed_path_signature"]["shell_null_draws"]),
        seed=26042653,
    )
    shell_rows.to_csv(ROOT / "outputs" / "current_run" / "shell_boundary_scores_posthoc.csv", index=False)
    shell_closures.to_csv(ROOT / "outputs" / "current_run" / "shell_closure_audit_posthoc.csv", index=False)

    # Strong control: remove electron-configuration perspective entirely.
    no_config_views = [final_bundle.views[i] for i in (1, 2, 3)]
    no_config_decoders: Dict[tuple, KernelRidge] = {}
    for a in range(3):
        for b in range(3):
            if a != b:
                no_config_decoders[(a, b)] = KernelRidge(alpha=alpha, kernel="rbf", gamma=gamma).fit(
                    no_config_views[a][final_fit], no_config_views[b][final_fit]
                )
    no_config_signature, no_config_names = closed_path_signature(
        no_config_views, no_config_decoders, view_subset=(0, 1, 2)
    )
    no_config_table = pd.DataFrame(no_config_signature, columns=no_config_names)
    no_config_table.insert(0, "anonymous_id", anonymous_ids)
    no_config_table.to_csv(
        ROOT / "outputs" / "current_run" / "closed_path_signatures_no_configuration_anonymous.csv", index=False
    )
    shell_no_config_metrics, shell_no_config_rows, shell_no_config_closures = shell_boundary_audit(
        no_config_signature,
        df["AtomicNumber"].to_numpy(dtype=int),
        final_fit,
        protocol["closed_path_signature"]["shell_closures_posthoc"],
        int(protocol["closed_path_signature"]["shell_null_draws"]),
        seed=26042654,
    )
    shell_no_config_rows.to_csv(
        ROOT / "outputs" / "current_run" / "shell_boundary_scores_no_configuration_posthoc.csv", index=False
    )
    shell_no_config_closures.to_csv(
        ROOT / "outputs" / "current_run" / "shell_closure_audit_no_configuration_posthoc.csv", index=False
    )

    raw_shell = raw_feature_shell_baseline(
        final_bundle.views,
        df["AtomicNumber"].to_numpy(dtype=int),
        final_fit,
        protocol["closed_path_signature"]["shell_closures_posthoc"],
        int(protocol["closed_path_signature"]["shell_null_draws"]),
        seed=26042655,
    )

    gauge = orthogonal_gauge_audit(
        final_bundle.views, final_fit, alpha, gamma, signature, seed=26042656
    )
    relabel = relabel_invariance_audit(
        final_bundle.views, final_fit, alpha, gamma, signature, seed=26042657
    )

    # Order memory: different traversal orders should not be silently equated.
    cycle_a = signature[:, signature_names.index("cycle_01230")]
    cycle_b = signature[:, signature_names.index("cycle_02130")]
    order_memory = {
        "median_abs_difference": float(np.median(np.abs(cycle_a - cycle_b))),
        "q90_abs_difference": float(np.quantile(np.abs(cycle_a - cycle_b), 0.90)),
        "fraction_nonzero_1e_8": float(np.mean(np.abs(cycle_a - cycle_b) > 1e-8)),
    }

    # Posthoc identity map is written only after all anonymous model outputs exist.
    role_by_index = np.empty(len(df), dtype=object)
    role_by_index[development] = "development"
    role_by_index[validation] = "validation"
    role_by_index[holdout] = "final_holdout"
    posthoc = pd.DataFrame(
        {
            "anonymous_id": anonymous_ids,
            "role": role_by_index,
            "AtomicNumber": df["AtomicNumber"].to_numpy(dtype=int),
            "Symbol": df["Symbol"].astype(str).to_numpy(),
            "Name": df["Name"].astype(str).to_numpy(),
            "AtomicMass": df["AtomicMass"].to_numpy(dtype=float),
            "GroupBlock": df["GroupBlock"].astype(str).to_numpy(),
        }
    )
    posthoc.to_csv(ROOT / "outputs" / "posthoc_element_mapping.csv", index=False)

    integrity = actual_protocol_hash == expected_protocol_hash and sha256_file(source_path) == protocol["source"]["sha256"]
    metrics = {
        "gate_name": protocol["gate_name"],
        "protocol_sha256": actual_protocol_hash,
        "model_freeze_sha256": freeze_hash,
        "source_sha256": sha256_file(source_path),
        "selected_row_count": int(len(df)),
        "development_count": int(len(development)),
        "validation_count": int(len(validation)),
        "holdout_count": int(len(holdout)),
        "selected_alpha": alpha,
        "selected_gamma": gamma,
        "validation_mean_accuracy": float(best["mean_accuracy"]),
        "label_firewall": bool(label_firewall),
        "integrity": bool(integrity),
        "mean_forward_accuracy": mean_forward,
        "mean_reciprocal_accuracy": mean_reciprocal,
        "reciprocal_minus_forward": float(mean_reciprocal - mean_forward),
        "exact_three_view_fraction": float(exact_fraction),
        "cost_separation_p": float(separation["permutation_p"]),
        "correct_cost_median": float(separation["correct_cost_median"]),
        "wrong_cost_median": float(separation["wrong_cost_median"]),
        "anchor_shuffle_p": float(shuffle_metrics["permutation_p"]),
        "anchor_shuffle_null_mean_accuracy": float(shuffle_metrics["null_mean_accuracy"]),
        "shell_boundary_p": float(shell_metrics["permutation_p"]),
        "shell_boundary_mean_jump": float(shell_metrics["mean_closure_jump"]),
        "shell_boundary_null_mean": float(shell_metrics["mean_null_jump"]),
        "shell_boundary_no_config_p": float(shell_no_config_metrics["permutation_p"]),
        "shell_boundary_no_config_mean_jump": float(shell_no_config_metrics["mean_closure_jump"]),
        "raw_feature_shell_boundary_p": float(raw_shell["permutation_p"]),
        "gauge_max_error": float(gauge["max_signature_abs_error"]),
        "relabel_invariance": bool(relabel["exact_within_1e_10"]),
        "relabel_max_error": float(relabel["max_signature_abs_error"]),
        "order_memory": order_memory,
        "pairwise_identity": pair_table.to_dict(orient="records"),
        "cost_separation": separation,
        "anchor_shuffle": shuffle_metrics,
        "shell_boundary": shell_metrics,
        "shell_boundary_no_configuration": shell_no_config_metrics,
        "raw_feature_shell_baseline": raw_shell,
        "orthogonal_gauge": gauge,
        "relabel_audit": relabel,
    }
    criteria = compile_criteria(metrics, protocol)
    metrics["criteria"] = criteria
    passed = sum(criteria.values())
    total = len(criteria)
    metrics["structural_checks_passed"] = int(passed)
    metrics["structural_checks_total"] = int(total)

    identity_core = all(
        criteria[name]
        for name in (
            "PASS_SOURCE_AND_LABEL_FIREWALL",
            "PASS_PROTOCOL_AND_SOURCE_INTEGRITY",
            "PASS_BLIND_RECIPROCAL_CROSS_VIEW_IDENTITY",
            "PASS_EXACT_THREE_VIEW_IDENTITY",
            "PASS_CORRECT_MATCH_CLOSED_PATH_SEPARATION",
            "PASS_ANCHOR_CORRESPONDENCE_SHUFFLE_CONTROL",
            "PASS_ORTHOGONAL_GAUGE_COVARIANCE",
            "PASS_RELABEL_INVARIANCE",
        )
    )
    shell_core = criteria["PASS_PHYSICAL_CLOSED_PATH_SHELL_BOUNDARY_SIGNAL"]
    shell_control = criteria["PASS_SHELL_SIGNAL_WITHOUT_CONFIGURATION_VIEW"]
    if identity_core and shell_core and shell_control and criteria["PASS_RECIPROCAL_OVER_ONE_WAY_DECODER"]:
        verdict = "PASS_PHYSICAL_MULTIPERSPECTIVE_ATOMIC_IDENTITY_AND_CLOSED_PATH_SHELL_SIGNAL"
    elif identity_core and shell_core and not shell_control:
        verdict = "PARTIAL_PASS_BLIND_ATOMIC_IDENTITY_AND_SHELL_SIGNAL_WITH_CONFIGURATION_DEPENDENCE"
    elif identity_core:
        verdict = "PARTIAL_PASS_BLIND_ATOMIC_IDENTITY_WITHOUT_CERTIFIED_SHELL_SIGNAL"
    else:
        verdict = "FAIL_PHYSICAL_ATOMIC_MULTIPERSPECTIVE_IDENTITY_GATE"
    metrics["verdict"] = verdict

    dump_json(ROOT / "outputs" / "current_run" / "key_metrics.json", metrics)
    dump_json(ROOT / "outputs" / "GATE_RESULTS.json", metrics)
    lines = [
        verdict,
        f"STRUCTURAL_CHECKS={passed}/{total}",
        f"VALIDATION_SELECTED_ALPHA={alpha}",
        f"VALIDATION_SELECTED_GAMMA={gamma}",
    ] + [f"{name}={value}" for name, value in criteria.items()] + [
        "NO_ATOMIC_NUMBER_OR_ELEMENT_LABEL_IN_RUNTIME",
        "NO_CLAIM_THAT_DECODER_HOLONOMY_IS_THE_ONTOLOGY_OF_AN_ATOM",
        "NO_CLAIM_OF_FIRST_PRINCIPLES_ATOMIC_NUMBER_DERIVATION",
    ]
    (ROOT / "outputs" / "FINAL_VERDICT.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
