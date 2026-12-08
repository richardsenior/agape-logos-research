from __future__ import annotations


def test_refinement_preserves_module_rank_and_converges(protocol_result: dict[str, object]) -> None:
    grouped: dict[str, list[dict[str, object]]] = {}
    for row in protocol_result["refinement_rows"]:  # type: ignore[index]
        grouped.setdefault(str(row["network"]), []).append(row)
    for rows in grouped.values():
        assert len({row["oriented_module_rank"] for row in rows}) == 1
        distances = [float(row["distance_from_previous"]) for row in rows[1:]]
        assert all(later < earlier for earlier, later in zip(distances, distances[1:]))


def test_return_stride_rechart_and_port_mix_are_invariant(protocol_result: dict[str, object]) -> None:
    for network in protocol_result["main_networks"]:  # type: ignore[index]
        assert len({row["oriented_module_rank"] for row in network["return_stride_rows"]}) == 1
        assert all(row["oriented_certified"] for row in network["return_stride_rows"])
        for row in network["rechart_rows"]:
            assert row["base_rank"] == row["chart_rank"]
            assert row["base_orientation_closed"] == row["chart_orientation_closed"]
        mix = network["invertible_port_mix"]
        assert mix["base_rank"] == mix["mixed_rank"]
        assert mix["base_orientation_closed"] == mix["mixed_orientation_closed"]
