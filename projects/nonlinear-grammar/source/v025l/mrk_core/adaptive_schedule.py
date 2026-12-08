from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import sqrt
from typing import Any, Iterable, Sequence

import numpy as np

from .finite_resolution import EscrowProbeContext, build_escrow_probe_context
from .network import LinearReturnNetwork, Port


def _fraction(value: object) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    return Fraction(str(value))


def _serialize_fraction(value: Fraction) -> str:
    return str(value)


def _serialize_array(value: np.ndarray) -> list[float] | list[list[float]]:
    array = np.asarray(value, dtype=float)
    if array.ndim == 1:
        return [float(item) for item in array]
    return [[float(item) for item in row] for row in array]


@dataclass(frozen=True, order=True)
class RelationState:
    """One finite-model hypothesis at the beginning of a full return.

    `common` changes both relation strengths in the same direction. `difference`
    changes them oppositely. The two velocities are held constant during a
    campaign, while the strengths drift linearly inside every measured return.
    """

    common: Fraction
    difference: Fraction
    common_velocity: Fraction
    difference_velocity: Fraction

    def end_of_return(self) -> "RelationState":
        return RelationState(
            self.common + self.common_velocity,
            self.difference + self.difference_velocity,
            self.common_velocity,
            self.difference_velocity,
        )

    def at_fraction(self, alpha: Fraction) -> tuple[Fraction, Fraction]:
        return (
            self.common + alpha * self.common_velocity,
            self.difference + alpha * self.difference_velocity,
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "common": _serialize_fraction(self.common),
            "difference": _serialize_fraction(self.difference),
            "common_velocity": _serialize_fraction(self.common_velocity),
            "difference_velocity": _serialize_fraction(self.difference_velocity),
            "common_float": float(self.common),
            "difference_float": float(self.difference),
            "common_velocity_float": float(self.common_velocity),
            "difference_velocity_float": float(self.difference_velocity),
        }


@dataclass(frozen=True)
class PerspectivePort:
    name: str
    family: str
    conjugate_direction: str
    row: np.ndarray
    access_energy: float
    noise_scale: float

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "family": self.family,
            "conjugate_direction": self.conjugate_direction,
            "access_energy": self.access_energy,
            "noise_scale": self.noise_scale,
            "row": _serialize_array(self.row),
        }


@dataclass(frozen=True)
class AdaptiveContext:
    escrow: EscrowProbeContext
    ring_count: int
    base_strength: Fraction
    ports: tuple[PerspectivePort, ...]
    probe_dimension: int
    per_read_radius: float
    unit_row_error_radius: float
    future_allocation_radius: float
    target_matrix_radius: float
    baseline_rows: tuple[tuple[str, tuple[float, ...]], ...]

    def port(self, name: str) -> PerspectivePort:
        return next(item for item in self.ports if item.name == name)

    def baseline_row(self, name: str) -> np.ndarray:
        raw = dict(self.baseline_rows)[name]
        return np.asarray(raw, dtype=float)

    def to_dict(self) -> dict[str, object]:
        return {
            "ring_count": self.ring_count,
            "base_strength": str(self.base_strength),
            "probe_dimension": self.probe_dimension,
            "per_read_radius": self.per_read_radius,
            "unit_row_error_radius": self.unit_row_error_radius,
            "future_allocation_radius": self.future_allocation_radius,
            "target_matrix_radius": self.target_matrix_radius,
            "ports": [item.to_dict() for item in self.ports],
            "baseline_rows": {name: list(row) for name, row in self.baseline_rows},
            "escrow_scalar_rank": self.escrow.escrow_scalar_rank,
            "escrow_module_rank": self.escrow.escrow_module_rank,
        }


@dataclass(frozen=True)
class CandidateAction:
    port_name: str
    perspective_family: str
    conjugate_direction: str
    amplitude: float
    energy_cost: float
    row_error_radius: float
    guaranteed_width_drop: float
    worst_posterior_width: float
    guaranteed_class_drop: int
    worst_posterior_class_count: int
    scaffold_gain: int
    pair_completion_gain: int
    source: str

    def to_dict(self) -> dict[str, object]:
        return {
            "port_name": self.port_name,
            "perspective_family": self.perspective_family,
            "conjugate_direction": self.conjugate_direction,
            "amplitude": self.amplitude,
            "energy_cost": self.energy_cost,
            "row_error_radius": self.row_error_radius,
            "guaranteed_width_drop": self.guaranteed_width_drop,
            "worst_posterior_width": self.worst_posterior_width,
            "guaranteed_class_drop": self.guaranteed_class_drop,
            "worst_posterior_class_count": self.worst_posterior_class_count,
            "scaffold_gain": self.scaffold_gain,
            "pair_completion_gain": self.pair_completion_gain,
            "source": self.source,
        }


@dataclass(frozen=True)
class SchedulerDecision:
    status: str
    action: CandidateAction | None
    current_width: float
    current_class_count: int
    structurally_identifiable: bool
    structural_hidden_width: float
    minimum_informative_energy: float | None
    resource_capacity_sufficient: bool
    missing_scaffold_ports: tuple[str, ...]
    suggested_additional_ports: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "action": None if self.action is None else self.action.to_dict(),
            "current_width": self.current_width,
            "current_class_count": self.current_class_count,
            "structurally_identifiable": self.structurally_identifiable,
            "structural_hidden_width": self.structural_hidden_width,
            "minimum_informative_energy": self.minimum_informative_energy,
            "resource_capacity_sufficient": self.resource_capacity_sufficient,
            "missing_scaffold_ports": list(self.missing_scaffold_ports),
            "suggested_additional_ports": list(self.suggested_additional_ports),
        }


def _q_shear_matrix(ring_count: int, amount: float) -> np.ndarray:
    matrix = np.eye(2 * int(ring_count), dtype=float)
    for ring in range(int(ring_count)):
        matrix[2 * ring, 2 * ring + 1] += float(amount)
    return matrix


def _p_shear_matrix(ring_count: int, amount: float) -> np.ndarray:
    matrix = np.eye(2 * int(ring_count), dtype=float)
    for ring in range(int(ring_count)):
        matrix[2 * ring + 1, 2 * ring] += float(amount)
    return matrix


def _edge_kick_matrix(
    ring_count: int,
    strengths: Sequence[tuple[int, int, float]],
    scale: float,
) -> np.ndarray:
    """Sequential edge kicks, matching the exact primitive order."""

    matrix = np.eye(2 * int(ring_count), dtype=float)
    for left, right, strength in strengths:
        kick = np.eye(2 * int(ring_count), dtype=float)
        coefficient = float(strength) * float(scale)
        kick[2 * left + 1, 2 * left] -= coefficient
        kick[2 * left + 1, 2 * right] += coefficient
        kick[2 * right + 1, 2 * left] += coefficient
        kick[2 * right + 1, 2 * right] -= coefficient
        matrix = kick @ matrix
    return matrix


def _quarter_matrix(
    ring_count: int,
    strengths: Sequence[tuple[int, int, float]],
    refinement: int,
) -> np.ndarray:
    pieces = int(refinement)
    if pieces <= 0:
        raise ValueError("refinement must be positive")
    matrix = np.eye(2 * int(ring_count), dtype=float)
    edge_scale = 1.0 / float(3 * pieces)
    stages = (
        ("q", -1.0 / pieces),
        ("p", 1.0 / pieces),
        ("q", -1.0 / pieces),
    )
    for kind, amount in stages:
        for _ in range(pieces):
            shear = _q_shear_matrix(ring_count, amount) if kind == "q" else _p_shear_matrix(ring_count, amount)
            kick = _edge_kick_matrix(ring_count, strengths, edge_scale)
            matrix = kick @ shear @ matrix
    return matrix


@lru_cache(maxsize=None)
def _drifting_monodromy_cached(
    ring_count: int,
    base_strength: Fraction,
    common: Fraction,
    difference: Fraction,
    common_velocity: Fraction,
    difference_velocity: Fraction,
    refinement: int,
) -> tuple[tuple[float, ...], ...]:
    matrix = np.eye(2 * int(ring_count), dtype=float)
    state = RelationState(common, difference, common_velocity, difference_velocity)
    for quarter in range(4):
        alpha = Fraction(2 * quarter + 1, 8)
        common_value, difference_value = state.at_fraction(alpha)
        strengths = (
            (0, 1, float(base_strength + common_value + difference_value)),
            (0, 2, float(base_strength + common_value - difference_value)),
        )
        matrix = _quarter_matrix(ring_count, strengths, refinement) @ matrix
    return tuple(tuple(float(value) for value in row) for row in matrix)


def drifting_monodromy(
    context: AdaptiveContext,
    state: RelationState,
    refinement: int,
) -> np.ndarray:
    return np.asarray(
        _drifting_monodromy_cached(
            context.ring_count,
            context.base_strength,
            state.common,
            state.difference,
            state.common_velocity,
            state.difference_velocity,
            int(refinement),
        ),
        dtype=float,
    )


@lru_cache(maxsize=None)
def _response_row_cached(
    port_name: str,
    port_row: tuple[float, ...],
    probe_bank: tuple[tuple[float, ...], ...],
    ring_count: int,
    base_strength: Fraction,
    common: Fraction,
    difference: Fraction,
    common_velocity: Fraction,
    difference_velocity: Fraction,
    refinement: int,
) -> tuple[float, ...]:
    monodromy = np.asarray(
        _drifting_monodromy_cached(
            ring_count,
            base_strength,
            common,
            difference,
            common_velocity,
            difference_velocity,
            int(refinement),
        ),
        dtype=float,
    )
    row = np.asarray(port_row, dtype=float) @ monodromy @ np.asarray(probe_bank, dtype=float)
    return tuple(float(value) for value in row)


def response_row(
    context: AdaptiveContext,
    state: RelationState,
    port_name: str,
    refinement: int,
) -> np.ndarray:
    port = context.port(port_name)
    raw = _response_row_cached(
        port.name,
        tuple(float(value) for value in port.row),
        tuple(tuple(float(value) for value in row) for row in context.escrow.probe_bank),
        context.ring_count,
        context.base_strength,
        state.common,
        state.difference,
        state.common_velocity,
        state.difference_velocity,
        int(refinement),
    )
    return np.asarray(raw, dtype=float)


def build_adaptive_context(config: dict[str, Any]) -> AdaptiveContext:
    adaptive = config["adaptive_schedule"]
    escrow = build_escrow_probe_context(config)
    base_name = str(adaptive["base_network"])
    base_raw = next(raw for raw in config["linear_networks"] if str(raw["name"]) == base_name)
    network = LinearReturnNetwork.from_dict(base_raw)

    access = adaptive["port_access_energy"]
    noise_scale = adaptive["port_noise_scale"]
    raw_ports = adaptive["perspective_ports"]
    ports: list[PerspectivePort] = []
    for raw in raw_ports:
        port = Port.from_dict(raw)
        row = np.asarray([float(value) for value in network.port_row(port)], dtype=float)
        name = str(raw["name"])
        ports.append(
            PerspectivePort(
                name=name,
                family=str(raw["family"]),
                conjugate_direction=str(raw["conjugate_direction"]),
                row=row,
                access_energy=float(_fraction(access[name])),
                noise_scale=float(_fraction(noise_scale[name])),
            )
        )

    sensor = float(_fraction(adaptive["sensor_noise_bound"]))
    quantization = float(_fraction(adaptive["quantization_step"]))
    per_read = sensor + quantization / 2.0
    probe_dimension = escrow.probe_bank.shape[1]
    difference_reads = int(adaptive["difference_read_count"])
    unit_row_error = difference_reads * per_read * sqrt(probe_dimension)
    future_radius = per_read * sqrt(2.0)
    target_radius = unit_row_error

    provisional = AdaptiveContext(
        escrow=escrow,
        ring_count=network.ring_count,
        base_strength=_fraction(adaptive["base_strength"]),
        ports=tuple(ports),
        probe_dimension=probe_dimension,
        per_read_radius=per_read,
        unit_row_error_radius=unit_row_error,
        future_allocation_radius=future_radius,
        target_matrix_radius=target_radius,
        baseline_rows=tuple(),
    )
    zero = RelationState(Fraction(0), Fraction(0), Fraction(0), Fraction(0))
    baseline = tuple(
        (port.name, tuple(float(value) for value in response_row(provisional, zero, port.name, int(adaptive["refinement"]))))
        for port in ports
    )
    return AdaptiveContext(
        escrow=escrow,
        ring_count=network.ring_count,
        base_strength=_fraction(adaptive["base_strength"]),
        ports=tuple(ports),
        probe_dimension=probe_dimension,
        per_read_radius=per_read,
        unit_row_error_radius=unit_row_error,
        future_allocation_radius=future_radius,
        target_matrix_radius=target_radius,
        baseline_rows=baseline,
    )


def hypothesis_grid(adaptive: dict[str, Any], prior: dict[str, Any] | None = None) -> tuple[RelationState, ...]:
    model = adaptive["hypothesis_grid"]
    prior = prior or {}
    common_indices = prior.get("common_indices", model["common_indices"])
    difference_indices = prior.get("difference_indices", model["difference_indices"])
    common_velocity_indices = prior.get("common_velocity_indices", model["common_velocity_indices"])
    difference_velocity_indices = prior.get("difference_velocity_indices", model["difference_velocity_indices"])
    position_quantum = _fraction(model["position_quantum"])
    velocity_quantum = _fraction(model["velocity_quantum"])
    states = {
        RelationState(
            int(common_index) * position_quantum,
            int(difference_index) * position_quantum,
            int(common_velocity_index) * velocity_quantum,
            int(difference_velocity_index) * velocity_quantum,
        )
        for common_index in common_indices
        for difference_index in difference_indices
        for common_velocity_index in common_velocity_indices
        for difference_velocity_index in difference_velocity_indices
    }
    return tuple(sorted(states))


def state_from_indices(adaptive: dict[str, Any], raw: dict[str, object]) -> RelationState:
    model = adaptive["hypothesis_grid"]
    position_quantum = _fraction(model["position_quantum"])
    velocity_quantum = _fraction(model["velocity_quantum"])
    return RelationState(
        int(raw["common_index"]) * position_quantum,
        int(raw["difference_index"]) * position_quantum,
        int(raw["common_velocity_index"]) * velocity_quantum,
        int(raw["difference_velocity_index"]) * velocity_quantum,
    )


def target_signature(
    context: AdaptiveContext,
    state: RelationState,
    refinement: int,
) -> np.ndarray:
    values: list[float] = []
    for port in context.ports:
        delta = response_row(context, state, port.name, refinement) - context.baseline_row(port.name)
        values.extend(float(value) / context.target_matrix_radius for value in delta)
    return np.asarray(values, dtype=float)


def target_matrix(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    refinement: int,
) -> np.ndarray:
    return np.vstack([target_signature(context, state, refinement) for state in states])


def _box_width(values: np.ndarray) -> float:
    if values.shape[0] <= 1:
        return 0.0
    return float(np.max(np.ptp(values, axis=0)))


def future_set_width(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    refinement: int,
) -> float:
    if not states:
        return float("inf")
    return _box_width(target_matrix(context, states, refinement))


def allocation_class(
    context: AdaptiveContext,
    state: RelationState,
    refinement: int,
) -> str:
    matrix = np.vstack(
        [
            response_row(context, state, "sum_q", refinement),
            response_row(context, state, "sum_p", refinement),
        ]
    )
    singular = np.linalg.svd(matrix, compute_uv=False)
    if float(singular[0]) <= context.future_allocation_radius:
        return "SEALED"
    if float(singular[-1]) > context.future_allocation_radius:
        return "OPEN"
    return "BOUNDARY"


def _sign_label(value: Fraction, prefix: str) -> str:
    if value == 0:
        return f"{prefix}0"
    return f"{prefix}+" if value > 0 else f"{prefix}-"


def future_class(
    context: AdaptiveContext,
    state: RelationState,
    refinement: int,
) -> tuple[str, str, str, str, str]:
    return (
        allocation_class(context, state, refinement),
        _sign_label(state.common, "C"),
        _sign_label(state.difference, "D"),
        _sign_label(state.common_velocity, "VC"),
        _sign_label(state.difference_velocity, "VD"),
    )


def _class_count(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    refinement: int,
) -> int:
    return len({future_class(context, state, refinement) for state in states})


def _critical_amplitudes(
    predictions: np.ndarray,
    unit_error: float,
    adaptive: dict[str, Any],
) -> tuple[float, ...]:
    count = predictions.shape[0]
    separations: list[float] = []
    for index in range(count):
        distances = np.linalg.norm(predictions[index + 1 :] - predictions[index], axis=1)
        separations.extend(float(value) for value in distances if value > 1e-14)
    if not separations:
        return tuple()
    safety = float(_fraction(adaptive["critical_amplitude_safety_factor"]))
    maximum = float(_fraction(adaptive["maximum_probe_amplitude"]))
    critical = sorted(
        {
            round(2.0 * float(unit_error) * safety / separation, 12)
            for separation in separations
            if 0 < 2.0 * float(unit_error) * safety / separation <= maximum
        }
    )
    limit = int(adaptive["maximum_critical_amplitudes_per_port"])
    if len(critical) > limit:
        indices = np.linspace(0, len(critical) - 1, limit).round().astype(int)
        critical = [critical[index] for index in sorted(set(int(value) for value in indices))]
    return tuple(float(value) for value in critical)


def _validation_amplitude(context: AdaptiveContext, adaptive: dict[str, Any], port: PerspectivePort) -> float:
    fraction = float(_fraction(adaptive["validation_error_fraction_of_target_radius"]))
    if not 0 < fraction < 1:
        raise ValueError("validation error fraction must lie in (0,1)")
    target = context.target_matrix_radius * fraction
    amplitude = context.unit_row_error_radius * port.noise_scale / target
    return min(float(_fraction(adaptive["maximum_probe_amplitude"])), float(amplitude))


def _action_energy(context: AdaptiveContext, port: PerspectivePort, amplitude: float) -> float:
    return context.probe_dimension * float(amplitude) ** 2 + port.access_energy


def _action_metrics(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    target_values: np.ndarray,
    port: PerspectivePort,
    amplitude: float,
    refinement: int,
    seen_ports: set[str],
) -> CandidateAction:
    predictions = np.vstack([response_row(context, state, port.name, refinement) for state in states])
    error = context.unit_row_error_radius * port.noise_scale / float(amplitude)
    current_width = _box_width(target_values)
    current_classes = _class_count(context, states, refinement)
    worst_width = 0.0
    worst_classes = 0
    labels = [future_class(context, state, refinement) for state in states]
    for index in range(len(states)):
        mask = np.linalg.norm(predictions - predictions[index], axis=1) <= 2.0 * error + 1e-12
        posterior = target_values[mask]
        worst_width = max(worst_width, _box_width(posterior))
        worst_classes = max(worst_classes, len({label for label, keep in zip(labels, mask) if bool(keep)}))

    family_peer = next(
        (item.name for item in context.ports if item.family == port.family and item.name != port.name),
        None,
    )
    pair_completion = int(port.name not in seen_ports and family_peer is not None and family_peer in seen_ports)
    scaffold_gain = int(port.name not in seen_ports)
    return CandidateAction(
        port_name=port.name,
        perspective_family=port.family,
        conjugate_direction=port.conjugate_direction,
        amplitude=float(amplitude),
        energy_cost=_action_energy(context, port, amplitude),
        row_error_radius=error,
        guaranteed_width_drop=max(0.0, current_width - worst_width),
        worst_posterior_width=worst_width,
        guaranteed_class_drop=max(0, current_classes - worst_classes),
        worst_posterior_class_count=worst_classes,
        scaffold_gain=scaffold_gain,
        pair_completion_gain=pair_completion,
        source="critical_separation",
    )


def structural_identifiability(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    allowed_ports: Sequence[str],
    refinement: int,
) -> dict[str, object]:
    if not states:
        return {
            "identifiable": False,
            "worst_hidden_target_width": float("inf"),
            "equivalence_class_count": 0,
            "suggested_additional_ports": [],
        }
    target_values = target_matrix(context, states, refinement)
    signatures = np.hstack(
        [np.vstack([response_row(context, state, name, refinement) for state in states]) for name in allowed_ports]
    )
    groups: dict[tuple[float, ...], list[int]] = {}
    decimals = 12
    for index, signature in enumerate(signatures):
        key = tuple(float(round(value, decimals)) for value in signature)
        groups.setdefault(key, []).append(index)
    hidden_width = max(_box_width(target_values[indices]) for indices in groups.values())
    identifiable = hidden_width <= 1e-10

    absent = [port.name for port in context.ports if port.name not in allowed_ports]
    suggestions: list[tuple[float, str]] = []
    for name in absent:
        candidate = structural_identifiability_no_suggestions(
            context,
            states,
            tuple(allowed_ports) + (name,),
            refinement,
        )
        suggestions.append((float(candidate["worst_hidden_target_width"]), name))
    suggestions.sort(key=lambda item: (item[0], item[1]))
    return {
        "identifiable": identifiable,
        "worst_hidden_target_width": hidden_width,
        "equivalence_class_count": len(groups),
        "suggested_additional_ports": [name for _, name in suggestions],
    }


def structural_identifiability_no_suggestions(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    allowed_ports: Sequence[str],
    refinement: int,
) -> dict[str, object]:
    target_values = target_matrix(context, states, refinement)
    signatures = np.hstack(
        [np.vstack([response_row(context, state, name, refinement) for state in states]) for name in allowed_ports]
    )
    groups: dict[tuple[float, ...], list[int]] = {}
    for index, signature in enumerate(signatures):
        key = tuple(float(round(value, 12)) for value in signature)
        groups.setdefault(key, []).append(index)
    hidden_width = max(_box_width(target_values[indices]) for indices in groups.values())
    return {
        "identifiable": hidden_width <= 1e-10,
        "worst_hidden_target_width": hidden_width,
        "equivalence_class_count": len(groups),
    }


def choose_probe_action(
    context: AdaptiveContext,
    adaptive: dict[str, Any],
    states: Sequence[RelationState],
    allowed_ports: Sequence[str],
    available_energy: float,
    storage_capacity: float,
    seen_ports: Iterable[str],
) -> SchedulerDecision:
    refinement = int(adaptive["refinement"])
    seen = set(seen_ports)
    target_values = target_matrix(context, states, refinement)
    current_width = _box_width(target_values)
    current_classes = _class_count(context, states, refinement)
    required = tuple(name for name in adaptive["required_scaffold_ports"] if name in allowed_ports)
    missing = tuple(name for name in required if name not in seen)
    structural = structural_identifiability(context, states, allowed_ports, refinement)

    candidates: list[CandidateAction] = []
    all_action_costs: list[float] = []
    for name in allowed_ports:
        port = context.port(name)
        predictions = np.vstack([response_row(context, state, name, refinement) for state in states])
        unit_error = context.unit_row_error_radius * port.noise_scale
        amplitudes = list(_critical_amplitudes(predictions, unit_error, adaptive))
        if name in missing:
            amplitudes.append(_validation_amplitude(context, adaptive, port))
        for amplitude in sorted(set(round(value, 12) for value in amplitudes if value > 0)):
            action = _action_metrics(
                context,
                states,
                target_values,
                port,
                amplitude,
                refinement,
                seen,
            )
            if action.source == "critical_separation" and action.guaranteed_width_drop <= 1e-12 and action.scaffold_gain:
                action = CandidateAction(**{**action.__dict__, "source": "scaffold_validation"})
            all_action_costs.append(action.energy_cost)
            if action.energy_cost <= float(available_energy) + 1e-12:
                if (
                    action.guaranteed_width_drop > 1e-12
                    or action.guaranteed_class_drop > 0
                    or action.scaffold_gain > 0
                ):
                    candidates.append(action)

    def action_key(action: CandidateAction) -> tuple[float, ...]:
        return (
            float(action.guaranteed_class_drop),
            round(float(action.guaranteed_width_drop), 12),
            float(action.pair_completion_gain),
            float(action.scaffold_gain),
            -round(float(action.energy_cost), 12),
        )

    action = max(candidates, key=action_key) if candidates else None
    minimum = min(all_action_costs) if all_action_costs else None
    capacity_sufficient = minimum is not None and minimum <= float(storage_capacity) + 1e-12

    if action is not None:
        status = "PROBE_SELECTED"
    elif current_width <= 1.0 and not missing:
        status = "FUTURE_SET_WITHIN_ONE_RESOLUTION_BALL"
    elif not bool(structural["identifiable"]):
        status = "UNDECIDABLE_IN_CURRENT_CHANNEL_NEEDS_PERSPECTIVE_SCAFFOLD"
    elif minimum is not None and minimum > float(available_energy) + 1e-12 and capacity_sufficient:
        status = "UNDECIDABLE_NOW_WAIT_RESOURCE_REPLENISHMENT"
    elif minimum is not None and not capacity_sufficient:
        status = "RESOURCE_CEILING_PREVENTS_CERTIFICATE"
    else:
        status = "NO_POSITIVE_GUARANTEED_CONTRACTION_AT_CURRENT_RESOLUTION"

    return SchedulerDecision(
        status=status,
        action=action,
        current_width=current_width,
        current_class_count=current_classes,
        structurally_identifiable=bool(structural["identifiable"]),
        structural_hidden_width=float(structural["worst_hidden_target_width"]),
        minimum_informative_energy=minimum,
        resource_capacity_sufficient=capacity_sufficient,
        missing_scaffold_ports=missing,
        suggested_additional_ports=tuple(str(value) for value in structural["suggested_additional_ports"]),
    )


def _noise_vector(
    true_prediction: np.ndarray,
    competing_predictions: np.ndarray,
    radius: float,
    kind: str,
    seed: int,
) -> np.ndarray:
    if kind == "zero":
        return np.zeros_like(true_prediction)
    if kind == "random":
        raw = np.random.default_rng(int(seed)).normal(size=true_prediction.shape)
    elif kind == "checkerboard":
        raw = np.asarray([1.0 if index % 2 == 0 else -1.0 for index in range(len(true_prediction))])
    elif kind == "adversarial_nearest":
        deltas = competing_predictions - true_prediction
        norms = np.linalg.norm(deltas, axis=1)
        valid = np.where(norms > 1e-14)[0]
        if len(valid) == 0:
            raw = np.ones_like(true_prediction)
        else:
            nearest = valid[int(np.argmin(norms[valid]))]
            raw = deltas[nearest]
    elif kind == "invalid_overbound":
        raw = np.ones_like(true_prediction)
        norm = float(np.linalg.norm(raw))
        return raw * (1.5 * float(radius) / norm)
    else:
        raise ValueError(f"unsupported adaptive noise kind: {kind}")
    norm = float(np.linalg.norm(raw))
    if norm == 0:
        return np.zeros_like(true_prediction)
    return raw * (0.95 * float(radius) / norm)


def measure_action(
    context: AdaptiveContext,
    action: CandidateAction,
    true_state: RelationState,
    states: Sequence[RelationState],
    refinement: int,
    noise_kind: str,
    noise_seed: int,
) -> dict[str, object]:
    truth = response_row(context, true_state, action.port_name, refinement)
    predictions = np.vstack([response_row(context, state, action.port_name, refinement) for state in states])
    noise = _noise_vector(truth, predictions, action.row_error_radius, noise_kind, noise_seed)
    estimate = truth + noise
    valid = float(np.linalg.norm(noise)) <= action.row_error_radius + 1e-12
    posterior = tuple(
        state
        for state, prediction in zip(states, predictions)
        if float(np.linalg.norm(prediction - estimate)) <= action.row_error_radius + 1e-12
    )
    return {
        "truth": _serialize_array(truth),
        "estimate": _serialize_array(estimate),
        "noise": _serialize_array(noise),
        "noise_norm": float(np.linalg.norm(noise)),
        "noise_bound": action.row_error_radius,
        "measurement_valid": valid,
        "posterior": posterior,
        "true_state_retained": true_state in posterior,
    }


def scaffold_certificate(
    context: AdaptiveContext,
    state: RelationState,
    refinement: int,
) -> dict[str, object]:
    rows = {port.name: response_row(context, state, port.name, refinement) for port in context.ports}
    sum_matrix = np.vstack([rows["sum_q"], rows["sum_p"]])
    diff_matrix = np.vstack([rows["diff_q"], rows["diff_p"]])
    return {
        "state": state.to_dict(),
        "individual_scalar_ranks": {name: int(np.linalg.matrix_rank(row.reshape(1, -1), tol=1e-12)) for name, row in rows.items()},
        "sum_pair_rank": int(np.linalg.matrix_rank(sum_matrix, tol=1e-12)),
        "difference_pair_rank": int(np.linalg.matrix_rank(diff_matrix, tol=1e-12)),
        "sum_pair_singular_values": [float(value) for value in np.linalg.svd(sum_matrix, compute_uv=False)],
        "difference_pair_singular_values": [float(value) for value in np.linalg.svd(diff_matrix, compute_uv=False)],
        "interpretation": "each scalar perspective is rank one; each conjugate pair can close one oriented relational module",
    }


def exact_static_monodromy_control(
    context: AdaptiveContext,
    config: dict[str, Any],
    state: RelationState,
    refinement: int,
) -> dict[str, object]:
    """Compare the fast matrix generator with the inherited exact primitive."""

    adaptive = config["adaptive_schedule"]
    base_raw = next(raw for raw in config["linear_networks"] if str(raw["name"]) == str(adaptive["base_network"]))
    edges = [dict(item) for item in base_raw["edges"]]
    edges[0]["strength"] = str(context.base_strength + state.common + state.difference)
    edges[1]["strength"] = str(context.base_strength + state.common - state.difference)
    raw = dict(base_raw)
    raw["edges"] = edges
    network = LinearReturnNetwork.from_dict(raw)
    exact = np.asarray([[float(value) for value in row] for row in network.emergent_monodromy(refinement)], dtype=float)
    fast = drifting_monodromy(context, RelationState(state.common, state.difference, Fraction(0), Fraction(0)), refinement)
    return {
        "difference_norm": float(np.linalg.norm(exact - fast, ord=2)),
        "exact_determinant": float(np.linalg.det(exact)),
        "fast_determinant": float(np.linalg.det(fast)),
    }
