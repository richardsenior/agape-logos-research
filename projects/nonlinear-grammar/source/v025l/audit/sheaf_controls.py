from __future__ import annotations


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    controls = protocol["sheaf_controls"]  # type: ignore[assignment]
    checks = {
        "ambiguous_correspondence_is_refused": bool(
            controls["ambiguous_structural_correspondence"]["ambiguity_refused"]
        ),
        "missing_event_is_refused": bool(
            controls["missing_event_total_correspondence"]["total_correspondence_refused"]
        ),
        "overlap_incompatibility_is_refused": bool(
            controls["overlap_incompatibility"]["overlap_seal_refused"]
        ),
        "holdout_failure_is_refused": bool(
            controls["holdout_failure"]["training_interpolation_not_enough"]
        ),
        "uncovered_event_is_not_extrapolated": bool(
            controls["uncovered_event"]["uncovered_event_not_extrapolated"]
        ),
        "one_way_imposition_is_refused": bool(controls["one_way_imposition"]["relation_birth_refused"]),
        "modifier_version_reopen_preserves_lower_prefixes": bool(
            controls["modifier_version_reopen"]["lower_compiler_prefixes_preserved"]
        ),
        "old_modifier_version_enters_escrow": bool(
            controls["modifier_version_reopen"]["old_last_layer_retained_in_relational_escrow"]
        ),
        "gauge_decision_is_invariant": bool(controls["gauge_covariance"]["decision_invariant"]),
        "gauge_correspondence_is_invariant": bool(
            controls["gauge_covariance"]["correspondence_mapping_invariant"]
        ),
        "gauge_changes_local_coefficients": bool(
            controls["gauge_covariance"]["compiler_coefficients_changed"]
        ),
        "layer_order_is_not_commutative": bool(controls["layer_order"]["ordered_layers_noncommutative"]),
        "local_sheaf_beats_single_bounded_global_section": bool(
            controls["no_global_compiler"]["local_sheaf_passes"]
        )
        and bool(controls["no_global_compiler"]["single_global_bounded_polynomial_refused"]),
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {"checks": checks, "pass": not failed, "failed_checks": failed}
