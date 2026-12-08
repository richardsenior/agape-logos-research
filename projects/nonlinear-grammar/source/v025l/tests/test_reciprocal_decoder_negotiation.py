from __future__ import annotations


def test_all_pairwise_links_are_certified(decoder_result: dict[str, object]) -> None:
    main = decoder_result["main_decoder_campaign"]
    assert main["all_pairwise_links_certified"]
    assert len(main["negotiations"]) == 3
    assert all(row["status"] == "CERTIFIED" for row in main["negotiations"])


def test_each_direction_uses_three_independent_anchors(decoder_result: dict[str, object]) -> None:
    for row in decoder_result["main_decoder_campaign"]["negotiations"]:
        assert len(row["forward"]["selected_event_ids"]) == 3
        assert len(row["reverse"]["selected_event_ids"]) == 3
        assert row["independent_directional_roots"]


def test_rank_and_decoder_uncertainty_collapse_together(decoder_result: dict[str, object]) -> None:
    for row in decoder_result["main_decoder_campaign"]["negotiations"]:
        for proposal in (row["forward"], row["reverse"]):
            assert [step["rank_after"] for step in proposal["schedule"][:3]] == [1, 2, 3]
            assert [step["degrees_of_freedom_after"] for step in proposal["schedule"][:3]] == [4, 2, 0]


def test_reciprocal_roundtrip_and_two_sided_holdout_are_required(decoder_result: dict[str, object]) -> None:
    for row in decoder_result["main_decoder_campaign"]["negotiations"]:
        assert row["reciprocal_roundtrip_exact"]
        assert row["forward_holdout_exact"]
        assert row["reverse_holdout_exact"]


def test_one_way_decoder_imposition_is_refused(decoder_result: dict[str, object]) -> None:
    control = decoder_result["decoder_controls"]["one_way_imposition"]
    assert control["status"] == "REFUSED"
    assert control["refusal_reason"] == "REVERSE_UNDERDETERMINED"
    assert control["one_way_imposition_refused"]


def test_training_fit_without_holdout_does_not_certify(decoder_result: dict[str, object]) -> None:
    control = decoder_result["decoder_controls"]["holdout_failure"]
    assert control["training_maps_are_reciprocal"]
    assert not control["forward_holdout_exact"]
    assert control["refusal_reason"] == "INDEPENDENT_HOLDOUT_FAILURE"


def test_independently_good_nonreciprocal_maps_are_refused(decoder_result: dict[str, object]) -> None:
    control = decoder_result["decoder_controls"]["nonreciprocal_proposals"]
    assert control["both_directional_training_fits"]
    assert control["both_directional_holdouts_fit_own_models"]
    assert not control["reciprocal_roundtrip_exact"]
    assert control["nonreciprocal_maps_refused"]


def test_collinear_mutual_agreement_does_not_create_decoder(decoder_result: dict[str, object]) -> None:
    control = decoder_result["decoder_controls"]["collinear_reciprocity"]
    assert control["forward_affine_rank"] == 2
    assert control["reverse_affine_rank"] == 2
    assert control["candidate_maps_are_distinct"]
    assert control["both_candidate_pairs_are_exactly_reciprocal"]
    assert control["decision"] == "REFUSED_UNDERDETERMINED_SHARED_BLIND_AXIS"
