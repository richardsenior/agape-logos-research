from __future__ import annotations


def test_p2p_runtime_has_no_global_catalog(p2p_result):
    assert p2p_result["main_campaign"]["global_catalog_object_present"] is False


def test_p2p_runtime_has_no_central_posterior(p2p_result):
    main = p2p_result["main_campaign"]
    assert main["central_posterior_object_present"] is False
    assert main["final_germ"]["central_posterior_present"] is False


def test_centers_hold_local_convex_sections(p2p_result):
    memories = p2p_result["main_campaign"]["final_memory_by_center"]
    assert memories
    for memory in memories.values():
        polygon = memory["current_polygon"]
        assert "vertices" in polygon
        assert polygon["empty"] is False


def test_public_witness_has_no_private_posterior_copy(p2p_result):
    main = p2p_result["main_campaign"]
    assert main["private_posterior_copy_count"] == 0
    assert main["all_public_witnesses_private_memory_free"] is True


def test_no_declared_source_authorization_graph(config):
    layer = config["peer_to_peer"]
    assert "authorized_sources" not in layer
    assert "authorization_graph" not in layer
    assert "trust_graph" not in layer


def test_trust_is_receiver_origin_scoped(p2p_result):
    matrix = p2p_result["main_campaign"]["final_trust_matrix"]
    assert matrix["CENTER_A"]["CENTER_C"] == "CERTIFIED"
    assert matrix["CENTER_C"]["CENTER_A"] == "CERTIFIED"
    assert "CENTER_B" not in matrix.get("CENTER_A", {})


def test_shared_object_is_a_germ_not_a_state_vector(p2p_result):
    germ = p2p_result["main_campaign"]["final_germ"]
    assert germ["germ_id"].startswith("germ-")
    assert germ["germ_payload"]["left_section"]
    assert germ["germ_payload"]["right_section"]


def test_claim_boundary_is_explicit(config):
    boundary = config["claim_boundary"].lower()
    assert "no claim" in boundary
    assert "psychological" in boundary
