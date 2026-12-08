from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import sqrt
from typing import Any, Iterable, Sequence

import numpy as np

from .center_birth import seal_relation_centers
from .exact import Matrix, decoder_for_row_basis, matmul
from .network import LinearReturnNetwork
from .observability import certify_network_rank
from .subspaces import induced_transition


def _fraction(value: object) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    return Fraction(str(value))


def float_matrix(value: Sequence[Sequence[object]]) -> np.ndarray:
    return np.asarray([[float(_fraction(entry)) for entry in row] for row in value], dtype=float)


def serialize_float_matrix(value: np.ndarray) -> list[list[float]]:
    return [[float(entry) for entry in row] for row in np.asarray(value, dtype=float)]


def star_with_break(base_raw: dict[str, object], epsilon: Fraction, name: str | None = None) -> LinearReturnNetwork:
    edges = [dict(item) for item in base_raw["edges"]]  # type: ignore[index]
    if len(edges) != 2:
        raise ValueError("finite-resolution star probe expects exactly two declared relation edges")
    edges[1]["strength"] = str(_fraction(edges[0]["strength"]) + epsilon)
    raw = dict(base_raw)
    raw["name"] = name or f"star_break_{epsilon}"
    raw["role"] = "finite_resolution_symmetry_probe"
    raw["edges"] = edges
    return LinearReturnNetwork.from_dict(raw)


@dataclass(frozen=True)
class EscrowProbeContext:
    base_network_name: str
    own_basis_exact: Matrix
    escrow_basis_exact: Matrix
    full_basis_exact: Matrix
    probe_bank: np.ndarray
    full_right_inverse: np.ndarray
    own_scalar_rank: int
    escrow_scalar_rank: int
    escrow_module_rank: int
    own_annihilation_error: float
    probe_orthonormality_error: float
    escrow_coordinate_condition: float
    seal_contract_hash: str

    def to_dict(self) -> dict[str, object]:
        return {
            "base_network_name": self.base_network_name,
            "own_scalar_rank": self.own_scalar_rank,
            "escrow_scalar_rank": self.escrow_scalar_rank,
            "escrow_module_rank": self.escrow_module_rank,
            "own_annihilation_error": self.own_annihilation_error,
            "probe_orthonormality_error": self.probe_orthonormality_error,
            "escrow_coordinate_condition": self.escrow_coordinate_condition,
            "seal_contract_hash": self.seal_contract_hash,
            "probe_bank": serialize_float_matrix(self.probe_bank),
        }


def build_escrow_probe_context(config: dict[str, Any]) -> EscrowProbeContext:
    finite = config["finite_resolution"]
    base_name = str(finite["base_quotient_network"])
    base_raw = next(raw for raw in config["linear_networks"] if str(raw["name"]) == base_name)
    network = LinearReturnNetwork.from_dict(base_raw)
    certificate = certify_network_rank(
        network,
        config["training_horizons"],
        config["holdout_horizons"],
        int(config["stability_window"]),
        int(config["main_refinement"]),
    )
    seal = seal_relation_centers(
        network,
        certificate,
        int(config["main_refinement"]),
        int(config["decision_horizon"]),
    )
    centers = seal.get("centers", [])
    if len(centers) != 1:
        raise ValueError("finite-resolution gate requires one quotient center")
    center = centers[0]
    own_exact: Matrix = tuple(tuple(_fraction(entry) for entry in row) for row in center["own_basis"])
    escrow_exact: Matrix = tuple(tuple(_fraction(entry) for entry in row) for row in center["escrow_basis"])
    if not escrow_exact:
        raise ValueError("base quotient center contains no escrow")
    full_exact: Matrix = tuple(own_exact) + tuple(escrow_exact)

    own = float_matrix(own_exact)
    escrow = float_matrix(escrow_exact)
    full = np.vstack([own, escrow])
    gram = full @ full.T
    right_inverse = full.T @ np.linalg.inv(gram)
    escrow_decoder = right_inverse[:, own.shape[0] :]
    escrow_energy_metric = escrow_decoder.T @ escrow_decoder
    eigenvalues, eigenvectors = np.linalg.eigh(escrow_energy_metric)
    if np.min(eigenvalues) <= 0:
        raise ValueError("escrow decoder energy metric is not positive definite")
    inverse_sqrt = eigenvectors @ np.diag(1.0 / np.sqrt(eigenvalues)) @ eigenvectors.T
    probe_bank = escrow_decoder @ inverse_sqrt

    own_error = float(np.linalg.norm(own @ probe_bank, ord=2))
    orth_error = float(np.linalg.norm(probe_bank.T @ probe_bank - np.eye(probe_bank.shape[1]), ord=2))
    condition = float(np.linalg.cond(escrow_energy_metric))
    return EscrowProbeContext(
        base_network_name=base_name,
        own_basis_exact=own_exact,
        escrow_basis_exact=escrow_exact,
        full_basis_exact=full_exact,
        probe_bank=probe_bank,
        full_right_inverse=right_inverse,
        own_scalar_rank=own.shape[0],
        escrow_scalar_rank=escrow.shape[0],
        escrow_module_rank=escrow.shape[0] // 2,
        own_annihilation_error=own_error,
        probe_orthonormality_error=orth_error,
        escrow_coordinate_condition=condition,
        seal_contract_hash=str(center["seal_contract_hash"]),
    )


@dataclass(frozen=True)
class ResolutionEnvelope:
    sensor_noise_bound: float
    quantization_step: float
    per_read_radius: float
    future_trace_radius: float
    probe_matrix_radius: float
    horizon: int
    output_dimension: int
    probe_dimension: int
    difference_read_count: int

    def to_dict(self) -> dict[str, object]:
        return {
            "sensor_noise_bound": self.sensor_noise_bound,
            "quantization_step": self.quantization_step,
            "per_read_radius": self.per_read_radius,
            "future_trace_radius": self.future_trace_radius,
            "probe_matrix_radius": self.probe_matrix_radius,
            "horizon": self.horizon,
            "output_dimension": self.output_dimension,
            "probe_dimension": self.probe_dimension,
            "difference_read_count": self.difference_read_count,
            "derivation": {
                "per_read": "sensor_bound + quantization_step/2",
                "future_trace": "per_read * sqrt(horizon * output_dimension)",
                "probe_matrix": "difference_read_count * per_read * sqrt(horizon * output_dimension * probe_dimension)",
            },
        }


def resolution_envelope(
    finite: dict[str, Any],
    horizon: int,
    output_dimension: int,
    probe_dimension: int,
    output_scale: float = 1.0,
) -> ResolutionEnvelope:
    sensor = float(_fraction(finite["sensor_noise_bound"])) * abs(float(output_scale))
    quant = float(_fraction(finite["quantization_step"])) * abs(float(output_scale))
    per_read = sensor + quant / 2.0
    difference_reads = int(finite["difference_read_count"])
    future_radius = per_read * sqrt(int(horizon) * int(output_dimension))
    probe_radius = difference_reads * per_read * sqrt(
        int(horizon) * int(output_dimension) * int(probe_dimension)
    )
    return ResolutionEnvelope(
        sensor_noise_bound=sensor,
        quantization_step=quant,
        per_read_radius=per_read,
        future_trace_radius=future_radius,
        probe_matrix_radius=probe_radius,
        horizon=int(horizon),
        output_dimension=int(output_dimension),
        probe_dimension=int(probe_dimension),
        difference_read_count=difference_reads,
    )


@dataclass(frozen=True)
class HiddenResponse:
    epsilon: Fraction
    horizon: int
    refinement: int
    response: np.ndarray
    singular_values: tuple[float, ...]
    scalar_rank: int
    orientation_complete: bool
    numerical_tolerance: float

    @property
    def s_max(self) -> float:
        return self.singular_values[0] if self.singular_values else 0.0

    @property
    def s_min(self) -> float:
        return self.singular_values[-1] if self.singular_values else 0.0

    def to_dict(self) -> dict[str, object]:
        return {
            "epsilon": str(self.epsilon),
            "epsilon_float": float(self.epsilon),
            "horizon": self.horizon,
            "refinement": self.refinement,
            "singular_values": list(self.singular_values),
            "s_max": self.s_max,
            "s_min": self.s_min,
            "scalar_rank": self.scalar_rank,
            "orientation_complete": self.orientation_complete,
            "numerical_tolerance": self.numerical_tolerance,
        }


def hidden_response(
    base_raw: dict[str, object],
    context: EscrowProbeContext,
    epsilon: Fraction,
    horizon: int,
    refinement: int,
    output_scale: float = 1.0,
) -> HiddenResponse:
    network = star_with_break(base_raw, epsilon)
    future = float_matrix(network.future_response(int(horizon), int(refinement))) * float(output_scale)
    response = future @ context.probe_bank
    singular = np.linalg.svd(response, compute_uv=False)
    dimension = context.probe_bank.shape[1]
    padded = np.zeros(dimension, dtype=float)
    padded[: min(len(singular), dimension)] = singular[:dimension]
    scale = max(1.0, float(np.linalg.norm(response, ord=2)))
    tolerance = float(np.finfo(float).eps * max(response.shape) * scale * 64.0)
    scalar_rank = int(np.linalg.matrix_rank(response, tol=tolerance))
    orientation_complete = scalar_rank == dimension and dimension % 2 == 0
    return HiddenResponse(
        epsilon=epsilon,
        horizon=int(horizon),
        refinement=int(refinement),
        response=response,
        singular_values=tuple(float(value) for value in padded),
        scalar_rank=scalar_rank,
        orientation_complete=orientation_complete,
        numerical_tolerance=tolerance,
    )


def _normalized_noise_template(
    response: np.ndarray,
    kind: str,
    seed: int = 0,
) -> np.ndarray:
    rows, columns = response.shape
    if kind == "zero":
        return np.zeros_like(response)
    u, _, vt = np.linalg.svd(response, full_matrices=False)
    if kind == "adversarial_low" and min(rows, columns) >= columns:
        return -np.outer(u[:, columns - 1], vt[columns - 1, :])
    if kind == "adversarial_high":
        return np.outer(u[:, 0], vt[0, :])
    if kind == "adversarial_raise_min" and min(rows, columns) >= columns:
        return np.outer(u[:, columns - 1], vt[columns - 1, :])
    if kind == "checkerboard":
        raw = np.fromfunction(lambda i, j: np.where(((i + j) % 2) == 0, 1.0, -1.0), (rows, columns))
    elif kind == "random":
        raw = np.random.default_rng(int(seed)).normal(size=(rows, columns))
    elif kind == "invalid_overbound":
        raw = np.ones((rows, columns), dtype=float)
        norm = float(np.linalg.norm(raw, ord=2))
        return raw * (1.5 / norm)
    else:
        raise ValueError(f"unsupported noise template: {kind}")
    norm = float(np.linalg.norm(raw, ord=2))
    return raw / norm if norm > 0 else raw


@dataclass(frozen=True)
class ProbeStep:
    amplitude: float
    incremental_energy: float
    cumulative_energy: float
    noise_template: str
    noise_norm: float
    measurement_valid: bool
    estimate_singular_values: tuple[float, ...]
    singular_error_radius: float
    s_min_lower: float
    s_min_upper: float
    s_max_lower: float
    s_max_upper: float
    future_loss_lower: float
    future_loss_upper: float
    evidence: str

    def to_dict(self) -> dict[str, object]:
        return {
            "amplitude": self.amplitude,
            "incremental_energy": self.incremental_energy,
            "cumulative_energy": self.cumulative_energy,
            "noise_template": self.noise_template,
            "noise_norm": self.noise_norm,
            "measurement_valid": self.measurement_valid,
            "estimate_singular_values": list(self.estimate_singular_values),
            "singular_error_radius": self.singular_error_radius,
            "s_min_lower": self.s_min_lower,
            "s_min_upper": self.s_min_upper,
            "s_max_lower": self.s_max_lower,
            "s_max_upper": self.s_max_upper,
            "future_loss_lower": self.future_loss_lower,
            "future_loss_upper": self.future_loss_upper,
            "evidence": self.evidence,
        }


def probe_step(
    hidden: HiddenResponse,
    envelope: ResolutionEnvelope,
    amplitude: float,
    cumulative_energy_before: float,
    residual_radius: float,
    noise_kind: str,
    noise_seed: int = 0,
) -> ProbeStep:
    if amplitude <= 0:
        raise ValueError("probe amplitude must be positive")
    dimension = hidden.response.shape[1]
    template = _normalized_noise_template(hidden.response, noise_kind, noise_seed)
    noise_norm = float(np.linalg.norm(template, ord=2))
    valid = noise_norm <= 1.0 + 1e-12
    scaled_error = envelope.probe_matrix_radius / float(amplitude)
    estimate = hidden.response + scaled_error * template
    singular = np.linalg.svd(estimate, compute_uv=False)
    padded = np.zeros(dimension, dtype=float)
    padded[: min(len(singular), dimension)] = singular[:dimension]
    s_max_hat = float(padded[0]) if dimension else 0.0
    s_min_hat = float(padded[-1]) if dimension else 0.0
    s_min_lower = max(0.0, s_min_hat - scaled_error)
    s_min_upper = s_min_hat + scaled_error
    s_max_lower = max(0.0, s_max_hat - scaled_error)
    s_max_upper = s_max_hat + scaled_error
    future_lower = float(residual_radius) * s_min_lower
    future_upper = float(residual_radius) * s_max_upper
    if not valid:
        evidence = "NOISE_BOUND_VIOLATION"
    elif future_upper <= envelope.future_trace_radius:
        # A complete orientation certificate is not needed to show that every
        # possible hidden direction lies inside one finite-resolution ball.
        evidence = "ALL_ESCROW_SUBRESOLUTION"
    elif hidden.response.shape[0] < dimension or s_min_lower <= hidden.numerical_tolerance:
        evidence = "ORIENTATION_NOT_CERTIFIED" if future_lower > envelope.future_trace_radius else "AMBIGUOUS"
    elif future_lower > envelope.future_trace_radius:
        evidence = "FULL_MODULE_RESOLVABLE"
    else:
        evidence = "AMBIGUOUS"
    incremental = float(dimension) * float(amplitude) ** 2
    return ProbeStep(
        amplitude=float(amplitude),
        incremental_energy=incremental,
        cumulative_energy=float(cumulative_energy_before) + incremental,
        noise_template=noise_kind,
        noise_norm=noise_norm,
        measurement_valid=valid,
        estimate_singular_values=tuple(float(value) for value in padded),
        singular_error_radius=scaled_error,
        s_min_lower=s_min_lower,
        s_min_upper=s_min_upper,
        s_max_lower=s_max_lower,
        s_max_upper=s_max_upper,
        future_loss_lower=future_lower,
        future_loss_upper=future_upper,
        evidence=evidence,
    )


def memory_energy_requirement(
    context: EscrowProbeContext,
    finite: dict[str, Any],
) -> dict[str, float]:
    activation_per_scalar = float(_fraction(finite["memory_activation_energy_per_scalar"]))
    maintenance_per_scalar_return = float(_fraction(finite["memory_maintenance_energy_per_scalar_return"]))
    reserve_returns = int(finite["memory_maintenance_reserve_returns"])
    activation = context.escrow_scalar_rank * activation_per_scalar
    maintenance = context.escrow_scalar_rank * maintenance_per_scalar_return * reserve_returns
    return {
        "activation": activation,
        "maintenance_reserve": maintenance,
        "total": activation + maintenance,
        "promoted_scalar_rank": float(context.escrow_scalar_rank),
        "reserve_returns": float(reserve_returns),
    }


def run_energy_bounded_decision(
    hidden: HiddenResponse,
    envelope: ResolutionEnvelope,
    context: EscrowProbeContext,
    finite: dict[str, Any],
    initial_state: str,
    probe_budget: float,
    memory_budget: float,
    residual_radius: float,
    noise_kind: str,
    amplitudes: Iterable[float] | None = None,
    noise_seed: int = 0,
) -> dict[str, object]:
    if initial_state not in {"SEALED", "OPEN"}:
        raise ValueError("initial_state must be SEALED or OPEN")
    schedule = [float(value) for value in (amplitudes or finite["probe_amplitudes"])]
    memory = memory_energy_requirement(context, finite)
    memory_feasible = float(memory_budget) + 1e-15 >= memory["total"]
    steps: list[ProbeStep] = []
    cumulative = 0.0
    terminal_evidence = "AMBIGUOUS"
    budget_exhausted = False

    for index, amplitude in enumerate(schedule):
        energy = hidden.response.shape[1] * amplitude * amplitude
        if cumulative + energy > float(probe_budget) + 1e-12:
            budget_exhausted = True
            break
        step = probe_step(
            hidden,
            envelope,
            amplitude,
            cumulative,
            residual_radius,
            noise_kind,
            noise_seed + index,
        )
        steps.append(step)
        cumulative = step.cumulative_energy
        terminal_evidence = step.evidence
        if terminal_evidence in {
            "FULL_MODULE_RESOLVABLE",
            "ALL_ESCROW_SUBRESOLUTION",
            "NOISE_BOUND_VIOLATION",
        }:
            break

    if not steps:
        terminal_evidence = "AMBIGUOUS"
        budget_exhausted = True

    state_after = initial_state
    event: str
    if terminal_evidence == "NOISE_BOUND_VIOLATION":
        event = "REFUSED_NOISE_BOUND_VIOLATION"
    elif terminal_evidence == "FULL_MODULE_RESOLVABLE":
        if initial_state == "OPEN":
            event = "KEEP_OPEN_CERTIFIED"
        elif memory_feasible:
            event = "REOPEN"
            state_after = "OPEN"
        else:
            event = "DETECTED_MEMORY_LIMITED"
    elif terminal_evidence == "ALL_ESCROW_SUBRESOLUTION":
        if initial_state == "OPEN":
            event = "RESEAL"
            state_after = "SEALED"
        else:
            event = "KEEP_SEALED_CERTIFIED"
    else:
        if initial_state == "OPEN":
            event = "KEEP_OPEN_HYSTERESIS"
        else:
            event = "KEEP_SEALED_ESCROW_AMBIGUOUS"
        if budget_exhausted:
            event += "_ENERGY_LIMITED"

    next_amplitude = schedule[len(steps)] if len(steps) < len(schedule) else None
    return {
        "initial_state": initial_state,
        "state_after": state_after,
        "event": event,
        "terminal_evidence": terminal_evidence,
        "probe_budget": float(probe_budget),
        "probe_energy_used": cumulative,
        "probe_energy_remaining": max(0.0, float(probe_budget) - cumulative),
        "budget_exhausted": budget_exhausted,
        "next_amplitude_not_affordable_or_unavailable": next_amplitude,
        "memory_budget": float(memory_budget),
        "memory_required": memory,
        "memory_feasible": memory_feasible,
        "residual_radius": float(residual_radius),
        "future_resolution_radius": envelope.future_trace_radius,
        "measurement_bound_valid": all(step.measurement_valid for step in steps),
        "steps": [step.to_dict() for step in steps],
        "last_interval": None
        if not steps
        else {
            "future_loss_lower": steps[-1].future_loss_lower,
            "future_loss_upper": steps[-1].future_loss_upper,
            "resolution_radius": envelope.future_trace_radius,
        },
        "hysteresis_rule": {
            "reopen": "lower future-loss bound exceeds one derived resolution ball",
            "reseal": "upper future-loss bound lies inside the derived resolution ball",
            "hold": "otherwise retain the previous state",
            "manual_dual_thresholds": False,
        },
    }


def oracle_certificate_energy(
    hidden: HiddenResponse,
    envelope: ResolutionEnvelope,
    residual_radius: float,
) -> dict[str, object]:
    dimension = hidden.response.shape[1]
    threshold = envelope.future_trace_radius / float(residual_radius)
    if hidden.s_min > threshold:
        margin = hidden.s_min - threshold
        kind = "reopen"
    elif hidden.s_max < threshold:
        margin = threshold - hidden.s_max
        kind = "reseal"
    else:
        return {
            "kind": "intrinsically_ambiguous_between_orientations",
            "margin": 0.0,
            "minimum_probe_energy": float("inf"),
        }
    # Worst-case measured singular value may move once and the certified interval
    # expands once more. Hence 2*error < margin is sufficient for every bounded
    # noise direction.
    required_amplitude = 2.0 * envelope.probe_matrix_radius / margin
    return {
        "kind": kind,
        "margin": margin,
        "required_amplitude_strict": required_amplitude,
        "minimum_probe_energy_strict": dimension * required_amplitude**2,
    }


def exact_live_escrow_certificate(
    base_raw: dict[str, object],
    context: EscrowProbeContext,
    epsilon: Fraction,
    refinement: int,
    horizon: int,
    steps: int,
) -> dict[str, object]:
    network = star_with_break(base_raw, epsilon, name="live_escrow_probe")
    monodromy = network.emergent_monodromy(int(refinement))
    full_basis = context.full_basis_exact
    transition = induced_transition(full_basis, monodromy)
    future = network.future_response(int(horizon), int(refinement))
    future_decoder = decoder_for_row_basis(future, full_basis)

    rank = len(full_basis)
    seed = tuple(Fraction(index + 1, index + 2) for index in range(rank))
    current = tuple((value,) for value in seed)
    updated_rows: list[dict[str, object]] = []
    for step in range(int(steps) + 1):
        exact_future = matmul(future_decoder, current)
        updated_rows.append(
            {
                "step": step,
                "memory": [str(row[0]) for row in current],
                "future_signature": [str(row[0]) for row in exact_future],
            }
        )
        current = matmul(transition, current)

    own_rank = context.own_scalar_rank
    transition_float = float_matrix(transition)
    seed_float = np.asarray([float(value) for value in seed], dtype=float)
    live = seed_float.copy()
    frozen = seed_float.copy()
    future_decoder_float = float_matrix(future_decoder)
    frozen_errors: list[float] = []
    for _ in range(int(steps)):
        live = transition_float @ live
        next_frozen = frozen.copy()
        next_frozen[:own_rank] = transition_float[:own_rank, :own_rank] @ frozen[:own_rank]
        # escrow coordinates are deliberately not updated in the control.
        frozen = next_frozen
        frozen_errors.append(float(np.linalg.norm(future_decoder_float @ (live - frozen))))

    return {
        "epsilon": str(epsilon),
        "steps": int(steps),
        "exact_transition_available": True,
        "exact_live_update_rows": updated_rows,
        "live_escrow_rank_preserved": len(transition) == rank and all(len(row) == rank for row in transition),
        "frozen_escrow_future_errors": frozen_errors,
        "frozen_escrow_eventually_fails": any(value > 1e-12 for value in frozen_errors),
    }


def proper_rechart_gain_certificate(hidden: HiddenResponse, probe_bank: np.ndarray) -> dict[str, object]:
    dimension = probe_bank.shape[0]
    chart = np.eye(dimension)
    if dimension >= 2:
        chart[0, 1] = 1.0
    chart_inverse = np.linalg.inv(chart)
    transformed_future = hidden.response @ np.linalg.pinv(probe_bank) @ chart_inverse
    transformed_probe = chart @ probe_bank
    transformed_response = transformed_future @ transformed_probe
    return {
        "base_singular_values": list(hidden.singular_values),
        "chart_singular_values": [float(value) for value in np.linalg.svd(transformed_response, compute_uv=False)],
        "response_difference": float(np.linalg.norm(transformed_response - hidden.response)),
        "physical_metric_preserved": float(
            np.linalg.norm(
                transformed_probe.T @ (chart_inverse.T @ chart_inverse) @ transformed_probe
                - np.eye(probe_bank.shape[1])
            )
        ),
    }
