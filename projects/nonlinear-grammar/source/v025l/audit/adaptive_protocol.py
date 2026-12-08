from __future__ import annotations

from collections import Counter
from typing import Any

from .protocol import audit_protocol as audit_finite_protocol


def _campaign_map(protocol: dict[str, object]) -> dict[str, dict[str, object]]:
    return {str(row["name"]): row for row in protocol["campaigns"]}  # type: ignore[index]


def _adaptive_config_has_no_frozen_kernel_schedule(config: dict[str, Any]) -> bool:
    adaptive = config["adaptive_schedule"]
    forbidden = {
        "probe_amplitudes",
        "expected_action",
        "expected_port",
        "expected_reopen_epoch",
        "target_schedule",
        "score_weights",
        "weighted_score",
    }
    for key in adaptive:
        if str(key).lower() in forbidden:
            return False
    # A frozen schedule is permitted only as a named negative control.
    return "frozen_schedule_control" in adaptive


def _action_ledgers_close(campaign: dict[str, object]) -> bool:
    for row in campaign["rows"]:  # type: ignore[index]
        energy = row["energy"]
        maintenance = float(energy["maintenance_required"]) if bool(energy["maintenance_paid"]) else 0.0
        expected = (
            float(energy["after_replenishment"])
            - maintenance
            - float(energy["action_energy"])
            - float(energy["activation_energy"])
        )
        if abs(expected - float(energy["storage_end"])) > 1e-9:
            return False
        if float(energy["storage_end"]) < -1e-12:
            return False
    return True


def _all_valid_measurements_retain_truth(campaign: dict[str, object]) -> bool:
    if campaign["refusal_reason"] is not None:
        return True
    for row in campaign["rows"]:  # type: ignore[index]
        measurement = row["measurement"]
        if measurement is not None and bool(measurement["measurement_valid"]):
            if not bool(measurement["true_state_retained"]):
                return False
    return True


def _all_actions_are_affordable(campaign: dict[str, object]) -> bool:
    for row in campaign["rows"]:  # type: ignore[index]
        action = row["scheduler"].get("action")
        if action is None:
            continue
        available_after_maintenance = float(row["energy"]["after_replenishment"]) - float(
            row["energy"]["maintenance_required"]
        )
        if float(action["energy_cost"]) > available_after_maintenance + 1e-9:
            return False
    return True


def _reopen_only_after_scaffold(campaign: dict[str, object]) -> bool:
    for row in campaign["rows"]:  # type: ignore[index]
        if row["allocation_event"] == "REOPEN_AFTER_ENDOGENOUS_SCAFFOLD_CERTIFICATE":
            if not bool(row["scaffold_complete"]):
                return False
            if row["allocation_classes_end"] != ["OPEN"]:
                return False
    return True


def _critical_actions_have_reason(campaign: dict[str, object]) -> bool:
    for row in campaign["rows"]:  # type: ignore[index]
        action = row["scheduler"].get("action")
        if action is None or row["policy"] != "adaptive":
            continue
        if not (
            float(action["guaranteed_width_drop"]) > 1e-12
            or int(action["guaranteed_class_drop"]) > 0
            or int(action["scaffold_gain"]) > 0
        ):
            return False
    return True


def audit_protocol(protocol: dict[str, object], config: dict[str, Any]) -> dict[str, object]:
    finite_audit = audit_finite_protocol(protocol["finite_resolution_anchor"], config)  # type: ignore[arg-type]
    campaigns = _campaign_map(protocol)
    joint = campaigns["joint_drifting_scaffold"]
    resource = campaigns["resource_replenishment_delay"]
    sum_only = campaigns["sum_only_structural_blindness"]
    diff_only = campaigns["difference_only_provenance_blindness"]
    joint_static = campaigns["joint_static_provenance_resolution"]
    invalid_noise = campaigns["invalid_measurement_bound_control"]
    invalid_model = campaigns["out_of_model_drift_control"]
    comparison = protocol["fixed_schedule_comparison"]  # type: ignore[assignment]
    channels = {row["name"]: row for row in protocol["channel_decidability"]["rows"]}  # type: ignore[index]
    scaffold = protocol["perspective_scaffold"]  # type: ignore[assignment]
    monodromy = protocol["static_monodromy_control"]  # type: ignore[assignment]

    joint_action_sources = Counter(str(action["source"]) for action in joint["actions"])
    resource_statuses = set(str(value) for value in resource["scheduler_statuses"])
    resource_events = set(str(value) for value in resource["allocation_events"])

    checks = {
        "v0_25F_finite_resolution_anchor_remains_certified": bool(finite_audit["structural_pass"]),
        "adaptive_kernel_has_no_frozen_amplitude_ladder_or_weighted_score": _adaptive_config_has_no_frozen_kernel_schedule(config),
        "fast_drifting_return_matches_inherited_exact_static_primitive": float(monodromy["difference_norm"]) < 1e-12,
        "drifting_return_remains_volume_preserving_in_static_control": abs(float(monodromy["fast_determinant"]) - 1.0) < 1e-12,
        "main_relation_actually_drifts_inside_campaign": any(
            row["true_state_start"] != row["true_state_end"] for row in joint["rows"]
        ),
        "main_scheduler_selects_all_four_complementary_perspectives": set(joint["unique_ports_used"])
        == {"sum_q", "sum_p", "diff_q", "diff_p"},
        "main_schedule_is_not_geometric": bool(joint["non_geometric_schedule"]),
        "main_schedule_collapses_declared_future_set": int(joint["final_belief_size"]) == 1
        and float(joint["final_future_width"]) == 0.0,
        "main_schedule_reopens_only_after_four_port_scaffold": joint["first_reopen_epoch"] is not None
        and _reopen_only_after_scaffold(joint),
        "main_schedule_retains_true_drifting_hypothesis_under_bounded_noise": bool(
            joint["true_retained_all_valid_epochs"]
        ),
        "every_adaptive_action_has_guaranteed_contraction_or_scaffold_role": all(
            _critical_actions_have_reason(campaign)
            for campaign in campaigns.values()
            if campaign["policy"] == "adaptive"
        ),
        "every_selected_action_is_affordable_from_current_storage": all(
            _all_actions_are_affordable(campaign) for campaign in campaigns.values()
        ),
        "all_energy_ledgers_close_with_inflow_leak_maintenance_probe_and_activation": all(
            _action_ledgers_close(campaign) for campaign in campaigns.values()
        ),
        "all_valid_in_contract_campaigns_keep_true_world_in_set": all(
            _all_valid_measurements_retain_truth(campaign)
            for name, campaign in campaigns.items()
            if name not in {"invalid_measurement_bound_control", "out_of_model_drift_control"}
        ),
        "resource_limited_campaign_explicitly_marks_undecidable_now": "UNDECIDABLE_NOW_WAIT_RESOURCE_REPLENISHMENT"
        in resource_statuses,
        "resource_limited_campaign_replenishes_until_all_perspectives_are_affordable": set(
            resource["unique_ports_used"]
        )
        == {"sum_q", "sum_p", "diff_q", "diff_p"},
        "resource_limited_campaign_separates_detection_from_memory_activation": "DETECTED_WAIT_MEMORY_REPLENISHMENT"
        in resource_events,
        "resource_limited_campaign_eventually_reopens_after_memory_reserve_arrives": resource[
            "first_reopen_epoch"
        ]
        is not None
        and resource["final_allocation_state"] == "OPEN",
        "sum_only_channel_is_structurally_blind_to_common_deformation": not bool(
            channels["sum_family_cannot_see_common_deformation"]["identifiable"]
        )
        and "UNDECIDABLE_IN_CURRENT_CHANNEL_NEEDS_PERSPECTIVE_SCAFFOLD"
        in set(sum_only["scheduler_statuses"]),
        "difference_only_channel_cannot_assign_differential_provenance": not bool(
            channels["difference_family_cannot_assign_differential_sign"]["identifiable"]
        )
        and "UNDECIDABLE_IN_CURRENT_CHANNEL_NEEDS_PERSPECTIVE_SCAFFOLD"
        in set(diff_only["scheduler_statuses"]),
        "joint_channels_identify_full_declared_relation": bool(
            channels["joint_families_identify_full_declared_relation"]["identifiable"]
        )
        and int(joint_static["final_belief_size"]) == 1,
        "single_channel_ablations_preserve_unresolved_future_width": float(sum_only["final_future_width"]) > 1.0
        and float(diff_only["final_future_width"]) > 1.0,
        "joint_static_scaffold_resolves_provenance_and_reopens": joint_static["first_reopen_epoch"] is not None
        and joint_static["final_allocation_state"] == "OPEN",
        "sum_conjugate_pair_closes_one_oriented_module_for_differential_deformation": int(
            scaffold["differential_module"]["sum_pair_rank"]
        )
        == 2,
        "common_deformation_is_invisible_to_sum_family_at_declared_symmetry": int(
            scaffold["common_module"]["sum_pair_rank"]
        )
        == 0,
        "difference_conjugate_pair_closes_common_deformation_module": int(
            scaffold["common_module"]["difference_pair_rank"]
        )
        == 2,
        "combined_perspective_scaffold_spans_both_declared_deformation_directions": int(
            scaffold["joint_deformation_jacobian_rank"]
        )
        == 2,
        "fixed_geometric_control_fails_under_same_horizon_where_adaptive_succeeds": comparison[
            "adaptive_first_reopen_epoch"
        ]
        is not None
        and comparison["fixed_first_reopen_epoch"] is None
        and float(comparison["adaptive_final_future_width"])
        < float(comparison["fixed_final_future_width"]),
        "invalid_measurement_bound_is_refused_without_allocation_change": invalid_noise["refusal_reason"]
        == "MEASUREMENT_BOUND_VIOLATION"
        and invalid_noise["final_allocation_state"] == "SEALED",
        "out_of_model_drift_empties_set_and_is_refused_not_forced_into_false_center": invalid_model[
            "refusal_reason"
        ]
        == "EMPTY_SET_DRIFT_OR_MODEL_CONTRACT_VIOLATION"
        and int(invalid_model["final_belief_size"]) == 0,
        "no_reopen_occurs_before_scaffold_completion_in_any_campaign": all(
            _reopen_only_after_scaffold(campaign) for campaign in campaigns.values()
        ),
        "resource_wait_and_channel_blindness_are_distinct_statuses": "UNDECIDABLE_NOW_WAIT_RESOURCE_REPLENISHMENT"
        in resource_statuses
        and "UNDECIDABLE_IN_CURRENT_CHANNEL_NEEDS_PERSPECTIVE_SCAFFOLD"
        in set(sum_only["scheduler_statuses"]),
        "main_actions_include_model_contraction_and_direct_scaffold_validation": joint_action_sources[
            "critical_separation"
        ]
        >= 1
        and joint_action_sources["scaffold_validation"] >= 1,
        "three_plus_one_memory_constitution_is_preserved": {
            "perspective_plus_one",
            "shared_memory",
            "own_memory",
            "relational_memory",
        }
        <= set(protocol["memory_constitution"]),
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": failed,
        "structural_pass": not failed,
        "finite_anchor_audit": finite_audit,
    }
