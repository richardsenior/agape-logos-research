from __future__ import annotations

from math import sqrt
from typing import Any

from .architecture import architecture_certificate
from .exact import Matrix, identity, inverse, matmul, rank
from .lift import ModuleLift
from .network import LinearReturnNetwork
from .nonlinear import run_local_probe
from .observability import certify_network_rank, orientation_closed, rechart_certificate


def _frobenius_distance(left: Matrix, right: Matrix) -> float:
    if len(left) != len(right) or (left and len(left[0]) != len(right[0])):
        raise ValueError("matrix shape mismatch")
    return sqrt(
        sum(
            float(left[row][column] - right[row][column]) ** 2
            for row in range(len(left))
            for column in range(len(left[row]))
        )
    )


def _charts(dimension: int) -> list[tuple[str, Matrix]]:
    values: list[tuple[str, Matrix]] = [("identity", identity(dimension))]
    if dimension >= 2:
        shear = [list(row) for row in identity(dimension)]
        shear[0][1] += 1
        values.append(("local_shear", tuple(tuple(row) for row in shear)))
    if dimension >= 4:
        reverse = [list(row) for row in identity(dimension)]
        ring_count = dimension // 2
        reverse = [[0 for _ in range(dimension)] for _ in range(dimension)]
        for ring in range(ring_count):
            target = ring_count - 1 - ring
            reverse[2 * target][2 * ring] = 1
            reverse[2 * target + 1][2 * ring + 1] = 1
        values.append(("reverse_ring_order", tuple(tuple(row) for row in reverse)))
    signed = [list(row) for row in identity(dimension)]
    signed[-1][-1] = -1
    values.append(("last_axis_flip", tuple(tuple(row) for row in signed)))
    return values


def _mix_ports_response(response: Matrix, port_count: int, horizon: int) -> Matrix:
    if port_count < 2:
        return response
    rows = [list(row) for row in response]
    for step in range(int(horizon)):
        first = step * port_count
        second = first + 1
        original_first = rows[first][:]
        rows[first] = [left + right for left, right in zip(rows[first], rows[second])]
        rows[second] = original_first
    return tuple(tuple(value for value in row) for row in rows)


def _network_record(
    network: LinearReturnNetwork,
    suite: str,
    config: dict[str, Any],
) -> dict[str, object]:
    refinement = int(config["main_refinement"])
    certificate = certify_network_rank(
        network,
        config["training_horizons"],
        config["holdout_horizons"],
        int(config["stability_window"]),
        refinement,
    )
    horizon = int(config["architecture_horizon"])
    architecture = architecture_certificate(network, certificate, refinement, horizon)
    record = network.to_dict()
    record.update(certificate.to_dict())
    record["suite"] = suite
    record["monodromy"] = network.monodromy_certificate(refinement)
    record["architecture_certificate"] = architecture

    response = network.future_response(horizon, refinement)
    orientation = network.orientation()
    rechart_rows: list[dict[str, object]] = []
    for name, chart in _charts(network.state_dimension):
        chart_inv = inverse(chart)
        row = rechart_certificate(response, orientation, chart, chart_inv)
        row.update({"network": network.name, "chart": name})
        rechart_rows.append(row)
    record["rechart_rows"] = rechart_rows

    mixed = _mix_ports_response(response, network.output_dimension, horizon)
    record["invertible_port_mix"] = {
        "applicable": network.output_dimension >= 2,
        "base_rank": rank(response),
        "mixed_rank": rank(mixed),
        "base_orientation_closed": orientation_closed(response, orientation),
        "mixed_orientation_closed": orientation_closed(mixed, orientation),
    }

    stride_rows: list[dict[str, object]] = []
    for stride_value in config["return_stride_factors"]:
        stride = int(stride_value)
        stride_certificate = certify_network_rank(
            network,
            config["training_horizons"],
            config["holdout_horizons"],
            int(config["stability_window"]),
            refinement,
            stride,
        )
        stride_rows.append(
            {
                "stride": stride,
                "scalar_rank": stride_certificate.selected_scalar_rank,
                "holdout_rank": stride_certificate.holdout_scalar_rank,
                "oriented_module_rank": stride_certificate.oriented_module_rank,
                "oriented_certified": stride_certificate.oriented_certified,
            }
        )
    record["return_stride_rows"] = stride_rows
    return record


def _refinement_rows(
    network: LinearReturnNetwork,
    config: dict[str, Any],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    previous: Matrix | None = None
    for level_value in config["refinement_levels"]:
        level = int(level_value)
        monodromy = network.emergent_monodromy(level)
        certificate = certify_network_rank(
            network,
            config["training_horizons"],
            config["holdout_horizons"],
            int(config["stability_window"]),
            level,
        )
        rows.append(
            {
                "network": network.name,
                "refinement": level,
                "distance_from_previous": None if previous is None else _frobenius_distance(previous, monodromy),
                "selected_scalar_rank": certificate.selected_scalar_rank,
                "holdout_scalar_rank": certificate.holdout_scalar_rank,
                "oriented_module_rank": certificate.oriented_module_rank,
                "oriented_certified": certificate.oriented_certified,
                "monodromy": network.monodromy_certificate(level),
            }
        )
        previous = monodromy
    return rows


def _architecture_lift_record(record: dict[str, object], depth: int) -> dict[str, object]:
    architecture = record["architecture_certificate"]  # type: ignore[assignment]
    components = architecture["dependency_components"]  # type: ignore[index]
    component_lifts: list[dict[str, object]] = []
    for component in components:
        module_rank = component["oriented_module_rank"]
        if module_rank is None:
            continue
        law = ModuleLift(int(module_rank))
        row = law.to_dict()
        row.update(
            {
                "component_index": int(component["index"]),
                "ports": component["ports"],
                "sources": component["sources"],
            }
        )
        component_lifts.append(row)
    return {
        "network": record["name"],
        "architecture": architecture["architecture"],  # type: ignore[index]
        "component_lifts": component_lifts,
        "component_count": len(component_lifts),
    }


def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    main_networks = [LinearReturnNetwork.from_dict(raw) for raw in config["linear_networks"]]
    controls = [LinearReturnNetwork.from_dict(raw) for raw in config["diagnostic_controls"]]

    records = [_network_record(network, "main", config) for network in main_networks]
    control_records = [_network_record(network, "diagnostic_control", config) for network in controls]

    selected = set(str(value) for value in config["refinement_networks"])
    refinement_rows: list[dict[str, object]] = []
    for network in main_networks:
        if network.name in selected:
            refinement_rows.extend(_refinement_rows(network, config))

    nonlinear_rows = run_local_probe(
        config["nonlinear_local_probe"],
        int(config["main_refinement"]),
    )

    all_records = records + control_records
    certified_module_ranks = sorted(
        {
            int(record["oriented_module_rank"])
            for record in records
            if bool(record["oriented_certified"]) and record["oriented_module_rank"] is not None
        }
    )
    module_lifts = [ModuleLift(value).to_dict() for value in certified_module_ranks]
    architecture_lifts = [
        _architecture_lift_record(record, int(config["lift_iteration_depth"]))
        for record in records
        if bool(record["oriented_certified"])
    ]

    return {
        "gate_name": config["gate_name"],
        "main_networks": records,
        "diagnostic_controls": control_records,
        "refinement_rows": refinement_rows,
        "nonlinear_local_rows": nonlinear_rows,
        "certified_module_ranks": certified_module_ranks,
        "module_lifts": module_lifts,
        "architecture_lifts": architecture_lifts,
        "memory_constitution": {
            "perspective_count": 1,
            "memory_kind_count": 3,
            "memory_kinds": ["shared", "own", "relational"],
            "scalar_predictive_rank_is_not_yet_carry_count": True,
            "oriented_carry_requires_row_space_closure_under_local_orientation": True,
            "relational_module_rank_can_vary_with_perspective_horizon_symmetry_and_topology": True,
        },
    }
