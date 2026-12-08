from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pytest

from src.common import canonical_json_bytes, load_json, sha256_bytes, sha256_file
from src.dirac_algebra import DIRECTED_CHANNELS
from src.external_zeta_holdout import (
    FAMILY_NAMES,
    HoldoutSpec,
    frame_family,
    project_to_probability_simplex,
)
from src.full_one_loop_transverse_vertex import (
    OneLoopKinematics,
    QuadratureSpec,
    RegulatorSpec,
    ball_chiu_transverse_basis,
    compute_one_loop_vertex,
    euclidean_clifford_residual,
    euclidean_gamma_matrices,
    momentum_subtraction_certificate,
)
from src.operator_runtime import compile_execution_plan, validate_execution_plan
from src.trajectory_tension_hodge import hodge_projectors, incidence_matrix, public_readback_matrix
from src.transverse_hodge_bridge import transverse_hodge_bridge_certificate


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
PRIMARY_KINEMATICS = OneLoopKinematics((0.21, -0.33, 0.47, 0.59), (-0.44, 0.38, 0.17, 0.92), 1.0)


def read_json(relative: str):
    return load_json(ROOT / relative)


def test_summary_status_and_runtime_gates() -> None:
    summary = read_json("results/summary.json")
    assert summary["runtime_gates"] == {"pass": 24, "total": 24}
    assert "CANONICAL_ZETA_LAYER_PRIVILEGE_REJECTED" in summary["status"]


def test_summary_witness() -> None:
    summary = read_json("results/summary.json")
    witness = summary.pop("summary_witness")
    assert witness == sha256_bytes(canonical_json_bytes(summary))


def test_seed_claim_boundary_is_explicit() -> None:
    seed = read_json("config/seed_environment.json")
    assert seed["omega0_status"].endswith("NOT_DERIVED_FROM_NUMBERS")
    assert not seed["claim_boundary"]["full_continuum_qed"]


def test_dna_does_not_contain_primary_coefficient() -> None:
    text = (ROOT / "genomes" / "layers.json").read_text(encoding="utf-8")
    assert "0.000248678" not in text
    assert "116.226680" not in text
    assert "median_relative_trace_error" not in text


def test_euclidean_gamma_clifford() -> None:
    assert euclidean_clifford_residual(euclidean_gamma_matrices()) < 1e-13


@pytest.mark.parametrize("tensor_index", range(8))
def test_each_ball_chiu_tensor_is_transverse(tensor_index: int) -> None:
    gamma = euclidean_gamma_matrices()
    p, k = PRIMARY_KINEMATICS.arrays()
    q = k - p
    tensor = ball_chiu_transverse_basis(gamma, p, k)[tensor_index]
    assert np.linalg.norm(np.einsum("m,mij->ij", q, tensor)) < 1e-12


def test_ball_chiu_basis_rank_eight() -> None:
    gamma = euclidean_gamma_matrices()
    p, k = PRIMARY_KINEMATICS.arrays()
    basis = ball_chiu_transverse_basis(gamma, p, k)
    matrix = np.column_stack([tensor.reshape(-1) for tensor in basis])
    assert np.linalg.matrix_rank(matrix) == 8


@pytest.mark.parametrize("xi", [0.0, 0.25, 0.5, 1.0, 1.5])
def test_small_direct_integral_preserves_ward_and_transversality(xi: float) -> None:
    result = compute_one_loop_vertex(
        PRIMARY_KINEMATICS,
        RegulatorSpec(0.15, 20.0, xi),
        QuadratureSpec(8, 5, 4, 6, 1.0),
    )
    assert result.metrics["full_ward_residual"] < 1e-10
    assert result.metrics["transverse_residual"] < 2e-5
    assert result.metrics["basis_rank"] == 8
    assert result.metrics["tensor_reconstruction_relative"] < 3e-2


def test_mom_z1_equals_z2() -> None:
    certificate = momentum_subtraction_certificate(
        PRIMARY_KINEMATICS,
        RegulatorSpec(0.15, 20.0, 0.25),
        QuadratureSpec(8, 5, 4, 6, 1.0),
    )
    assert certificate["Z1_minus_Z2"] == 0.0
    assert certificate["renormalized_ward_residual"] < 1e-9


def test_primary_artifact_residuals() -> None:
    certificate = read_json("results/full_one_loop_transverse_vertex_certificate.json")
    metrics = certificate["metrics"]
    assert metrics["quadrature_points"] == 38016
    assert metrics["full_ward_residual"] < 1e-12
    assert metrics["transverse_residual"] < 1e-8
    assert metrics["tensor_reconstruction_relative"] < 1e-5
    assert metrics["basis_rank"] == 8


@pytest.mark.parametrize("index", range(8))
def test_primary_all_eight_coefficients_nonzero(index: int) -> None:
    certificate = read_json("results/full_one_loop_transverse_vertex_certificate.json")
    assert certificate["transverse_coefficients"][index]["abs"] > 1e-8


@pytest.mark.parametrize("index", [4, 5, 7])
def test_feynman_gauge_expected_three_coefficients_vanish(index: int) -> None:
    rows = list(csv.DictReader((RESULTS / "gauge_parameter_scan.csv").open(encoding="utf-8")))
    row = next(item for item in rows if float(item["gauge_xi"]) == 1.0)
    assert float(row[f"tau{index}_abs"]) < 1e-10


@pytest.mark.parametrize("index", [1, 2, 3, 6, 8])
def test_feynman_gauge_other_coefficients_survive(index: int) -> None:
    rows = list(csv.DictReader((RESULTS / "gauge_parameter_scan.csv").open(encoding="utf-8")))
    row = next(item for item in rows if float(item["gauge_xi"]) == 1.0)
    assert float(row[f"tau{index}_abs"]) > 1e-8


def test_pv_convergence_contracts() -> None:
    rows = list(csv.DictReader((RESULTS / "pauli_villars_convergence.csv").open(encoding="utf-8")))
    a = np.asarray([float(rows[-2][f"tau{i}_abs"]) for i in range(1, 9)])
    b = np.asarray([float(rows[-1][f"tau{i}_abs"]) for i in range(1, 9)])
    assert np.linalg.norm(a - b) / np.linalg.norm(b) < 0.02


def test_quadrature_convergence_contracts() -> None:
    rows = list(csv.DictReader((RESULTS / "quadrature_convergence.csv").open(encoding="utf-8")))
    a = np.asarray([float(rows[-2][f"tau{i}_abs"]) for i in range(1, 9)])
    b = np.asarray([float(rows[-1][f"tau{i}_abs"]) for i in range(1, 9)])
    assert np.linalg.norm(a - b) / np.linalg.norm(b) < 0.02


def test_bridge_rank_split() -> None:
    bridge = read_json("results/transverse_hodge_bridge_certificate.json")
    assert bridge["full_lorentz_spinor_rank"] == 8
    assert bridge["directed_anchor_transfer_rank"] == 7
    assert bridge["hodge_residual_transfer_rank"] == 7
    assert bridge["combined_diagonal_and_transfer_rank"] == 8


def test_bridge_t1_is_diagonal_bed() -> None:
    bridge = read_json("results/transverse_hodge_bridge_certificate.json")
    assert bridge["T1_offdiagonal_norm"] < 1e-12
    assert bridge["T1_diagonal_norm"] > 1.0
    assert bridge["offdiagonal_null_alignment_with_T1"] > 1.0 - 1e-12


@pytest.mark.parametrize("index", range(1, 8))
def test_other_transverse_tensors_reach_directed_channels(index: int) -> None:
    bridge = read_json("results/transverse_hodge_bridge_certificate.json")
    assert bridge["per_tensor_offdiagonal_norm"][index] > 1e-3


def test_bridge_offdiagonal_rank_is_representation_invariant() -> None:
    bridge = read_json("results/transverse_hodge_bridge_certificate.json")
    assert bridge["offdiagonal_rank_invariant_under_unitary_chart"]
    assert set(bridge["transformed_offdiagonal_ranks"]) == {7}


def test_direct_bridge_recomputation() -> None:
    gamma = euclidean_gamma_matrices()
    p, k = PRIMARY_KINEMATICS.arrays()
    bridge = transverse_hodge_bridge_certificate(gamma, p, k, 1.0, representation_trials=3, seed=11)
    assert bridge["full_lorentz_spinor_rank"] == 8
    assert bridge["directed_anchor_transfer_rank"] == 7
    assert bridge["combined_diagonal_and_transfer_rank"] == 8


def test_hodge_dimensions() -> None:
    assert np.linalg.matrix_rank(incidence_matrix()) == 3
    assert np.linalg.matrix_rank(public_readback_matrix()) == 4
    assert np.linalg.matrix_rank(hodge_projectors()["residual"]) == 8


def test_external_zero_source_has_48_strictly_increasing_values() -> None:
    rows = [line.split(" ", 1) for line in (ROOT / "sources" / "odlyzko_zeros_37_84.txt").read_text().splitlines() if line]
    values = np.asarray([float(value) for _, value in rows])
    assert len(values) == 48
    assert rows[0][0] == "037"
    assert rows[-1][0] == "084"
    assert np.all(np.diff(values) > 0)


def test_frame_freeze_witness() -> None:
    freeze = read_json("config/external_frame_freeze.json")
    witness = freeze.pop("freeze_witness")
    assert witness == sha256_bytes(canonical_json_bytes(freeze))


@pytest.mark.parametrize("family", FAMILY_NAMES)
@pytest.mark.parametrize("layer_index", range(8))
def test_every_frame_is_full_rank(family: str, layer_index: int) -> None:
    freeze = read_json("config/external_frame_freeze.json")
    frame = frame_family(freeze, family)[layer_index]
    assert frame.shape == (12, 12)
    assert np.linalg.matrix_rank(frame) == 12


@pytest.mark.parametrize("family", FAMILY_NAMES)
@pytest.mark.parametrize("layer_index", range(8))
def test_every_frame_roundtrip_is_lossless(family: str, layer_index: int) -> None:
    freeze = read_json("config/external_frame_freeze.json")
    frame = frame_family(freeze, family)[layer_index]
    rng = np.random.default_rng(5000 + 17 * layer_index + FAMILY_NAMES.index(family))
    vector = rng.normal(size=12)
    code = frame @ vector
    reconstructed = np.linalg.lstsq(frame, code, rcond=None)[0]
    assert np.linalg.norm(reconstructed - vector) / np.linalg.norm(vector) < 1e-9


@pytest.mark.parametrize("seed", range(12))
def test_simplex_projection_is_physical(seed: int) -> None:
    vector = np.random.default_rng(seed).normal(size=12)
    projected = project_to_probability_simplex(vector)
    assert np.all(projected >= 0)
    assert abs(float(np.sum(projected)) - 1.0) < 1e-12


@pytest.mark.parametrize("track_index", range(8))
def test_holdout_train_target_split(track_index: int) -> None:
    track = f"QED_EXT_{track_index:02d}"
    train = np.load(ROOT / "holdout" / "training" / f"{track}.npz")
    target = np.load(ROOT / "evaluation" / "targets" / f"{track}.npz")
    assert train["traces"].shape == (5, 12)
    assert target["traces"].shape == (3, 12)
    assert np.allclose(np.sum(train["traces"], axis=1), 1.0)
    assert np.allclose(np.sum(target["traces"], axis=1), 1.0)


def test_blind_workspace_had_no_evaluation_directory() -> None:
    audit = read_json("results/external_zeta_blind_access_audit.json")
    assert not audit["workspace_contains_evaluation_directory"]
    assert audit["evaluation_reads"] == []
    assert audit["network_attempts"] == []


def test_prediction_witness_and_seal() -> None:
    prediction = read_json("holdout/predictions/external_zeta_blind_predictions.json")
    witness = prediction.pop("prediction_witness")
    assert witness == sha256_bytes(canonical_json_bytes(prediction))
    seal = read_json("results/external_zeta_prediction_seal.json")
    assert seal["evaluation_reads"] == 0
    assert seal["network_attempts"] == 0
    assert seal["prediction_file_sha256"] == sha256_file(ROOT / "holdout" / "predictions" / "external_zeta_blind_predictions.json")


@pytest.mark.parametrize("family", FAMILY_NAMES)
@pytest.mark.parametrize("track_index", range(8))
def test_blind_predictions_have_expected_shape_and_simplex(family: str, track_index: int) -> None:
    prediction = read_json("holdout/predictions/external_zeta_blind_predictions.json")
    values = np.asarray(prediction["families"][family][track_index], dtype=float)
    assert values.shape == (3, 12)
    assert np.all(values >= -1e-14)
    assert np.allclose(np.sum(values, axis=1), 1.0)


def test_external_zeta_hypothesis_is_honestly_rejected() -> None:
    evaluation = read_json("results/external_zeta_layer_holdout_evaluation.json")
    tests = evaluation["hypothesis_tests"]
    assert not tests["zeta_beats_best_matched_control_by_10_percent"]
    assert not tests["zeta_beats_native_affine"]
    assert not tests["canonical_zero_order_top_five_percent"]


def test_external_zeta_frames_still_encode_losslessly_and_add_redundancy() -> None:
    evaluation = read_json("results/external_zeta_layer_holdout_evaluation.json")
    assert evaluation["hypothesis_tests"]["zeta_frames_are_lossless_at_each_layer"]
    assert evaluation["hypothesis_tests"]["cumulative_zeta_readback_improves_noise_robustness"]
    assert evaluation["cumulative_noise_redundancy"]["improvement_factor_first_to_last"] > 2.0


def test_native_semantics_beat_zeta_coordinates() -> None:
    evaluation = read_json("results/external_zeta_layer_holdout_evaluation.json")
    zeta = evaluation["family_metrics"]["ZETA_EXTERNAL_CANONICAL"]["median_relative_trace_error"]
    native = evaluation["native_affine_metrics"]["median_relative_trace_error"]
    assert native < 0.1
    assert zeta > 1.0
    assert native < zeta


def test_canonical_zero_order_not_special_under_permutations() -> None:
    evaluation = read_json("results/external_zeta_layer_holdout_evaluation.json")
    audit = evaluation["canonical_block_permutation_audit"]
    assert audit["permutation_trials"] == 512
    assert audit["canonical_lower_tail_percentile"] > 0.05


def test_gate_matrix_preserves_four_failures_and_two_open_items() -> None:
    rows = list(csv.DictReader((RESULTS / "gate_matrix.csv").open(encoding="utf-8")))
    runtime = [row for row in rows if row["gate_id"].startswith("V06_R")]
    scientific = [row for row in rows if row["gate_id"].startswith("V06_S")]
    open_rows = [row for row in rows if row["gate_id"].startswith("V06_O")]
    assert len(runtime) == 24 and all(row["status"] == "PASS" for row in runtime)
    assert len(scientific) == 4 and all(row["status"] == "FAIL" for row in scientific)
    assert len(open_rows) == 2 and all(row["status"] == "OPEN" for row in open_rows)


def test_crystal_publishes_claim_boundary() -> None:
    crystal = read_json("results/one_loop_transverse_vertex_crystal.json")
    assert crystal["identity"] == "WARD_CONSISTENT_ONE_LOOP_FERMION_PHOTON_VERTEX"
    assert not crystal["claim_boundary"]["dimensional_regularization_continuum"]
    assert crystal["public_ports"]["FOUR_ANCHOR_TRACE_PORT"]["transfer_rank"] == 7


def test_execution_plans_validate() -> None:
    genome = read_json("genomes/layers.json")
    for layer in genome["layers"]:
        plan = compile_execution_plan(layer, "0" * 64)
        validate_execution_plan(plan)
        assert len(plan.plan_id) == 64


def test_source_closure_is_explicit() -> None:
    closure = read_json("sources/SOURCE_CLOSURE.json")
    assert len(closure["primary_sources"]) == 3
    assert closure["claim_boundary"]["direct_numerical_regulated_loop_execution"]
    assert not closure["claim_boundary"]["dimensional_regularization"]
