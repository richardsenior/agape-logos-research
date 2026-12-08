from __future__ import annotations


def audit_named_invariants(protocol: dict[str, object], config: dict[str, object]) -> dict[str, object]:
    main = protocol["main_sheaf_campaign"]  # type: ignore[assignment]
    forward = main["forward_negotiation"]
    reverse = main["reverse_negotiation"]
    controls = protocol["sheaf_controls"]  # type: ignore[assignment]
    checks = {
        "forward_hidden_modifiers_are_recovered_only_post_hoc": main["forward_discovered_shear_coefficients"]
        == ["1/2", "-1/3"],
        "reverse_compiler_recovers_inverse_modifier_coefficients": main["reverse_discovered_shear_coefficients"]
        == ["1/3", "-1/2"],
        "initial_structural_ambiguity_is_twofold": int(forward["structural_candidate_count"]) == 2
        and int(reverse["structural_candidate_count"]) == 2,
        "compiler_and_holdout_leave_one_correspondence_each_way": int(forward["compiler_valid_candidate_count"]) == 1
        and int(reverse["compiler_valid_candidate_count"]) == 1,
        "local_sections_form_a_three_level_tower": int(forward["sheaf"]["section_count"]) == 3
        and int(reverse["sheaf"]["section_count"]) == 3,
        "single_bounded_global_polynomial_does_not_exist_in_audited_degrees": all(
            not bool(value) for value in main["global_polynomial_exists_by_degree"].values()
        ),
        "versioned_drift_changes_only_deepest_rule": controls["modifier_version_reopen"]["decision"]
        == "REOPEN_MODIFIER_LAYER_VERSION",
        "relation_center_is_open": main["relation_sheaf_center_state"] == "OPEN",
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {"checks": checks, "pass": not failed, "failed_checks": failed}
