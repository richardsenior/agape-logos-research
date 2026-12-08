from __future__ import annotations

from collections import deque
from fractions import Fraction

from .exact import Matrix, as_matrix, matmul, rank, transpose
from .network import LinearReturnNetwork
from .observability import NetworkRankCertificate


def _source_matrix(network: LinearReturnNetwork) -> Matrix:
    columns: list[tuple[Fraction, ...]] = []
    for q_mode, p_mode in network.edge_mode_vectors():
        columns.extend([q_mode, p_mode])
    return transpose(tuple(columns)) if columns else tuple()


def _port_rows(port_index: int, port_count: int, horizon: int) -> tuple[int, ...]:
    return tuple(port_index + step * port_count for step in range(int(horizon)))


def source_dependency_matrix(
    network: LinearReturnNetwork,
    response: Matrix,
    horizon: int,
) -> list[list[bool]]:
    modes = network.edge_mode_vectors()
    dependencies: list[list[bool]] = []
    for port_index in range(network.output_dimension):
        selected_rows = _port_rows(port_index, network.output_dimension, horizon)
        port_rows = tuple(response[index] for index in selected_rows)
        row: list[bool] = []
        for q_mode, p_mode in modes:
            q_response = matmul(port_rows, transpose((q_mode,)))
            p_response = matmul(port_rows, transpose((p_mode,)))
            row.append(any(value != 0 for item in q_response + p_response for value in item))
        dependencies.append(row)
    return dependencies


def bipartite_components(dependencies: list[list[bool]]) -> list[dict[str, list[int]]]:
    port_count = len(dependencies)
    source_count = 0 if not dependencies else len(dependencies[0])
    adjacency: dict[tuple[str, int], set[tuple[str, int]]] = {}
    for port in range(port_count):
        adjacency[("p", port)] = set()
    for source in range(source_count):
        adjacency[("s", source)] = set()
    for port, row in enumerate(dependencies):
        for source, active in enumerate(row):
            if active:
                adjacency[("p", port)].add(("s", source))
                adjacency[("s", source)].add(("p", port))

    unseen = set(adjacency)
    components: list[dict[str, list[int]]] = []
    while unseen:
        start = min(unseen)
        queue: deque[tuple[str, int]] = deque([start])
        unseen.remove(start)
        ports: list[int] = []
        sources: list[int] = []
        while queue:
            kind, index = queue.popleft()
            if kind == "p":
                ports.append(index)
            else:
                sources.append(index)
            for nxt in adjacency[(kind, index)]:
                if nxt in unseen:
                    unseen.remove(nxt)
                    queue.append(nxt)
        if ports or sources:
            components.append({"ports": sorted(ports), "sources": sorted(sources)})
    return components


def _component_rank(
    network: LinearReturnNetwork,
    response: Matrix,
    horizon: int,
    component: dict[str, list[int]],
) -> int:
    if not component["sources"] or not component["ports"]:
        return 0
    row_indices = sorted(
        port + step * network.output_dimension
        for step in range(int(horizon))
        for port in component["ports"]
    )
    rows = tuple(response[index] for index in row_indices)
    source_columns: list[tuple[Fraction, ...]] = []
    modes = network.edge_mode_vectors()
    for source in component["sources"]:
        source_columns.extend([modes[source][0], modes[source][1]])
    source_map = transpose(tuple(source_columns))
    return rank(matmul(rows, source_map))


def architecture_certificate(
    network: LinearReturnNetwork,
    certificate: NetworkRankCertificate,
    refinement: int,
    horizon: int,
) -> dict[str, object]:
    response = network.future_response(horizon, refinement)
    dependencies = source_dependency_matrix(network, response, horizon)
    components = bipartite_components(dependencies)
    source_map = _source_matrix(network)
    source_future_rank = rank(matmul(response, source_map)) if source_map else 0
    component_rows: list[dict[str, object]] = []
    for index, component in enumerate(components):
        scalar = _component_rank(network, response, horizon, component)
        component_rows.append(
            {
                "index": index,
                "ports": component["ports"],
                "sources": component["sources"],
                "scalar_rank": scalar,
                "oriented_module_rank": scalar // 2 if scalar % 2 == 0 else None,
            }
        )

    capacity = network.topological_module_capacity()
    module_rank = certificate.oriented_module_rank
    active_components = [value for value in components if value["sources"]]
    if not certificate.oriented_certified:
        architecture = "uncertified"
    elif len(active_components) > 1:
        architecture = "parallel_resolved" if module_rank == capacity else "parallel_quotient"
    elif len(network.edges) <= 1:
        architecture = "single_resolved" if module_rank == capacity else "single_quotient"
    else:
        architecture = "fused_resolved" if module_rank == capacity else "fused_quotient"

    return {
        "network": network.name,
        "role": network.role,
        "dependency_matrix": dependencies,
        "dependency_components": component_rows,
        "dependency_component_count": len(active_components),
        "source_future_rank": source_future_rank,
        "full_future_rank": rank(response),
        "source_span_is_sufficient": source_future_rank == rank(response),
        "topological_module_capacity": capacity,
        "edge_cycle_redundancy": max(0, len(network.edges) - capacity),
        "certified_module_rank": module_rank,
        "architecture": architecture,
    }
