#!/usr/bin/env python3
"""Transparent baselines for the continuous hysteretic benchmark."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True, slots=True)
class NARXConfig:
    lag_count: int = 36
    ridge: float = 0.05


class RidgeNARX:
    """One-step polynomial NARX recursively rolled over known future input."""

    def __init__(self, config: NARXConfig | None = None) -> None:
        self.config = NARXConfig() if config is None else config
        self.fitted = False

    def _features(self, input_history: np.ndarray, output_history: np.ndarray, current_input: float) -> np.ndarray:
        lag = self.config.lag_count
        u = np.asarray(input_history[-lag:], dtype=float)
        y = np.asarray(output_history[-lag:], dtype=float)
        if len(u) < lag or len(y) < lag:
            raise ValueError("insufficient NARX history")
        scalars = np.asarray([current_input, y[-1], u[-1], y[-1] * current_input, current_input**2, y[-1] ** 2])
        return np.concatenate([[1.0], y[::-1], u[::-1], scalars])

    def fit(self, input_signal: np.ndarray, output_signal: np.ndarray) -> "RidgeNARX":
        input_array = np.asarray(input_signal, dtype=float)
        output_array = np.asarray(output_signal, dtype=float)
        lag = self.config.lag_count
        rows: list[np.ndarray] = []
        targets: list[float] = []
        for index in range(lag, len(input_array) - 1):
            rows.append(self._features(input_array[index - lag : index], output_array[index - lag : index], input_array[index]))
            targets.append(float(output_array[index]))
        matrix = np.asarray(rows)
        target = np.asarray(targets)
        self.mean = np.mean(matrix, axis=0)
        self.scale = np.std(matrix, axis=0)
        self.scale[self.scale < 1.0e-9] = 1.0
        normalized = (matrix - self.mean) / self.scale
        gram = normalized.T @ normalized + self.config.ridge * np.eye(normalized.shape[1])
        self.weights = np.linalg.solve(gram, normalized.T @ target)
        residual = target - normalized @ self.weights
        self.sigma = float(np.std(residual) + 1.0e-9)
        self.fitted = True
        return self

    def forecast(
        self,
        *,
        input_signal: np.ndarray,
        observed_output: np.ndarray,
        sample_index: int,
        sample_count: int,
    ) -> tuple[np.ndarray, np.ndarray]:
        if not self.fitted:
            raise RuntimeError("NARX baseline is not fitted")
        input_array = np.asarray(input_signal, dtype=float)
        output_array = np.asarray(observed_output, dtype=float)
        lag = self.config.lag_count
        if sample_index < lag:
            raise ValueError("sample index is too early for NARX")
        u_history = list(input_array[sample_index - lag : sample_index])
        y_history = list(output_array[sample_index - lag : sample_index])
        if not np.isfinite(y_history).all():
            raise ValueError("causal NARX output history contains missing values")
        prediction: list[float] = []
        uncertainty: list[float] = []
        for offset in range(sample_count):
            index = sample_index + offset
            if index >= len(input_array):
                break
            feature = self._features(np.asarray(u_history), np.asarray(y_history), float(input_array[index]))
            value = float(((feature - self.mean) / self.scale) @ self.weights)
            prediction.append(value)
            uncertainty.append(self.sigma * np.sqrt(1.0 + 0.04 * offset))
            u_history.append(float(input_array[index]))
            y_history.append(value)
            u_history = u_history[-lag:]
            y_history = y_history[-lag:]
        return np.asarray(prediction), np.asarray(uncertainty)
