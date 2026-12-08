from __future__ import annotations


def test_frequent_common_blindness_does_not_create_truth(p2p_result: dict[str, object]) -> None:
    control = p2p_result["common_blindness_control"]
    assert control["frequent_agreement_count"] == 16
    assert control["relation_center_state_before_reveal"] == "SEALED"
    assert set(control["tiers_before_independent_reveal"].values()) == {"PROVISIONAL"}
    assert control["frequency_is_not_truth"]


def test_independent_perspective_exposes_shared_error(p2p_result: dict[str, object]) -> None:
    control = p2p_result["common_blindness_control"]
    assert control["naive_majority_is_wrong"]
    assert control["independent_perspective_tier"] == "CERTIFIED"
    assert set(control["tiers_after_independent_reveal"].values()) == {"SUSPENDED"}


def test_provisional_soft_seal_is_exactly_reversible(p2p_result: dict[str, object]) -> None:
    control = p2p_result["reversible_soft_seal_control"]
    assert control["p_receive_status"] == "SOFT_SEAL_PROVISIONAL_CONSTRAINT"
    assert control["area_soft_sealed"] != control["area_base"]
    assert control["exact_area_restoration"]
    assert control["area_after_reopen"] == control["area_base"]
    assert control["bad_witness_quarantined"]


def test_source_error_and_relation_drift_are_separated(p2p_result: dict[str, object]) -> None:
    control = p2p_result["drift_vs_source_error_control"]
    assert control["source_error_tier_after"] == "SUSPENDED"
    assert control["drift_case_tier_after"] == "CERTIFIED"
    assert control["accepted_drift_certificate"]["accepted"]
    assert not control["incomplete_drift_certificate"]["accepted"]
    assert control["same_mismatch_different_classification"]


def test_integrity_and_replay_mutations_are_refused(p2p_result: dict[str, object]) -> None:
    controls = p2p_result["integrity_and_path_controls"]
    assert controls["valid_witness"]["accepted"]
    expected = {
        "duplicate": "DUPLICATE_ROOT_WITNESS",
        "forged_digest": "WITNESS_DIGEST_MISMATCH",
        "tampered_interval": "WITNESS_DIGEST_MISMATCH",
        "unknown_link_id": "DECODER_PATH_OR_DIGEST_MISMATCH",
        "target_epoch_replay": "ROOT_TOP_LEVEL_FIELD_MISMATCH",
    }
    for name, status in expected.items():
        assert not controls[name]["accepted"]
        assert controls[name]["status"] == status


def test_path_holonomy_refuses_false_center_gluing(p2p_result: dict[str, object]) -> None:
    control = p2p_result["path_holonomy_control"]
    assert control["consistent_two_path_composition_equal"]
    assert control["inconsistent_cycle_detected"]
    assert control["center_birth_refused_on_nonzero_chart_holonomy"]
