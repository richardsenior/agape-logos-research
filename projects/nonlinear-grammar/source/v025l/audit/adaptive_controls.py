from __future__ import annotations

import inspect

from mrk_core import adaptive_schedule

from .control_suite import run_controls as run_finite_controls


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    campaigns = {str(row["name"]): row for row in protocol["campaigns"]}  # type: ignore[index]
    finite = run_finite_controls(protocol["finite_resolution_anchor"])  # type: ignore[arg-type]
    joint = campaigns["joint_drifting_scaffold"]
    resource = campaigns["resource_replenishment_delay"]
    sum_only = campaigns["sum_only_structural_blindness"]
    diff_only = campaigns["difference_only_provenance_blindness"]
    invalid_noise = campaigns["invalid_measurement_bound_control"]
    invalid_model = campaigns["out_of_model_drift_control"]
    fixed = protocol["fixed_schedule_comparison"]["fixed_control"]  # type: ignore[index]

    scheduler_source = inspect.getsource(adaptive_schedule.choose_probe_action)
    checks = {
        "finite_anchor_negative_controls_pass": bool(finite["pass"]),
        "scheduler_signature_contains_no_true_state_or_expected_action": "true_state" not in scheduler_source
        and "expected_action" not in scheduler_source,
        "fixed_schedule_control_does_not_get_silent_adaptive_amplitudes": all(
            action["source"] == "frozen_schedule_control" for action in fixed["actions"]
        ),
        "fixed_schedule_control_does_not_reopen": fixed["first_reopen_epoch"] is None,
        "sum_only_ablation_does_not_invent_common_provenance": int(sum_only["final_belief_size"]) > 1,
        "difference_only_ablation_does_not_invent_differential_sign": int(diff_only["final_belief_size"]) > 1,
        "joint_scaffold_resolves_where_both_single_families_fail": int(joint["final_belief_size"]) == 1
        and int(sum_only["final_belief_size"]) > 1
        and int(diff_only["final_belief_size"]) > 1,
        "resource_starvation_yields_wait_not_false_certificate": any(
            value == "UNDECIDABLE_NOW_WAIT_RESOURCE_REPLENISHMENT"
            for value in resource["scheduler_statuses"]
        ),
        "invalid_noise_is_refused": invalid_noise["refusal_reason"] == "MEASUREMENT_BOUND_VIOLATION",
        "out_of_model_drift_is_refused": invalid_model["refusal_reason"]
        == "EMPTY_SET_DRIFT_OR_MODEL_CONTRACT_VIOLATION",
    }
    return {
        "checks": checks,
        "pass": all(checks.values()),
        "finite_anchor_controls": finite,
    }
