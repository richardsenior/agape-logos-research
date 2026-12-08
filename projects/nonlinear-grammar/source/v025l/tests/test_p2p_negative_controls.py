from __future__ import annotations


def test_valid_witness_is_accepted(p2p_result):
    assert p2p_result["integrity_and_path_controls"]["valid_witness"]["accepted"] is True


def test_duplicate_root_is_refused(p2p_result):
    row = p2p_result["integrity_and_path_controls"]["duplicate"]
    assert row == {"accepted": False, "status": "DUPLICATE_ROOT_WITNESS"}


def test_forged_digest_is_refused(p2p_result):
    row = p2p_result["integrity_and_path_controls"]["forged_digest"]
    assert row["accepted"] is False
    assert row["status"] == "WITNESS_DIGEST_MISMATCH"


def test_tampered_interval_is_refused(p2p_result):
    row = p2p_result["integrity_and_path_controls"]["tampered_interval"]
    assert row["accepted"] is False
    assert row["status"] == "WITNESS_DIGEST_MISMATCH"


def test_unknown_decoder_link_is_refused(p2p_result):
    row = p2p_result["integrity_and_path_controls"]["unknown_link_id"]
    assert row["accepted"] is False
    assert row["status"] == "DECODER_PATH_OR_DIGEST_MISMATCH"


def test_target_epoch_replay_is_refused(p2p_result):
    row = p2p_result["integrity_and_path_controls"]["target_epoch_replay"]
    assert row["accepted"] is False
    assert row["status"] == "ROOT_TOP_LEVEL_FIELD_MISMATCH"


def test_relay_loop_is_refused(p2p_result):
    assert p2p_result["integrity_and_path_controls"]["relay_loop"] == "RELAY_LOOP_REFUSED"


def test_unknown_decoder_edge_is_refused(p2p_result):
    assert p2p_result["integrity_and_path_controls"]["unknown_decoder"] == "UNKNOWN_DECODER_EDGE_REFUSED"


def test_provisional_witness_only_soft_seals(p2p_result):
    control = p2p_result["reversible_soft_seal_control"]
    assert control["tier_after_q"] == "PROVISIONAL"
    assert control["p_receive_status"] == "SOFT_SEAL_PROVISIONAL_CONSTRAINT"


def test_contradiction_reopens_exactly(p2p_result):
    control = p2p_result["reversible_soft_seal_control"]
    assert control["p_outcome"] == "SOURCE_CONTRADICTION"
    assert control["tier_after_contradiction"] == "SUSPENDED"
    assert control["exact_area_restoration"] is True
    assert control["area_after_reopen"] == control["area_base"]
    assert control["bad_witness_quarantined"] is True


def test_relation_drift_and_source_error_are_separated(p2p_result):
    control = p2p_result["drift_vs_source_error_control"]
    assert control["same_mismatch_different_classification"] is True
    assert control["source_error_tier_after"] == "SUSPENDED"
    assert control["drift_case_tier_after"] == "CERTIFIED"


def test_drift_certificate_requires_orientation_and_independence(p2p_result):
    control = p2p_result["drift_vs_source_error_control"]
    assert control["accepted_drift_certificate"]["accepted"] is True
    assert control["accepted_drift_certificate"]["orientation_complete"] is True
    assert control["accepted_drift_certificate"]["independent_centers"] is True
    assert control["incomplete_drift_certificate"]["accepted"] is False
    assert control["drift_reopen"]["status"] == "REOPEN_RELATION_MODEL_VERSION"
