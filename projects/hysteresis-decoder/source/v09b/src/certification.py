#!/usr/bin/env python3
"""Causal and physical certification for trajectory-only DNA forecasts."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Mapping, Sequence

import numpy as np

from .cycle_analysis import output_descriptor
from .continuous_dna_model import CycleGeometry, ForecastResult
from .io_utils import normalized_nrmse
from .trajectory_dna import compile_trajectory_dna, port_cosine, trajectory_edit_fraction


@dataclass(frozen=True, slots=True)
class CertificationThresholds:
    median_nrmse_3s: float = 0.18
    p90_nrmse_3s: float = 0.34
    median_energy_relative_error: float = 0.22
    median_port_cosine: float = 0.93
    median_trajectory_dna_edit: float = 0.25
    history_improvement_fraction: float = 0.25
    finite_prediction_fraction: float = 1.0
    uncertainty_coverage_2sigma: float = 0.80


HORIZONS = (0.5, 1.0, 2.0, 3.0)


def _relative_energy_error(predicted: float, reference: float) -> float:
    return float(abs(predicted - reference) / (abs(reference) + 0.05))


def evaluate_forecast(
    forecast: ForecastResult,
    *,
    time: np.ndarray,
    input_signal: np.ndarray,
    true_output: np.ndarray,
    geometries: Sequence[CycleGeometry],
) -> dict[str, Any]:
    del geometries  # kept in the ABI for compatibility and future structural checks
    indices = forecast.sample_indices
    truth = np.asarray(true_output[indices], dtype=float)
    prediction = np.asarray(forecast.prediction, dtype=float)
    dt = float(np.median(np.diff(time)))
    row: dict[str, Any] = {
        "sample_index": int(forecast.sample_index),
        "mode": forecast.mode,
        "trajectory_count": int(forecast.trajectory_count),
        "current_loop_fraction": float(forecast.current_loop_fraction),
        "finite_prediction": bool(np.isfinite(prediction).all()),
        "nrmse_3s": normalized_nrmse(truth, prediction),
        "uncertainty_2sigma_coverage": float(
            np.mean(np.abs(truth - prediction) <= 2.0 * np.maximum(forecast.uncertainty_1sigma, 1.0e-9))
        ),
    }
    for horizon in HORIZONS:
        count = min(len(prediction), max(2, int(round(horizon / dt)) + 1))
        row[f"nrmse_{horizon:.1f}s"] = normalized_nrmse(truth[:count], prediction[:count])

    energy_errors: list[float] = []
    port_similarities: list[float] = []
    dna_edits: list[float] = []
    last_index = int(indices[-1])
    for predicted_loop in forecast.prediction_loops:
        if predicted_loop.start < forecast.sample_index or predicted_loop.stop - 1 > last_index:
            continue
        reference_output = true_output[predicted_loop.start : predicted_loop.stop]
        input_values = input_signal[predicted_loop.start : predicted_loop.stop]
        reference_descriptor = output_descriptor(input_values, reference_output)
        energy_errors.append(_relative_energy_error(predicted_loop.output_descriptor[0], reference_descriptor[0]))
        reference_dna = compile_trajectory_dna(input_values, reference_output)
        port_similarities.append(port_cosine(predicted_loop.port_vector, reference_dna.port_vector))
        dna_edits.append(trajectory_edit_fraction(predicted_loop.short_dna, reference_dna.short_dna))
    row.update(
        {
            "complete_future_loop_count": len(energy_errors),
            "median_energy_relative_error": float(np.median(energy_errors)) if energy_errors else float("nan"),
            "median_port_cosine": float(np.median(port_similarities)) if port_similarities else float("nan"),
            "median_trajectory_dna_edit": float(np.median(dna_edits)) if dna_edits else float("nan"),
        }
    )
    return row


def aggregate_certificate(
    rows_by_mode: Mapping[str, Sequence[Mapping[str, Any]]],
    thresholds: CertificationThresholds | None = None,
) -> dict[str, Any]:
    limits = CertificationThresholds() if thresholds is None else thresholds
    full = list(rows_by_mode.get("full", ()))
    if not full:
        raise ValueError("full-model rows are required")

    def finite_values(rows: Sequence[Mapping[str, Any]], key: str) -> np.ndarray:
        values = np.asarray([float(row[key]) for row in rows], dtype=float)
        return values[np.isfinite(values)]

    full_nrmse = finite_values(full, "nrmse_3s")
    no_history = finite_values(rows_by_mode.get("no_history", ()), "nrmse_3s")
    frozen = finite_values(rows_by_mode.get("frozen_state", ()), "nrmse_3s")
    shuffled = finite_values(rows_by_mode.get("shuffled_history", ()), "nrmse_3s")
    no_dna = finite_values(rows_by_mode.get("no_trajectory_dna", ()), "nrmse_3s")
    energy = finite_values(full, "median_energy_relative_error")
    ports = finite_values(full, "median_port_cosine")
    dna_edit = finite_values(full, "median_trajectory_dna_edit")
    coverage = finite_values(full, "uncertainty_2sigma_coverage")
    finite_fraction = float(np.mean([bool(row["finite_prediction"]) for row in full]))

    baseline_candidates = [values for values in (no_history, frozen, shuffled) if len(values)]
    strongest_baseline = min(float(np.median(values)) for values in baseline_candidates)
    history_improvement = float((strongest_baseline - np.median(full_nrmse)) / max(strongest_baseline, 1.0e-12))
    dna_improvement = (
        float((np.median(no_dna) - np.median(full_nrmse)) / max(np.median(no_dna), 1.0e-12))
        if len(no_dna)
        else float("nan")
    )

    metrics = {
        "request_count": len(full),
        "median_nrmse_3s": float(np.median(full_nrmse)),
        "p90_nrmse_3s": float(np.quantile(full_nrmse, 0.90)),
        "median_no_history_nrmse_3s": float(np.median(no_history)) if len(no_history) else float("nan"),
        "median_frozen_state_nrmse_3s": float(np.median(frozen)) if len(frozen) else float("nan"),
        "median_shuffled_history_nrmse_3s": float(np.median(shuffled)) if len(shuffled) else float("nan"),
        "median_no_trajectory_dna_nrmse_3s": float(np.median(no_dna)) if len(no_dna) else float("nan"),
        "history_improvement_fraction": history_improvement,
        "trajectory_dna_improvement_fraction": dna_improvement,
        "median_energy_relative_error": float(np.median(energy)) if len(energy) else float("nan"),
        "median_port_cosine": float(np.median(ports)) if len(ports) else float("nan"),
        "median_trajectory_dna_edit": float(np.median(dna_edit)) if len(dna_edit) else float("nan"),
        "median_uncertainty_2sigma_coverage": float(np.median(coverage)) if len(coverage) else float("nan"),
        "finite_prediction_fraction": finite_fraction,
        "median_trajectory_count": float(np.median([int(row["trajectory_count"]) for row in full])),
    }
    gates = {
        "H09B_01_MEDIAN_3S_NRMSE": metrics["median_nrmse_3s"] <= limits.median_nrmse_3s,
        "H09B_02_P90_3S_NRMSE": metrics["p90_nrmse_3s"] <= limits.p90_nrmse_3s,
        "H09B_03_LOOP_ENERGY": metrics["median_energy_relative_error"] <= limits.median_energy_relative_error,
        "H09B_04_SOFT_PORT_IMPRINT": metrics["median_port_cosine"] >= limits.median_port_cosine,
        "H09B_05_TRAJECTORY_DNA": metrics["median_trajectory_dna_edit"] <= limits.median_trajectory_dna_edit,
        "H09B_06_HISTORY_CAUSALITY": metrics["history_improvement_fraction"] >= limits.history_improvement_fraction,
        "H09B_07_FINITE_FREE_RUN": metrics["finite_prediction_fraction"] >= limits.finite_prediction_fraction,
        "H09B_08_UNCERTAINTY_COVERAGE": metrics["median_uncertainty_2sigma_coverage"] >= limits.uncertainty_coverage_2sigma,
        "H09B_09_MULTI_TRAJECTORY_HORIZON": metrics["median_trajectory_count"] >= 2.0,
    }
    return {
        "schema": "rnql-hysteretic-causal-certificate/v0.9B",
        "thresholds": asdict(limits),
        "metrics": metrics,
        "gates": gates,
        "required_pass": bool(all(gates.values())),
        "trajectory_dna_ablation_note": "reported diagnostically; not a required gate in this representation-correction release",
    }
