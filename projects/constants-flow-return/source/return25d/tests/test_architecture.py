from __future__ import annotations


def _main(protocol_result: dict[str, object]) -> dict[str, dict[str, object]]:
    return {row["name"]: row for row in protocol_result["main_networks"]}  # type: ignore[index]


def test_parallel_and_fused_are_not_the_same_architecture(protocol_result: dict[str, object]) -> None:
    rows = _main(protocol_result)
    parallel = rows["parallel_disjoint_relations"]
    fused = rows["connected_chain_resolved"]
    assert parallel["oriented_module_rank"] == fused["oriented_module_rank"] == 2
    assert parallel["architecture_certificate"]["architecture"] == "parallel_resolved"
    assert fused["architecture_certificate"]["architecture"] == "fused_resolved"
    assert parallel["architecture_certificate"]["dependency_component_count"] == 2
    assert fused["architecture_certificate"]["dependency_component_count"] == 1


def test_cycle_edges_are_not_independent_carries(protocol_result: dict[str, object]) -> None:
    triangle = _main(protocol_result)["triangle_cycle_resolved"]
    assert triangle["edge_count"] == 3
    assert triangle["topological_module_capacity"] == 2
    assert triangle["oriented_module_rank"] == 2
    assert triangle["architecture_certificate"]["edge_cycle_redundancy"] == 1


def test_symmetry_and_port_define_a_predictive_quotient(protocol_result: dict[str, object]) -> None:
    rows = _main(protocol_result)
    resolved = rows["symmetric_star_resolved"]
    quotient = rows["symmetric_star_aggregate"]
    perturbed = rows["perturbed_star_aggregate"]
    assert resolved["oriented_module_rank"] == 2
    assert quotient["oriented_module_rank"] == 1
    assert quotient["architecture_certificate"]["architecture"] == "fused_quotient"
    assert perturbed["oriented_module_rank"] == 2
    assert perturbed["architecture_certificate"]["architecture"] == "fused_resolved"


def test_one_port_reveals_chain_over_horizon(protocol_result: dict[str, object]) -> None:
    chain = _main(protocol_result)["connected_chain_single_port"]
    curve = [int(value["rank"]) for value in chain["scalar_rank_curve"]]
    assert curve[:5] == [1, 2, 3, 4, 4]
