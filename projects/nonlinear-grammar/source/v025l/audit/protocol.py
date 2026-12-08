from __future__ import annotations

from collections import defaultdict
from typing import Any

import numpy as np

from .exact_birth_protocol import audit_protocol as audit_exact_birth_protocol


def _scenario_map(protocol: dict[str, object]) -> dict[str, dict[str, object]]:
    return {str(row["name"]): row for row in protocol["static_scenarios"]}  # type: ignore[index]


def _no_forbidden_config_shortcuts(config: dict[str, Any]) -> bool:
    forbidden_exact_keys = {
        "reopen_epsilon",
        "reseal_epsilon",
        "expected_decision",
        "target_decision",
        "score_weights",
        "p_value_threshold",
    }

    def walk(value: object) -> bool:
        if isinstance(value, dict):
            for key, child in value.items():
                if str(key).lower() in forbidden_exact_keys:
                    return False
                if not walk(child):
                    return False
        elif isinstance(value, list):
            return all(walk(child) for child in value)
        return True

    return walk(config)


def _intervals_cover_truth(protocol: dict[str, object]) -> bool:
    for row in protocol["static_scenarios"]:  # type: ignore[index]
        truth_min = float(row["hidden_response"]["s_min"])
        truth_max = float(row["hidden_response"]["s_max"])
        for step in row["decision"]["steps"]:
            if not step["measurement_valid"]:
                continue
            if not (float(step["s_min_lower"]) - 1e-12 <= truth_min <= float(step["s_min_upper"]) + 1e-12):
                return False
            if not (float(step["s_max_lower"]) - 1e-12 <= truth_max <= float(step["s_max_upper"]) + 1e-12):
                return False
    return True


def _energy_ledgers_close(protocol: dict[str, object]) -> bool:
    for row in protocol["static_scenarios"]:  # type: ignore[index]
        decision = row["decision"]
        increments = sum(float(step["incremental_energy"]) for step in decision["steps"])
        used = float(decision["probe_energy_used"])
        budget = float(decision["probe_budget"])
        remaining = float(decision["probe_energy_remaining"])
        if abs(increments - used) > 1e-9:
            return False
        if used > budget + 1e-9:
            return False
        if abs((used + remaining) - budget) > 1e-9:
            return False
    return True


def _certified_events_obey_bounds(protocol: dict[str, object]) -> bool:
    for row in protocol["static_scenarios"]:  # type: ignore[index]
        decision = row["decision"]
        interval = decision["last_interval"]
        if interval is None:
            continue
        lower = float(interval["future_loss_lower"])
        upper = float(interval["future_loss_upper"])
        radius = float(interval["resolution_radius"])
        event = str(decision["event"])
        if event in {"REOPEN", "KEEP_OPEN_CERTIFIED", "DETECTED_MEMORY_LIMITED"} and not lower > radius:
            return False
        if event in {"RESEAL", "KEEP_SEALED_CERTIFIED"} and not upper <= radius + 1e-15:
            return False
        if "AMBIGUOUS" in event and not (lower <= radius < upper):
            return False
    return True


def _ambiguous_retains_state(protocol: dict[str, object]) -> bool:
    for row in protocol["static_scenarios"]:  # type: ignore[index]
        decision = row["decision"]
        if "AMBIGUOUS" in str(decision["event"]):
            if decision["state_after"] != decision["initial_state"]:
                return False
    return True


def _phase_information_monotone(protocol: dict[str, object]) -> bool:
    grouped: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in protocol["finite_resolution_phase_rows"]:  # type: ignore[index]
        grouped[str(row["epsilon"])].append(row)
    for rows in grouped.values():
        rows.sort(key=lambda row: float(row["probe_budget"]))
        decisive: str | None = None
        for row in rows:
            event = str(row["event"])
            current = "OPEN" if event == "REOPEN" else "SEALED" if event == "KEEP_SEALED_CERTIFIED" else None
            if current is not None:
                if decisive is not None and current != decisive:
                    return False
                decisive = current
    return True


def _small_break_energy_slope(protocol: dict[str, object]) -> float:
    rows = [
        row
        for row in protocol["energy_law_rows"]  # type: ignore[index]
        if row["raw_nonzero_detection_energy"] is not None
        and 0 < float(row["epsilon_float"]) <= 1.0 / 4096.0
    ]
    x = np.log([float(row["epsilon_float"]) for row in rows])
    y = np.log([float(row["raw_nonzero_detection_energy"]) for row in rows])
    return float(np.polyfit(x, y, 1)[0])


def audit_protocol(protocol: dict[str, object], config: dict[str, Any]) -> dict[str, object]:
    scenarios = _scenario_map(protocol)
    exact_audit = audit_exact_birth_protocol(protocol["exact_birth_layer"], config)  # type: ignore[arg-type]
    context = protocol["escrow_probe_context"]  # type: ignore[assignment]
    trajectory = protocol["hysteresis_trajectory_rows"]  # type: ignore[assignment]
    flicker = protocol["flicker_control"]  # type: ignore[assignment]
    noise_rows = protocol["noise_robustness_rows"]  # type: ignore[assignment]
    invariance = protocol["invariance"]  # type: ignore[assignment]
    live = protocol["live_escrow"]  # type: ignore[assignment]

    exact_symmetry = scenarios["exact_symmetry_robust_seal"]["decision"]
    subresolution = scenarios["subresolution_break_robust_seal"]["decision"]
    strong = scenarios["strong_break_robust_reopen"]["decision"]
    medium_high = scenarios["medium_break_high_energy_reopen"]["decision"]
    medium_low = scenarios["medium_break_low_energy_hold"]["decision"]
    boundary = scenarios["near_boundary_energy_limited"]["decision"]
    memory_limited = scenarios["detected_memory_limited"]["decision"]
    open_ambiguous = scenarios["open_ambiguous_holds"]["decision"]
    open_subresolution = scenarios["open_subresolution_reseal"]["decision"]
    short_horizon = scenarios["short_horizon_orientation_refusal"]
    invalid_noise = scenarios["invalid_noise_bound_control"]["decision"]

    trajectory_events = [str(row["event"]) for row in trajectory]
    reopen_index = trajectory_events.index("REOPEN") if "REOPEN" in trajectory_events else -1
    reseal_index = trajectory_events.index("RESEAL") if "RESEAL" in trajectory_events else -1

    noise_by_epsilon: dict[str, set[str]] = defaultdict(set)
    for row in noise_rows:
        noise_by_epsilon[str(row["epsilon"])].add(str(row["event"]))

    scale_rows = invariance["output_unit_scale_rows"]
    refinement_rows = invariance["refinement_rows"]
    slope = _small_break_energy_slope(protocol)
    energy_by_epsilon = {str(row["epsilon"]): row for row in protocol["energy_law_rows"]}  # type: ignore[index]

    checks = {
        "v0_25E_exact_birth_layer_remains_fully_certified": bool(exact_audit["structural_pass"]),
        "no_hand_set_open_close_threshold_or_weighted_score_in_config": _no_forbidden_config_shortcuts(config),
        "base_center_contains_one_active_and_one_escrow_oriented_module": int(context["own_scalar_rank"]) == 2
        and int(context["escrow_scalar_rank"]) == 2
        and int(context["escrow_module_rank"]) == 1,
        "escrow_probe_bank_annihilates_active_memory": float(context["own_annihilation_error"]) < 1e-12,
        "escrow_probe_bank_is_physical_orthonormal": float(context["probe_orthonormality_error"]) < 1e-12,
        "all_valid_measurement_intervals_cover_true_singular_values": _intervals_cover_truth(protocol),
        "all_probe_energy_ledgers_close": _energy_ledgers_close(protocol),
        "all_certified_actions_obey_lower_upper_resolution_bounds": _certified_events_obey_bounds(protocol),
        "ambiguous_region_always_retains_previous_state": _ambiguous_retains_state(protocol),
        "exact_symmetry_is_certified_subresolution_not_reopened": exact_symmetry["event"] == "KEEP_SEALED_CERTIFIED",
        "nonzero_but_subresolution_break_can_remain_certified_sealed": subresolution["event"] == "KEEP_SEALED_CERTIFIED",
        "strong_break_reopens_under_all_bounded_adversarial_error": strong["event"] == "REOPEN",
        "same_medium_break_reopens_with_more_probe_energy": medium_high["event"] == "REOPEN",
        "same_medium_break_remains_escrow_ambiguous_with_less_energy": "AMBIGUOUS_ENERGY_LIMITED" in str(medium_low["event"]),
        "near_operational_boundary_can_remain_undecidable_despite_large_finite_budget": "AMBIGUOUS_ENERGY_LIMITED" in str(boundary["event"]),
        "detectable_direction_does_not_reopen_without_memory_reserve": memory_limited["event"] == "DETECTED_MEMORY_LIMITED"
        and not bool(memory_limited["memory_feasible"]),
        "open_center_is_held_open_inside_uncertainty_band": str(open_ambiguous["event"]).startswith("KEEP_OPEN_HYSTERESIS"),
        "open_center_reseals_only_after_upper_bound_enters_resolution_ball": open_subresolution["event"] == "RESEAL",
        "short_horizon_cannot_promote_incomplete_oriented_module": short_horizon["hidden_response"]["orientation_complete"] is False
        and short_horizon["decision"]["state_after"] == "SEALED",
        "declared_noise_bound_violation_is_refused": invalid_noise["event"] == "REFUSED_NOISE_BOUND_VIOLATION"
        and not bool(invalid_noise["measurement_bound_valid"]),
        "hysteresis_trajectory_has_one_reopen_then_one_reseal": trajectory_events.count("REOPEN") == 1
        and trajectory_events.count("RESEAL") == 1
        and 0 <= reopen_index < reseal_index,
        "hysteresis_trajectory_preserves_state_through_middle_band": all(
            row["state_after"] == row["state_before"]
            for row in trajectory
            if "HYSTERESIS" in str(row["event"]) or "AMBIGUOUS" in str(row["event"])
        ),
        "interval_hysteresis_switches_less_than_naive_point_estimate": int(flicker["hysteresis_switches"])
        < int(flicker["naive_point_estimate_switches"]),
        "bounded_noise_templates_do_not_change_robust_far_from_boundary_decisions": noise_by_epsilon["0"] == {"KEEP_SEALED_CERTIFIED"}
        and noise_by_epsilon["1/8192"] == {"KEEP_SEALED_CERTIFIED"}
        and noise_by_epsilon["1/512"] == {"REOPEN"},
        "more_probe_energy_never_reverses_a_certified_phase_decision": _phase_information_monotone(protocol),
        "small_break_nonzero_detection_energy_has_inverse_square_scaling": -2.05 < slope < -1.95,
        "operational_certificate_energy_peaks_near_resolution_boundary": float(
            energy_by_epsilon["1/1024"]["operational_minimum_probe_energy_strict"]
        )
        > float(energy_by_epsilon["1/768"]["operational_minimum_probe_energy_strict"])
        > float(energy_by_epsilon["1/512"]["operational_minimum_probe_energy_strict"]),
        "proper_nonorthogonal_state_rechart_preserves_hidden_response": float(
            invariance["proper_state_rechart"]["response_difference"]
        ) < 1e-12
        and float(invariance["proper_state_rechart"]["physical_metric_preserved"]) < 1e-12,
        "output_unit_scaling_preserves_dimensionless_decision": len({str(row["event"]) for row in scale_rows}) == 1
        and max(float(row["normalized_s_min"]) for row in scale_rows)
        - min(float(row["normalized_s_min"]) for row in scale_rows)
        < 1e-12,
        "orientation_basis_rotation_preserves_singular_spectrum": float(
            invariance["escrow_orientation_rotation"]["difference"]
        ) < 1e-12,
        "refinement_preserves_robust_reopen_decision": {str(row["event"]) for row in refinement_rows} == {"REOPEN"},
        "live_escrow_preserves_full_rank_and_exact_update_contract": bool(live["live_escrow_rank_preserved"])
        and bool(live["exact_transition_available"]),
        "freezing_escrow_is_a_failing_control": bool(live["frozen_escrow_eventually_fails"])
        and max(float(value) for value in live["frozen_escrow_future_errors"]) > 1e-3,
        "memory_constitution_remains_three_plus_one": set(protocol["memory_constitution"].keys())
        >= {"perspective_plus_one", "shared_memory", "own_memory", "relational_memory"},
    }
    failed = [name for name, passed in checks.items() if not bool(passed)]
    return {
        "structural_pass": not failed,
        "checks": checks,
        "failed_checks": failed,
        "check_count": len(checks),
        "small_break_energy_loglog_slope": slope,
        "exact_birth_audit": exact_audit,
    }
