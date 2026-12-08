#!/usr/bin/env python3
"""Cycle discovery, continuous loop coordinates and Fourier loop imprints."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
from scipy.signal import savgol_filter


@dataclass(frozen=True, slots=True)
class CycleBoundaryConfig:
    center_window_seconds: float = 8.0
    minimum_period_seconds: float = 0.50
    minimum_samples: int = 32


@dataclass(frozen=True, slots=True)
class CycleBoundaryResult:
    boundaries: np.ndarray
    slow_center: np.ndarray
    centered_input: np.ndarray


def positive_going_cycle_boundaries(
    input_signal: Sequence[float],
    dt: float,
    config: CycleBoundaryConfig | None = None,
) -> CycleBoundaryResult:
    settings = CycleBoundaryConfig() if config is None else config
    signal = np.asarray(input_signal, dtype=float)
    if signal.ndim != 1 or len(signal) < 128:
        raise ValueError("input signal must be one-dimensional and contain at least 128 samples")
    window = max(101, int(round(settings.center_window_seconds / dt)))
    if window % 2 == 0:
        window += 1
    if window >= len(signal):
        window = len(signal) - 1 if len(signal) % 2 == 0 else len(signal)
    if window % 2 == 0:
        window -= 1
    slow_center = savgol_filter(signal, window, 2, mode="interp")
    centered = signal - slow_center
    speed = np.gradient(centered, dt)
    candidates = np.where((centered[:-1] < 0.0) & (centered[1:] >= 0.0) & (speed[1:] > 0.0))[0] + 1
    minimum_separation = max(settings.minimum_samples, int(round(settings.minimum_period_seconds / dt)))
    accepted: list[int] = []
    for candidate in candidates:
        if not accepted or int(candidate) - accepted[-1] >= minimum_separation:
            accepted.append(int(candidate))
    if len(accepted) < 4:
        raise ValueError("not enough complete trajectories were found")
    return CycleBoundaryResult(
        boundaries=np.asarray(accepted, dtype=np.int64),
        slow_center=np.asarray(slow_center, dtype=float),
        centered_input=np.asarray(centered, dtype=float),
    )


def phase_basis(progress: np.ndarray, harmonic_count: int) -> np.ndarray:
    phase = np.asarray(progress, dtype=float)
    columns = [np.ones_like(phase)]
    for harmonic in range(1, int(harmonic_count) + 1):
        columns.append(np.cos(2.0 * np.pi * harmonic * phase))
        columns.append(np.sin(2.0 * np.pi * harmonic * phase))
    return np.column_stack(columns)


def fit_loop_coefficients(
    progress: np.ndarray,
    output: np.ndarray,
    harmonic_count: int,
    *,
    ridge: float = 1.0e-7,
    prior: np.ndarray | None = None,
    prior_strength: float = 0.0,
) -> np.ndarray:
    basis = phase_basis(progress, harmonic_count)
    gram = basis.T @ basis + float(ridge) * np.eye(basis.shape[1])
    rhs = basis.T @ np.asarray(output, dtype=float)
    if prior is not None and prior_strength > 0.0:
        vector = np.asarray(prior, dtype=float)
        if vector.shape != (basis.shape[1],):
            raise ValueError("prior coefficient vector has the wrong shape")
        gram = gram + float(prior_strength) * np.eye(basis.shape[1])
        rhs = rhs + float(prior_strength) * vector
    return np.linalg.solve(gram, rhs)


def materialize_loop(progress: np.ndarray, coefficients: np.ndarray) -> np.ndarray:
    harmonic_count = (len(coefficients) - 1) // 2
    return np.asarray(phase_basis(progress, harmonic_count) @ coefficients, dtype=float)


def input_descriptor(time: np.ndarray, input_signal: np.ndarray, start: int, stop: int) -> np.ndarray:
    if stop - start < 16:
        raise ValueError("cycle is too short")
    dt = float(time[1] - time[0])
    values = np.asarray(input_signal[start:stop], dtype=float)
    speed = np.gradient(values, dt)
    amplitude = 0.5 * float(np.max(values) - np.min(values))
    center = 0.5 * float(np.max(values) + np.min(values))
    period = float(time[stop] - time[start])
    rms = float(np.sqrt(np.mean(values * values)))
    speed_rms = float(np.sqrt(np.mean(speed * speed)))
    progress = np.linspace(0.0, 1.0, len(values), endpoint=False)
    coefficients = np.linalg.lstsq(phase_basis(progress, 3), values, rcond=None)[0]
    fundamental = float(np.hypot(coefficients[1], coefficients[2]) + 1.0e-12)
    third_ratio = float(np.hypot(coefficients[-2], coefficients[-1]) / fundamental)
    asymmetry = float((np.max(values) + np.min(values) - 2.0 * np.mean(values)) / (2.0 * amplitude + 1.0e-12))
    return np.asarray([amplitude, center, period, speed_rms, rms, third_ratio, asymmetry], dtype=float)


def output_descriptor(input_values: np.ndarray, output_values: np.ndarray) -> np.ndarray:
    input_array = np.asarray(input_values, dtype=float)
    output_array = np.asarray(output_values, dtype=float)
    area = float(np.trapezoid(output_array, input_array))
    rms = float(np.sqrt(np.mean(output_array * output_array)))
    correlation = float(np.corrcoef(input_array, output_array)[0, 1]) if np.std(output_array) > 1.0e-12 else 0.0
    return np.asarray([area, rms, correlation], dtype=float)
