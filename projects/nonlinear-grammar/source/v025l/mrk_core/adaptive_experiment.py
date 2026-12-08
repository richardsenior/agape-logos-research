from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from typing import Any, Sequence

import numpy as np

from .adaptive_schedule import (
    AdaptiveContext,
    CandidateAction,
    RelationState,
    allocation_class,
    build_adaptive_context,
    choose_probe_action,
    exact_static_monodromy_control,
    future_class,
    future_set_width,
    hypothesis_grid,
    measure_action,
    response_row,
    scaffold_certificate,
    state_from_indices,
    structural_identifiability,
    target_matrix,
)
from .finite_experiment import run_protocol as run_finite_protocol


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
    if isinstance(value, list):
        return [_finite(child) for child in value]
    if isinstance(value, tuple):
        return [_finite(child) for child in value]
    return value


@dataclass
class EnergyTank:
    capacity: float
    leak_fraction: float
    stored: float

    def replenish(self, inflow: float) -> dict[str, float]:
        before = self.stored
        leaked = before * self.leak_fraction
        after_leak = before - leaked
        accepted = min(float(inflow), max(0.0, self.capacity - after_leak))
        overflow = max(0.0, float(inflow) - accepted)
        self.stored = after_leak + accepted
        return {
            "storage_before": before,
            "leak": leaked,
            "inflow_offered": float(inflow),
            "inflow_accepted": accepted,
            "overflow": overflow,
            "after_replenishment": self.stored,
        }

    def spend(self, amount: float) -> bool:
        if amount < -1e-15:
            raise ValueError("energy expenditure cannot be negative")
        if self.stored + 1e-12 < amount:
            return False
        self.stored = max(0.0, self.stored - float(amount))
        return True


def _inflow_for_epoch(raw: object, epoch: int) -> float:
    if isinstance(raw, list):
        if not raw:
            return 0.0
        return float(_fraction(raw[min(int(epoch), len(raw) - 1)]))
    return float(_fraction(raw))


def _noise_for_epoch(raw: object, epoch: int) -> str:
    if isinstance(raw, list):
        if not raw:
            return "zero"
        return str(raw[int(epoch) % len(raw)])
    return str(raw)


def _maintenance_cost(context: AdaptiveContext, adaptive: dict[str, Any], state: str) -> float:
    live = float(_fraction(adaptive["live_escrow_maintenance_energy_per_scalar_return"]))
    active_extra = float(_fraction(adaptive["active_memory_extra_maintenance_energy_per_scalar_return"]))
    scalar_rank = context.escrow.escrow_scalar_rank
    per_scalar = live + (active_extra if state == "OPEN" else 0.0)
    return float(scalar_rank) * per_scalar


def _activation_and_reserve(context: AdaptiveContext, adaptive: dict[str, Any]) -> dict[str, float]:
    activation = context.escrow.escrow_scalar_rank * float(
        _fraction(adaptive["memory_activation_energy_per_scalar"])
    )
    active_maintenance = _maintenance_cost(context, adaptive, "OPEN")
    reserve_returns = int(adaptive["memory_maintenance_reserve_returns"])
    reserve = active_maintenance * reserve_returns
    return {
        "activation": activation,
        "maintenance_reserve": reserve,
        "total_required_before_reopen": activation + reserve,
        "reserve_returns": float(reserve_returns),
    }


def _allocation_set(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    refinement: int,
) -> set[str]:
    return {allocation_class(context, state, refinement) for state in states}


def _scaffold_complete(seen_ports: set[str], required_ports: Sequence[str]) -> bool:
    return all(name in seen_ports for name in required_ports)


def _class_set(
    context: AdaptiveContext,
    states: Sequence[RelationState],
    refinement: int,
) -> set[tuple[str, str, str, str, str]]:
    return {future_class(context, state, refinement) for state in states}


def _true_state_matches_model(true_state: RelationState, states: Sequence[RelationState]) -> bool:
    return true_state in states


def _fixed_action(
    context: AdaptiveContext,
    adaptive: dict[str, Any],
    raw: dict[str, object],
) -> CandidateAction:
    port = context.port(str(raw["port_name"]))
    amplitude = float(_fraction(raw["amplitude"]))
    error = context.unit_row_error_radius * port.noise_scale / amplitude
    energy = context.probe_dimension * amplitude**2 + port.access_energy
    return CandidateAction(
        port_name=port.name,
        perspective_family=port.family,
        conjugate_direction=port.conjugate_direction,
        amplitude=amplitude,
        energy_cost=energy,
        row_error_radius=error,
        guaranteed_width_drop=0.0,
        worst_posterior_width=float("nan"),
        guaranteed_class_drop=0,
        worst_posterior_class_count=0,
        scaffold_gain=0,
        pair_completion_gain=0,
        source="frozen_schedule_control",
    )


def _run_campaign(
    context: AdaptiveContext,
    adaptive: dict[str, Any],
    scenario: dict[str, Any],
    policy: str,
) -> dict[str, object]:
    refinement = int(adaptive["refinement"])
    allowed_ports = tuple(str(value) for value in scenario["allowed_ports"])
    required_ports = tuple(
        str(value) for value in adaptive["required_scaffold_ports"] if str(value) in allowed_ports
    )
    states = tuple(hypothesis_grid(adaptive, scenario.get("prior")))
    true_state = state_from_indices(adaptive, scenario["true_state"])
    true_initial = true_state
    state = str(scenario.get("initial_allocation_state", "SEALED"))
    tank = EnergyTank(
        capacity=float(_fraction(scenario.get("storage_capacity", adaptive["storage_capacity"]))),
        leak_fraction=float(_fraction(adaptive["storage_leak_fraction"])),
        stored=float(_fraction(scenario.get("initial_energy", adaptive["initial_energy"]))),
    )
    memory = _activation_and_reserve(context, adaptive)
    seen_ports: set[str] = set()
    rows: list[dict[str, object]] = []
    total_probe_energy = 0.0
    total_access_and_probe_energy = 0.0
    total_maintenance_energy = 0.0
    total_activation_energy = 0.0
    true_retained_all_epochs = True
    refusal_reason: str | None = None
    fixed_schedule = list(adaptive["frozen_schedule_control"])
    fixed_index = 0

    for epoch in range(int(scenario["epochs"])):
        start_states = states
        start_true = true_state
        start_width = future_set_width(context, states, refinement)
        start_classes = _class_set(context, states, refinement)
        energy = tank.replenish(_inflow_for_epoch(scenario["energy_inflow"], epoch))
        maintenance = _maintenance_cost(context, adaptive, state)
        maintenance_paid = tank.spend(maintenance)
        if maintenance_paid:
            total_maintenance_energy += maintenance
        else:
            refusal_reason = "LIVE_MEMORY_MAINTENANCE_RESOURCE_CONTRACT_BREACH"

        action: CandidateAction | None = None
        scheduler_dict: dict[str, object]
        if refusal_reason is not None:
            scheduler_dict = {
                "status": "REFUSED_RESOURCE_CONTRACT_BREACH",
                "action": None,
            }
        elif policy == "adaptive":
            scheduler = choose_probe_action(
                context,
                adaptive,
                states,
                allowed_ports,
                tank.stored,
                tank.capacity,
                seen_ports,
            )
            action = scheduler.action
            scheduler_dict = scheduler.to_dict()
        elif policy == "fixed":
            raw_action = fixed_schedule[fixed_index % len(fixed_schedule)]
            proposed = _fixed_action(context, adaptive, raw_action)
            if proposed.port_name not in allowed_ports:
                scheduler_dict = {
                    "status": "FROZEN_CONTROL_PORT_UNAVAILABLE",
                    "action": None,
                }
            elif proposed.energy_cost <= tank.stored + 1e-12:
                action = proposed
                scheduler_dict = {
                    "status": "FROZEN_CONTROL_PROBE_SELECTED",
                    "action": action.to_dict(),
                }
                fixed_index += 1
            else:
                scheduler_dict = {
                    "status": "FROZEN_CONTROL_WAIT_RESOURCE",
                    "action": None,
                    "next_action_energy": proposed.energy_cost,
                }
        else:
            raise ValueError(f"unsupported campaign policy: {policy}")

        measurement: dict[str, object] | None = None
        if action is not None:
            if not tank.spend(action.energy_cost):
                refusal_reason = "ACTION_LEDGER_UNDERFLOW"
            else:
                total_access_and_probe_energy += action.energy_cost
                total_probe_energy += context.probe_dimension * action.amplitude**2
                noise_kind = _noise_for_epoch(scenario.get("noise_sequence", "zero"), epoch)
                measurement = measure_action(
                    context,
                    action,
                    true_state,
                    states,
                    refinement,
                    noise_kind,
                    int(scenario.get("noise_seed", 0)) + epoch,
                )
                if not bool(measurement["measurement_valid"]):
                    refusal_reason = "MEASUREMENT_BOUND_VIOLATION"
                else:
                    states = tuple(measurement["posterior"])  # type: ignore[arg-type]
                    seen_ports.add(action.port_name)
                    if not states:
                        refusal_reason = "EMPTY_SET_DRIFT_OR_MODEL_CONTRACT_VIOLATION"
                    true_retained_all_epochs = true_retained_all_epochs and bool(
                        measurement["true_state_retained"]
                    )

        # A full return elapses even if the observer waits. The relation and all
        # still-admissible hypotheses therefore drift before the allocation test.
        true_state = true_state.end_of_return()
        states = tuple(sorted({candidate.end_of_return() for candidate in states}))
        end_width = future_set_width(context, states, refinement) if states else float("inf")
        allocations = _allocation_set(context, states, refinement) if states else set()
        scaffold_ready = _scaffold_complete(seen_ports, required_ports)
        state_before_allocation = state
        allocation_event = "HOLD"

        if refusal_reason is None and states:
            if allocations == {"OPEN"} and scaffold_ready:
                if state == "OPEN":
                    allocation_event = "KEEP_OPEN_TRACKED"
                elif tank.stored + 1e-12 >= memory["total_required_before_reopen"]:
                    tank.spend(memory["activation"])
                    total_activation_energy += memory["activation"]
                    state = "OPEN"
                    allocation_event = "REOPEN_AFTER_ENDOGENOUS_SCAFFOLD_CERTIFICATE"
                else:
                    allocation_event = "DETECTED_WAIT_MEMORY_REPLENISHMENT"
            elif allocations == {"SEALED"} and scaffold_ready:
                if state == "OPEN":
                    state = "SEALED"
                    allocation_event = "RESEAL_AFTER_TRACKED_SUBRESOLUTION"
                else:
                    allocation_event = "KEEP_SEALED_TRACKED"
            elif len(allocations) == 1 and "BOUNDARY" in allocations:
                allocation_event = "HOLD_BOUNDARY"
            else:
                allocation_event = "HOLD_SET_MEMBERSHIP_HYSTERESIS"
        elif refusal_reason is not None:
            allocation_event = "REFUSED_NO_ALLOCATION_CHANGE"

        rows.append(
            {
                "epoch": epoch,
                "policy": policy,
                "true_state_start": start_true.to_dict(),
                "true_state_end": true_state.to_dict(),
                "true_state_in_prior_at_start": _true_state_matches_model(start_true, start_states),
                "belief_size_start": len(start_states),
                "belief_size_after_measurement": len(measurement["posterior"]) if measurement is not None else len(start_states),
                "belief_size_end": len(states),
                "future_width_start": start_width,
                "future_width_end": end_width,
                "future_class_count_start": len(start_classes),
                "allocation_classes_end": sorted(allocations),
                "allocation_state_before": state_before_allocation,
                "allocation_event": allocation_event,
                "allocation_state_after": state,
                "scaffold_ports_seen": sorted(seen_ports),
                "scaffold_complete": scaffold_ready,
                "scheduler": scheduler_dict,
                "measurement": None
                if measurement is None
                else {
                    key: value for key, value in measurement.items() if key != "posterior"
                },
                "energy": {
                    **energy,
                    "maintenance_required": maintenance,
                    "maintenance_paid": maintenance_paid,
                    "action_energy": 0.0 if action is None else action.energy_cost,
                    "activation_energy": memory["activation"]
                    if allocation_event == "REOPEN_AFTER_ENDOGENOUS_SCAFFOLD_CERTIFICATE"
                    else 0.0,
                    "storage_end": tank.stored,
                },
                "refusal_reason": refusal_reason,
            }
        )
        if refusal_reason is not None:
            break

    actions = [
        row["scheduler"]["action"]
        for row in rows
        if isinstance(row["scheduler"], dict) and row["scheduler"].get("action") is not None
    ]
    statuses = [str(row["scheduler"].get("status")) for row in rows]
    allocation_events = [str(row["allocation_event"]) for row in rows]
    amplitudes = [float(action["amplitude"]) for action in actions]
    ports_used = [str(action["port_name"]) for action in actions]
    ratios = [amplitudes[index + 1] / amplitudes[index] for index in range(len(amplitudes) - 1) if amplitudes[index] > 0]
    final_identifiability = structural_identifiability(
        context,
        states if states else start_states,
        allowed_ports,
        refinement,
    )
    return {
        "name": str(scenario["name"]),
        "policy": policy,
        "allowed_ports": list(allowed_ports),
        "required_scaffold_ports": list(required_ports),
        "true_initial_state": true_initial.to_dict(),
        "true_final_state": true_state.to_dict(),
        "initial_belief_size": len(hypothesis_grid(adaptive, scenario.get("prior"))),
        "final_belief_size": len(states),
        "final_future_width": future_set_width(context, states, refinement) if states else None,
        "final_allocation_state": state,
        "final_structural_identifiability": final_identifiability,
        "rows": rows,
        "actions": actions,
        "action_count": len(actions),
        "wait_count": sum("WAIT" in value for value in statuses),
        "ports_used": ports_used,
        "unique_ports_used": sorted(set(ports_used)),
        "amplitudes": amplitudes,
        "amplitude_ratios": ratios,
        "non_geometric_schedule": len(ratios) < 2
        or max(ratios) - min(ratios) > float(_fraction(adaptive["non_geometric_ratio_tolerance"])),
        "total_probe_energy": total_probe_energy,
        "total_action_energy": total_access_and_probe_energy,
        "total_maintenance_energy": total_maintenance_energy,
        "total_activation_energy": total_activation_energy,
        "total_accounted_energy": total_access_and_probe_energy
        + total_maintenance_energy
        + total_activation_energy,
        "first_reopen_epoch": next(
            (
                int(row["epoch"])
                for row in rows
                if row["allocation_event"] == "REOPEN_AFTER_ENDOGENOUS_SCAFFOLD_CERTIFICATE"
            ),
            None,
        ),
        "first_reseal_epoch": next(
            (
                int(row["epoch"])
                for row in rows
                if row["allocation_event"] == "RESEAL_AFTER_TRACKED_SUBRESOLUTION"
            ),
            None,
        ),
        "true_retained_all_valid_epochs": true_retained_all_epochs,
        "refusal_reason": refusal_reason,
        "scheduler_statuses": statuses,
        "allocation_events": allocation_events,
    }


def _campaigns(config: dict[str, Any], context: AdaptiveContext) -> tuple[list[dict[str, object]], dict[str, object]]:
    adaptive = config["adaptive_schedule"]
    adaptive_rows = [
        _run_campaign(context, adaptive, scenario, "adaptive")
        for scenario in adaptive["campaigns"]
    ]
    control_name = str(adaptive["control_campaign_name"])
    control_scenario = next(
        scenario for scenario in adaptive["campaigns"] if str(scenario["name"]) == control_name
    )
    fixed = _run_campaign(context, adaptive, control_scenario, "fixed")
    adaptive_main = next(row for row in adaptive_rows if row["name"] == control_name)
    comparison = {
        "campaign_name": control_name,
        "adaptive_action_count": adaptive_main["action_count"],
        "fixed_action_count": fixed["action_count"],
        "adaptive_total_action_energy": adaptive_main["total_action_energy"],
        "fixed_total_action_energy": fixed["total_action_energy"],
        "adaptive_final_future_width": adaptive_main["final_future_width"],
        "fixed_final_future_width": fixed["final_future_width"],
        "adaptive_first_reopen_epoch": adaptive_main["first_reopen_epoch"],
        "fixed_first_reopen_epoch": fixed["first_reopen_epoch"],
        "fixed_control": fixed,
    }
    return adaptive_rows, comparison


def _channel_taxonomy(config: dict[str, Any], context: AdaptiveContext) -> dict[str, object]:
    adaptive = config["adaptive_schedule"]
    refinement = int(adaptive["refinement"])
    rows: list[dict[str, object]] = []
    for raw in adaptive["identifiability_ablations"]:
        states = hypothesis_grid(adaptive, raw["prior"])
        result = structural_identifiability(
            context,
            states,
            tuple(str(value) for value in raw["allowed_ports"]),
            refinement,
        )
        rows.append(
            {
                "name": str(raw["name"]),
                "allowed_ports": list(raw["allowed_ports"]),
                "hypothesis_count": len(states),
                **result,
            }
        )
    return {
        "rows": rows,
        "taxonomy": {
            "decidable_now": "an informative action is affordable from the current storage",
            "undecidable_now": "the channel is structurally informative but the required action is not yet affordable",
            "undecidable_in_channel": "different full relational futures have identical signatures for every action available to that perspective family",
            "resource_ceiling": "the channel is informative in principle, but the declared storage and amplitude limits cannot reach a separating certificate",
        },
    }


def _scaffold_results(config: dict[str, Any], context: AdaptiveContext) -> dict[str, object]:
    adaptive = config["adaptive_schedule"]
    refinement = int(adaptive["refinement"])
    differential_state = state_from_indices(adaptive, adaptive["scaffold_differential_state"])
    common_state = state_from_indices(adaptive, adaptive["scaffold_common_state"])
    differential = scaffold_certificate(context, differential_state, refinement)
    common = scaffold_certificate(context, common_state, refinement)

    # Finite differences in the two deformation directions show that the two
    # perspective families supply complementary coordinates of the relation.
    quantum = _fraction(adaptive["hypothesis_grid"]["position_quantum"])
    zero = RelationState(Fraction(0), Fraction(0), Fraction(0), Fraction(0))
    common_plus = RelationState(quantum, Fraction(0), Fraction(0), Fraction(0))
    difference_plus = RelationState(Fraction(0), quantum, Fraction(0), Fraction(0))
    base = np.concatenate([response_row(context, zero, port.name, refinement) for port in context.ports])
    common_delta = np.concatenate(
        [response_row(context, common_plus, port.name, refinement) for port in context.ports]
    ) - base
    difference_delta = np.concatenate(
        [response_row(context, difference_plus, port.name, refinement) for port in context.ports]
    ) - base
    jacobian = np.column_stack([common_delta / float(quantum), difference_delta / float(quantum)])
    return {
        "differential_module": differential,
        "common_module": common,
        "joint_deformation_jacobian_rank": int(np.linalg.matrix_rank(jacobian)),
        "joint_deformation_jacobian_singular_values": [
            float(value) for value in np.linalg.svd(jacobian, compute_uv=False)
        ],
        "common_delta_by_port": {
            port.name: [float(value) for value in common_delta[2 * index : 2 * index + 2]]
            for index, port in enumerate(context.ports)
        },
        "difference_delta_by_port": {
            port.name: [float(value) for value in difference_delta[2 * index : 2 * index + 2]]
            for index, port in enumerate(context.ports)
        },
    }


def _energy_ledger_check(campaign: dict[str, object]) -> dict[str, object]:
    rows = campaign["rows"]  # type: ignore[assignment]
    errors: list[float] = []
    for row in rows:
        energy = row["energy"]
        expected = (
            float(energy["after_replenishment"])
            - float(energy["maintenance_required"] if energy["maintenance_paid"] else 0.0)
            - float(energy["action_energy"])
            - float(energy["activation_energy"])
        )
        errors.append(abs(expected - float(energy["storage_end"])))
    return {
        "maximum_closure_error": max(errors, default=0.0),
        "all_rows_close": all(value < 1e-9 for value in errors),
    }


def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    finite_layer = run_finite_protocol(config)
    context = build_adaptive_context(config)
    campaigns, fixed_comparison = _campaigns(config, context)
    adaptive = config["adaptive_schedule"]
    static_control_state = state_from_indices(adaptive, adaptive["static_monodromy_control_state"])
    ledgers = {row["name"]: _energy_ledger_check(row) for row in campaigns}
    ledgers["fixed_control"] = _energy_ledger_check(fixed_comparison["fixed_control"])
    return {
        "gate_name": config["gate_name"],
        "finite_resolution_anchor": finite_layer,
        "adaptive_context": context.to_dict(),
        "campaigns": _finite(campaigns),
        "fixed_schedule_comparison": _finite(fixed_comparison),
        "channel_decidability": _finite(_channel_taxonomy(config, context)),
        "perspective_scaffold": _finite(_scaffold_results(config, context)),
        "static_monodromy_control": exact_static_monodromy_control(
            context,
            config,
            static_control_state,
            int(adaptive["refinement"]),
        ),
        "energy_ledger_checks": ledgers,
        "memory_constitution": {
            "perspective_plus_one": "a local port family, conjugate direction, finite model set, resource tank and current scheduling contract",
            "shared_memory": "the intersection of bounded witness sets contributed by several perspectives, with provenance preserved",
            "own_memory": "the oriented modules currently certified and energetically maintained by the center",
            "relational_memory": "live escrow plus unresolved drifting hypotheses that remain attached to the relation rather than copied into every observer",
            "scaffold_rule": "perspectives contribute constraints, not private-state copies; their common intersection can close a module that no single channel can certify",
            "probe_rule": "choose a port, conjugate direction, amplitude and moment by lexicographic guaranteed contraction, then minimum energy; no weighted score and no frozen amplitude ladder",
            "time_rule": "waiting is a legal action when an informative certificate exists but replenishment has not yet made it affordable",
        },
    }
