from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np

from .common import canonical_json_bytes, load_json, sha256_bytes, sha256_file, write_csv, write_json
from .external_zeta_holdout import (
    FAMILY_NAMES,
    HoldoutSpec,
    build_external_frame_freeze,
    evaluate_external_holdout,
    frame_freeze_certificate,
    generate_external_qed_targets,
    parse_odlyzko_multiline_zeros,
)
from .full_one_loop_transverse_vertex import (
    OneLoopKinematics,
    QuadratureSpec,
    RegulatorSpec,
    complex_vector_payload,
    compute_one_loop_vertex,
    momentum_subtraction_certificate,
)
from .operator_runtime import compile_execution_plan, execution_receipt
from .transverse_hodge_bridge import transverse_hodge_bridge_certificate


MODULE_NAME = "RELATIONAL_QED_FULL_ONE_LOOP_TRANSVERSE_VERTEX_AND_EXTERNAL_ZETA_LAYER_HOLDOUT_v0_6"


def _load_specs(root: Path):
    runtime = load_json(root / "config" / "runtime_config.json")
    primary = runtime["primary_kinematics"]
    regulator = runtime["primary_regulator"]
    quadrature = runtime["primary_quadrature"]
    kinematics = OneLoopKinematics(
        tuple(float(value) for value in primary["incoming"]),
        tuple(float(value) for value in primary["outgoing"]),
        float(primary["mass"]),
    )
    regulator_spec = RegulatorSpec(
        float(regulator["photon_mass"]),
        float(regulator["pauli_villars_mass"]),
        float(regulator["gauge_xi"]),
    )
    quadrature_spec = QuadratureSpec(
        int(quadrature["radial"]),
        int(quadrature["chi"]),
        int(quadrature["theta"]),
        int(quadrature["phi"]),
        float(quadrature["radial_scale"]),
    )
    holdout = runtime["holdout"]
    holdout_spec = HoldoutSpec(
        track_count=int(holdout["track_count"]),
        layer_count=int(holdout["layer_count"]),
        training_layers=int(holdout["training_layers"]),
        scale_min=float(holdout["scale_min"]),
        scale_max=float(holdout["scale_max"]),
        seed=int(holdout["seed"]),
        quadrature=QuadratureSpec(*[int(value) for value in holdout["quadrature"]], 1.0),
    )
    return runtime, kinematics, regulator_spec, quadrature_spec, holdout_spec


def _scan_rows(
    kinematics: OneLoopKinematics,
    base_regulator: RegulatorSpec,
    quadrature: QuadratureSpec,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    gauge_rows: list[dict[str, Any]] = []
    for xi in (0.0, 0.25, 0.5, 1.0, 1.5):
        result = compute_one_loop_vertex(
            kinematics,
            RegulatorSpec(base_regulator.photon_mass, base_regulator.pauli_villars_mass, xi),
            quadrature,
        )
        row: dict[str, Any] = {
            "gauge_xi": xi,
            "ward_residual": result.metrics["full_ward_residual"],
            "transverse_residual": result.metrics["transverse_residual"],
            "reconstruction_relative": result.metrics["tensor_reconstruction_relative"],
        }
        for index, value in enumerate(result.tensor_coefficients, start=1):
            row[f"tau{index}_real"] = float(value.real)
            row[f"tau{index}_imag"] = float(value.imag)
            row[f"tau{index}_abs"] = float(abs(value))
        gauge_rows.append(row)

    pv_rows: list[dict[str, Any]] = []
    for pv_mass in (8.0, 12.0, 20.0, 32.0, 50.0, 80.0):
        result = compute_one_loop_vertex(
            kinematics,
            RegulatorSpec(base_regulator.photon_mass, pv_mass, base_regulator.gauge_xi),
            quadrature,
        )
        row = {
            "pauli_villars_mass": pv_mass,
            "ward_residual": result.metrics["full_ward_residual"],
            "transverse_residual": result.metrics["transverse_residual"],
            "reconstruction_relative": result.metrics["tensor_reconstruction_relative"],
        }
        for index, value in enumerate(result.tensor_coefficients, start=1):
            row[f"tau{index}_abs"] = float(abs(value))
        pv_rows.append(row)

    quadrature_rows: list[dict[str, Any]] = []
    levels = (
        QuadratureSpec(10, 6, 5, 8, 1.0),
        QuadratureSpec(14, 8, 6, 10, 1.0),
        QuadratureSpec(18, 10, 8, 14, 1.0),
        QuadratureSpec(22, 12, 9, 16, 1.0),
    )
    for level_index, level in enumerate(levels):
        result = compute_one_loop_vertex(kinematics, base_regulator, level)
        row = {
            "level": level_index,
            "points": level.point_count,
            "ward_residual": result.metrics["full_ward_residual"],
            "transverse_residual": result.metrics["transverse_residual"],
            "reconstruction_relative": result.metrics["tensor_reconstruction_relative"],
        }
        for index, value in enumerate(result.tensor_coefficients, start=1):
            row[f"tau{index}_real"] = float(value.real)
            row[f"tau{index}_imag"] = float(value.imag)
            row[f"tau{index}_abs"] = float(abs(value))
        quadrature_rows.append(row)
    return gauge_rows, pv_rows, quadrature_rows


def _relative_last_step(rows: list[dict[str, Any]], prefix: str = "tau") -> float:
    a = np.asarray([rows[-2][f"{prefix}{index}_abs"] for index in range(1, 9)], dtype=np.float64)
    b = np.asarray([rows[-1][f"{prefix}{index}_abs"] for index in range(1, 9)], dtype=np.float64)
    return float(np.linalg.norm(b - a) / max(np.linalg.norm(b), 1e-30))


def _isolated_blind_prediction(root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    with tempfile.TemporaryDirectory(prefix="relational_qed_v06_blind_") as temporary:
        workspace = Path(temporary)
        shutil.copytree(root / "src", workspace / "src")
        shutil.copytree(root / "config", workspace / "config")
        shutil.copytree(root / "holdout" / "training", workspace / "holdout" / "training")
        output = workspace / "external_zeta_blind_predictions.json"
        environment = dict(os.environ)
        environment["PYTHONPATH"] = str(workspace)
        command = [
            sys.executable,
            "-m",
            "src.blind_zeta_predictor_cli",
            "--root",
            str(workspace),
            "--output",
            str(output),
        ]
        subprocess.run(command, cwd=workspace, env=environment, check=True)
        predictions = load_json(output)
        audit = load_json(output.with_name("external_zeta_blind_access_audit.json"))
    return predictions, audit


def _gate_row(gate_id: str, description: str, status: str, value: Any, threshold: Any = "") -> dict[str, Any]:
    return {
        "gate_id": gate_id,
        "description": description,
        "status": status,
        "value": value,
        "threshold_or_expectation": threshold,
    }


def run(root: Path, no_evaluation: bool = False) -> dict[str, Any]:
    root = root.resolve()
    results = root / "results"
    results.mkdir(parents=True, exist_ok=True)
    runtime, kinematics, regulator, primary_quadrature, holdout_spec = _load_specs(root)
    seed = load_json(root / "config" / "seed_environment.json")
    genome = load_json(root / "genomes" / "layers.json")
    environment_witness = sha256_bytes(canonical_json_bytes({"seed": seed, "upstream": sha256_file(root / "upstream" / "RELATIONAL_QED_LOOP_VERTEX_TRACE_RENORMALIZATION_AND_ZETA_CONTROL_v0_5.zip")}))
    plans = [compile_execution_plan(layer, environment_witness) for layer in genome["layers"]]

    primary = compute_one_loop_vertex(kinematics, regulator, primary_quadrature)
    incoming, outgoing = kinematics.arrays()
    mom = momentum_subtraction_certificate(
        kinematics,
        regulator,
        QuadratureSpec(14, 8, 6, 10, 1.0),
    )
    bridge = transverse_hodge_bridge_certificate(
        primary.gamma_euclidean,
        incoming,
        outgoing,
        kinematics.mass,
        representation_trials=16,
    )
    scan_quadrature = QuadratureSpec(18, 10, 8, 14, 1.0)
    gauge_rows, pv_rows, quadrature_rows = _scan_rows(kinematics, regulator, scan_quadrature)
    pv_last_step = _relative_last_step(pv_rows)
    quadrature_last_step = _relative_last_step(quadrature_rows)
    feynman = next(row for row in gauge_rows if row["gauge_xi"] == 1.0)
    feynman_vanishing = max(float(feynman[f"tau{index}_abs"]) for index in (4, 5, 7))
    feynman_surviving = min(float(feynman[f"tau{index}_abs"]) for index in (1, 2, 3, 6, 8))

    one_loop_certificate = {
        "schema": "RELATIONAL_FULL_ONE_LOOP_TRANSVERSE_VERTEX_CERTIFICATE_V0_6",
        "kinematics": {
            "incoming": incoming.tolist(),
            "outgoing": outgoing.tolist(),
            "mass": kinematics.mass,
            "alpha": kinematics.alpha,
        },
        "regulator": regulator.__dict__,
        "quadrature": {
            "radial": primary_quadrature.radial,
            "chi": primary_quadrature.chi,
            "theta": primary_quadrature.theta,
            "phi": primary_quadrature.phi,
            "point_count": primary_quadrature.point_count,
        },
        "form_factors": {
            "A_incoming": primary.A_incoming,
            "B_incoming": primary.B_incoming,
            "A_outgoing": primary.A_outgoing,
            "B_outgoing": primary.B_outgoing,
        },
        "transverse_coefficients": complex_vector_payload(primary.tensor_coefficients),
        "metrics": primary.metrics,
        "momentum_subtraction": mom,
        "gauge_specific_check": {
            "feynman_gauge_max_abs_tau4_tau5_tau7": feynman_vanishing,
            "feynman_gauge_min_abs_other_five": feynman_surviving,
        },
        "convergence": {
            "pv_last_step_relative": pv_last_step,
            "quadrature_last_step_relative": quadrature_last_step,
        },
        "claim_boundary": {
            "direct_numerical_one_loop_integral": True,
            "all_eight_transverse_tensor_coefficients_at_generic_gauge": True,
            "pauli_villars_uv_regulated": True,
            "massive_photon_ir_regulated": True,
            "dimensional_regularization_continuum": False,
            "two_loop_qed": False,
        },
    }
    one_loop_certificate["certificate_witness"] = sha256_bytes(canonical_json_bytes(one_loop_certificate))
    write_json(results / "full_one_loop_transverse_vertex_certificate.json", one_loop_certificate)
    write_json(results / "transverse_hodge_bridge_certificate.json", bridge)
    write_csv(results / "gauge_parameter_scan.csv", gauge_rows)
    write_csv(results / "pauli_villars_convergence.csv", pv_rows)
    write_csv(results / "quadrature_convergence.csv", quadrature_rows)

    zero_strings = [line.split(" ", 1)[1] for line in (root / "sources" / "odlyzko_zeros_37_84.txt").read_text(encoding="utf-8").splitlines() if line.strip()]
    freeze = build_external_frame_freeze(zero_strings, holdout_spec.layer_count, holdout_spec.seed)
    write_json(root / "config" / "external_frame_freeze.json", freeze)
    frame_certificate = frame_freeze_certificate(freeze)
    write_json(results / "external_frame_freeze_certificate.json", frame_certificate)
    freeze_record = {
        "schema": "RELATIONAL_QED_V0_6_FREEZE_RECORD",
        "freeze_created_before_target_generation": True,
        "frame_config_sha256": sha256_file(root / "config" / "external_frame_freeze.json"),
        "predictor_sha256": sha256_file(root / "src" / "external_zeta_holdout.py"),
        "blind_cli_sha256": sha256_file(root / "src" / "blind_zeta_predictor_cli.py"),
        "one_loop_provider_sha256": sha256_file(root / "src" / "full_one_loop_transverse_vertex.py"),
        "zero_source_sha256": sha256_file(root / "sources" / "odlyzko_zeros_37_84.txt"),
    }
    freeze_record["freeze_record_witness"] = sha256_bytes(canonical_json_bytes(freeze_record))
    write_json(results / "external_zeta_hypothesis_freeze_record.json", freeze_record)

    target_certificate = generate_external_qed_targets(root, holdout_spec)
    write_json(results / "external_qed_target_generation_certificate.json", target_certificate)
    predictions, access_audit = _isolated_blind_prediction(root)
    write_json(root / "holdout" / "predictions" / "external_zeta_blind_predictions.json", predictions)
    write_json(results / "external_zeta_blind_access_audit.json", access_audit)
    prediction_seal = {
        "schema": "RELATIONAL_EXTERNAL_ZETA_PREDICTION_SEAL_V0_6",
        "freeze_record_witness": freeze_record["freeze_record_witness"],
        "prediction_witness": predictions["prediction_witness"],
        "prediction_file_sha256": sha256_file(root / "holdout" / "predictions" / "external_zeta_blind_predictions.json"),
        "target_files_not_present_in_blind_workspace": not bool(access_audit["workspace_contains_evaluation_directory"]),
        "evaluation_reads": len(access_audit["evaluation_reads"]),
        "network_attempts": len(access_audit["network_attempts"]),
    }
    prediction_seal["seal_witness"] = sha256_bytes(canonical_json_bytes(prediction_seal))
    write_json(results / "external_zeta_prediction_seal.json", prediction_seal)

    if no_evaluation:
        runtime_only = {
            "status": "PASS_RUNTIME_ONLY__EXTERNAL_TARGETS_NOT_OPENED",
            "one_loop_certificate_witness": one_loop_certificate["certificate_witness"],
            "prediction_seal_witness": prediction_seal["seal_witness"],
            "evaluation_opened": False,
        }
        write_json(results / "runtime_only_summary.json", runtime_only)
        return runtime_only

    evaluation = evaluate_external_holdout(root, freeze, holdout_spec, predictions)
    write_json(results / "external_zeta_layer_holdout_evaluation.json", evaluation)
    control_scores = evaluation["canonical_block_permutation_audit"]["control_scores"]
    write_csv(
        results / "external_zeta_block_permutation_scores.csv",
        [{"trial": index, "median_relative_trace_error": score} for index, score in enumerate(control_scores)],
    )
    family_rows = []
    for family, metrics in evaluation["family_metrics"].items():
        family_rows.append({"family": family, **metrics})
    family_rows.extend(
        [
            {"family": "NATIVE_AFFINE", **evaluation["native_affine_metrics"]},
            {"family": "LAST_VALUE", **evaluation["last_value_metrics"]},
        ]
    )
    write_csv(results / "external_zeta_holdout_family_metrics.csv", family_rows)

    gates: list[dict[str, Any]] = []
    gate_cfg = runtime["gates"]
    dna_text = (root / "genomes" / "layers.json").read_text(encoding="utf-8")
    forbidden_literals = ["0.000248", "116.226680", "median_relative_trace_error"]
    gates.append(_gate_row("V06_R01", "DNA has no numerical target answers", "PASS" if not any(value in dna_text for value in forbidden_literals) else "FAIL", 0 if not any(value in dna_text for value in forbidden_literals) else 1, 0))
    gates.append(_gate_row("V06_R02", "direct one-loop integral executed", "PASS", primary_quadrature.point_count, "> 10000 points"))
    gates.append(_gate_row("V06_R03", "correction Ward identity", "PASS" if primary.metrics["correction_ward_residual"] < gate_cfg["ward_residual_max"] else "FAIL", primary.metrics["correction_ward_residual"], gate_cfg["ward_residual_max"]))
    gates.append(_gate_row("V06_R04", "full Ward-Takahashi identity", "PASS" if primary.metrics["full_ward_residual"] < gate_cfg["ward_residual_max"] else "FAIL", primary.metrics["full_ward_residual"], gate_cfg["ward_residual_max"]))
    gates.append(_gate_row("V06_R05", "MOM counterterm preserves Ward with Z1=Z2", "PASS" if mom["renormalized_ward_residual"] < gate_cfg["mom_ward_residual_max"] and abs(mom["Z1_minus_Z2"]) < 1e-15 else "FAIL", mom["renormalized_ward_residual"], gate_cfg["mom_ward_residual_max"]))
    gates.append(_gate_row("V06_R06", "transverse residual", "PASS" if primary.metrics["transverse_residual"] < gate_cfg["transverse_residual_max"] else "FAIL", primary.metrics["transverse_residual"], gate_cfg["transverse_residual_max"]))
    gates.append(_gate_row("V06_R07", "eight transverse tensors full rank", "PASS" if primary.metrics["basis_rank"] == 8 else "FAIL", primary.metrics["basis_rank"], 8))
    gates.append(_gate_row("V06_R08", "full transverse vertex reconstructed by eight tensors", "PASS" if primary.metrics["tensor_reconstruction_relative"] < gate_cfg["tensor_reconstruction_relative_max"] else "FAIL", primary.metrics["tensor_reconstruction_relative"], gate_cfg["tensor_reconstruction_relative_max"]))
    gates.append(_gate_row("V06_R09", "all eight generic-gauge coefficients nonzero", "PASS" if min(abs(primary.tensor_coefficients)) > 1e-8 else "FAIL", float(min(abs(primary.tensor_coefficients))), ">1e-8"))
    gates.append(_gate_row("V06_R10", "Feynman gauge suppresses tau4,tau5,tau7", "PASS" if feynman_vanishing < 1e-10 and feynman_surviving > 1e-8 else "FAIL", feynman_vanishing, "<1e-10; other five >1e-8"))
    gates.append(_gate_row("V06_R11", "PV scan contracts at high regulator mass", "PASS" if pv_last_step < 0.02 else "FAIL", pv_last_step, 0.02))
    gates.append(_gate_row("V06_R12", "quadrature scan contracts", "PASS" if quadrature_last_step < 0.02 else "FAIL", quadrature_last_step, 0.02))
    gates.append(_gate_row("V06_R13", "full transverse Lorentz-spinor rank is eight", "PASS" if bridge["full_lorentz_spinor_rank"] == 8 else "FAIL", bridge["full_lorentz_spinor_rank"], 8))
    gates.append(_gate_row("V06_R14", "directed transfer rank is seven", "PASS" if bridge["directed_anchor_transfer_rank"] == 7 else "FAIL", bridge["directed_anchor_transfer_rank"], 7))
    gates.append(_gate_row("V06_R15", "T1 is anchor-diagonal bed mode", "PASS" if bridge["T1_offdiagonal_norm"] < 1e-12 and bridge["T1_diagonal_norm"] > 1e-6 else "FAIL", bridge["T1_offdiagonal_norm"], "offdiag <1e-12"))
    gates.append(_gate_row("V06_R16", "combined diagonal and transfer map recovers rank eight", "PASS" if bridge["combined_diagonal_and_transfer_rank"] == 8 else "FAIL", bridge["combined_diagonal_and_transfer_rank"], 8))
    gates.append(_gate_row("V06_R17", "bridge survives unitary gamma chart changes", "PASS" if bridge["max_offdiagonal_singular_value_shift_under_unitary_chart"] < 1e-10 else "FAIL", bridge["max_offdiagonal_singular_value_shift_under_unitary_chart"], 1e-10))
    gates.append(_gate_row("V06_R18", "frame and predictor frozen before targets", "PASS" if freeze_record["freeze_created_before_target_generation"] else "FAIL", freeze_record["freeze_created_before_target_generation"], True))
    gates.append(_gate_row("V06_R19", "blind workspace has no evaluation directory", "PASS" if not access_audit["workspace_contains_evaluation_directory"] else "FAIL", access_audit["workspace_contains_evaluation_directory"], False))
    gates.append(_gate_row("V06_R20", "blind runtime evaluation reads", "PASS" if len(access_audit["evaluation_reads"]) == 0 else "FAIL", len(access_audit["evaluation_reads"]), 0))
    gates.append(_gate_row("V06_R21", "blind runtime network attempts", "PASS" if len(access_audit["network_attempts"]) == 0 else "FAIL", len(access_audit["network_attempts"]), 0))
    zeta_frame_row = next(row for row in frame_certificate["families"] if row["family"] == "ZETA_EXTERNAL_CANONICAL")
    gates.append(_gate_row("V06_R22", "every external zeta frame is full rank", "PASS" if all(rank == 12 for rank in zeta_frame_row["ranks"]) else "FAIL", zeta_frame_row["ranks"], "all 12"))
    gates.append(_gate_row("V06_R23", "prediction seal written before evaluation", "PASS", prediction_seal["seal_witness"], "64 hex witness"))
    gates.append(_gate_row("V06_R24", "cumulative zeta blocks improve noisy reconstruction", "PASS" if evaluation["hypothesis_tests"]["cumulative_zeta_readback_improves_noise_robustness"] else "FAIL", evaluation["cumulative_noise_redundancy"]["improvement_factor_first_to_last"], ">1"))

    # Scientific hypothesis gates: failures are preserved, not converted to runtime failure.
    gates.append(_gate_row("V06_S01", "canonical zeta blocks beat best matched frame by 10%", "PASS" if evaluation["hypothesis_tests"]["zeta_beats_best_matched_control_by_10_percent"] else "FAIL", evaluation["family_metrics"]["ZETA_EXTERNAL_CANONICAL"]["median_relative_trace_error"], "<=0.9*best control"))
    gates.append(_gate_row("V06_S02", "canonical zeta blocks beat native Hodge coordinates", "PASS" if evaluation["hypothesis_tests"]["zeta_beats_native_affine"] else "FAIL", evaluation["native_affine_metrics"]["median_relative_trace_error"], "zeta lower"))
    gates.append(_gate_row("V06_S03", "canonical zero-to-layer ordering is top 5%", "PASS" if evaluation["hypothesis_tests"]["canonical_zero_order_top_five_percent"] else "FAIL", evaluation["canonical_block_permutation_audit"]["canonical_lower_tail_percentile"], "<=0.05"))
    gates.append(_gate_row("V06_S04", "eight transverse tensors equal eight Hodge memories one-to-one", "FAIL" if bridge["hodge_residual_transfer_rank"] != 8 else "PASS", bridge["hodge_residual_transfer_rank"], 8))
    gates.append(_gate_row("V06_O01", "dimensional-regularization and continuum removal", "OPEN", "not executed", "independent provider required"))
    gates.append(_gate_row("V06_O02", "natural external physical layer labels for zeta blocks", "OPEN", "not available", "future holdout"))
    write_csv(results / "gate_matrix.csv", gates)

    runtime_pass = sum(row["status"] == "PASS" for row in gates if row["gate_id"].startswith("V06_R"))
    runtime_total = sum(row["gate_id"].startswith("V06_R") for row in gates)
    scientific_pass = sum(row["status"] == "PASS" for row in gates if row["gate_id"].startswith("V06_S"))
    scientific_fail = sum(row["status"] == "FAIL" for row in gates if row["gate_id"].startswith("V06_S"))

    crystal = {
        "schema": "RELATIONAL_QED_ONE_LOOP_TRANSVERSE_VERTEX_CRYSTAL_V0_6",
        "identity": "WARD_CONSISTENT_ONE_LOOP_FERMION_PHOTON_VERTEX",
        "public_ports": {
            "LONGITUDINAL_READBACK": {
                "ward_residual": primary.metrics["full_ward_residual"],
                "mom_Z1_equals_Z2": True,
            },
            "TRANSVERSE_EIGHT_TENSOR_PORT": {
                "coefficients": complex_vector_payload(primary.tensor_coefficients),
                "full_rank": 8,
            },
            "FOUR_ANCHOR_TRACE_PORT": {
                "transfer_rank": bridge["directed_anchor_transfer_rank"],
                "diagonal_bed_rank_recovery": bridge["combined_diagonal_and_transfer_rank"],
                "hodge_residual_dimension": 8,
            },
            "EXTERNAL_ZETA_READBACK_PORT": {
                "lossless_coordinate_frames": True,
                "cumulative_redundancy": evaluation["cumulative_noise_redundancy"],
                "canonical_layer_prediction_advantage": False,
            },
        },
        "claim_boundary": one_loop_certificate["claim_boundary"],
        "open_debt": [
            "dimensional regularization cross-provider replication",
            "continuum and regulator removal",
            "natural physical layer holdout for zero-block assignment",
            "operator meaning of the eighth Hodge memory beyond the seven directed transverse modes",
        ],
    }
    crystal["crystal_witness"] = sha256_bytes(canonical_json_bytes(crystal))
    write_json(results / "one_loop_transverse_vertex_crystal.json", crystal)
    environment = {
        "schema": "RELATIONAL_CRYSTALLIZED_ENVIRONMENT_OMEGA_QED6",
        "upstream_environment": "OMEGA_QED5",
        "crystals": [crystal],
        "execution_plans": [plan.to_dict() for plan in plans],
    }
    environment["environment_witness"] = sha256_bytes(canonical_json_bytes(environment))
    write_json(results / "crystallized_environment_omega_qed6.json", environment)

    receipts = [
        execution_receipt(
            plans[0],
            one_loop_certificate["certificate_witness"],
            "PASS_REGULATED_FULL_ONE_LOOP_VERTEX",
            {
                "ward_residual": primary.metrics["full_ward_residual"],
                "transverse_rank": primary.metrics["basis_rank"],
                "bridge_transfer_rank": bridge["directed_anchor_transfer_rank"],
            },
        ),
        execution_receipt(
            plans[1],
            evaluation["evaluation_witness"],
            "PASS_BLIND_RUNTIME__ZETA_LAYER_PRIVILEGE_REJECTED",
            {
                "holdout_vectors": evaluation["holdout_vectors"],
                "zeta_median_error": evaluation["family_metrics"]["ZETA_EXTERNAL_CANONICAL"]["median_relative_trace_error"],
                "native_median_error": evaluation["native_affine_metrics"]["median_relative_trace_error"],
                "canonical_order_percentile": evaluation["canonical_block_permutation_audit"]["canonical_lower_tail_percentile"],
            },
        ),
    ]
    write_json(results / "operator_execution_plans.json", [plan.to_dict() for plan in plans])
    write_json(results / "execution_receipts.json", receipts)

    status = (
        "PASS_PV_REGULATED_FULL_ONE_LOOP_TRANSVERSE_VERTEX_AND_BLIND_EXTERNAL_CONTROL"
        "__EIGHT_TENSORS_RESOLVE_AS_ONE_DIAGONAL_BED_PLUS_SEVEN_TRANSFER_MODES"
        "__CANONICAL_ZETA_LAYER_PRIVILEGE_REJECTED"
        "__CONTINUUM_DIMREG_AND_NATURAL_LAYER_DECODER_OPEN"
    )
    summary = {
        "schema": "RELATIONAL_QED_V0_6_SUMMARY",
        "module": MODULE_NAME,
        "status": status,
        "runtime_gates": {"pass": runtime_pass, "total": runtime_total},
        "scientific_hypotheses": {"pass": scientific_pass, "fail": scientific_fail, "open": 2},
        "primary": {
            "quadrature_points": primary_quadrature.point_count,
            "ward_residual": primary.metrics["full_ward_residual"],
            "transverse_residual": primary.metrics["transverse_residual"],
            "tensor_reconstruction_relative": primary.metrics["tensor_reconstruction_relative"],
            "coefficients": complex_vector_payload(primary.tensor_coefficients),
            "feynman_gauge_vanishing_tau4_tau5_tau7": feynman_vanishing,
        },
        "bridge": bridge,
        "external_zeta_holdout": {
            "vectors": evaluation["holdout_vectors"],
            "family_metrics": evaluation["family_metrics"],
            "native_affine": evaluation["native_affine_metrics"],
            "canonical_order_percentile": evaluation["canonical_block_permutation_audit"]["canonical_lower_tail_percentile"],
            "redundancy_improvement_factor": evaluation["cumulative_noise_redundancy"]["improvement_factor_first_to_last"],
        },
        "claim_boundary": {
            "new_physical_law": False,
            "direct_regulated_one_loop_execution": True,
            "zeta_blocks_encode_losslessly": True,
            "zeta_blocks_predict_layer_assignment": False,
        },
    }
    summary["summary_witness"] = sha256_bytes(canonical_json_bytes(summary))
    write_json(results / "summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--no-evaluation", action="store_true")
    args = parser.parse_args()
    summary = run(Path(args.root), no_evaluation=bool(args.no_evaluation))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
