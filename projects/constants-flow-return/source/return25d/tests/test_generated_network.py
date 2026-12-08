from __future__ import annotations

from mrk_core.network import LinearReturnNetwork
from mrk_core.observability import certify_network_rank


def _network(config: dict[str, object], name: str, suite: str = "linear_networks") -> LinearReturnNetwork:
    raw = next(value for value in config[suite] if value["name"] == name)  # type: ignore[index]
    return LinearReturnNetwork.from_dict(raw)


def test_generated_monodromies_are_symplectic_and_unimodular(config: dict[str, object]) -> None:
    for suite in ("linear_networks", "diagnostic_controls"):
        for raw in config[suite]:  # type: ignore[index]
            network = LinearReturnNetwork.from_dict(raw)
            certificate = network.monodromy_certificate(int(config["main_refinement"]))
            assert certificate["unimodular"]
            assert certificate["symplectic"]


def test_one_active_relation_is_one_oriented_module_carry(config: dict[str, object]) -> None:
    network = _network(config, "single_coupled_relation_q_port")
    certificate = certify_network_rank(
        network,
        config["training_horizons"],  # type: ignore[arg-type]
        config["holdout_horizons"],  # type: ignore[arg-type]
        int(config["stability_window"]),
        int(config["main_refinement"]),
    )
    assert dict(certificate.scalar_rank_curve)[1] == 1
    assert dict(certificate.scalar_rank_curve)[2] == 2
    assert not dict(certificate.orientation_closure_curve)[1]
    assert dict(certificate.orientation_closure_curve)[2]
    assert certificate.oriented_module_rank == 1
    assert certificate.oriented_certified


def test_duplicate_port_does_not_create_a_second_carry(protocol_result: dict[str, object]) -> None:
    rows = {row["name"]: row for row in protocol_result["main_networks"]}  # type: ignore[index]
    assert rows["single_relation_duplicated_port"]["oriented_module_rank"] == 1
    assert rows["single_relation_duplicated_port"]["oriented_module_rank"] == rows["single_coupled_relation_q_port"]["oriented_module_rank"]
