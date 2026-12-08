#!/usr/bin/env python3
"""Trajectory-conditioned hysteretic predictor with explicit continuous state.

A/C/G/T is reserved exclusively for face-change trajectory codons. Fourier
coefficients, descriptors, soft ports, learned matrices and history memory are
ordinary explicit numerical state. Every completed loop recompiles the route
DNA and updates the explicit state; an incomplete loop performs partial
readback against the current explicit prior.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable, Sequence

import numpy as np

from .cycle_analysis import (
    CycleBoundaryConfig,
    fit_loop_coefficients,
    input_descriptor,
    materialize_loop,
    output_descriptor,
    phase_basis,
    positive_going_cycle_boundaries,
)
from .trajectory_dna import TrajectoryDNA, compile_trajectory_dna, trajectory_signature


@dataclass(frozen=True, slots=True)
class ContinuousDNAModelConfig:
    harmonic_count: int = 8
    history_depth: int = 3
    memory_rank: int = 8
    memory_forgetting: float = 0.72
    transition_ridge: float = 0.08
    direct_ridge: float = 0.08
    partial_prior_strength: float = 30.0
    partial_prior_floor: float = 0.20
    loop_domain_count: int = 96
    port_softness: float = 5.0
    minimum_training_loops: int = 24
    prediction_sigma_growth: float = 0.35


@dataclass(frozen=True, slots=True)
class CycleGeometry:
    loop_index: int
    start: int
    stop: int
    input_descriptor: np.ndarray


@dataclass(frozen=True, slots=True)
class LoopRecord:
    loop_index: int
    start: int
    stop: int
    input_descriptor: np.ndarray
    output_descriptor: np.ndarray
    coefficients: np.ndarray
    short_dna: str
    port_vector: np.ndarray
    transition_matrix: np.ndarray
    bound_fraction: float
    transfer_fraction: float
    face_sequence: np.ndarray
    dna_signature: np.ndarray
    dna_sha256: str
    transition_count: int
    dwell_fractions: np.ndarray


@dataclass(frozen=True, slots=True)
class PredictionLoop:
    loop_index: int
    start: int
    stop: int
    coefficients: np.ndarray
    input_descriptor: np.ndarray
    output_descriptor: np.ndarray
    short_dna: str
    port_vector: np.ndarray
    history_state: np.ndarray
    face_sequence: np.ndarray
    dna_signature: np.ndarray
    dna_sha256: str
    transition_count: int
    transition_matrix: np.ndarray
    dwell_fractions: np.ndarray
    is_partial_readback: bool


@dataclass(frozen=True, slots=True)
class ForecastResult:
    sample_index: int
    horizon_seconds: float
    sample_indices: np.ndarray
    prediction: np.ndarray
    uncertainty_1sigma: np.ndarray
    current_loop_index: int
    current_loop_fraction: float
    trajectory_count: int
    prediction_loops: tuple[PredictionLoop, ...]
    mode: str
    known_future_input: bool


@dataclass(frozen=True, slots=True)
class FitSummary:
    training_loop_count: int
    coefficient_count: int
    transition_feature_count: int
    memory_rank: int
    transition_residual_rms: float
    direct_residual_rms: float
    explicit_state_count: int


def _poly_features(values: np.ndarray) -> np.ndarray:
    vector = np.asarray(values, dtype=float)
    # Squares are sufficient to capture the slowly evolving amplitude/frequency
    # and damage dependence without an opaque nonlinear network.
    return np.concatenate([vector, vector * vector])


def _record_from_loop(
    time: np.ndarray,
    input_signal: np.ndarray,
    output_signal: np.ndarray,
    loop_index: int,
    start: int,
    stop: int,
    config: ContinuousDNAModelConfig,
) -> LoopRecord:
    length = stop - start
    progress = np.linspace(0.0, 1.0, length, endpoint=False)
    coefficients = fit_loop_coefficients(progress, output_signal[start:stop], config.harmonic_count)
    trajectory = compile_trajectory_dna(
        input_signal[start:stop],
        output_signal[start:stop],
        domain_count=config.loop_domain_count,
        softness=config.port_softness,
    )
    return LoopRecord(
        loop_index=int(loop_index),
        start=int(start),
        stop=int(stop),
        input_descriptor=input_descriptor(time, input_signal, start, stop),
        output_descriptor=output_descriptor(input_signal[start:stop], output_signal[start:stop]),
        coefficients=np.asarray(coefficients, dtype=float),
        short_dna=trajectory.short_dna,
        face_sequence=trajectory.face_sequence,
        dna_signature=trajectory_signature(trajectory.short_dna),
        dna_sha256=trajectory.dna_sha256,
        transition_count=trajectory.transition_count,
        port_vector=trajectory.port_vector,
        transition_matrix=trajectory.transition_matrix,
        dwell_fractions=trajectory.dwell_fractions,
        bound_fraction=trajectory.bound_fraction,
        transfer_fraction=trajectory.transfer_fraction,
    )


def extract_cycle_geometries(
    time: Sequence[float],
    input_signal: Sequence[float],
) -> tuple[tuple[CycleGeometry, ...], np.ndarray]:
    time_array = np.asarray(time, dtype=float)
    input_array = np.asarray(input_signal, dtype=float)
    if time_array.ndim != 1 or input_array.ndim != 1 or len(time_array) != len(input_array):
        raise ValueError("time and input must be equally long one-dimensional arrays")
    dt = float(np.median(np.diff(time_array)))
    boundaries = positive_going_cycle_boundaries(input_array, dt, CycleBoundaryConfig()).boundaries
    geometries: list[CycleGeometry] = []
    for loop_index, (start, stop) in enumerate(zip(boundaries[:-1], boundaries[1:])):
        if stop - start < 32:
            continue
        geometries.append(
            CycleGeometry(
                loop_index=int(loop_index),
                start=int(start),
                stop=int(stop),
                input_descriptor=input_descriptor(time_array, input_array, int(start), int(stop)),
            )
        )
    return tuple(geometries), boundaries


def completed_records_from_geometry(
    time: Sequence[float],
    input_signal: Sequence[float],
    observed_output: Sequence[float],
    geometries: Sequence[CycleGeometry],
    *,
    maximum_sample: int,
    config: ContinuousDNAModelConfig | None = None,
) -> tuple[LoopRecord, ...]:
    settings = ContinuousDNAModelConfig() if config is None else config
    time_array = np.asarray(time, dtype=float)
    input_array = np.asarray(input_signal, dtype=float)
    output_array = np.asarray(observed_output, dtype=float)
    records: list[LoopRecord] = []
    for geometry in geometries:
        if geometry.stop - 1 > int(maximum_sample):
            break
        values = output_array[geometry.start : geometry.stop]
        if len(values) != geometry.stop - geometry.start or not np.isfinite(values).all():
            raise ValueError("completed trajectory output is missing from causal history")
        records.append(
            _record_from_loop(
                time_array, input_array, output_array, geometry.loop_index, geometry.start, geometry.stop, settings
            )
        )
    return tuple(records)


def extract_loop_records(
    time: Sequence[float],
    input_signal: Sequence[float],
    output_signal: Sequence[float],
    config: ContinuousDNAModelConfig | None = None,
) -> tuple[tuple[LoopRecord, ...], np.ndarray]:
    settings = ContinuousDNAModelConfig() if config is None else config
    time_array = np.asarray(time, dtype=float)
    input_array = np.asarray(input_signal, dtype=float)
    output_array = np.asarray(output_signal, dtype=float)
    if not (time_array.ndim == input_array.ndim == output_array.ndim == 1):
        raise ValueError("time, input and output must be one-dimensional")
    if not (len(time_array) == len(input_array) == len(output_array)):
        raise ValueError("time, input and output must have equal length")
    dt = float(np.median(np.diff(time_array)))
    boundaries = positive_going_cycle_boundaries(input_array, dt, CycleBoundaryConfig()).boundaries
    records: list[LoopRecord] = []
    for loop_index, (start, stop) in enumerate(zip(boundaries[:-1], boundaries[1:])):
        if stop - start < 32:
            continue
        records.append(
            _record_from_loop(
                time_array,
                input_array,
                output_array,
                loop_index,
                int(start),
                int(stop),
                settings,
            )
        )
    if len(records) < settings.minimum_training_loops:
        raise ValueError(f"only {len(records)} complete trajectories were found")
    return tuple(records), boundaries


class ContinuousTrajectoryDNAModel:
    """Interpretable loop-to-loop model with online partial-loop readback."""

    def __init__(self, config: ContinuousDNAModelConfig | None = None) -> None:
        self.config = ContinuousDNAModelConfig() if config is None else config
        self.fitted = False

    @property
    def coefficient_count(self) -> int:
        return 1 + 2 * self.config.harmonic_count

    def _dna_features(self, record: LoopRecord | PredictionLoop, include_dna: bool = True) -> np.ndarray:
        if include_dna:
            return np.asarray(record.dna_signature, dtype=float)
        if hasattr(self, "dna_signature_mean"):
            return np.asarray(self.dna_signature_mean, dtype=float)
        return np.zeros(12, dtype=float)

    def _raw_state_vector(self, record: LoopRecord | PredictionLoop, include_dna: bool = True) -> np.ndarray:
        return np.concatenate([
            record.coefficients,
            record.output_descriptor,
            record.port_vector,
            record.dwell_fractions,
            self._dna_features(record, include_dna),
        ])

    def _history_feature(
        self,
        history: Sequence[LoopRecord | PredictionLoop],
        memory: np.ndarray,
        next_input_descriptor: np.ndarray,
        *,
        include_dna: bool = True,
    ) -> np.ndarray:
        if not history:
            raise ValueError("history must contain at least one completed trajectory")
        coefficients: list[np.ndarray] = []
        outputs: list[np.ndarray] = []
        for depth in range(self.config.history_depth):
            record = history[max(0, len(history) - 1 - depth)]
            coefficients.append(np.asarray(record.coefficients, dtype=float))
            outputs.append(np.asarray(record.output_descriptor, dtype=float))
        current = history[-1]
        context = np.concatenate(
            [
                current.input_descriptor,
                np.asarray(next_input_descriptor, dtype=float),
                np.asarray(next_input_descriptor, dtype=float) - current.input_descriptor,
            ]
        )
        return np.concatenate(
            [
                np.asarray([1.0]),
                *coefficients,
                *outputs,
                current.port_vector,
                current.dwell_fractions,
                self._dna_features(current, include_dna),
                np.asarray(memory, dtype=float),
                _poly_features(context),
            ]
        )

    def _compress_state(self, record: LoopRecord | PredictionLoop, *, include_dna: bool = True) -> np.ndarray:
        return (self._raw_state_vector(record, include_dna) - self.state_mean) @ self.memory_projection

    def update_memory(
        self, memory: np.ndarray, record: LoopRecord | PredictionLoop, *, include_dna: bool = True
    ) -> np.ndarray:
        latent = self._compress_state(record, include_dna=include_dna)
        return self.config.memory_forgetting * np.asarray(memory, dtype=float) + (
            1.0 - self.config.memory_forgetting
        ) * latent

    def memory_from_history(
        self, history: Sequence[LoopRecord | PredictionLoop], *, include_dna: bool = True
    ) -> np.ndarray:
        memory = np.zeros(self.config.memory_rank, dtype=float)
        for record in history:
            memory = self.update_memory(memory, record, include_dna=include_dna)
        return memory

    def fit(self, records: Sequence[LoopRecord], training_loop_count: int | None = None) -> FitSummary:
        all_records = tuple(records)
        if training_loop_count is None:
            training_loop_count = len(all_records)
        training_loop_count = int(training_loop_count)
        if training_loop_count < self.config.minimum_training_loops:
            raise ValueError("not enough complete trajectories for training")
        if training_loop_count > len(all_records):
            raise ValueError("training_loop_count exceeds available trajectories")
        training = all_records[:training_loop_count]

        self.dna_signature_mean = np.mean(np.asarray([record.dna_signature for record in training]), axis=0)
        state_matrix = np.asarray([self._raw_state_vector(record) for record in training])
        self.state_mean = np.mean(state_matrix, axis=0)
        _left, _singular, right = np.linalg.svd(state_matrix - self.state_mean, full_matrices=False)
        rank = min(self.config.memory_rank, right.shape[0])
        self.memory_projection = right[:rank].T
        if rank < self.config.memory_rank:
            padding = np.zeros((self.memory_projection.shape[0], self.config.memory_rank - rank))
            self.memory_projection = np.column_stack([self.memory_projection, padding])

        memories: list[np.ndarray] = []
        memory = np.zeros(self.config.memory_rank, dtype=float)
        for record in training:
            memory = self.update_memory(memory, record)
            memories.append(memory.copy())
        self.training_memories = tuple(memories)
        self.training_end_memory = memories[-1].copy()

        features: list[np.ndarray] = []
        targets: list[np.ndarray] = []
        for index in range(self.config.history_depth - 1, training_loop_count - 1):
            features.append(
                self._history_feature(
                    training[: index + 1], memories[index], training[index + 1].input_descriptor, include_dna=True
                )
            )
            targets.append(training[index + 1].coefficients - training[index].coefficients)
        feature_matrix = np.asarray(features)
        target_matrix = np.asarray(targets)
        self.feature_mean = np.mean(feature_matrix, axis=0)
        self.feature_scale = np.std(feature_matrix, axis=0)
        self.feature_scale[self.feature_scale < 1.0e-9] = 1.0
        normalized = (feature_matrix - self.feature_mean) / self.feature_scale
        gram = normalized.T @ normalized + self.config.transition_ridge * np.eye(normalized.shape[1])
        self.transition_weights = np.linalg.solve(gram, normalized.T @ target_matrix)
        transition_residual = target_matrix - normalized @ self.transition_weights
        self.transition_sigma = np.std(transition_residual, axis=0) + 1.0e-7
        # Calibrate the public forecast interval in output space rather than in
        # coefficient space.  This uses only one-loop-ahead residuals inside the
        # training segment.
        output_errors: list[float] = []
        for row_index, loop_index in enumerate(range(self.config.history_depth - 1, training_loop_count - 1)):
            predicted_coefficients = training[loop_index].coefficients + normalized[row_index] @ self.transition_weights
            target_record = training[loop_index + 1]
            progress = np.linspace(0.0, 1.0, target_record.stop - target_record.start, endpoint=False)
            predicted_output = materialize_loop(progress, predicted_coefficients)
            target_output = materialize_loop(progress, target_record.coefficients)
            output_errors.extend((predicted_output - target_output).tolist())
        self.output_sigma = float(max(np.std(output_errors) + 1.0e-6, 0.035 * np.median([record.output_descriptor[1] for record in training])))

        direct_features = np.asarray([_poly_features(record.input_descriptor) for record in training])
        self.direct_mean = np.mean(direct_features, axis=0)
        self.direct_scale = np.std(direct_features, axis=0)
        self.direct_scale[self.direct_scale < 1.0e-9] = 1.0
        direct_normalized = (direct_features - self.direct_mean) / self.direct_scale
        direct_targets = np.asarray([record.coefficients for record in training])
        direct_gram = direct_normalized.T @ direct_normalized + self.config.direct_ridge * np.eye(
            direct_normalized.shape[1]
        )
        self.direct_weights = np.linalg.solve(direct_gram, direct_normalized.T @ direct_targets)
        direct_residual = direct_targets - direct_normalized @ self.direct_weights
        self.direct_sigma = np.std(direct_residual, axis=0) + 1.0e-7

        self.training_records = training
        self.fitted = True

        self.training_records_with_state = tuple(training)

        return FitSummary(
            training_loop_count=training_loop_count,
            coefficient_count=self.coefficient_count,
            transition_feature_count=int(feature_matrix.shape[1]),
            memory_rank=self.config.memory_rank,
            transition_residual_rms=float(np.sqrt(np.mean(transition_residual * transition_residual))),
            direct_residual_rms=float(np.sqrt(np.mean(direct_residual * direct_residual))),
            explicit_state_count=len(training),
        )

    def predict_next_coefficients(
        self,
        history: Sequence[LoopRecord | PredictionLoop],
        memory: np.ndarray,
        next_input_descriptor: np.ndarray,
        *,
        include_dna: bool = True,
    ) -> np.ndarray:
        if not self.fitted:
            raise RuntimeError("model has not been fitted")
        feature = self._history_feature(
            history, memory, next_input_descriptor, include_dna=include_dna
        )
        normalized = (feature - self.feature_mean) / self.feature_scale
        return np.asarray(history[-1].coefficients + normalized @ self.transition_weights, dtype=float)

    def predict_direct_coefficients(self, next_input_descriptor: np.ndarray) -> np.ndarray:
        feature = _poly_features(np.asarray(next_input_descriptor, dtype=float))
        normalized = (feature - self.direct_mean) / self.direct_scale
        return np.asarray(normalized @ self.direct_weights, dtype=float)

    def _prediction_loop(
        self,
        time: np.ndarray,
        input_signal: np.ndarray,
        loop_index: int,
        start: int,
        stop: int,
        coefficients: np.ndarray,
        history_state: np.ndarray,
        *,
        partial: bool,
    ) -> PredictionLoop:
        progress = np.linspace(0.0, 1.0, stop - start, endpoint=False)
        output = materialize_loop(progress, coefficients)
        trajectory = compile_trajectory_dna(
            input_signal[start:stop],
            output,
            domain_count=self.config.loop_domain_count,
            softness=self.config.port_softness,
        )
        input_desc = input_descriptor(time, input_signal, start, stop)
        output_desc = output_descriptor(input_signal[start:stop], output)
        return PredictionLoop(
            loop_index=int(loop_index),
            start=int(start),
            stop=int(stop),
            coefficients=np.asarray(coefficients, dtype=float),
            input_descriptor=input_desc,
            output_descriptor=output_desc,
            short_dna=trajectory.short_dna,
            face_sequence=trajectory.face_sequence,
            dna_signature=trajectory_signature(trajectory.short_dna),
            dna_sha256=trajectory.dna_sha256,
            transition_count=trajectory.transition_count,
            port_vector=trajectory.port_vector,
            transition_matrix=trajectory.transition_matrix,
            dwell_fractions=trajectory.dwell_fractions,
            history_state=np.asarray(history_state, dtype=float),
            is_partial_readback=bool(partial),
        )

    def forecast(
        self,
        *,
        time: np.ndarray,
        input_signal: np.ndarray,
        observed_output: np.ndarray,
        cycle_geometries: Sequence[CycleGeometry],
        completed_context: Sequence[LoopRecord],
        sample_index: int,
        horizon_seconds: float = 3.0,
        mode: str = "full",
        shuffled_seed: int = 0,
    ) -> ForecastResult:
        """Forecast output conditioned on known future input and causal output history."""
        if not self.fitted:
            raise RuntimeError("model has not been fitted")
        time_array = np.asarray(time, dtype=float)
        input_array = np.asarray(input_signal, dtype=float)
        output_array = np.asarray(observed_output, dtype=float)
        dt = float(np.median(np.diff(time_array)))
        horizon_samples = max(2, int(round(float(horizon_seconds) / dt)) + 1)
        end_index = min(len(time_array), int(sample_index) + horizon_samples)
        loop_index = next(
            (index for index, geometry in enumerate(cycle_geometries) if geometry.start <= int(sample_index) < geometry.stop),
            None,
        )
        if loop_index is None:
            raise ValueError("sample index is outside all complete trajectories")

        # The fixed training history is never rebuilt from test targets.  Only
        # trajectories that ended before sample_index are appended.
        completed_history: list[LoopRecord | PredictionLoop] = list(self.training_records) + list(completed_context)
        include_dna = mode != "no_trajectory_dna"
        if include_dna:
            memory = self.training_end_memory.copy()
            for record in completed_context:
                memory = self.update_memory(memory, record, include_dna=True)
        else:
            memory = self.memory_from_history(completed_history, include_dna=False)
        if len(completed_history) < self.config.history_depth:
            raise ValueError("not enough completed history before requested sample")
        if mode == "shuffled_history":
            rng = np.random.default_rng(int(shuffled_seed) + int(sample_index))
            selected = rng.choice(len(self.training_records), size=self.config.history_depth + 3, replace=True)
            completed_history = [self.training_records[int(index)] for index in selected]
            memory = self.memory_from_history(completed_history, include_dna=include_dna)

        current = cycle_geometries[loop_index]
        if mode == "no_history":
            prior = self.predict_direct_coefficients(current.input_descriptor)
        elif mode == "frozen_state":
            prior = np.asarray(completed_history[-1].coefficients, dtype=float)
        else:
            prior = self.predict_next_coefficients(
                completed_history, memory, current.input_descriptor, include_dna=include_dna
            )

        partial_count = int(sample_index) - current.start + 1
        partial_progress = np.linspace(0.0, 1.0, current.stop - current.start, endpoint=False)[:partial_count]
        partial_output = output_array[current.start : int(sample_index) + 1]
        if len(partial_output) != partial_count or not np.isfinite(partial_output).all():
            raise ValueError("observed output does not contain the causal history up to sample_index")
        fraction = partial_count / (current.stop - current.start)
        prior_strength = self.config.partial_prior_strength * (1.0 - fraction) ** 2 + self.config.partial_prior_floor
        posterior = fit_loop_coefficients(
            partial_progress, partial_output, self.config.harmonic_count, prior=prior, prior_strength=prior_strength
        )

        prediction_loops: list[PredictionLoop] = []
        current_prediction = self._prediction_loop(
            time_array, input_array, current.loop_index, current.start, current.stop, posterior, memory, partial=True
        )
        prediction_loops.append(current_prediction)
        provisional_history: list[LoopRecord | PredictionLoop] = list(completed_history) + [current_prediction]
        provisional_memory = self.update_memory(memory, current_prediction, include_dna=include_dna)

        for future_index in range(loop_index + 1, len(cycle_geometries)):
            geometry = cycle_geometries[future_index]
            if geometry.start >= end_index:
                break
            if mode == "no_history":
                coefficients = self.predict_direct_coefficients(geometry.input_descriptor)
            elif mode == "frozen_state":
                coefficients = posterior.copy()
            else:
                coefficients = self.predict_next_coefficients(
                    provisional_history, provisional_memory, geometry.input_descriptor, include_dna=include_dna
                )
            predicted = self._prediction_loop(
                time_array, input_array, geometry.loop_index, geometry.start, geometry.stop, coefficients, provisional_memory, partial=False
            )
            prediction_loops.append(predicted)
            provisional_history.append(predicted)
            provisional_memory = self.update_memory(
                provisional_memory, predicted, include_dna=include_dna
            )

        prediction_values: list[float] = []
        uncertainty_values: list[float] = []
        sigma_base = float(self.output_sigma)
        for absolute_index in range(int(sample_index), end_index):
            selected_loop = next(
                (candidate for candidate in prediction_loops if candidate.start <= absolute_index < candidate.stop),
                None,
            )
            if selected_loop is None:
                break
            progress = (absolute_index - selected_loop.start) / (selected_loop.stop - selected_loop.start)
            prediction_values.append(
                float(phase_basis(np.asarray([progress]), self.config.harmonic_count)[0] @ selected_loop.coefficients)
            )
            loop_distance = selected_loop.loop_index - current.loop_index
            uncertainty_values.append(sigma_base * (1.0 + self.config.prediction_sigma_growth * loop_distance))
        if not prediction_values:
            raise RuntimeError("forecast produced no samples")
        prediction = np.asarray(prediction_values, dtype=float)
        uncertainty = np.asarray(uncertainty_values, dtype=float)
        sample_indices = np.arange(int(sample_index), int(sample_index) + len(prediction), dtype=np.int64)
        return ForecastResult(
            sample_index=int(sample_index),
            horizon_seconds=float((len(prediction) - 1) * dt),
            sample_indices=sample_indices,
            prediction=prediction,
            uncertainty_1sigma=uncertainty,
            current_loop_index=int(current.loop_index),
            current_loop_fraction=float(fraction),
            trajectory_count=len(prediction_loops),
            prediction_loops=tuple(prediction_loops),
            mode=str(mode),
            known_future_input=True,
        )

    def model_contract(self) -> dict[str, Any]:
        if not self.fitted:
            raise RuntimeError("model has not been fitted")
        return {
            "schema": "rnql-hysteretic-trajectory-dna-explicit-state-model/v0.9B",
            "config": asdict(self.config),
            "coefficient_count": self.coefficient_count,
            "transition_feature_count": int(len(self.feature_mean)),
            "memory_rank": self.config.memory_rank,
            "input_future_contract": "future displacement command is a known environment port",
            "output_future_contract": "future restoring force is never read by forecast runtime",
            "trajectory_dna_contract": "A/C/G/T encodes only face changes; no continuous values are hidden in DNA",
            "explicit_state_contract": "Fourier coefficients, descriptors, ports, memory and model weights are public JSON arrays",
            "update_contract": "trajectory DNA and explicit state are recomputed after each completed loop; current loop is updated by partial readback",
        }
