from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def jload(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


PROTOCOL = jload(ROOT / "config" / "frozen_protocol.json")
METRICS = jload(ROOT / "outputs" / "current_run" / "key_metrics.json")
FREEZE = jload(ROOT / "outputs" / "stage_a" / "model_freeze.json")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_protocol_seal():
    assert sha(ROOT / "config" / "frozen_protocol.json") == (ROOT / "config" / "frozen_protocol.json.sha256").read_text().strip()


def test_source_seal():
    assert sha(ROOT / PROTOCOL["source"]["file"]) == PROTOCOL["source"]["sha256"]


def test_model_freeze_seal():
    assert sha(ROOT / "outputs" / "stage_a" / "model_freeze.json") == (ROOT / "outputs" / "stage_a" / "model_freeze.json.sha256").read_text().strip()


def test_stage_a_precedes_holdout_claim():
    assert FREEZE["stage_a_did_not_evaluate_final_holdout"] is True
    assert FREEZE["protocol_sha256"] == METRICS["protocol_sha256"]


def test_row_and_split_counts():
    assert METRICS["selected_row_count"] == 93
    assert METRICS["development_count"] == 55
    assert METRICS["validation_count"] == 18
    assert METRICS["holdout_count"] == 20


def test_label_firewall():
    forbidden = set(PROTOCOL["row_contract"]["runtime_forbidden_fields"])
    used = set(FREEZE["runtime_source_columns"])
    assert forbidden.isdisjoint(used)
    assert "AtomicMass" not in used
    assert METRICS["label_firewall"] is True


def test_holdout_orders_are_independently_permuted():
    orders = pd.read_csv(ROOT / "outputs" / "stage_b" / "holdout_view_orders.csv")
    sequences = []
    for view in range(4):
        sequences.append(tuple(orders[orders.view_index == view].sort_values("position").anonymous_id))
    assert len(set(sequences)) == 4
    assert all(len(s) == 20 for s in sequences)


def test_validation_selection_table_contains_selected_pair():
    table = pd.read_csv(ROOT / "outputs" / "stage_a" / "hyperparameter_selection.csv")
    row = table.iloc[0]
    assert np.isclose(row.alpha, METRICS["selected_alpha"])
    assert np.isclose(row.gamma, METRICS["selected_gamma"])


def test_pairwise_identity_table():
    table = pd.read_csv(ROOT / "outputs" / "stage_b" / "holdout_pairwise_identity.csv")
    assert len(table) == 3
    assert np.isclose(table.reciprocal_accuracy.mean(), METRICS["mean_reciprocal_accuracy"])
    assert np.isclose(table.forward_accuracy.mean(), METRICS["mean_forward_accuracy"])


def test_reciprocal_improves_one_way():
    assert METRICS["reciprocal_minus_forward"] >= 0.05


def test_blind_accuracy_above_chance():
    assert METRICS["mean_reciprocal_accuracy"] >= 0.25
    assert METRICS["mean_reciprocal_accuracy"] > 1.0 / METRICS["holdout_count"]


def test_exact_multiview_fraction():
    table = pd.read_csv(ROOT / "outputs" / "stage_b" / "holdout_multiview_identity.csv")
    assert np.isclose(table.all_three.mean(), METRICS["exact_three_view_fraction"])
    assert METRICS["exact_three_view_fraction"] >= 0.10


def test_correct_match_cost_separation():
    assert METRICS["correct_cost_median"] < METRICS["wrong_cost_median"]
    assert METRICS["cost_separation_p"] <= 0.01


def test_anchor_shuffle_control():
    table = pd.read_csv(ROOT / "outputs" / "stage_b" / "anchor_correspondence_shuffle_null.csv")
    assert np.isclose(table.mean_accuracy.mean(), METRICS["anchor_shuffle_null_mean_accuracy"])
    assert METRICS["anchor_shuffle_p"] <= 0.01


def test_closed_path_signature_shape():
    table = pd.read_csv(ROOT / "outputs" / "current_run" / "closed_path_signatures_anonymous.csv")
    assert table.shape == (93, 10)  # anonymous id + 6 pair loops + 3 full cycles


def test_no_configuration_signature_shape():
    table = pd.read_csv(ROOT / "outputs" / "current_run" / "closed_path_signatures_no_configuration_anonymous.csv")
    assert table.shape == (93, 5)  # anonymous id + 3 pair loops + 1 cycle


def test_shell_closure_signal_passes_full_signature():
    assert METRICS["shell_boundary_p"] <= 0.05
    closure = pd.read_csv(ROOT / "outputs" / "current_run" / "shell_closure_audit_posthoc.csv")
    assert set(closure.closure_Z) == {2, 10, 18, 36, 54, 86}


def test_no_configuration_control_is_honestly_failed():
    assert METRICS["shell_boundary_no_config_p"] > 0.05
    assert METRICS["criteria"]["PASS_SHELL_SIGNAL_WITHOUT_CONFIGURATION_VIEW"] is False


def test_raw_feature_baseline_is_recorded_not_claimed_as_inferior():
    assert METRICS["raw_feature_shell_boundary_p"] <= METRICS["shell_boundary_p"]
    assert PROTOCOL["criteria"]["no_claim_of_holonomy_superiority_over_raw_features"] is True


def test_gauge_covariance():
    assert METRICS["gauge_max_error"] <= 1e-8


def test_relabel_invariance():
    assert METRICS["relabel_invariance"] is True
    assert METRICS["relabel_max_error"] == 0.0


def test_order_memory():
    order = METRICS["order_memory"]
    assert order["fraction_nonzero_1e_8"] == 1.0
    assert order["median_abs_difference"] > 0.0


def test_criteria_count_and_single_failure():
    criteria = METRICS["criteria"]
    assert sum(bool(v) for v in criteria.values()) == 10
    assert len(criteria) == 11
    failed = [k for k, v in criteria.items() if not v]
    assert failed == ["PASS_SHELL_SIGNAL_WITHOUT_CONFIGURATION_VIEW"]


def test_final_verdict_is_partial_not_full():
    assert METRICS["verdict"] == "PARTIAL_PASS_BLIND_ATOMIC_IDENTITY_AND_SHELL_SIGNAL_WITH_CONFIGURATION_DEPENDENCE"


def test_required_figures_exist():
    expected = [
        "01_physical_atomic_multiperspective_architecture.png",
        "02_validation_decoder_selection.png",
        "03_blind_holdout_cross_view_identity.png",
        "04_reciprocal_closed_path_cost_matrix.png",
        "05_anchor_correspondence_shuffle_null.png",
        "06_shell_boundary_closed_path_signal.png",
        "07_shell_closure_percentiles.png",
        "08_gate_decision_matrix.png",
    ]
    assert all((ROOT / "figures" / name).is_file() for name in expected)
