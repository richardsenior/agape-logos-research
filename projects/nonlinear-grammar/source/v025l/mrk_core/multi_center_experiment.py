from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from typing import Any, Iterable, Mapping, Sequence

import numpy as np

from .adaptive_experiment import EnergyTank, run_protocol as run_adaptive_protocol
from .adaptive_schedule import (
    AdaptiveContext,
    RelationState,
    allocation_class,
    future_set_width,
    hypothesis_grid,
    response_row,
    state_from_indices,
)
from .multi_center import (
    CenterSpec,
    build_multi_center_context,
    ProbeReceipt,
    SharedProbeAction,
    TrustDecision,
    WitnessContract,
    choose_shared_probe_action,
    create_witness_contract,
    filter_states_by_witness,
    local_probe_request,
    orientation_scaffold_complete,
    serial_cost_audit,
    validate_witness_contract,
    witness_public_schema_has_no_private_memory,
)


def _fraction(value: object) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    return Fraction(str(value))


def _finite(value: object) -> object:
    if isinstance(value, float) and not isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: _finite(child) for key, child in value.items()}
    if isinstance(value, (list, tuple)):
        return [_finite(child) for child in value]
    return value


def _noise_for_center(multi: Mapping[str, object], center_id: str, epoch: int) -> str:
    raw = multi["noise_sequences"][center_id]  # type: ignore[index]
    if isinstance(raw, list):
        return str(raw[int(epoch) % len(raw)])
    return str(raw)


@dataclass
class CenterRuntime:
    spec: CenterSpec
    states: tuple[RelationState, ...]
    tank: EnergyTank
    seen_own_ports: set[str]
    accepted_witness_ids: set[str]
    accepted_witnesses: list[WitnessContract]
    allocation_state: str
    total_probe_and_access_energy: float = 0.0
    total_maintenance_energy: float = 0.0
    total_activation_energy: float = 0.0
    total_contract_energy: float = 0.0
    wait_count: int = 0

    def public_snapshot(self, context: AdaptiveContext, refinement: int) -> dict[str, object]:
        allocations = sorted({allocation_class(context, state, refinement) for state in self.states})
        return {
            "center_id": self.spec.center_id,
            "private_future_set_size": len(self.states),
            "private_future_width": future_set_width(context, self.states, refinement),
            "private_allocation_classes": allocations,
            "seen_own_ports": sorted(self.seen_own_ports),
            "accepted_witness_count": len(self.accepted_witnesses),
            "allocation_state": self.allocation_state,
            "energy_stored": self.tank.stored,
        }


def _build_specs(multi: dict[str, Any], overrides: Mapping[str, Mapping[str, object]] | None = None, include_redundant: bool = False) -> list[CenterSpec]:
    raws = [deepcopy(raw) for raw in multi["centers"]]
    if include_redundant:
        raws.append(deepcopy(multi["redundant_center"]))
    overrides = overrides or {}
    for raw in raws:
        raw.update(overrides.get(str(raw["center_id"]), {}))
    return [CenterSpec.from_dict(raw) for raw in raws]


def _maintenance_cost(context: AdaptiveContext, multi: dict[str, Any], allocation_state: str) -> float:
    live = float(_fraction(multi["live_private_residual_maintenance_energy_per_scalar_return"]))
    active = float(_fraction(multi["active_memory_extra_maintenance_energy_per_scalar_return"]))
    scalar_rank = context.escrow.escrow_scalar_rank
    return float(scalar_rank) * (live + (active if allocation_state == "OPEN" else 0.0))


def _activation_contract(context: AdaptiveContext, multi: dict[str, Any]) -> dict[str, float]:
    scalar_rank = context.escrow.escrow_scalar_rank
    activation = scalar_rank * float(_fraction(multi["memory_activation_energy_per_scalar"]))
    active_maintenance = _maintenance_cost(context, multi, "OPEN")
    reserve = active_maintenance * int(multi["memory_maintenance_reserve_returns"])
    return {
        "activation": activation,
        "reserve": reserve,
        "required_before_open": activation + reserve,
    }


def _center_map(runtimes: Sequence[CenterRuntime]) -> dict[str, CenterRuntime]:
    return {runtime.spec.center_id: runtime for runtime in runtimes}


def _required_specs(specs: Sequence[CenterSpec]) -> list[CenterSpec]:
    return [spec for spec in specs if spec.required_for_shared_center]


def _all_required_witnesses_accepted_by_each_center(
    runtimes: Sequence[CenterRuntime],
    accepted_global: Sequence[WitnessContract],
) -> bool:
    required_ids = {runtime.spec.center_id for runtime in runtimes if runtime.spec.required_for_shared_center}
    essential = {
        witness.witness_id
        for witness in accepted_global
        if witness.source_center in required_ids
    }
    return all(
        essential.issubset(runtime.accepted_witness_ids)
        for runtime in runtimes
        if runtime.spec.required_for_shared_center
    )


def _apply_global_witness(
    *,
    context: AdaptiveContext,
    refinement: int,
    witness: WitnessContract,
    receipt: ProbeReceipt,
    source_spec: CenterSpec,
    shared_states: tuple[RelationState, ...],
    global_witness_ids: set[str],
) -> tuple[TrustDecision, tuple[RelationState, ...]]:
    decision = validate_witness_contract(
        context=context,
        witness=witness,
        receipt=receipt,
        source_spec=source_spec,
        current_states=shared_states,
        refinement=refinement,
        existing_witness_ids=global_witness_ids,
    )
    return decision, decision.posterior if decision.accepted else shared_states


def _apply_to_center(
    *,
    context: AdaptiveContext,
    refinement: int,
    witness: WitnessContract,
    receipt: ProbeReceipt,
    source_spec: CenterSpec,
    receiver: CenterRuntime,
) -> TrustDecision:
    decision = validate_witness_contract(
        context=context,
        witness=witness,
        receipt=receipt,
        source_spec=source_spec,
        current_states=receiver.states,
        refinement=refinement,
        existing_witness_ids=receiver.accepted_witness_ids,
        receiver_center_id=receiver.spec.center_id,
        receiver_authorized_sources=receiver.spec.authorized_sources,
    )
    if decision.accepted:
        receiver.states = decision.posterior
        receiver.accepted_witness_ids.add(witness.witness_id)
        receiver.accepted_witnesses.append(witness)
    return decision


def _run_multi_campaign(
    config: dict[str, Any],
    *,
    name: str,
    center_overrides: Mapping[str, Mapping[str, object]] | None = None,
    include_redundant: bool = False,
    authorization_overrides: Mapping[str, Sequence[str]] | None = None,
    epochs: int | None = None,
) -> dict[str, object]:
    context = build_multi_center_context(config)
    adaptive = config["adaptive_schedule"]
    multi = config["multi_center"]
    refinement = int(multi["refinement"])
    specs = _build_specs(multi, center_overrides, include_redundant)
    if authorization_overrides:
        specs = [
            CenterSpec(
                center_id=spec.center_id,
                allowed_ports=spec.allowed_ports,
                required_ports=spec.required_ports,
                authorized_sources=tuple(authorization_overrides.get(spec.center_id, spec.authorized_sources)),
                required_for_shared_center=spec.required_for_shared_center,
                initial_energy=spec.initial_energy,
                storage_capacity=spec.storage_capacity,
                energy_inflow=spec.energy_inflow,
                maximum_probe_amplitude=spec.maximum_probe_amplitude,
                private_prior=spec.private_prior,
            )
            for spec in specs
        ]
    runtimes = [
        CenterRuntime(
            spec=spec,
            states=tuple(hypothesis_grid(adaptive, dict(spec.private_prior))),
            tank=EnergyTank(spec.storage_capacity, float(_fraction(adaptive["storage_leak_fraction"])), spec.initial_energy),
            seen_own_ports=set(),
            accepted_witness_ids=set(),
            accepted_witnesses=[],
            allocation_state="SEALED",
        )
        for spec in specs
    ]
    runtime_by_id = _center_map(runtimes)
    shared_states = tuple(hypothesis_grid(adaptive, multi["shared_catalog_prior"]))
    true_state = state_from_indices(adaptive, multi["true_state"])
    accepted_global: list[WitnessContract] = []
    global_witness_ids: set[str] = set()
    receipts: list[ProbeReceipt] = []
    rows: list[dict[str, object]] = []
    activation = _activation_contract(context, multi)
    relation_center_state = "SEALED"
    first_birth_epoch: int | None = None
    refusal_reason: str | None = None
    required_center_ids = set(str(value) for value in multi["required_center_ids"])
    run_epochs = int(epochs if epochs is not None else multi["epochs"])

    for epoch in range(run_epochs):
        energy_rows: dict[str, dict[str, float | bool]] = {}
        for runtime in runtimes:
            energy = runtime.tank.replenish(runtime.spec.energy_inflow)
            maintenance = _maintenance_cost(context, multi, runtime.allocation_state)
            paid = runtime.tank.spend(maintenance)
            if paid:
                runtime.total_maintenance_energy += maintenance
            else:
                refusal_reason = f"{runtime.spec.center_id}:PRIVATE_MEMORY_MAINTENANCE_BREACH"
            energy_rows[runtime.spec.center_id] = {
                **energy,
                "maintenance_required": maintenance,
                "maintenance_paid": paid,
                "storage_after_maintenance": runtime.tank.stored,
                "shared_contract_storage_charge": 0.0,
                "shared_probe_charge": 0.0,
                "activation_energy": 0.0,
            }

        shared_storage_cost = (
            len(accepted_global)
            * float(_fraction(multi["shared_contract_storage_energy_per_witness_return"]))
        )
        required_runtimes = [runtime for runtime in runtimes if runtime.spec.required_for_shared_center]
        shared_storage_share = shared_storage_cost / max(1, len(required_runtimes))
        if refusal_reason is None and shared_storage_share > 0:
            for runtime in required_runtimes:
                if runtime.tank.spend(shared_storage_share):
                    runtime.total_contract_energy += shared_storage_share
                    energy_rows[runtime.spec.center_id]["shared_contract_storage_charge"] = shared_storage_share
                    energy_rows[runtime.spec.center_id]["storage_after_contract"] = runtime.tank.stored
                else:
                    refusal_reason = f"{runtime.spec.center_id}:SHARED_CONTRACT_MAINTENANCE_BREACH"

        local_requests = []
        request_status: dict[str, str] = {}
        if refusal_reason is None:
            for runtime in runtimes:
                request = local_probe_request(
                    context,
                    adaptive,
                    runtime.spec,
                    runtime.states,
                    runtime.seen_own_ports,
                )
                if request is None:
                    request_status[runtime.spec.center_id] = "NO_LOCAL_REQUEST"
                else:
                    request_status[runtime.spec.center_id] = "LOCAL_REQUEST_AVAILABLE"
                    local_requests.append(request)

        local_state_map = {runtime.spec.center_id: runtime.states for runtime in runtimes}
        seen_map = {runtime.spec.center_id: runtime.seen_own_ports for runtime in runtimes}
        available = {runtime.spec.center_id: runtime.tank.stored for runtime in runtimes}
        scheduler = (
            choose_shared_probe_action(
                context,
                adaptive,
                multi,
                local_requests,
                shared_states,
                local_state_map,
                seen_map,
                required_center_ids,
                available,
            )
            if refusal_reason is None
            else {"status": "REFUSED_RESOURCE_CONTRACT_BREACH", "action": None, "candidates": []}
        )
        action: SharedProbeAction | None = scheduler["action"]  # type: ignore[assignment]
        receipt: ProbeReceipt | None = None
        witness_rows: list[dict[str, object]] = []
        shared_size_before = len(shared_states)
        local_sizes_before = {runtime.spec.center_id: len(runtime.states) for runtime in runtimes}

        if action is not None:
            paid_centers: list[str] = []
            for center_id, charge in action.total_center_charges:
                runtime = runtime_by_id[center_id]
                if not runtime.tank.spend(charge):
                    refusal_reason = f"{center_id}:SHARED_ACTION_LEDGER_UNDERFLOW"
                    break
                runtime.total_probe_and_access_energy += charge
                paid_centers.append(center_id)
                energy_rows[center_id]["shared_probe_charge"] = charge
                energy_rows[center_id]["storage_after_action"] = runtime.tank.stored
            if refusal_reason is None:
                receipt = ProbeReceipt.build(epoch, action, paid_centers)
                receipts.append(receipt)
                for index, request in enumerate(action.requests):
                    source_runtime = runtime_by_id[request.center_id]
                    witness, measurement = create_witness_contract(
                        context,
                        receipt,
                        request,
                        true_state,
                        source_runtime.states,
                        refinement,
                        _noise_for_center(multi, request.center_id, epoch),
                        int(multi["noise_seed"]) + 100 * epoch + index,
                    )
                    global_decision, new_shared = _apply_global_witness(
                        context=context,
                        refinement=refinement,
                        witness=witness,
                        receipt=receipt,
                        source_spec=source_runtime.spec,
                        shared_states=shared_states,
                        global_witness_ids=global_witness_ids,
                    )
                    receiver_decisions: dict[str, dict[str, object]] = {}
                    if global_decision.accepted:
                        shared_states = new_shared
                        global_witness_ids.add(witness.witness_id)
                        accepted_global.append(witness)
                        source_runtime.seen_own_ports.add(request.port_name)
                        for receiver in runtimes:
                            receiver_decision = _apply_to_center(
                                context=context,
                                refinement=refinement,
                                witness=witness,
                                receipt=receipt,
                                source_spec=source_runtime.spec,
                                receiver=receiver,
                            )
                            receiver_decisions[receiver.spec.center_id] = receiver_decision.to_dict()
                    witness_rows.append(
                        {
                            "witness": witness.to_public_dict(),
                            "public_schema_private_memory_free": witness_public_schema_has_no_private_memory(witness),
                            "measurement": measurement,
                            "global_decision": global_decision.to_dict(),
                            "receiver_decisions": receiver_decisions,
                        }
                    )
                    if not global_decision.accepted and global_decision.status in {
                        "MEASUREMENT_BOUND_VIOLATION",
                        "QUARANTINED_EMPTY_INTERSECTION",
                    }:
                        refusal_reason = global_decision.status
                        break
        elif scheduler["status"] == "WAIT_SHARED_RESOURCE_REPLENISHMENT":
            for runtime in runtimes:
                runtime.wait_count += 1

        orientation_complete = orientation_scaffold_complete(accepted_global, specs)
        mutual_acceptance = _all_required_witnesses_accepted_by_each_center(runtimes, accepted_global)
        shared_allocations = sorted({allocation_class(context, state, refinement) for state in shared_states})
        allocation_events: dict[str, str] = {}
        if refusal_reason is None and orientation_complete and mutual_acceptance and shared_allocations == ["OPEN"]:
            for runtime in required_runtimes:
                if runtime.allocation_state == "OPEN":
                    allocation_events[runtime.spec.center_id] = "KEEP_OPEN_MUTUAL_SCAFFOLD"
                elif runtime.tank.stored + 1e-12 >= activation["required_before_open"]:
                    runtime.tank.spend(activation["activation"])
                    runtime.total_activation_energy += activation["activation"]
                    energy_rows[runtime.spec.center_id]["activation_energy"] = activation["activation"]
                    runtime.allocation_state = "OPEN"
                    allocation_events[runtime.spec.center_id] = "OPEN_AFTER_MUTUAL_WITNESS_CERTIFICATE"
                else:
                    allocation_events[runtime.spec.center_id] = "DETECTED_WAIT_PRIVATE_MEMORY_REPLENISHMENT"
            if all(runtime.allocation_state == "OPEN" for runtime in required_runtimes):
                relation_center_state = "OPEN"
                if first_birth_epoch is None:
                    first_birth_epoch = epoch
        elif refusal_reason is None:
            for runtime in required_runtimes:
                allocation_events[runtime.spec.center_id] = "HOLD_MUTUAL_SCAFFOLD_INCOMPLETE"
        else:
            for runtime in required_runtimes:
                allocation_events[runtime.spec.center_id] = "REFUSED_NO_ALLOCATION_CHANGE"

        for runtime in runtimes:
            energy_rows[runtime.spec.center_id]["storage_end"] = runtime.tank.stored

        row = {
            "epoch": epoch,
            "true_state_start": true_state.to_dict(),
            "shared_future_set_size_start": shared_size_before,
            "shared_future_set_size_end": len(shared_states),
            "shared_future_width_end": future_set_width(context, shared_states, refinement),
            "shared_allocation_classes": shared_allocations,
            "local_private_sizes_start": local_sizes_before,
            "local_private_sizes_end": {runtime.spec.center_id: len(runtime.states) for runtime in runtimes},
            "request_status": request_status,
            "local_requests": [request.to_dict() for request in local_requests],
            "scheduler_status": scheduler["status"],
            "selected_action": None if action is None else action.to_dict(),
            "serial_cost_audit": None if action is None else serial_cost_audit(action, context),
            "receipt": None if receipt is None else receipt.to_dict(),
            "witnesses": witness_rows,
            "orientation_scaffold_complete": orientation_complete,
            "mutual_acceptance_complete": mutual_acceptance,
            "relation_center_state": relation_center_state,
            "center_allocation_events": allocation_events,
            "centers": [runtime.public_snapshot(context, refinement) for runtime in runtimes],
            "energy": energy_rows,
            "refusal_reason": refusal_reason,
        }
        rows.append(row)
        if refusal_reason is not None:
            break

        # One physical full return elapses after the shared observation round.
        true_state = true_state.end_of_return()
        shared_states = tuple(sorted({state.end_of_return() for state in shared_states}))
        for runtime in runtimes:
            runtime.states = tuple(sorted({state.end_of_return() for state in runtime.states}))

    # Counterfactuals computed from exactly the selected actions.
    selected_actions = [row["selected_action"] for row in rows if row["selected_action"] is not None]
    shared_total = sum(float(action["total_energy"]) for action in selected_actions)
    duplicated_total = sum(float(action["duplicated_same_quality_energy"]) for action in selected_actions)
    standalone_requested_total = sum(float(action["standalone_requested_energy"]) for action in selected_actions)
    physical_shared = sum(float(action["physical_actuation_energy"]) for action in selected_actions)
    physical_duplicated = sum(
        float(action["physical_actuation_energy"]) * len(action["participant_ids"])
        for action in selected_actions
    )

    required_sources = set(required_center_ids)
    cross_gain: dict[str, dict[str, int]] = {}
    for receiver in runtimes:
        cross_gain[receiver.spec.center_id] = {}
        initial_states = tuple(hypothesis_grid(adaptive, dict(receiver.spec.private_prior)))
        own_witnesses = [w for w in accepted_global if w.source_center == receiver.spec.center_id]
        own_posterior = initial_states
        for witness in own_witnesses:
            own_posterior = filter_states_by_witness(context, own_posterior, witness, refinement)
        for source_id in sorted(required_sources - {receiver.spec.center_id}):
            with_source = own_posterior
            for witness in accepted_global:
                if witness.source_center == source_id:
                    with_source = filter_states_by_witness(context, with_source, witness, refinement)
            cross_gain[receiver.spec.center_id][source_id] = len(own_posterior) - len(with_source)

    public_contract = {
        "probe_receipts": [receipt.to_dict() for receipt in receipts],
        "witnesses": [witness.to_public_dict() for witness in accepted_global],
        "shared_future_set_size": len(shared_states),
        "shared_future_width": future_set_width(context, shared_states, refinement),
        "relation_center_state": relation_center_state,
    }
    forbidden_public_keys = {
        "private_prior",
        "private_posterior",
        "private_states",
        "private_residual",
        "energy_stored",
    }
    public_schema_text = str(public_contract)
    privacy_pass = all(key not in public_schema_text for key in forbidden_public_keys)

    return {
        "name": name,
        "center_specs_public": [spec.to_public_dict() for spec in specs],
        "required_center_ids": sorted(required_center_ids),
        "true_initial_state": state_from_indices(adaptive, multi["true_state"]).to_dict(),
        "rows": _finite(rows),
        "final_relation_center_state": relation_center_state,
        "first_relation_center_birth_epoch": first_birth_epoch,
        "final_shared_future_set_size": len(shared_states),
        "final_shared_future_width": future_set_width(context, shared_states, refinement),
        "true_state_retained_in_shared_set": true_state in shared_states,
        "true_state_retained_by_center": {runtime.spec.center_id: true_state in runtime.states for runtime in runtimes},
        "final_centers": [runtime.public_snapshot(context, refinement) for runtime in runtimes],
        "accepted_witness_count": len(accepted_global),
        "accepted_witness_sources": sorted({witness.source_center for witness in accepted_global}),
        "accepted_witness_ports": sorted({witness.port_name for witness in accepted_global}),
        "orientation_scaffold_complete": orientation_scaffold_complete(accepted_global, specs),
        "mutual_acceptance_complete": _all_required_witnesses_accepted_by_each_center(runtimes, accepted_global),
        "cross_scaffold_gain_matrix": cross_gain,
        "shared_probe_economy": {
            "shared_total_action_energy": shared_total,
            "duplicated_same_quality_energy": duplicated_total,
            "standalone_requested_energy": standalone_requested_total,
            "savings_vs_duplicated_same_quality": duplicated_total - shared_total,
            "savings_fraction_vs_duplicated_same_quality": 0.0 if duplicated_total == 0 else (duplicated_total - shared_total) / duplicated_total,
            "savings_vs_standalone_requested": standalone_requested_total - shared_total,
            "physical_actuation_shared": physical_shared,
            "physical_actuation_if_duplicated": physical_duplicated,
            "physical_actuation_events": len(receipts),
            "duplicated_physical_events": sum(len(receipt.participants) for receipt in receipts),
        },
        "energy_ledgers": {
            runtime.spec.center_id: {
                "probe_access_and_share": runtime.total_probe_and_access_energy,
                "private_memory_maintenance": runtime.total_maintenance_energy,
                "activation": runtime.total_activation_energy,
                "shared_contract_maintenance": runtime.total_contract_energy,
                "stored_final": runtime.tank.stored,
                "wait_count": runtime.wait_count,
            }
            for runtime in runtimes
        },
        "public_shared_contract": public_contract,
        "public_contract_contains_no_private_memory_fields": privacy_pass,
        "private_state_copy_count": 0,
        "centralized_raw_pool_counterfactual_copy_count": sum(
            len(hypothesis_grid(adaptive, dict(spec.private_prior))) for spec in specs
        ),
        "refusal_reason": refusal_reason,
    }


def _isolated_center_control(config: dict[str, Any]) -> dict[str, object]:
    context = build_multi_center_context(config)
    adaptive = config["adaptive_schedule"]
    multi = config["multi_center"]
    refinement = int(multi["refinement"])
    true_state = state_from_indices(adaptive, multi["true_state"])
    rows = []
    for spec in _build_specs(multi):
        states = tuple(hypothesis_grid(adaptive, dict(spec.private_prior)))
        seen: set[str] = set()
        actions = []
        for epoch in range(4):
            request = local_probe_request(context, adaptive, spec, states, seen)
            if request is None:
                break
            # Isolated center pays its own physical action and observes only its port.
            port = context.port(request.port_name)
            radius = context.unit_row_error_radius * port.noise_scale / request.requested_amplitude
            estimate = response_row(context, true_state, request.port_name, refinement)
            states = tuple(
                state
                for state in states
                if float(np.linalg.norm(response_row(context, state, request.port_name, refinement) - estimate))
                <= radius + 1e-12
            )
            seen.add(request.port_name)
            actions.append(request.to_dict())
        rows.append(
            {
                "center_id": spec.center_id,
                "final_private_future_set_size": len(states),
                "final_private_future_width": future_set_width(context, states, refinement),
                "ports_seen": sorted(seen),
                "actions": actions,
                "can_certify_full_relation": len(states) == 1 and set(spec.required_ports).issubset(seen),
            }
        )
    return {"centers": rows, "any_isolated_full_certificate": any(row["can_certify_full_relation"] for row in rows)}


def _trust_and_integrity_controls(config: dict[str, Any], main: dict[str, object]) -> dict[str, object]:
    context = build_multi_center_context(config)
    adaptive = config["adaptive_schedule"]
    multi = config["multi_center"]
    refinement = int(multi["refinement"])
    specs = {spec.center_id: spec for spec in _build_specs(multi)}
    shared_states = tuple(hypothesis_grid(adaptive, multi["shared_catalog_prior"]))

    first_row = next(row for row in main["rows"] if row["receipt"] is not None)  # type: ignore[index]
    receipt_raw = first_row["receipt"]
    receipt = ProbeReceipt(
        probe_id=str(receipt_raw["probe_id"]),
        epoch=int(receipt_raw["epoch"]),
        physical_amplitude=float(receipt_raw["physical_amplitude"]),
        physical_actuation_energy=float(receipt_raw["physical_actuation_energy"]),
        participants=tuple((str(a), str(b)) for a, b in receipt_raw["participants"]),
        center_charges=tuple(sorted((str(k), float(v)) for k, v in receipt_raw["center_charges"].items())),
        paid_centers=tuple(str(value) for value in receipt_raw["paid_centers"]),
        pulse_digest=str(receipt_raw["pulse_digest"]),
    )
    witness_raw = first_row["witnesses"][0]["witness"]
    witness = WitnessContract(
        witness_id=str(witness_raw["witness_id"]),
        probe_id=str(witness_raw["probe_id"]),
        pulse_digest=str(witness_raw["pulse_digest"]),
        epoch=int(witness_raw["epoch"]),
        source_center=str(witness_raw["source_center"]),
        port_name=str(witness_raw["port_name"]),
        physical_amplitude=float(witness_raw["physical_amplitude"]),
        estimate=tuple(float(value) for value in witness_raw["estimate"]),
        row_error_radius=float(witness_raw["row_error_radius"]),
        measurement_valid=bool(witness_raw["measurement_valid"]),
        paid=bool(witness_raw["paid"]),
        relay_chain=tuple(str(value) for value in witness_raw["relay_chain"]),
        witness_digest=str(witness_raw["witness_digest"]),
    )

    forged = WitnessContract(
        **{**witness.__dict__, "estimate": tuple(value + 0.25 for value in witness.estimate)}
    )
    duplicate_decision = validate_witness_contract(
        context=context,
        witness=witness,
        receipt=receipt,
        source_spec=specs[witness.source_center],
        current_states=shared_states,
        refinement=refinement,
        existing_witness_ids={witness.witness_id},
    )
    forged_decision = validate_witness_contract(
        context=context,
        witness=forged,
        receipt=receipt,
        source_spec=specs[witness.source_center],
        current_states=shared_states,
        refinement=refinement,
        existing_witness_ids=set(),
    )
    unauthorized_port = next(
        port_name
        for other_id, other_spec in specs.items()
        if other_id != witness.source_center
        for port_name in other_spec.allowed_ports
        if port_name not in specs[witness.source_center].allowed_ports
    )
    unauthorized = WitnessContract.create(
        receipt=receipt,
        source_center=witness.source_center,
        port_name=unauthorized_port,
        estimate=witness.estimate,
        row_error_radius=witness.row_error_radius,
        measurement_valid=True,
        paid=True,
    )
    unauthorized_decision = validate_witness_contract(
        context=context,
        witness=unauthorized,
        receipt=receipt,
        source_spec=specs[witness.source_center],
        current_states=shared_states,
        refinement=refinement,
        existing_witness_ids=set(),
    )
    unpaid = WitnessContract.create(
        receipt=receipt,
        source_center=witness.source_center,
        port_name=witness.port_name,
        estimate=witness.estimate,
        row_error_radius=witness.row_error_radius,
        measurement_valid=True,
        paid=False,
    )
    unpaid_decision = validate_witness_contract(
        context=context,
        witness=unpaid,
        receipt=receipt,
        source_spec=specs[witness.source_center],
        current_states=shared_states,
        refinement=refinement,
        existing_witness_ids=set(),
    )
    poison = WitnessContract.create(
        receipt=receipt,
        source_center=witness.source_center,
        port_name=witness.port_name,
        estimate=[100.0 for _ in witness.estimate],
        row_error_radius=witness.row_error_radius,
        measurement_valid=True,
        paid=True,
    )
    poison_decision = validate_witness_contract(
        context=context,
        witness=poison,
        receipt=receipt,
        source_spec=specs[witness.source_center],
        current_states=shared_states,
        refinement=refinement,
        existing_witness_ids=set(),
    )
    return {
        "duplicate": duplicate_decision.to_dict(),
        "forged_digest": forged_decision.to_dict(),
        "unauthorized_port": unauthorized_decision.to_dict(),
        "unpaid": unpaid_decision.to_dict(),
        "poison_empty_intersection": poison_decision.to_dict(),
        "private_memory_free_schema": witness_public_schema_has_no_private_memory(witness),
    }


def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    inherited = run_adaptive_protocol(config)
    multi = config["multi_center"]
    main = _run_multi_campaign(config, name="mutual_scaffold_shared_probe")
    resource_raw = multi["resource_scenario"]
    resource = _run_multi_campaign(
        config,
        name=str(resource_raw["name"]),
        center_overrides=resource_raw["center_overrides"],
        epochs=int(resource_raw["epochs"]),
    )
    required_ids = [str(value) for value in multi["required_center_ids"]]
    asymmetric = _run_multi_campaign(
        config,
        name="asymmetric_authorization_control",
        authorization_overrides={required_ids[-1]: []},
    )
    redundant = _run_multi_campaign(
        config,
        name="redundant_center_economy_control",
        include_redundant=True,
    )
    isolated = _isolated_center_control(config)
    controls = _trust_and_integrity_controls(config, main)
    return {
        "gate_name": config["gate_name"],
        "v0_25G_anchor": inherited,
        "main_campaign": main,
        "resource_campaign": resource,
        "asymmetric_authorization_control": asymmetric,
        "redundant_center_control": redundant,
        "isolated_center_control": isolated,
        "trust_and_integrity_controls": controls,
        "memory_constitution": {
            "perspective_plus_one": "each center has its own port family, private future set, energy tank, authorization boundary and active-memory state",
            "shared_memory": "a ledger of time-stamped bounded witness contracts and their nonempty intersection; no private posterior is copied",
            "own_memory": "the center-local oriented module and private unresolved future set maintained from its own resource",
            "relational_memory": "the live shared witness contract, unresolved cross-center provenance and any difference not yet promoted by mutual acceptance",
            "mutual_scaffold_rule": "a center accepts a peer contribution only through a paid, authorized, digest-valid, bounded witness whose intersection remains nonempty",
            "shared_probe_rule": "one physical actuation may feed several authorized observation ports; the quadratic maximum-amplitude cost is paid once and serially split by required amplitude layers",
            "economy_rule": "a center never pays more actuation energy than its stand-alone request; informational priority remains lexicographic and energy breaks only exact informational ties",
        },
    }
