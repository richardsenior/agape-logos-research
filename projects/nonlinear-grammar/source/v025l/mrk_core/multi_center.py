from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
from typing import Any, Iterable, Mapping, Sequence

import numpy as np

from .adaptive_schedule import (
    AdaptiveContext,
    CandidateAction,
    PerspectivePort,
    RelationState,
    _class_count,
    _validation_amplitude,
    allocation_class,
    build_adaptive_context,
    choose_probe_action,
    future_set_width,
    measure_action,
    response_row,
)
from .network import LinearReturnNetwork, Port


def _fraction(value: object) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    return Fraction(str(value))


def _canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(value: object) -> str:
    return sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _array_list(value: np.ndarray | Sequence[float]) -> list[float]:
    return [float(item) for item in np.asarray(value, dtype=float).reshape(-1)]


def state_key(state: RelationState) -> tuple[str, str, str, str]:
    return (
        str(state.common),
        str(state.difference),
        str(state.common_velocity),
        str(state.difference_velocity),
    )


def build_multi_center_context(config: dict[str, Any]) -> AdaptiveContext:
    """Extend the inherited observer with local edge perspectives only for v0.25H.

    The v0.25G anchor keeps its original four ports. The multi-center layer adds
    edge-local q/p ports without changing the inherited protocol.
    """

    inherited = build_adaptive_context(config)
    multi = config["multi_center"]
    adaptive = config["adaptive_schedule"]
    base_name = str(multi["base_network"])
    base_raw = next(raw for raw in config["linear_networks"] if str(raw["name"]) == base_name)
    network = LinearReturnNetwork.from_dict(base_raw)
    access = multi["port_access_energy"]
    noise = multi["port_noise_scale"]
    extra: list[PerspectivePort] = []
    for raw in multi["perspective_ports"]:
        port = Port.from_dict(raw)
        name = str(raw["name"])
        extra.append(
            PerspectivePort(
                name=name,
                family=str(raw["family"]),
                conjugate_direction=str(raw["conjugate_direction"]),
                row=np.asarray([float(value) for value in network.port_row(port)], dtype=float),
                access_energy=float(_fraction(access[name])),
                noise_scale=float(_fraction(noise[name])),
            )
        )
    ports = tuple(inherited.ports) + tuple(extra)
    provisional = AdaptiveContext(
        escrow=inherited.escrow,
        ring_count=inherited.ring_count,
        base_strength=inherited.base_strength,
        ports=ports,
        probe_dimension=inherited.probe_dimension,
        per_read_radius=inherited.per_read_radius,
        unit_row_error_radius=inherited.unit_row_error_radius,
        future_allocation_radius=inherited.future_allocation_radius,
        target_matrix_radius=inherited.target_matrix_radius,
        baseline_rows=tuple(),
    )
    zero = RelationState(Fraction(0), Fraction(0), Fraction(0), Fraction(0))
    baseline = tuple(
        (port.name, tuple(float(value) for value in response_row(provisional, zero, port.name, int(adaptive["refinement"]))))
        for port in ports
    )
    return AdaptiveContext(
        escrow=provisional.escrow,
        ring_count=provisional.ring_count,
        base_strength=provisional.base_strength,
        ports=ports,
        probe_dimension=provisional.probe_dimension,
        per_read_radius=provisional.per_read_radius,
        unit_row_error_radius=provisional.unit_row_error_radius,
        future_allocation_radius=provisional.future_allocation_radius,
        target_matrix_radius=provisional.target_matrix_radius,
        baseline_rows=baseline,
    )


@dataclass(frozen=True)
class CenterSpec:
    center_id: str
    allowed_ports: tuple[str, ...]
    required_ports: tuple[str, ...]
    authorized_sources: tuple[str, ...]
    required_for_shared_center: bool
    initial_energy: float
    storage_capacity: float
    energy_inflow: float
    maximum_probe_amplitude: float
    private_prior: Mapping[str, object]

    @staticmethod
    def from_dict(raw: Mapping[str, object]) -> "CenterSpec":
        return CenterSpec(
            center_id=str(raw["center_id"]),
            allowed_ports=tuple(str(value) for value in raw["allowed_ports"]),
            required_ports=tuple(str(value) for value in raw["required_ports"]),
            authorized_sources=tuple(str(value) for value in raw.get("authorized_sources", ())),
            required_for_shared_center=bool(raw.get("required_for_shared_center", True)),
            initial_energy=float(_fraction(raw["initial_energy"])),
            storage_capacity=float(_fraction(raw["storage_capacity"])),
            energy_inflow=float(_fraction(raw["energy_inflow"])),
            maximum_probe_amplitude=float(_fraction(raw.get("maximum_probe_amplitude", "32"))),
            private_prior=dict(raw["private_prior"]),
        )

    def to_public_dict(self) -> dict[str, object]:
        """Public constitution intentionally omits the private prior."""
        return {
            "center_id": self.center_id,
            "allowed_ports": list(self.allowed_ports),
            "required_ports": list(self.required_ports),
            "authorized_sources": list(self.authorized_sources),
            "required_for_shared_center": self.required_for_shared_center,
            "storage_capacity": self.storage_capacity,
            "maximum_probe_amplitude": self.maximum_probe_amplitude,
        }


@dataclass(frozen=True)
class LocalProbeRequest:
    center_id: str
    port_name: str
    perspective_family: str
    conjugate_direction: str
    requested_amplitude: float
    requested_row_error_radius: float
    standalone_actuation_energy: float
    access_energy: float
    standalone_total_energy: float
    guaranteed_width_drop: float
    guaranteed_class_drop: int
    scaffold_gain: int
    pair_completion_gain: int
    source: str

    def to_dict(self) -> dict[str, object]:
        return {
            "center_id": self.center_id,
            "port_name": self.port_name,
            "perspective_family": self.perspective_family,
            "conjugate_direction": self.conjugate_direction,
            "requested_amplitude": self.requested_amplitude,
            "requested_row_error_radius": self.requested_row_error_radius,
            "standalone_actuation_energy": self.standalone_actuation_energy,
            "access_energy": self.access_energy,
            "standalone_total_energy": self.standalone_total_energy,
            "guaranteed_width_drop": self.guaranteed_width_drop,
            "guaranteed_class_drop": self.guaranteed_class_drop,
            "scaffold_gain": self.scaffold_gain,
            "pair_completion_gain": self.pair_completion_gain,
            "source": self.source,
        }


@dataclass(frozen=True)
class SharedProbeAction:
    requests: tuple[LocalProbeRequest, ...]
    physical_amplitude: float
    physical_actuation_energy: float
    actuation_shares: tuple[tuple[str, float], ...]
    access_charges: tuple[tuple[str, float], ...]
    contract_write_charges: tuple[tuple[str, float], ...]
    total_center_charges: tuple[tuple[str, float], ...]
    total_energy: float
    duplicated_same_quality_energy: float
    standalone_requested_energy: float
    guaranteed_shared_width_drop: float
    guaranteed_shared_class_drop: int
    worst_shared_posterior_size: int
    mutual_centers_helped: int
    guaranteed_local_size_drop: tuple[tuple[str, int], ...]
    pair_completion_gain: int
    scaffold_gain: int
    affordable: bool
    source: str

    @property
    def participant_ids(self) -> tuple[str, ...]:
        return tuple(request.center_id for request in self.requests)

    @property
    def port_names(self) -> tuple[str, ...]:
        return tuple(request.port_name for request in self.requests)

    def charge(self, center_id: str) -> float:
        return dict(self.total_center_charges)[center_id]

    def to_dict(self) -> dict[str, object]:
        return {
            "requests": [request.to_dict() for request in self.requests],
            "participant_ids": list(self.participant_ids),
            "port_names": list(self.port_names),
            "physical_amplitude": self.physical_amplitude,
            "physical_actuation_energy": self.physical_actuation_energy,
            "actuation_shares": dict(self.actuation_shares),
            "access_charges": dict(self.access_charges),
            "contract_write_charges": dict(self.contract_write_charges),
            "total_center_charges": dict(self.total_center_charges),
            "total_energy": self.total_energy,
            "duplicated_same_quality_energy": self.duplicated_same_quality_energy,
            "standalone_requested_energy": self.standalone_requested_energy,
            "shared_savings_vs_duplicated_same_quality": self.duplicated_same_quality_energy - self.total_energy,
            "shared_savings_vs_standalone_requested": self.standalone_requested_energy - self.total_energy,
            "guaranteed_shared_width_drop": self.guaranteed_shared_width_drop,
            "guaranteed_shared_class_drop": self.guaranteed_shared_class_drop,
            "worst_shared_posterior_size": self.worst_shared_posterior_size,
            "mutual_centers_helped": self.mutual_centers_helped,
            "guaranteed_local_size_drop": dict(self.guaranteed_local_size_drop),
            "pair_completion_gain": self.pair_completion_gain,
            "scaffold_gain": self.scaffold_gain,
            "affordable": self.affordable,
            "source": self.source,
        }


@dataclass(frozen=True)
class ProbeReceipt:
    probe_id: str
    epoch: int
    physical_amplitude: float
    physical_actuation_energy: float
    participants: tuple[tuple[str, str], ...]
    center_charges: tuple[tuple[str, float], ...]
    paid_centers: tuple[str, ...]
    pulse_digest: str

    @staticmethod
    def build(epoch: int, action: SharedProbeAction, paid_centers: Iterable[str]) -> "ProbeReceipt":
        participants = tuple((request.center_id, request.port_name) for request in action.requests)
        payload = {
            "epoch": int(epoch),
            "physical_amplitude": round(float(action.physical_amplitude), 15),
            "physical_actuation_energy": round(float(action.physical_actuation_energy), 15),
            "participants": [list(item) for item in participants],
            "center_charges": [[key, round(value, 15)] for key, value in action.total_center_charges],
        }
        pulse_digest = _digest(payload)
        probe_id = f"probe-{epoch:04d}-{pulse_digest[:16]}"
        return ProbeReceipt(
            probe_id=probe_id,
            epoch=int(epoch),
            physical_amplitude=float(action.physical_amplitude),
            physical_actuation_energy=float(action.physical_actuation_energy),
            participants=participants,
            center_charges=action.total_center_charges,
            paid_centers=tuple(sorted(set(str(value) for value in paid_centers))),
            pulse_digest=pulse_digest,
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "probe_id": self.probe_id,
            "epoch": self.epoch,
            "physical_amplitude": self.physical_amplitude,
            "physical_actuation_energy": self.physical_actuation_energy,
            "participants": [list(item) for item in self.participants],
            "center_charges": dict(self.center_charges),
            "paid_centers": list(self.paid_centers),
            "pulse_digest": self.pulse_digest,
        }


@dataclass(frozen=True)
class WitnessContract:
    witness_id: str
    probe_id: str
    pulse_digest: str
    epoch: int
    source_center: str
    port_name: str
    physical_amplitude: float
    estimate: tuple[float, ...]
    row_error_radius: float
    measurement_valid: bool
    paid: bool
    relay_chain: tuple[str, ...]
    witness_digest: str

    @staticmethod
    def create(
        *,
        receipt: ProbeReceipt,
        source_center: str,
        port_name: str,
        estimate: Sequence[float],
        row_error_radius: float,
        measurement_valid: bool,
        paid: bool,
        relay_chain: Sequence[str] = (),
    ) -> "WitnessContract":
        payload = {
            "probe_id": receipt.probe_id,
            "pulse_digest": receipt.pulse_digest,
            "epoch": receipt.epoch,
            "source_center": str(source_center),
            "port_name": str(port_name),
            "physical_amplitude": round(float(receipt.physical_amplitude), 15),
            "estimate": [round(float(value), 15) for value in estimate],
            "row_error_radius": round(float(row_error_radius), 15),
            "measurement_valid": bool(measurement_valid),
            "paid": bool(paid),
            "relay_chain": [str(value) for value in relay_chain],
        }
        witness_digest = _digest(payload)
        witness_id = f"witness-{receipt.epoch:04d}-{source_center}-{port_name}-{witness_digest[:12]}"
        return WitnessContract(
            witness_id=witness_id,
            probe_id=receipt.probe_id,
            pulse_digest=receipt.pulse_digest,
            epoch=receipt.epoch,
            source_center=str(source_center),
            port_name=str(port_name),
            physical_amplitude=float(receipt.physical_amplitude),
            estimate=tuple(float(value) for value in estimate),
            row_error_radius=float(row_error_radius),
            measurement_valid=bool(measurement_valid),
            paid=bool(paid),
            relay_chain=tuple(str(value) for value in relay_chain),
            witness_digest=witness_digest,
        )

    def canonical_payload(self) -> dict[str, object]:
        return {
            "probe_id": self.probe_id,
            "pulse_digest": self.pulse_digest,
            "epoch": self.epoch,
            "source_center": self.source_center,
            "port_name": self.port_name,
            "physical_amplitude": round(self.physical_amplitude, 15),
            "estimate": [round(value, 15) for value in self.estimate],
            "row_error_radius": round(self.row_error_radius, 15),
            "measurement_valid": self.measurement_valid,
            "paid": self.paid,
            "relay_chain": list(self.relay_chain),
        }

    def recompute_digest(self) -> str:
        return _digest(self.canonical_payload())

    def to_public_dict(self) -> dict[str, object]:
        """A witness exposes a bounded measurement contract, never private memory."""
        return {
            "witness_id": self.witness_id,
            **self.canonical_payload(),
            "witness_digest": self.witness_digest,
        }


@dataclass(frozen=True)
class TrustDecision:
    accepted: bool
    status: str
    posterior: tuple[RelationState, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "accepted": self.accepted,
            "status": self.status,
            "posterior_size": len(self.posterior),
        }


def serial_max_amplitude_cost_shares(
    requested_amplitudes: Mapping[str, float],
    probe_dimension: int,
) -> dict[str, float]:
    """Budget-balanced serial sharing for C(S)=d*max(a_i)^2.

    Each amplitude layer is divided only among centers that need at least that
    layer. The rule is cross-monotone here and never charges a center more than
    its own stand-alone actuation cost.
    """

    if not requested_amplitudes:
        return {}
    if any(float(value) <= 0 for value in requested_amplitudes.values()):
        raise ValueError("requested amplitudes must be positive")
    shares = {str(center_id): 0.0 for center_id in requested_amplitudes}
    previous = 0.0
    for threshold in sorted(set(float(value) for value in requested_amplitudes.values())):
        active = [
            str(center_id)
            for center_id, required in requested_amplitudes.items()
            if float(required) + 1e-12 >= threshold
        ]
        increment = float(probe_dimension) * (threshold**2 - previous**2)
        portion = increment / float(len(active))
        for center_id in active:
            shares[center_id] += portion
        previous = threshold
    return shares


def local_probe_request(
    context: AdaptiveContext,
    adaptive: dict[str, Any],
    spec: CenterSpec,
    states: Sequence[RelationState],
    seen_own_ports: Iterable[str],
) -> LocalProbeRequest | None:
    local_adaptive = dict(adaptive)
    local_adaptive["required_scaffold_ports"] = list(spec.required_ports)
    local_adaptive["maximum_probe_amplitude"] = str(spec.maximum_probe_amplitude)
    decision = choose_probe_action(
        context,
        local_adaptive,
        states,
        spec.allowed_ports,
        available_energy=float("inf"),
        storage_capacity=float("inf"),
        seen_ports=seen_own_ports,
    )
    action = decision.action
    if action is None:
        return None
    port = context.port(action.port_name)
    actuation = float(context.probe_dimension) * float(action.amplitude) ** 2
    access = float(port.access_energy)
    return LocalProbeRequest(
        center_id=spec.center_id,
        port_name=action.port_name,
        perspective_family=action.perspective_family,
        conjugate_direction=action.conjugate_direction,
        requested_amplitude=float(action.amplitude),
        requested_row_error_radius=float(action.row_error_radius),
        standalone_actuation_energy=actuation,
        access_energy=access,
        standalone_total_energy=actuation + access,
        guaranteed_width_drop=float(action.guaranteed_width_drop),
        guaranteed_class_drop=int(action.guaranteed_class_drop),
        scaffold_gain=int(action.scaffold_gain),
        pair_completion_gain=int(action.pair_completion_gain),
        source=str(action.source),
    )


def _posterior_mask_for_ports(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    truth_index: int,
    requests: Sequence[LocalProbeRequest],
    physical_amplitude: float,
    refinement: int,
) -> np.ndarray:
    mask = np.ones(len(states), dtype=bool)
    for request in requests:
        port = context.port(request.port_name)
        predictions = np.vstack(
            [response_row(context, state, request.port_name, refinement) for state in states]
        )
        error = context.unit_row_error_radius * port.noise_scale / float(physical_amplitude)
        truth = predictions[int(truth_index)]
        mask &= np.linalg.norm(predictions - truth, axis=1) <= 2.0 * error + 1e-12
    return mask


def _candidate_metrics(
    context: AdaptiveContext,
    requests: Sequence[LocalProbeRequest],
    shared_states: Sequence[RelationState],
    local_states: Mapping[str, Sequence[RelationState]],
    physical_amplitude: float,
    refinement: int,
) -> dict[str, object]:
    current_width = future_set_width(context, shared_states, refinement)
    current_classes = _class_count(context, shared_states, refinement)
    worst_width = 0.0
    worst_classes = 0
    worst_size = 0
    for index in range(len(shared_states)):
        mask = _posterior_mask_for_ports(
            context,
            shared_states,
            index,
            requests,
            physical_amplitude,
            refinement,
        )
        posterior = tuple(state for state, keep in zip(shared_states, mask) if bool(keep))
        worst_width = max(worst_width, future_set_width(context, posterior, refinement))
        worst_classes = max(worst_classes, _class_count(context, posterior, refinement))
        worst_size = max(worst_size, len(posterior))

    local_size_drop: dict[str, int] = {}
    helped = 0
    for center_id, states in local_states.items():
        center_worst = 0
        for index in range(len(states)):
            mask = _posterior_mask_for_ports(
                context,
                states,
                index,
                requests,
                physical_amplitude,
                refinement,
            )
            center_worst = max(center_worst, int(np.count_nonzero(mask)))
        drop = max(0, len(states) - center_worst)
        local_size_drop[str(center_id)] = drop
        helped += int(drop > 0)

    return {
        "guaranteed_shared_width_drop": max(0.0, current_width - worst_width),
        "guaranteed_shared_class_drop": max(0, current_classes - worst_classes),
        "worst_shared_posterior_size": worst_size,
        "mutual_centers_helped": helped,
        "guaranteed_local_size_drop": local_size_drop,
    }


def build_shared_action(
    context: AdaptiveContext,
    adaptive: dict[str, Any],
    multi: dict[str, Any],
    requests: Sequence[LocalProbeRequest],
    shared_states: Sequence[RelationState],
    local_states: Mapping[str, Sequence[RelationState]],
    seen_own_ports: Mapping[str, set[str]],
    required_centers: set[str],
    available_energy: Mapping[str, float],
) -> SharedProbeAction:
    ordered = tuple(sorted(requests, key=lambda item: item.center_id))
    amplitudes = {request.center_id: request.requested_amplitude for request in ordered}
    physical_amplitude = max(amplitudes.values())
    shares = serial_max_amplitude_cost_shares(amplitudes, context.probe_dimension)
    write_cost = float(_fraction(multi["contract_write_energy_per_witness"]))
    access = {request.center_id: request.access_energy for request in ordered}
    write = {request.center_id: write_cost for request in ordered}
    charges = {
        request.center_id: shares[request.center_id] + access[request.center_id] + write[request.center_id]
        for request in ordered
    }
    affordable = all(charges[key] <= float(available_energy[key]) + 1e-12 for key in charges)
    physical_energy = context.probe_dimension * physical_amplitude**2
    metrics = _candidate_metrics(
        context,
        ordered,
        shared_states,
        local_states,
        physical_amplitude,
        int(adaptive["refinement"]),
    )
    pair_completion = sum(
        int(
            request.center_id in required_centers
            and request.port_name not in seen_own_ports[request.center_id]
            and any(
                context.port(port_name).family == request.perspective_family
                and port_name != request.port_name
                for port_name in seen_own_ports[request.center_id]
            )
        )
        for request in ordered
    )
    scaffold_gain = sum(
        int(
            request.center_id in required_centers
            and request.port_name not in seen_own_ports[request.center_id]
        )
        for request in ordered
    )
    duplicated = sum(
        context.probe_dimension * physical_amplitude**2 + request.access_energy + write_cost
        for request in ordered
    )
    standalone_requested = sum(request.standalone_total_energy + write_cost for request in ordered)
    return SharedProbeAction(
        requests=ordered,
        physical_amplitude=physical_amplitude,
        physical_actuation_energy=physical_energy,
        actuation_shares=tuple(sorted((key, float(value)) for key, value in shares.items())),
        access_charges=tuple(sorted((key, float(value)) for key, value in access.items())),
        contract_write_charges=tuple(sorted((key, float(value)) for key, value in write.items())),
        total_center_charges=tuple(sorted((key, float(value)) for key, value in charges.items())),
        total_energy=sum(charges.values()),
        duplicated_same_quality_energy=duplicated,
        standalone_requested_energy=standalone_requested,
        guaranteed_shared_width_drop=float(metrics["guaranteed_shared_width_drop"]),
        guaranteed_shared_class_drop=int(metrics["guaranteed_shared_class_drop"]),
        worst_shared_posterior_size=int(metrics["worst_shared_posterior_size"]),
        mutual_centers_helped=int(metrics["mutual_centers_helped"]),
        guaranteed_local_size_drop=tuple(
            sorted((key, int(value)) for key, value in metrics["guaranteed_local_size_drop"].items())
        ),
        pair_completion_gain=pair_completion,
        scaffold_gain=scaffold_gain,
        affordable=affordable,
        source="shared_critical_probe",
    )


def choose_shared_probe_action(
    context: AdaptiveContext,
    adaptive: dict[str, Any],
    multi: dict[str, Any],
    requests: Sequence[LocalProbeRequest],
    shared_states: Sequence[RelationState],
    local_states: Mapping[str, Sequence[RelationState]],
    seen_own_ports: Mapping[str, set[str]],
    required_centers: set[str],
    available_energy: Mapping[str, float],
) -> dict[str, object]:
    if not requests:
        return {"status": "NO_CENTER_REQUEST", "action": None, "candidates": []}
    candidates: list[SharedProbeAction] = []
    for count in range(1, len(requests) + 1):
        for subset in combinations(requests, count):
            candidates.append(
                build_shared_action(
                    context,
                    adaptive,
                    multi,
                    subset,
                    shared_states,
                    local_states,
                    seen_own_ports,
                    required_centers,
                    available_energy,
                )
            )

    informative = [
        action
        for action in candidates
        if action.affordable
        and (
            action.guaranteed_shared_class_drop > 0
            or action.guaranteed_shared_width_drop > 1e-12
            or action.pair_completion_gain > 0
            or action.scaffold_gain > 0
        )
    ]

    def key(action: SharedProbeAction) -> tuple[float, ...]:
        local_drops = dict(action.guaranteed_local_size_drop)
        required_local = [local_drops.get(center_id, 0) for center_id in sorted(required_centers)]
        minimum_required_drop = min(required_local, default=0)
        return (
            float(action.guaranteed_shared_class_drop),
            round(float(action.guaranteed_shared_width_drop), 12),
            float(action.mutual_centers_helped),
            float(minimum_required_drop),
            float(action.pair_completion_gain),
            float(action.scaffold_gain),
            -round(float(action.total_energy), 12),
            -float(len(action.requests)),
        )

    selected = max(informative, key=key) if informative else None
    if selected is not None:
        status = "SHARED_PROBE_SELECTED" if len(selected.requests) > 1 else "LOCAL_PROBE_SELECTED"
    else:
        has_required_request = any(request.center_id in required_centers for request in requests)
        any_structural_reason = any(
            action.guaranteed_shared_class_drop > 0
            or action.guaranteed_shared_width_drop > 1e-12
            or action.pair_completion_gain > 0
            or action.scaffold_gain > 0
            for action in candidates
        )
        potentially_affordable = any(
            all(action.charge(center_id) <= float(multi_center_capacity(multi, center_id)) + 1e-12 for center_id in action.participant_ids)
            for action in candidates
        )
        if not has_required_request or not any_structural_reason:
            status = "NO_MARGINAL_SHARED_GAIN_REDUNDANT_REQUEST_DECLINED"
        else:
            status = (
                "WAIT_SHARED_RESOURCE_REPLENISHMENT"
                if potentially_affordable
                else "SHARED_RESOURCE_CEILING_PREVENTS_CERTIFICATE"
            )
    return {
        "status": status,
        "action": selected,
        "candidates": candidates,
    }


def multi_center_capacity(multi: dict[str, Any], center_id: str) -> float:
    rows = list(multi["centers"])
    if "redundant_center" in multi:
        rows.append(multi["redundant_center"])
    raw = next(item for item in rows if str(item["center_id"]) == str(center_id))
    return float(_fraction(raw["storage_capacity"]))


def create_witness_contract(
    context: AdaptiveContext,
    receipt: ProbeReceipt,
    request: LocalProbeRequest,
    true_state: RelationState,
    states: Sequence[RelationState],
    refinement: int,
    noise_kind: str,
    noise_seed: int,
) -> tuple[WitnessContract, dict[str, object]]:
    port = context.port(request.port_name)
    radius = context.unit_row_error_radius * port.noise_scale / receipt.physical_amplitude
    candidate = CandidateAction(
        port_name=request.port_name,
        perspective_family=request.perspective_family,
        conjugate_direction=request.conjugate_direction,
        amplitude=receipt.physical_amplitude,
        energy_cost=receipt.physical_actuation_energy + request.access_energy,
        row_error_radius=radius,
        guaranteed_width_drop=request.guaranteed_width_drop,
        worst_posterior_width=float("nan"),
        guaranteed_class_drop=request.guaranteed_class_drop,
        worst_posterior_class_count=0,
        scaffold_gain=request.scaffold_gain,
        pair_completion_gain=request.pair_completion_gain,
        source="shared_probe_measurement",
    )
    measurement = measure_action(
        context,
        candidate,
        true_state,
        states,
        refinement,
        noise_kind,
        noise_seed,
    )
    witness = WitnessContract.create(
        receipt=receipt,
        source_center=request.center_id,
        port_name=request.port_name,
        estimate=measurement["estimate"],
        row_error_radius=radius,
        measurement_valid=bool(measurement["measurement_valid"]),
        paid=request.center_id in receipt.paid_centers,
    )
    return witness, {key: value for key, value in measurement.items() if key != "posterior"}


def filter_states_by_witness(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    witness: WitnessContract,
    refinement: int,
) -> tuple[RelationState, ...]:
    estimate = np.asarray(witness.estimate, dtype=float)
    return tuple(
        state
        for state in states
        if float(np.linalg.norm(response_row(context, state, witness.port_name, refinement) - estimate))
        <= witness.row_error_radius + 1e-12
    )


def validate_witness_contract(
    *,
    context: AdaptiveContext,
    witness: WitnessContract,
    receipt: ProbeReceipt,
    source_spec: CenterSpec,
    current_states: Sequence[RelationState],
    refinement: int,
    existing_witness_ids: set[str],
    receiver_center_id: str | None = None,
    receiver_authorized_sources: Sequence[str] = (),
) -> TrustDecision:
    if witness.witness_id in existing_witness_ids:
        return TrustDecision(False, "DUPLICATE_WITNESS_ID", tuple(current_states))
    if witness.recompute_digest() != witness.witness_digest:
        return TrustDecision(False, "WITNESS_DIGEST_MISMATCH", tuple(current_states))
    if witness.probe_id != receipt.probe_id or witness.pulse_digest != receipt.pulse_digest:
        return TrustDecision(False, "PROBE_PROVENANCE_MISMATCH", tuple(current_states))
    if witness.epoch != receipt.epoch:
        return TrustDecision(False, "STALE_OR_FUTURE_WITNESS_EPOCH", tuple(current_states))
    if witness.source_center != source_spec.center_id:
        return TrustDecision(False, "SOURCE_IDENTITY_MISMATCH", tuple(current_states))
    if witness.port_name not in source_spec.allowed_ports:
        return TrustDecision(False, "UNAUTHORIZED_PORT_PROVENANCE", tuple(current_states))
    participants = dict(receipt.participants)
    if participants.get(witness.source_center) != witness.port_name:
        return TrustDecision(False, "SOURCE_DID_NOT_PARTICIPATE_IN_PROBE", tuple(current_states))
    if witness.source_center not in receipt.paid_centers or not witness.paid:
        return TrustDecision(False, "UNPAID_PARTICIPATION", tuple(current_states))
    if abs(witness.physical_amplitude - receipt.physical_amplitude) > 1e-12:
        return TrustDecision(False, "AMPLITUDE_RECEIPT_MISMATCH", tuple(current_states))
    if not witness.measurement_valid:
        return TrustDecision(False, "MEASUREMENT_BOUND_VIOLATION", tuple(current_states))
    if not isfinite(witness.row_error_radius) or witness.row_error_radius <= 0:
        return TrustDecision(False, "INVALID_WITNESS_RADIUS", tuple(current_states))
    if receiver_center_id is not None and witness.source_center != receiver_center_id:
        if witness.source_center not in set(str(value) for value in receiver_authorized_sources):
            return TrustDecision(False, "SOURCE_NOT_AUTHORIZED_BY_RECEIVER", tuple(current_states))
    posterior = filter_states_by_witness(context, current_states, witness, refinement)
    if not posterior:
        return TrustDecision(False, "QUARANTINED_EMPTY_INTERSECTION", tuple(current_states))
    return TrustDecision(True, "ACCEPTED_BOUNDED_PROVENANCE_WITNESS", posterior)


def witness_public_schema_has_no_private_memory(witness: WitnessContract) -> bool:
    forbidden = {
        "private_prior",
        "private_posterior",
        "private_states",
        "private_residual",
        "energy_stored",
        "memory_state",
        "hypothesis_ids",
    }
    return forbidden.isdisjoint(witness.to_public_dict())


def orientation_scaffold_complete(
    accepted_witnesses: Sequence[WitnessContract],
    specs: Sequence[CenterSpec],
) -> bool:
    by_source: dict[str, set[str]] = {}
    for witness in accepted_witnesses:
        by_source.setdefault(witness.source_center, set()).add(witness.port_name)
    for spec in specs:
        if not spec.required_for_shared_center:
            continue
        if not set(spec.required_ports).issubset(by_source.get(spec.center_id, set())):
            return False
    return True


def serial_cost_audit(action: SharedProbeAction, context: AdaptiveContext) -> dict[str, object]:
    shares = dict(action.actuation_shares)
    request_map = {request.center_id: request for request in action.requests}
    budget_error = abs(sum(shares.values()) - action.physical_actuation_energy)
    individually_rational = all(
        shares[center_id] <= request_map[center_id].standalone_actuation_energy + 1e-12
        for center_id in shares
    )
    return {
        "budget_balance_error": budget_error,
        "budget_balanced": budget_error < 1e-10,
        "individual_rationality": individually_rational,
        "shares_nonnegative": all(value >= -1e-12 for value in shares.values()),
        "probe_dimension": context.probe_dimension,
    }
