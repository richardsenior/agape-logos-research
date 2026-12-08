from __future__ import annotations

from fractions import Fraction


def test_no_global_catalog_or_central_posterior_exists(p2p_result: dict[str, object]) -> None:
    main = p2p_result["main_campaign"]
    assert not main["global_catalog_object_present"]
    assert not main["central_posterior_object_present"]
    assert not main["final_germ"]["central_posterior_present"]


def test_all_multihop_compositions_are_exact(p2p_result: dict[str, object]) -> None:
    main = p2p_result["main_campaign"]
    assert main["all_exact_compositions"]
    assert all(row["exact_constraint_composition"] for row in main["composition_checks"])


def test_relation_center_births_after_first_matured_qp_pair(p2p_result: dict[str, object]) -> None:
    main = p2p_result["main_campaign"]
    assert main["first_relation_center_birth_epoch"] == 1
    assert main["final_relation_center_state"] == "OPEN"


def test_endpoint_trust_matures_unknown_provisional_certified(p2p_result: dict[str, object]) -> None:
    transitions = p2p_result["main_campaign"]["trust_transitions"]
    assert any(row["tier_before"] == "UNKNOWN" and row["tier_after"] == "PROVISIONAL" for row in transitions)
    assert any(row["tier_before"] == "PROVISIONAL" and row["tier_after"] == "CERTIFIED" for row in transitions)


def test_both_endpoint_ledgers_end_certified(p2p_result: dict[str, object]) -> None:
    matrix = p2p_result["main_campaign"]["final_trust_matrix"]
    assert matrix == {"CENTER_A": {"CENTER_C": "CERTIFIED"}, "CENTER_C": {"CENTER_A": "CERTIFIED"}}


def test_relay_transports_but_does_not_inherit_trust(p2p_result: dict[str, object]) -> None:
    controls = p2p_result["integrity_and_path_controls"]
    assert controls["relay_does_not_inherit_origin_trust"]
    matrix = p2p_result["main_campaign"]["final_trust_matrix"]
    assert "CENTER_B" not in matrix.get("CENTER_A", {})
    assert "CENTER_B" not in matrix.get("CENTER_C", {})


def test_holdout_prediction_round_remains_confirmed(p2p_result: dict[str, object]) -> None:
    assert p2p_result["main_campaign"]["holdout_round_confirmed"]


def test_unique_root_provenance_is_preserved(p2p_result: dict[str, object]) -> None:
    main = p2p_result["main_campaign"]
    assert main["received_witness_count"] == main["unique_root_witness_count"]
    roots = [row["root_witness_id"] for row in main["composition_checks"]]
    assert len(roots) == len(set(roots))


def test_distributed_germ_glues_nonzero_local_sections(p2p_result: dict[str, object]) -> None:
    germ = p2p_result["main_campaign"]["final_germ"]
    assert germ["mutual_certified"]
    assert germ["orientation_complete"]
    assert germ["roundtrip_exact"]
    assert germ["local_sections_overlap"]
    assert Fraction(str(germ["overlap_area_in_right_chart"])) > 0


def test_three_plus_one_memory_constitution_is_present(p2p_result: dict[str, object]) -> None:
    constitution = p2p_result["memory_constitution"]
    assert {"perspective_plus_one", "own_memory", "relational_memory", "shared_memory"} <= set(constitution)
    assert "escrow" in constitution["relational_memory"].lower()
    assert "distributed relation germ" in constitution["shared_memory"].lower()
