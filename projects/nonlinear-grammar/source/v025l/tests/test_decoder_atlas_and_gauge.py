from __future__ import annotations


def test_negotiated_atlas_has_six_directional_edges(decoder_result: dict[str, object]) -> None:
    atlas = decoder_result["main_decoder_campaign"]["negotiated_atlas"]
    assert atlas["certified_directional_edge_count"] == 6
    assert set(atlas["centers"]) == {"CENTER_A", "CENTER_B", "CENTER_C"}


def test_global_cycle_holonomy_is_exact_identity(decoder_result: dict[str, object]) -> None:
    main = decoder_result["main_decoder_campaign"]
    assert main["cycle_holonomy_exact_identity"]
    assert main["cycle_holonomy"]["matrix"] == [["1", "0"], ["0", "1"]]
    assert main["cycle_holonomy"]["offset"] == ["0", "0"]


def test_direct_and_composed_decoder_paths_agree_on_holdout(decoder_result: dict[str, object]) -> None:
    main = decoder_result["main_decoder_campaign"]
    assert main["path_composition_exact"]
    assert main["path_holdout_exact"]


def test_post_birth_witness_is_path_independent(decoder_result: dict[str, object]) -> None:
    main = decoder_result["main_decoder_campaign"]
    assert main["post_birth_witness_transport_exact"]
    assert main["post_birth_witness_via_path"] == main["post_birth_witness_via_direct_link"]


def test_orientation_reversing_chart_links_are_legal_and_tracked(decoder_result: dict[str, object]) -> None:
    parities = {
        proposal["orientation_parity"]
        for row in decoder_result["main_decoder_campaign"]["negotiations"]
        for proposal in (row["forward"], row["reverse"])
    }
    assert parities == {-1, 1}


def test_independent_gauge_recharts_change_coefficients_not_decisions(decoder_result: dict[str, object]) -> None:
    gauge = decoder_result["decoder_controls"]["gauge_covariance"]
    assert gauge["all_links_covariant"]
    assert gauge["all_coefficients_changed"]
    assert gauge["base_cycle_flat"]
    assert gauge["recharted_cycle_flat"]
    assert gauge["atlas_birth_decision_invariant"]


def test_local_reciprocity_is_not_enough_when_cycle_has_holonomy(decoder_result: dict[str, object]) -> None:
    control = decoder_result["decoder_controls"]["holonomy"]
    assert control["all_local_links_reciprocally_certified"]
    assert not control["cycle_holonomy_is_identity"]
    assert control["global_atlas_birth_refused"]


def test_relation_atlas_center_opens_only_after_global_contract(decoder_result: dict[str, object]) -> None:
    main = decoder_result["main_decoder_campaign"]
    assert main["relation_atlas_center_state"] == "OPEN"
    assert main["global_atlas_birth_stage"] == 4
