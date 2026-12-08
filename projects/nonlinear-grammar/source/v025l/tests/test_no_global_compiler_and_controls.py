from __future__ import annotations


def test_no_single_polynomial_degree_one_to_four_fits(sheaf_result):
    results = sheaf_result["main_sheaf_campaign"]["global_polynomial_exists_by_degree"]
    assert results == {"1": False, "2": False, "3": False, "4": False}


def test_local_sheaf_passes_without_global_compiler(sheaf_result):
    main = sheaf_result["main_sheaf_campaign"]
    assert main["no_single_global_polynomial_in_frozen_grammar"]
    assert main["relation_sheaf_center_state"] == "OPEN"


def test_overlap_perturbation_refuses_seal(sheaf_result):
    control = sheaf_result["sheaf_controls"]["overlap_incompatibility"]
    assert control["status"] == "REFUSED"
    assert control["overlap_seal_refused"]


def test_holdout_perturbation_refuses_training_interpolation(sheaf_result):
    control = sheaf_result["sheaf_controls"]["holdout_failure"]
    assert control["status"] == "REFUSED"
    assert control["training_interpolation_not_enough"]


def test_uncovered_event_is_not_silently_extrapolated(sheaf_result):
    control = sheaf_result["sheaf_controls"]["uncovered_event"]
    assert control["status"] == "REFUSED"
    assert control["uncovered_event_not_extrapolated"]


def test_one_way_imposition_is_refused(sheaf_result):
    control = sheaf_result["sheaf_controls"]["one_way_imposition"]
    assert control["forward_status"] == "CERTIFIED"
    assert not control["reverse_proposal_present"]
    assert control["relation_birth_refused"]


def test_modifier_drift_reopens_only_deepest_layer(sheaf_result):
    control = sheaf_result["sheaf_controls"]["modifier_version_reopen"]
    assert control["decision"] == "REOPEN_MODIFIER_LAYER_VERSION"
    assert control["lower_compiler_prefixes_preserved"]


def test_old_modifier_version_is_retained_in_escrow(sheaf_result):
    control = sheaf_result["sheaf_controls"]["modifier_version_reopen"]
    assert control["old_last_layer_retained_in_relational_escrow"]


def test_diagonal_recharts_preserve_correspondence_and_decision(sheaf_result):
    control = sheaf_result["sheaf_controls"]["gauge_covariance"]
    assert control["correspondence_mapping_invariant"]
    assert control["decision_invariant"]


def test_recharts_change_local_coefficients(sheaf_result):
    assert sheaf_result["sheaf_controls"]["gauge_covariance"]["compiler_coefficients_changed"]


def test_reversing_layer_order_is_not_a_legal_rewrite(sheaf_result):
    control = sheaf_result["sheaf_controls"]["layer_order"]
    assert control["ordered_layers_noncommutative"]
    assert control["reversal_is_not_a_valid_compiler_rewrite"]
