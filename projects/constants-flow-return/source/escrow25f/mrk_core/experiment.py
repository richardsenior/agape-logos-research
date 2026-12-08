from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from math import sqrt
from typing import Any, Sequence

from .center_birth import (
    canonical_reveal_network,
    reopen_certificate,
    seal_relation_centers,
    transformed_seal_signature,
)
from .exact import Matrix, factor_through_row_basis, identity, independent_rows, inverse, matmul, rank
from .lift import ModuleLift
from .network import LinearReturnNetwork, Port, PortTerm
from .observability import certify_network_rank, orientation_closed
from .primitives import parse_fraction


def _strip_runtime(value: object) -> object:
    if isinstance(value, dict):
        return {
            key: _strip_runtime(child)
            for key, child in value.items()
            if not str(key).startswith("_runtime_")
        }
    if isinstance(value, list):
        return [_strip_runtime(child) for child in value]
    if isinstance(value, tuple):
        return [_strip_runtime(child) for child in value]
    return value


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


def _invertibly_mixed_network(network: LinearReturnNetwork) -> LinearReturnNetwork:
    if len(network.ports) < 2:
        return network
    first = network.ports[0]
    second = network.ports[1]
    mixed_terms = tuple(first.terms) + tuple(second.terms)
    return LinearReturnNetwork(
        name=f"{network.name}_invertible_port_mix",
        role=network.role,
        ring_count=network.ring_count,
        edges=network.edges,
        ports=(
            Port(name=f"{first.name}_plus_{second.name}", terms=mixed_terms),
            Port(name=f"{first.name}_copy", terms=tuple(first.terms)),
        )
        + tuple(network.ports[2:]),
        meaning="invertible output-basis change",
    )


def _certificate(network: LinearReturnNetwork, config: dict[str, Any], refinement: int | None = None, stride: int = 1):
    return certify_network_rank(
        network,
        config["training_horizons"],
        config["holdout_horizons"],
        int(config["stability_window"]),
        int(config["main_refinement"] if refinement is None else refinement),
        stride,
    )


def _network_record(network: LinearReturnNetwork, suite: str, config: dict[str, Any]) -> tuple[dict[str, object], dict[str, object]]:
    refinement = int(config["main_refinement"])
    certificate = _certificate(network, config)
    seal = seal_relation_centers(
        network,
        certificate,
        refinement,
        int(config["decision_horizon"]),
    )
    reveal = canonical_reveal_network(network)
    reopen = reopen_certificate(
        network,
        seal,
        reveal,
        refinement,
        int(config["reveal_horizon"]),
    )

    record = network.to_dict()
    record.update(certificate.to_dict())
    record["suite"] = suite
    record["monodromy"] = network.monodromy_certificate(refinement)
    record["seal"] = _strip_runtime(seal)
    record["canonical_reopen"] = _strip_runtime(reopen)

    base_signature = None
    if seal.get("status") == "SEALED":
        base_signature = {
            "partition": seal["partition_certificate"]["selected_partition"],  # type: ignore[index]
            "center_count": seal["center_count"],
            "own_scalar_rank": seal["total_own_scalar_rank"],
            "escrow_scalar_rank": seal["total_escrow_scalar_rank"],
        }
    chart_rows: list[dict[str, object]] = []
    if certificate.oriented_certified:
        for name, chart in _charts(network.state_dimension):
            chart_inverse = inverse(chart)
            signature = transformed_seal_signature(network, certificate, chart, chart_inverse, refinement)
            signature.update(
                {
                    "chart": name,
                    "same_partition": base_signature is not None and signature["partition"] == base_signature["partition"],
                    "same_center_count": base_signature is not None and signature["center_count"] == base_signature["center_count"],
                    "same_own_rank": base_signature is not None and signature["own_scalar_rank"] == base_signature["own_scalar_rank"],
                    "same_escrow_rank": base_signature is not None and signature["escrow_scalar_rank"] == base_signature["escrow_scalar_rank"],
                }
            )
            chart_rows.append(signature)
    record["rechart_rows"] = chart_rows

    mixed = _invertibly_mixed_network(network)
    if mixed is network:
        record["port_basis_change"] = {"applicable": False, "same_decision": True}
    else:
        mixed_certificate = _certificate(mixed, config)
        mixed_seal = seal_relation_centers(
            mixed,
            mixed_certificate,
            refinement,
            int(config["decision_horizon"]),
        )
        record["port_basis_change"] = {
            "applicable": True,
            "base_decision": seal.get("decision"),
            "mixed_decision": mixed_seal.get("decision"),
            "base_center_count": seal.get("center_count"),
            "mixed_center_count": mixed_seal.get("center_count"),
            "base_own_rank": seal.get("total_own_scalar_rank"),
            "mixed_own_rank": mixed_seal.get("total_own_scalar_rank"),
            "base_escrow_rank": seal.get("total_escrow_scalar_rank"),
            "mixed_escrow_rank": mixed_seal.get("total_escrow_scalar_rank"),
            "same_decision": seal.get("decision") == mixed_seal.get("decision"),
        }

    stride_rows: list[dict[str, object]] = []
    for stride_value in config["return_stride_factors"]:
        stride = int(stride_value)
        stride_certificate = _certificate(network, config, stride=stride)
        stride_seal = seal_relation_centers(
            network,
            stride_certificate,
            refinement,
            int(config["decision_horizon"]),
        )
        stride_rows.append(
            {
                "stride": stride,
                "oriented_certified": stride_certificate.oriented_certified,
                "decision": stride_seal.get("decision"),
                "center_count": stride_seal.get("center_count"),
                "own_scalar_rank": stride_seal.get("total_own_scalar_rank"),
                "escrow_scalar_rank": stride_seal.get("total_escrow_scalar_rank"),
            }
        )
    record["return_stride_rows"] = stride_rows
    return record, seal


def _refinement_rows(network: LinearReturnNetwork, config: dict[str, Any]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    previous: Matrix | None = None
    for level_value in config["refinement_levels"]:
        level = int(level_value)
        monodromy = network.emergent_monodromy(level)
        certificate = _certificate(network, config, refinement=level)
        seal = seal_relation_centers(network, certificate, level, int(config["decision_horizon"]))
        rows.append(
            {
                "network": network.name,
                "refinement": level,
                "distance_from_previous": None if previous is None else _frobenius_distance(previous, monodromy),
                "oriented_certified": certificate.oriented_certified,
                "decision": seal.get("decision"),
                "center_count": seal.get("center_count"),
                "own_scalar_rank": seal.get("total_own_scalar_rank"),
                "escrow_scalar_rank": seal.get("total_escrow_scalar_rank"),
            }
        )
        previous = monodromy
    return rows


def _star_aggregate(epsilon: Fraction) -> LinearReturnNetwork:
    return LinearReturnNetwork.from_dict(
        {
            "name": f"star_eps_{epsilon}",
            "role": "state_dependent_seal_probe",
            "ring_count": 3,
            "edges": [
                {"name": "r01", "left": 0, "right": 1, "strength": "1/4"},
                {"name": "r02", "left": 0, "right": 2, "strength": str(Fraction(1, 4) + epsilon)},
            ],
            "ports": [
                {
                    "name": "q01_plus_q02",
                    "terms": [
                        {"kind": "q_difference", "left": 0, "right": 1, "coefficient": "1"},
                        {"kind": "q_difference", "left": 0, "right": 2, "coefficient": "1"},
                    ],
                }
            ],
            "meaning": "exact symmetry and symmetry-breaking sweep",
        }
    )


def _state_sweep(config: dict[str, Any]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    refinement = int(config["main_refinement"])
    for epsilon_raw in config["state_sweep_epsilons"]:
        epsilon = parse_fraction(epsilon_raw)
        network = _star_aggregate(epsilon)
        orientation = network.orientation()
        for horizon_value in config["state_sweep_horizons"]:
            horizon = int(horizon_value)
            response = network.future_response(horizon, refinement)
            scalar_rank = rank(response)
            closed = orientation_closed(response, orientation)
            if not closed:
                state = "UNSEALED_ORIENTATION_INCOMPLETE"
            elif scalar_rank == 2:
                state = "QUOTIENT_SEAL_ESCROW"
            elif scalar_rank == 4:
                state = "REOPEN_TO_FUSED_CENTER"
            else:
                state = "UNCLASSIFIED"
            rows.append(
                {
                    "epsilon": str(epsilon),
                    "epsilon_float": float(epsilon),
                    "horizon": horizon,
                    "scalar_rank": scalar_rank,
                    "orientation_closed": closed,
                    "module_rank": scalar_rank // 2 if closed and scalar_rank % 2 == 0 else None,
                    "state": state,
                }
            )
    return rows


def _reopen_records(
    networks: dict[str, LinearReturnNetwork],
    runtime_seals: dict[str, dict[str, object]],
    config: dict[str, Any],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    refinement = int(config["main_refinement"])
    horizon = int(config["reveal_horizon"])
    for raw in config["reopen_pairs"]:
        base_name = str(raw["base"])
        reveal_name = str(raw["reveal"])
        base = networks[base_name]
        reveal = canonical_reveal_network(base) if reveal_name == "canonical" else networks[reveal_name]
        row = reopen_certificate(base, runtime_seals[base_name], reveal, refinement, horizon)
        row["kind"] = raw["kind"]
        rows.append(_strip_runtime(row))
    return rows


def _center_lifts(records: Sequence[dict[str, object]], depth: int) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for record in records:
        seal = record["seal"]  # type: ignore[assignment]
        if seal["status"] != "SEALED":  # type: ignore[index]
            continue
        for center in seal["centers"]:  # type: ignore[index]
            module_rank = int(center["own_module_rank"])
            law = ModuleLift(module_rank).to_dict()
            law.update(
                {
                    "network": record["name"],
                    "center_id": center["center_id"],
                    "decision": seal["decision"],
                    "source_names": center["source_names"],
                }
            )
            ratios = ModuleLift(module_rank).iterate_ratios(depth)
            law["ratio_rows"] = ratios
            law["final_ratio"] = ratios[-1]["ratio"]
            rows.append(law)
    return rows


def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    main_networks = [LinearReturnNetwork.from_dict(raw) for raw in config["linear_networks"]]
    control_networks = [LinearReturnNetwork.from_dict(raw) for raw in config["diagnostic_controls"]]
    networks = {network.name: network for network in main_networks + control_networks}

    main_records: list[dict[str, object]] = []
    control_records: list[dict[str, object]] = []
    runtime_seals: dict[str, dict[str, object]] = {}
    for network in main_networks:
        record, seal = _network_record(network, "main", config)
        main_records.append(record)
        runtime_seals[network.name] = seal
    for network in control_networks:
        record, seal = _network_record(network, "diagnostic_control", config)
        control_records.append(record)
        runtime_seals[network.name] = seal

    selected = set(str(value) for value in config["refinement_networks"])
    refinement_rows: list[dict[str, object]] = []
    for network in main_networks:
        if network.name in selected:
            refinement_rows.extend(_refinement_rows(network, config))

    reopen_rows = _reopen_records(networks, runtime_seals, config)
    state_rows = _state_sweep(config)
    center_lifts = _center_lifts(main_records, int(config["lift_iteration_depth"]))

    return {
        "gate_name": config["gate_name"],
        "main_networks": main_records,
        "diagnostic_controls": control_records,
        "refinement_rows": refinement_rows,
        "reopen_rows": reopen_rows,
        "state_dependent_rows": state_rows,
        "center_lifts": center_lifts,
        "memory_constitution": {
            "perspective_count": 1,
            "memory_kind_count": 3,
            "memory_kinds": ["shared", "own", "relational"],
            "birth_operation": "certified relational memory is repartitioned exactly into newborn own memory and relational escrow",
            "parallel_rule": "keep the finest provenance-aligned direct-sum blocks that are autonomous under one full return",
            "fused_rule": "fuse source relations when no finer provenance partition is simultaneously direct and autonomous",
            "quotient_rule": "seal the minimum autonomous orientation-closed basis that predicts the certified future; retain the exact hidden complement in relational escrow",
            "reopen_rule": "promote the minimum number of complete orientation pairs required by a revealing future",
        },
    }
