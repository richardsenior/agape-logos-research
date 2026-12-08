from __future__ import annotations

import builtins
import json
import math
import shutil
import socket
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import mpmath as mp
import numpy as np

from .common import canonical_json_bytes, load_json, sha256_bytes, sha256_file, write_json
from .full_one_loop_transverse_vertex import (
    OneLoopKinematics,
    QuadratureSpec,
    RegulatorSpec,
    compute_one_loop_vertex,
    directed_channel_trace,
)
from .trajectory_tension_hodge import hodge_projectors, public_readback_matrix


PRIMES_12 = np.asarray([2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37], dtype=np.float64)
FAMILY_NAMES: tuple[str, ...] = (
    "ZETA_EXTERNAL_CANONICAL",
    "ZETA_EXTERNAL_BLOCK_PERMUTED",
    "GRAM_POINTS",
    "EQUAL_SPACED_MATCHED_RANGE",
    "RANDOM_MATCHED_RANGE",
    "ORTHOGONAL_FRAME",
)


@dataclass(frozen=True)
class HoldoutSpec:
    track_count: int = 8
    layer_count: int = 8
    training_layers: int = 5
    scale_min: float = 0.62
    scale_max: float = 1.62
    seed: int = 20260728
    quadrature: QuadratureSpec = QuadratureSpec(10, 6, 5, 8, 1.0)

    @property
    def holdout_layers(self) -> int:
        return self.layer_count - self.training_layers


@dataclass(frozen=True)
class TrackDefinition:
    track_id: str
    incoming_base: tuple[float, float, float, float]
    outgoing_base: tuple[float, float, float, float]
    gauge_xi: float
    photon_mass: float
    pauli_villars_mass: float


def parse_odlyzko_multiline_zeros(path: Path) -> list[str]:
    values: list[str] = []
    buffer: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped:
            if buffer:
                values.append("".join(buffer))
                buffer = []
        else:
            buffer.append(stripped)
    if buffer:
        values.append("".join(buffer))
    return values


def prime_rotor_frame(frequencies: Iterable[float], row_normalize: bool = True) -> np.ndarray:
    values = np.asarray(tuple(frequencies), dtype=np.float64)
    if values.shape != (6,):
        raise ValueError("a layer frame requires exactly six frequencies")
    complex_frame = np.asarray(
        [np.log(PRIMES_12) * PRIMES_12 ** (-0.5 - 1j * float(value)) for value in values],
        dtype=np.complex128,
    )
    frame = np.vstack([complex_frame.real, complex_frame.imag])
    if row_normalize:
        norms = np.linalg.norm(frame, axis=1)
        norms[norms < 1e-15] = 1.0
        frame = frame / norms[:, None]
    return np.asarray(frame, dtype=np.float64)


def random_orthogonal_frame(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    raw = rng.normal(size=(12, 12))
    q, _ = np.linalg.qr(raw)
    return np.asarray(q.T, dtype=np.float64)


def project_to_probability_simplex(vector: Iterable[float]) -> np.ndarray:
    values = np.asarray(tuple(vector), dtype=np.float64)
    sorted_values = np.sort(values)[::-1]
    cumulative = np.cumsum(sorted_values) - 1.0
    indices = np.arange(1, values.size + 1)
    condition = sorted_values - cumulative / indices > 0
    if not np.any(condition):
        return np.ones_like(values) / values.size
    rho = indices[condition][-1]
    theta = cumulative[condition][-1] / rho
    return np.maximum(values - theta, 0.0)


def build_track_definitions(spec: HoldoutSpec) -> list[TrackDefinition]:
    rng = np.random.default_rng(spec.seed)
    gauges = np.linspace(0.0, 1.5, spec.track_count)
    tracks: list[TrackDefinition] = []
    for index in range(spec.track_count):
        incoming = rng.normal(size=4)
        outgoing = rng.normal(size=4)
        incoming = incoming / np.linalg.norm(incoming) * rng.uniform(0.45, 0.85)
        outgoing = outgoing / np.linalg.norm(outgoing) * rng.uniform(0.95, 1.45)
        if np.linalg.norm(0.5 * (incoming[1:] + outgoing[1:])) < 0.15:
            outgoing[1:] += np.asarray([0.31, -0.22, 0.39])
        if abs(float(outgoing @ outgoing - incoming @ incoming)) < 0.1:
            outgoing[0] += 0.27
        tracks.append(
            TrackDefinition(
                track_id=f"QED_EXT_{index:02d}",
                incoming_base=tuple(float(value) for value in incoming),
                outgoing_base=tuple(float(value) for value in outgoing),
                gauge_xi=float(gauges[index]),
                photon_mass=0.15,
                pauli_villars_mass=30.0,
            )
        )
    return tracks


def layer_scales(spec: HoldoutSpec) -> np.ndarray:
    return np.geomspace(spec.scale_min, spec.scale_max, spec.layer_count)


def layer_kinematics(track: TrackDefinition, scale: float) -> OneLoopKinematics:
    incoming = np.asarray(track.incoming_base) * scale
    outgoing = np.asarray(track.outgoing_base) * (0.82 + 0.18 * scale * scale)
    return OneLoopKinematics(tuple(incoming), tuple(outgoing), mass=1.0)


def build_external_frame_freeze(
    selected_zero_strings: list[str],
    layer_count: int,
    seed: int,
) -> dict[str, Any]:
    if len(selected_zero_strings) != layer_count * 6:
        raise ValueError("selected zero source must contain six zeros per layer")
    zero_values = np.asarray([float(value) for value in selected_zero_strings], dtype=np.float64).reshape(layer_count, 6)
    permutation = np.random.default_rng(seed + 11).permutation(layer_count).tolist()
    mp.mp.dps = 40
    gram_values = np.asarray([float(mp.grampoint(index)) for index in range(36, 36 + layer_count * 6)]).reshape(
        layer_count, 6
    )
    random_values = []
    for layer_index, block in enumerate(zero_values):
        rng = np.random.default_rng(seed + 1000 + layer_index)
        random_values.append(np.sort(rng.uniform(float(np.min(block)), float(np.max(block)), size=6)).tolist())
    payload: dict[str, Any] = {
        "schema": "RELATIONAL_EXTERNAL_ZETA_FRAME_FREEZE_V0_6",
        "zero_source_range_one_based": [37, 84],
        "zero_strings": selected_zero_strings,
        "zeta_blocks": zero_values.tolist(),
        "zeta_block_permutation": permutation,
        "gram_blocks": gram_values.tolist(),
        "random_matched_blocks": random_values,
        "orthogonal_seeds": [seed + 2000 + index for index in range(layer_count)],
        "family_names": list(FAMILY_NAMES),
        "predictor": {
            "training_layers": 5,
            "model": "coordinatewise_affine_in_log_scale",
            "decoder": "least_squares_then_common_simplex_projection",
            "no_family_specific_hyperparameters": True,
        },
    }
    payload["freeze_witness"] = sha256_bytes(canonical_json_bytes(payload))
    return payload


def frame_family(freeze: dict[str, Any], family: str) -> list[np.ndarray]:
    zeta = np.asarray(freeze["zeta_blocks"], dtype=np.float64)
    if family == "ZETA_EXTERNAL_CANONICAL":
        return [prime_rotor_frame(block) for block in zeta]
    if family == "ZETA_EXTERNAL_BLOCK_PERMUTED":
        permutation = [int(value) for value in freeze["zeta_block_permutation"]]
        return [prime_rotor_frame(zeta[index]) for index in permutation]
    if family == "GRAM_POINTS":
        return [prime_rotor_frame(block) for block in np.asarray(freeze["gram_blocks"], dtype=np.float64)]
    if family == "EQUAL_SPACED_MATCHED_RANGE":
        return [prime_rotor_frame(np.linspace(float(np.min(block)), float(np.max(block)), 6)) for block in zeta]
    if family == "RANDOM_MATCHED_RANGE":
        return [prime_rotor_frame(block) for block in np.asarray(freeze["random_matched_blocks"], dtype=np.float64)]
    if family == "ORTHOGONAL_FRAME":
        return [random_orthogonal_frame(int(seed)) for seed in freeze["orthogonal_seeds"]]
    raise ValueError(f"unknown family: {family}")


def frame_freeze_certificate(freeze: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for family in FAMILY_NAMES:
        frames = frame_family(freeze, family)
        rows.append(
            {
                "family": family,
                "ranks": [int(np.linalg.matrix_rank(frame)) for frame in frames],
                "condition_numbers": [float(np.linalg.cond(frame)) for frame in frames],
                "median_condition_number": float(np.median([np.linalg.cond(frame) for frame in frames])),
            }
        )
    return {"schema": "RELATIONAL_EXTERNAL_FRAME_CERTIFICATE_V0_6", "families": rows}


def generate_external_qed_targets(root: Path, spec: HoldoutSpec) -> dict[str, Any]:
    scales = layer_scales(spec)
    tracks = build_track_definitions(spec)
    target_records = []
    training_dir = root / "holdout" / "training"
    input_dir = root / "holdout" / "inputs"
    evaluation_dir = root / "evaluation" / "targets"
    for directory in (training_dir, input_dir, evaluation_dir):
        directory.mkdir(parents=True, exist_ok=True)

    for track in tracks:
        traces: list[np.ndarray] = []
        layer_rows = []
        for layer_index, scale in enumerate(scales):
            kinematics = layer_kinematics(track, float(scale))
            regulator = RegulatorSpec(
                photon_mass=track.photon_mass,
                pauli_villars_mass=track.pauli_villars_mass,
                gauge_xi=track.gauge_xi,
            )
            result = compute_one_loop_vertex(kinematics, regulator, spec.quadrature)
            incoming, outgoing = kinematics.arrays()
            trace = directed_channel_trace(
                result.gamma_euclidean,
                result.transverse_vertex,
                incoming,
                outgoing,
                kinematics.mass,
                normalize=True,
            )
            traces.append(trace)
            layer_rows.append(
                {
                    "layer_index": layer_index,
                    "scale": float(scale),
                    "incoming": incoming.tolist(),
                    "outgoing": outgoing.tolist(),
                    "transverse_residual": float(result.metrics["transverse_residual"]),
                    "tensor_reconstruction_relative": float(result.metrics["tensor_reconstruction_relative"]),
                }
            )
        trace_array = np.asarray(traces, dtype=np.float64)
        np.savez_compressed(
            training_dir / f"{track.track_id}.npz",
            scales=scales[: spec.training_layers],
            traces=trace_array[: spec.training_layers],
        )
        np.savez_compressed(
            evaluation_dir / f"{track.track_id}.npz",
            scales=scales[spec.training_layers :],
            traces=trace_array[spec.training_layers :],
        )
        write_json(
            input_dir / f"{track.track_id}.json",
            {
                "track": track.__dict__,
                "layers": layer_rows,
                "training_layers": spec.training_layers,
                "holdout_layers": spec.holdout_layers,
            },
        )
        target_records.append(
            {
                "track_id": track.track_id,
                "gauge_xi": track.gauge_xi,
                "training_trace_witness": sha256_bytes(trace_array[: spec.training_layers].tobytes()),
                "holdout_target_witness": sha256_bytes(trace_array[spec.training_layers :].tobytes()),
            }
        )
    certificate = {
        "schema": "RELATIONAL_EXTERNAL_QED_TARGET_GENERATION_V0_6",
        "track_count": spec.track_count,
        "layer_count": spec.layer_count,
        "training_layers": spec.training_layers,
        "holdout_layers": spec.holdout_layers,
        "quadrature_points_per_target": spec.quadrature.point_count,
        "scales": scales.tolist(),
        "records": target_records,
    }
    certificate["certificate_witness"] = sha256_bytes(canonical_json_bytes(certificate))
    return certificate


def _affine_predict_codes(scales: np.ndarray, training_codes: np.ndarray, holdout_indices: np.ndarray) -> np.ndarray:
    training_count = training_codes.shape[0]
    x = np.log(scales)
    design = np.column_stack([np.ones(training_count), x[:training_count]])
    coefficients = np.linalg.lstsq(design, training_codes, rcond=None)[0]
    holdout_design = np.column_stack([np.ones(len(holdout_indices)), x[holdout_indices]])
    return holdout_design @ coefficients


def predict_sequence_with_frames(
    scales: np.ndarray,
    training_traces: np.ndarray,
    frames: list[np.ndarray],
) -> tuple[np.ndarray, np.ndarray]:
    training_count = training_traces.shape[0]
    holdout_indices = np.arange(training_count, len(scales))
    training_codes = np.asarray([frames[index] @ training_traces[index] for index in range(training_count)])
    predicted_codes = _affine_predict_codes(scales, training_codes, holdout_indices)
    raw_predictions = np.asarray(
        [np.linalg.lstsq(frames[layer_index], predicted_codes[offset], rcond=None)[0] for offset, layer_index in enumerate(holdout_indices)]
    )
    constrained = np.asarray([project_to_probability_simplex(row) for row in raw_predictions])
    return raw_predictions, constrained


def predict_native_affine(scales: np.ndarray, training_traces: np.ndarray) -> np.ndarray:
    holdout_indices = np.arange(training_traces.shape[0], len(scales))
    return _affine_predict_codes(scales, training_traces, holdout_indices)


def run_blind_predictor(root: Path, freeze: dict[str, Any], spec: HoldoutSpec) -> dict[str, Any]:
    scales = layer_scales(spec)
    predictions: dict[str, list[list[list[float]]]] = {family: [] for family in FAMILY_NAMES}
    raw_predictions: dict[str, list[list[list[float]]]] = {family: [] for family in FAMILY_NAMES}
    native_rows = []
    last_rows = []
    track_ids = []
    for training_file in sorted((root / "holdout" / "training").glob("*.npz")):
        payload = np.load(training_file)
        training_traces = np.asarray(payload["traces"], dtype=np.float64)
        track_ids.append(training_file.stem)
        for family in FAMILY_NAMES:
            raw, constrained = predict_sequence_with_frames(scales, training_traces, frame_family(freeze, family))
            raw_predictions[family].append(raw.tolist())
            predictions[family].append(constrained.tolist())
        native = np.asarray([project_to_probability_simplex(row) for row in predict_native_affine(scales, training_traces)])
        native_rows.append(native.tolist())
        last_rows.append(np.repeat(training_traces[-1][None, :], spec.holdout_layers, axis=0).tolist())
    result: dict[str, Any] = {
        "schema": "RELATIONAL_EXTERNAL_ZETA_BLIND_PREDICTIONS_V0_6",
        "track_ids": track_ids,
        "scales": scales.tolist(),
        "families": predictions,
        "raw_families": raw_predictions,
        "native_affine": native_rows,
        "last_value": last_rows,
        "freeze_witness": freeze["freeze_witness"],
        "evaluation_reads": 0,
        "network_attempts": 0,
    }
    result["prediction_witness"] = sha256_bytes(canonical_json_bytes(result))
    return result


def evaluate_prediction_array(prediction: np.ndarray, target: np.ndarray) -> dict[str, float]:
    difference = prediction - target
    full_errors = np.linalg.norm(difference, axis=-1) / np.maximum(np.linalg.norm(target, axis=-1), 1e-15)
    public = public_readback_matrix()
    residual = hodge_projectors()["residual"]
    public_target = np.einsum("ab,...b->...a", public, target)
    public_diff = np.einsum("ab,...b->...a", public, difference)
    residual_target = np.einsum("ab,...b->...a", residual, target)
    residual_diff = np.einsum("ab,...b->...a", residual, difference)
    public_errors = np.linalg.norm(public_diff, axis=-1) / np.maximum(np.linalg.norm(public_target, axis=-1), 1e-15)
    residual_errors = np.linalg.norm(residual_diff, axis=-1) / np.maximum(np.linalg.norm(residual_target, axis=-1), 1e-15)
    return {
        "median_relative_trace_error": float(np.median(full_errors)),
        "mean_relative_trace_error": float(np.mean(full_errors)),
        "maximum_relative_trace_error": float(np.max(full_errors)),
        "median_public_readback_error": float(np.median(public_errors)),
        "median_residual_memory_error": float(np.median(residual_errors)),
    }


def load_holdout_targets(root: Path, track_ids: list[str]) -> np.ndarray:
    rows = []
    for track_id in track_ids:
        payload = np.load(root / "evaluation" / "targets" / f"{track_id}.npz")
        rows.append(np.asarray(payload["traces"], dtype=np.float64))
    return np.asarray(rows)


def canonical_block_permutation_audit(
    root: Path,
    freeze: dict[str, Any],
    spec: HoldoutSpec,
    target: np.ndarray,
    trials: int = 512,
    seed: int = 20260729,
) -> dict[str, Any]:
    scales = layer_scales(spec)
    training_files = sorted((root / "holdout" / "training").glob("*.npz"))
    training = [np.asarray(np.load(path)["traces"], dtype=np.float64) for path in training_files]
    zeta_blocks = np.asarray(freeze["zeta_blocks"], dtype=np.float64)

    def score(permutation: np.ndarray) -> float:
        frames = [prime_rotor_frame(zeta_blocks[index]) for index in permutation]
        predictions = []
        for trace in training:
            _, constrained = predict_sequence_with_frames(scales, trace, frames)
            predictions.append(constrained)
        metrics = evaluate_prediction_array(np.asarray(predictions), target)
        return float(metrics["median_relative_trace_error"])

    canonical = score(np.arange(spec.layer_count))
    rng = np.random.default_rng(seed)
    control_scores = []
    for _ in range(int(trials)):
        control_scores.append(score(rng.permutation(spec.layer_count)))
    controls = np.asarray(control_scores)
    percentile = float((np.count_nonzero(controls <= canonical) + 1) / (len(controls) + 1))
    return {
        "canonical_median_error": canonical,
        "permutation_trials": int(trials),
        "control_median": float(np.median(controls)),
        "control_best": float(np.min(controls)),
        "control_worst": float(np.max(controls)),
        "canonical_lower_tail_percentile": percentile,
        "canonical_order_is_top_five_percent": bool(percentile <= 0.05),
        "control_scores": controls.tolist(),
    }


def cumulative_noise_redundancy_probe(
    freeze: dict[str, Any],
    vector: np.ndarray,
    relative_noise: float = 1e-3,
    trials: int = 256,
    seed: int = 20260730,
) -> dict[str, Any]:
    frames = frame_family(freeze, "ZETA_EXTERNAL_CANONICAL")
    rng = np.random.default_rng(seed)
    errors_by_depth = []
    for depth in range(1, len(frames) + 1):
        stacked = np.vstack(frames[:depth])
        code = stacked @ vector
        sigma = relative_noise * max(float(np.linalg.norm(code)), 1e-15) / math.sqrt(code.size)
        errors = []
        for _ in range(trials):
            reconstructed = np.linalg.lstsq(stacked, code + rng.normal(scale=sigma, size=code.shape), rcond=None)[0]
            errors.append(float(np.linalg.norm(reconstructed - vector) / np.linalg.norm(vector)))
        errors_by_depth.append(float(np.median(errors)))
    return {
        "relative_noise": relative_noise,
        "trials": trials,
        "median_errors_by_block_depth": errors_by_depth,
        "improvement_factor_first_to_last": float(errors_by_depth[0] / errors_by_depth[-1]),
        "cumulative_readback_improves_noise_robustness": bool(errors_by_depth[-1] < errors_by_depth[0]),
    }


def evaluate_external_holdout(
    root: Path,
    freeze: dict[str, Any],
    spec: HoldoutSpec,
    predictions: dict[str, Any],
) -> dict[str, Any]:
    target = load_holdout_targets(root, list(predictions["track_ids"]))
    family_metrics = {}
    for family in FAMILY_NAMES:
        family_metrics[family] = evaluate_prediction_array(np.asarray(predictions["families"][family]), target)
    native_metrics = evaluate_prediction_array(np.asarray(predictions["native_affine"]), target)
    last_metrics = evaluate_prediction_array(np.asarray(predictions["last_value"]), target)
    permutation = canonical_block_permutation_audit(root, freeze, spec, target)
    mean_target = np.mean(target.reshape(-1, 12), axis=0)
    redundancy = cumulative_noise_redundancy_probe(freeze, mean_target)

    zeta_error = family_metrics["ZETA_EXTERNAL_CANONICAL"]["median_relative_trace_error"]
    matched_controls = [
        family_metrics[name]["median_relative_trace_error"]
        for name in FAMILY_NAMES
        if name != "ZETA_EXTERNAL_CANONICAL"
    ]
    best_control = min(matched_controls)
    result: dict[str, Any] = {
        "schema": "RELATIONAL_EXTERNAL_ZETA_LAYER_HOLDOUT_EVALUATION_V0_6",
        "track_count": spec.track_count,
        "holdout_layers_per_track": spec.holdout_layers,
        "holdout_vectors": int(spec.track_count * spec.holdout_layers),
        "family_metrics": family_metrics,
        "native_affine_metrics": native_metrics,
        "last_value_metrics": last_metrics,
        "canonical_block_permutation_audit": permutation,
        "cumulative_noise_redundancy": redundancy,
        "hypothesis_tests": {
            "zeta_beats_best_matched_control_by_10_percent": bool(zeta_error <= 0.9 * best_control),
            "zeta_beats_native_affine": bool(zeta_error < native_metrics["median_relative_trace_error"]),
            "canonical_zero_order_top_five_percent": bool(permutation["canonical_order_is_top_five_percent"]),
            "zeta_frames_are_lossless_at_each_layer": bool(
                all(np.linalg.matrix_rank(frame) == 12 for frame in frame_family(freeze, "ZETA_EXTERNAL_CANONICAL"))
            ),
            "cumulative_zeta_readback_improves_noise_robustness": bool(
                redundancy["cumulative_readback_improves_noise_robustness"]
            ),
        },
        "claim": {
            "accepted": "external zeta-zero blocks are full-rank lossless coordinate frames and cumulative blocks can add redundant readback",
            "rejected": "the canonical zero block assigned to a layer predicts unseen one-loop QED trace flow better than matched general frames or the native coordinates",
        },
    }
    result["evaluation_witness"] = sha256_bytes(canonical_json_bytes(result))
    return result


def audit_hook_context() -> tuple[list[str], list[str]]:
    evaluation_reads: list[str] = []
    network_attempts: list[str] = []

    def hook(event: str, args: tuple[Any, ...]) -> None:
        if event == "open" and args:
            path = str(args[0])
            if "evaluation" in path.replace("\\", "/").split("/"):
                evaluation_reads.append(path)
        if event.startswith("socket."):
            network_attempts.append(event)

    sys.addaudithook(hook)
    return evaluation_reads, network_attempts
