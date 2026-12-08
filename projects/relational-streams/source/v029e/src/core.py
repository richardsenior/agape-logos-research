from __future__ import annotations

import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment

NAME = "MRK RAW STREAM RELATIONAL BED GATE"
VERSION = "v0.29E"


def canonical_json(data: Any) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def permutation_is_bijective(permutation: Sequence[int]) -> bool:
    return sorted(int(x) for x in permutation) == list(range(len(permutation)))


def compose_permutations(left: Sequence[int], right: Sequence[int]) -> list[int]:
    return [int(left[int(right[i])]) for i in range(len(right))]


def permutation_power(permutation: Sequence[int], exponent: int) -> list[int]:
    result = list(range(len(permutation)))
    base = list(map(int, permutation))
    power = int(exponent)
    while power > 0:
        if power & 1:
            result = compose_permutations(base, result)
        base = compose_permutations(base, base)
        power >>= 1
    return result


def permutation_order(permutation: Sequence[int], cap: int = 100000) -> int | None:
    if not permutation_is_bijective(permutation):
        return None
    seen = [False] * len(permutation)
    order = 1
    for start in range(len(permutation)):
        if seen[start]:
            continue
        cur = start
        length = 0
        while not seen[cur]:
            seen[cur] = True
            cur = int(permutation[cur])
            length += 1
        if length:
            order = math.lcm(order, length)
            if order > cap:
                return order
    return order


def permutation_orbits(permutation: Sequence[int]) -> list[list[int]]:
    seen: set[int] = set()
    out: list[list[int]] = []
    for start in range(len(permutation)):
        if start in seen:
            continue
        orbit: list[int] = []
        cur = start
        while cur not in seen:
            seen.add(cur)
            orbit.append(cur)
            cur = int(permutation[cur])
        out.append(orbit)
    out.sort(key=lambda x: (len(x), tuple(sorted(x))))
    return out


def graph_from_edges(node_count: int, edges: Iterable[tuple[int, int]]) -> nx.Graph:
    g = nx.Graph()
    g.add_nodes_from(range(node_count))
    g.add_edges_from((int(a), int(b)) for a, b in edges if int(a) != int(b))
    return g


def infer_hamming_candidates(node_count: int, degree: int) -> list[tuple[int, int]]:
    candidates: list[tuple[int, int]] = []
    for d in range(1, 13):
        for q in range(2, max(3, node_count + 1)):
            if q**d == node_count and d * (q - 1) == degree:
                candidates.append((d, q))
    return candidates


def _line_direction_components(graph: nx.Graph, lines: list[frozenset[int]], q: int) -> list[set[int]]:
    lg = nx.Graph()
    lg.add_nodes_from(range(len(lines)))
    for i, j in itertools.combinations(range(len(lines)), 2):
        if lines[i] & lines[j]:
            continue
        cross = sum(1 for u in lines[i] for v in lines[j] if graph.has_edge(u, v))
        if cross == q:
            lg.add_edge(i, j)
    return [set(c) for c in nx.connected_components(lg)]


def discover_hamming_geometry(node_count: int, edges: Sequence[tuple[int, int]]) -> dict[str, Any]:
    graph = graph_from_edges(node_count, edges)
    degrees = [degree for _, degree in graph.degree()]
    if not degrees or len(set(degrees)) != 1:
        return {
            "sealed": False,
            "reason": "NONREGULAR_RELATION",
            "node_count": node_count,
            "degree_histogram": dict(sorted(Counter(degrees).items())),
        }
    degree = degrees[0]
    candidates = infer_hamming_candidates(node_count, degree)
    if len(candidates) != 1:
        return {
            "sealed": False,
            "reason": "HAMMING_PARAMETERS_NOT_UNIQUE",
            "node_count": node_count,
            "degree": degree,
            "candidates": candidates,
        }
    d, q = candidates[0]
    maximal = [frozenset(c) for c in nx.find_cliques(graph)]
    lines = sorted({c for c in maximal if len(c) == q}, key=lambda c: tuple(sorted(c)))
    expected_lines = d * q ** (d - 1)
    if len(lines) != expected_lines:
        return {
            "sealed": False,
            "reason": "LINE_COUNT_MISMATCH",
            "d": d,
            "q": q,
            "line_count": len(lines),
            "expected_line_count": expected_lines,
        }
    multiplicity = {tuple(sorted(e)): 0 for e in graph.edges()}
    for line in lines:
        for edge in itertools.combinations(sorted(line), 2):
            if edge in multiplicity:
                multiplicity[edge] += 1
    if set(multiplicity.values()) != {1}:
        return {
            "sealed": False,
            "reason": "EDGE_NOT_IN_UNIQUE_LINE",
            "d": d,
            "q": q,
            "multiplicity_histogram": dict(sorted(Counter(multiplicity.values()).items())),
        }
    direction_components = _line_direction_components(graph, lines, q)
    if len(direction_components) != d or any(len(c) != q ** (d - 1) for c in direction_components):
        return {
            "sealed": False,
            "reason": "DIRECTION_FACTORISATION_FAILED",
            "d": d,
            "q": q,
            "component_sizes": sorted(len(c) for c in direction_components),
        }
    line_direction = {line_i: direction for direction, comp in enumerate(direction_components) for line_i in comp}
    edge_direction: dict[tuple[int, int], int] = {}
    for line_i, line in enumerate(lines):
        for edge in itertools.combinations(sorted(line), 2):
            edge_direction[edge] = line_direction[line_i]
    coordinates = np.zeros((node_count, d), dtype=int)
    coordinate_blocks: list[list[list[int]]] = []
    for direction in range(d):
        reduced = nx.Graph()
        reduced.add_nodes_from(graph.nodes())
        reduced.add_edges_from(
            e for e in graph.edges() if edge_direction[tuple(sorted(e))] != direction
        )
        comps = [sorted(c) for c in nx.connected_components(reduced)]
        comps.sort(key=lambda c: tuple(c))
        if len(comps) != q or any(len(c) != q ** (d - 1) for c in comps):
            return {
                "sealed": False,
                "reason": "COORDINATE_PARTITION_FAILED",
                "d": d,
                "q": q,
                "direction": direction,
                "component_sizes": sorted(len(c) for c in comps),
            }
        for value, comp in enumerate(comps):
            for v in comp:
                coordinates[v, direction] = value
        coordinate_blocks.append(comps)
    reconstructed: set[tuple[int, int]] = set()
    for a, b in itertools.combinations(range(node_count), 2):
        if int(np.sum(coordinates[a] != coordinates[b])) == 1:
            reconstructed.add((a, b))
    actual = {tuple(sorted(e)) for e in graph.edges()}
    if reconstructed != actual:
        return {
            "sealed": False,
            "reason": "CARTESIAN_RECONSTRUCTION_FAILED",
            "d": d,
            "q": q,
            "missing_edges": len(actual - reconstructed),
            "extra_edges": len(reconstructed - actual),
        }
    return {
        "sealed": True,
        "reason": "EXACT_HAMMING_FACTORISATION",
        "node_count": node_count,
        "edge_count": len(actual),
        "degree": degree,
        "d": d,
        "q": q,
        "line_count": len(lines),
        "coordinates": coordinates.tolist(),
        "coordinate_blocks": coordinate_blocks,
        "edge_direction": {f"{a},{b}": int(direction) for (a, b), direction in edge_direction.items()},
        "cartesian_reconstruction_exact": True,
    }


def _encode_world_states(world: Mapping[str, Any]) -> tuple[list[dict[str, Any]], list[Any]]:
    tokens: set[Any] = set()
    for session in world.get("sessions", []):
        tokens.update(session.get("states", []))
    ordered = sorted(tokens, key=lambda x: (str(type(x)), str(x)))
    index = {token: i for i, token in enumerate(ordered)}
    sessions: list[dict[str, Any]] = []
    for session in world.get("sessions", []):
        states = [index[token] for token in session.get("states", [])]
        fiber = session.get("fiber")
        if fiber is not None:
            fiber = [int(x) & 1 for x in fiber]
        sessions.append({"session_id": session.get("session_id"), "states": states, "fiber": fiber})
    return sessions, ordered


def _transition_counts(states: Sequence[int]) -> Counter[tuple[int, int]]:
    return Counter((int(a), int(b)) for a, b in zip(states, states[1:]) if int(a) != int(b))


def _all_transition_counts(states: Sequence[int]) -> Counter[tuple[int, int]]:
    return Counter((int(a), int(b)) for a, b in zip(states, states[1:]))


def session_statistics(session: Mapping[str, Any], node_count: int) -> dict[str, Any]:
    states = list(map(int, session.get("states", [])))
    counts = _transition_counts(states)
    total = sum(counts.values())
    by_source: dict[int, Counter[int]] = defaultdict(Counter)
    for (a, b), count in counts.items():
        by_source[a][b] += count
    predictable = sum(max(row.values()) for row in by_source.values()) / total if total else 0.0
    reciprocal_weight = sum(count for (a, b), count in counts.items() if counts.get((b, a), 0) > 0)
    reciprocity = reciprocal_weight / total if total else 0.0
    outdegrees = [len(row) for row in by_source.values()]
    coverage = len(set(states)) / node_count if node_count else 0.0
    return {
        "session_id": session.get("session_id"),
        "transition_count": total,
        "coverage": coverage,
        "predictability": predictable,
        "reciprocity": reciprocity,
        "median_observed_outdegree": float(np.median(outdegrees)) if outdegrees else 0.0,
        "mean_observed_outdegree": float(np.mean(outdegrees)) if outdegrees else 0.0,
    }


def classify_sessions(sessions: Sequence[Mapping[str, Any]], node_count: int) -> dict[str, Any]:
    stats = [session_statistics(s, node_count) for s in sessions]
    loop_indices: list[int] = []
    local_indices: list[int] = []
    other_indices: list[int] = []
    for i, st in enumerate(stats):
        if st["coverage"] >= 0.72 and st["predictability"] >= 0.72:
            loop_indices.append(i)
        elif (
            st["coverage"] >= 0.72
            and st["reciprocity"] >= 0.68
            and st["predictability"] <= 0.58
            and st["median_observed_outdegree"] <= max(4.0, 0.35 * node_count)
        ):
            local_indices.append(i)
        else:
            other_indices.append(i)
    return {
        "statistics": stats,
        "loop_indices": loop_indices,
        "local_indices": local_indices,
        "other_indices": other_indices,
    }


def _recover_edges_from_session_subset(
    sessions: Sequence[Mapping[str, Any]], indices: Sequence[int], support_fraction: float
) -> tuple[set[tuple[int, int]], Counter[tuple[int, int]], dict[str, Any]]:
    """Recover a recurrent symmetric relation without a degree prior.

    An edge must recur reciprocally in independent sessions and carry nontrivial
    aggregate reciprocal mass.  A largest-gap diagnostic is reported, but the
    decision does not depend on a Hamming target or a known node degree.
    """
    support: Counter[tuple[int, int]] = Counter()
    reciprocal_mass: Counter[tuple[int, int]] = Counter()
    for i in indices:
        counts = _transition_counts(sessions[i]["states"])
        reciprocal: set[tuple[int, int]] = set()
        for (a, b), count in counts.items():
            if a == b or counts.get((b, a), 0) <= 0:
                continue
            reciprocal.add(tuple(sorted((a, b))))
        support.update(reciprocal)
        for a, b in reciprocal:
            reciprocal_mass[(a, b)] += min(counts.get((a, b), 0), counts.get((b, a), 0))
    support_threshold = max(2, int(math.ceil(support_fraction * len(indices)))) if indices else 999999
    mass_threshold = max(3, int(math.ceil(0.5 * len(indices)))) if indices else 999999
    edges = {
        edge for edge, count in support.items()
        if count >= support_threshold and reciprocal_mass.get(edge, 0) >= mass_threshold
    }
    ranked = sorted(reciprocal_mass.items(), key=lambda item: (-item[1], item[0]))
    best_gap: tuple[float, int, int, int] | None = None
    for idx in range(len(ranked) - 1):
        high = int(ranked[idx][1]); low = int(ranked[idx + 1][1])
        if low <= 0:
            continue
        candidate = (high / low, idx, high, low)
        if best_gap is None or candidate[0] > best_gap[0]:
            best_gap = candidate
    return edges, support, {
        "support_threshold": support_threshold,
        "mass_threshold": mass_threshold,
        "ranked_pair_count": len(ranked),
        "largest_ratio": None if best_gap is None else best_gap[0],
        "largest_gap_index": None if best_gap is None else best_gap[1],
        "edge_side_mass": None if best_gap is None else best_gap[2],
        "noise_side_mass": None if best_gap is None else best_gap[3],
    }


def recover_relational_bed(
    sessions: Sequence[Mapping[str, Any]], node_count: int, classification: Mapping[str, Any]
) -> dict[str, Any]:
    local = list(map(int, classification["local_indices"]))
    if len(local) < 3:
        return {
            "verdict": "INSUFFICIENT_RELATIONAL_BED",
            "sealed": False,
            "reason": "TOO_FEW_RECIPROCAL_SESSIONS",
            "local_session_count": len(local),
        }
    edges, support, gap_certificate = _recover_edges_from_session_subset(sessions, local, 0.35)
    midpoint = len(local) // 2
    left = local[:midpoint]
    right = local[midpoint:]
    _, left_support, left_gap = _recover_edges_from_session_subset(sessions, left, 0.25)
    _, right_support, right_gap = _recover_edges_from_session_subset(sessions, right, 0.25)
    left_coverage = sum(left_support.get(edge, 0) > 0 for edge in edges) / len(edges) if edges else 0.0
    right_coverage = sum(right_support.get(edge, 0) > 0 for edge in edges) / len(edges) if edges else 0.0
    split_jaccard = min(left_coverage, right_coverage)
    truncated_sessions: list[dict[str, Any]] = []
    for session in sessions:
        states = list(session["states"])
        stop = max(2, int(math.floor(0.75 * len(states))))
        truncated_sessions.append({"states": states[:stop]})
    earlier_edges, _, earlier_gap = _recover_edges_from_session_subset(truncated_sessions, local, 0.35)
    temporal_retention = len(earlier_edges & edges) / len(edges) if edges else 0.0
    temporal_jaccard = len(earlier_edges & edges) / len(earlier_edges | edges) if (earlier_edges | edges) else 0.0
    support_fractions = [support[e] / len(local) for e in edges]
    graph = graph_from_edges(node_count, edges)
    degrees = [d for _, d in graph.degree()]
    degree_cv = float(np.std(degrees) / np.mean(degrees)) if degrees and np.mean(degrees) else float("inf")
    isolated = sum(d == 0 for d in degrees)
    concatenated = [state for i in local for state in sessions[i]["states"]]
    quarter = max(1, len(concatenated) // 4)
    earlier = set(concatenated[:-quarter])
    late_new = set(concatenated[-quarter:]) - earlier
    late_new_fraction = len(late_new) / node_count if node_count else 1.0
    relation_stable = (
        len(edges) >= max(node_count - 1, 1)
        and split_jaccard >= 0.90
        and temporal_retention >= 0.98
        and temporal_jaccard >= 0.97
        and (float(np.median(support_fractions)) if support_fractions else 0.0) >= 0.55
        and isolated == 0
        and late_new_fraction <= 0.05
    )
    if not relation_stable:
        return {
            "verdict": "INSUFFICIENT_RELATIONAL_BED",
            "sealed": False,
            "reason": "RELATION_NOT_STABLE_ACROSS_STREAM_SPLITS",
            "local_session_count": len(local),
            "edge_count": len(edges),
            "split_jaccard": split_jaccard,
            "median_edge_support_fraction": float(np.median(support_fractions)) if support_fractions else 0.0,
            "degree_cv": degree_cv,
            "isolated_nodes": isolated,
            "late_new_state_fraction": late_new_fraction,
            "temporal_retention_at_75pct": temporal_retention,
            "temporal_jaccard_at_75pct": temporal_jaccard,
            "earlier_gap_certificate": earlier_gap,
            "gap_certificate": gap_certificate,
            "left_gap_certificate": left_gap,
            "right_gap_certificate": right_gap,
        }
    geometry = discover_hamming_geometry(node_count, sorted(edges))
    return {
        "verdict": "STABLE_RELATIONAL_BED",
        "sealed": True,
        "reason": "RECIPROCAL_RELATION_STABLE_ACROSS_STREAM_SPLITS",
        "local_session_count": len(local),
        "edge_count": len(edges),
        "edges": [list(edge) for edge in sorted(edges)],
        "split_jaccard": split_jaccard,
        "median_edge_support_fraction": float(np.median(support_fractions)),
        "minimum_edge_support_fraction": float(min(support_fractions)),
        "degree_cv": degree_cv,
        "isolated_nodes": isolated,
        "late_new_state_fraction": late_new_fraction,
        "temporal_retention_at_75pct": temporal_retention,
        "temporal_jaccard_at_75pct": temporal_jaccard,
        "earlier_gap_certificate": earlier_gap,
        "gap_certificate": gap_certificate,
        "left_gap_certificate": left_gap,
        "right_gap_certificate": right_gap,
        "geometry": geometry,
    }


def _session_successor_map(session: Mapping[str, Any], node_count: int) -> tuple[list[int], list[float]]:
    counts = np.zeros((node_count, node_count), dtype=np.int64)
    for a, b in zip(session["states"], session["states"][1:]):
        counts[int(a), int(b)] += 1
    mapping = [-1] * node_count
    confidence = [0.0] * node_count
    for source in range(node_count):
        row_sum = int(counts[source].sum())
        if row_sum:
            target = int(np.argmax(counts[source]))
            mapping[source] = target
            confidence[source] = float(counts[source, target] / row_sum)
    return mapping, confidence


def _mapping_agreement(a: Sequence[int], b: Sequence[int]) -> float:
    valid = [i for i, (x, y) in enumerate(zip(a, b)) if x >= 0 and y >= 0]
    return sum(a[i] == b[i] for i in valid) / len(valid) if valid else 0.0


def parse_edge_directions(geometry: Mapping[str, Any]) -> dict[tuple[int, int], int]:
    return {
        tuple(map(int, key.split(","))): int(value)
        for key, value in geometry.get("edge_direction", {}).items()
    }


def analyze_permutation(
    permutation: Sequence[int], graph: nx.Graph, geometry: Mapping[str, Any] | None
) -> dict[str, Any]:
    n = graph.number_of_nodes()
    if len(permutation) != n or not permutation_is_bijective(permutation):
        return {"bijective": False, "automorphism": False, "order": None}
    mapped_edges = {tuple(sorted((permutation[u], permutation[v]))) for u, v in graph.edges()}
    actual_edges = {tuple(sorted(e)) for e in graph.edges()}
    automorphism = mapped_edges == actual_edges
    out: dict[str, Any] = {
        "bijective": True,
        "automorphism": automorphism,
        "order": permutation_order(permutation),
        "fixed_points": sum(permutation[i] == i for i in range(n)),
    }
    if not automorphism or not geometry or not geometry.get("sealed"):
        return out
    directions = parse_edge_directions(geometry)
    d = int(geometry["d"])
    image_sets: list[set[int]] = [set() for _ in range(d)]
    for edge, direction in directions.items():
        mapped = tuple(sorted((permutation[edge[0]], permutation[edge[1]])))
        if mapped not in directions:
            out["direction_action_consistent"] = False
            return out
        image_sets[direction].add(directions[mapped])
    if any(len(values) != 1 for values in image_sets):
        out["direction_action_consistent"] = False
        return out
    induced = [next(iter(values)) for values in image_sets]
    out.update({
        "direction_action_consistent": True,
        "direction_permutation": induced,
        "preserves_directions": induced == list(range(d)),
        "direction_order": permutation_order(induced),
    })
    return out


def discover_stable_loop(
    sessions: Sequence[Mapping[str, Any]], node_count: int, classification: Mapping[str, Any], bed: Mapping[str, Any]
) -> dict[str, Any]:
    candidates = list(map(int, classification.get("loop_indices", [])))
    if len(candidates) < 2:
        return {
            "verdict": "NO_LOOP_EVIDENCE",
            "sealed": False,
            "candidate_session_count": len(candidates),
        }
    session_maps: list[list[int]] = []
    session_conf: list[list[float]] = []
    for i in candidates:
        mapping, conf = _session_successor_map(sessions[i], node_count)
        session_maps.append(mapping)
        session_conf.append(conf)
    agreement_graph = nx.Graph()
    agreement_graph.add_nodes_from(range(len(candidates)))
    agreement_matrix = np.eye(len(candidates))
    for i, j in itertools.combinations(range(len(candidates)), 2):
        agreement = _mapping_agreement(session_maps[i], session_maps[j])
        agreement_matrix[i, j] = agreement_matrix[j, i] = agreement
        if agreement >= 0.9:
            agreement_graph.add_edge(i, j)
    components = sorted(nx.connected_components(agreement_graph), key=lambda c: (-len(c), min(c)))
    largest = sorted(components[0]) if components else []
    if len(largest) < 2 or len(largest) / len(candidates) < 0.6:
        return {
            "verdict": "NO_STABLE_LOOP",
            "sealed": False,
            "candidate_session_count": len(candidates),
            "largest_consensus_cluster": len(largest),
            "cluster_fraction": len(largest) / len(candidates) if candidates else 0.0,
            "agreement_matrix": agreement_matrix.tolist(),
        }
    counts = np.zeros((node_count, node_count), dtype=np.float64)
    for local_i in largest:
        session = sessions[candidates[local_i]]
        for a, b in zip(session["states"], session["states"][1:]):
            counts[int(a), int(b)] += 1.0
    row_ind, col_ind = linear_sum_assignment(-counts)
    mapping = [-1] * node_count
    for a, b in zip(row_ind, col_ind):
        mapping[int(a)] = int(b)
    chosen = np.array([counts[a, mapping[a]] for a in range(node_count)])
    totals = counts.sum(axis=1)
    row_conf = np.divide(chosen, totals, out=np.zeros_like(chosen), where=totals > 0)
    cluster_agreement = [
        _mapping_agreement(mapping, session_maps[local_i]) for local_i in largest
    ]
    stable = (
        permutation_is_bijective(mapping)
        and float(np.median(row_conf)) >= 0.75
        and min(cluster_agreement) >= 0.9
    )
    if not stable:
        return {
            "verdict": "NO_STABLE_LOOP",
            "sealed": False,
            "candidate_session_count": len(candidates),
            "consensus_cluster_session_indices": [candidates[i] for i in largest],
            "median_row_confidence": float(np.median(row_conf)),
            "minimum_cluster_agreement": float(min(cluster_agreement)),
        }
    edges = [tuple(e) for e in bed.get("edges", [])]
    graph = graph_from_edges(node_count, edges)
    geometry = bed.get("geometry") if bed.get("sealed") else None
    analysis = analyze_permutation(mapping, graph, geometry)
    base: dict[str, Any] = {
        "sealed": True,
        "mapping": mapping,
        "candidate_session_count": len(candidates),
        "consensus_cluster_session_indices": [candidates[i] for i in largest],
        "consensus_cluster_fraction": len(largest) / len(candidates),
        "median_row_confidence": float(np.median(row_conf)),
        "minimum_row_confidence": float(np.min(row_conf)),
        "minimum_cluster_agreement": float(min(cluster_agreement)),
        "analysis": analysis,
    }
    if not analysis.get("automorphism"):
        base["verdict"] = "STABLE_TRANSFORM_NOT_RELATION_AUTOMORPHISM"
        return base
    order = analysis.get("order")
    base["orbit_count"] = len(permutation_orbits(mapping))
    base["orbit_length_histogram"] = dict(sorted(Counter(map(len, permutation_orbits(mapping))).items()))
    if geometry and geometry.get("sealed") and geometry.get("d") == 3 and geometry.get("q") == 4 and order == 6:
        k = permutation_power(mapping, 3)
        r = permutation_power(mapping, 4)
        ka = analyze_permutation(k, graph, geometry)
        ra = analyze_permutation(r, graph, geometry)
        exact = compose_permutations(k, r) == mapping == compose_permutations(r, k)
        if (
            exact
            and ka.get("order") == 2
            and ka.get("fixed_points") == 0
            and ka.get("preserves_directions")
            and ra.get("order") == 3
            and ra.get("direction_order") == 3
        ):
            base.update({
                "verdict": "SELF_DECOMPOSED_DUAL_HELIX_LOOP",
                "rotation": r,
                "complement": k,
                "self_decomposition": {
                    "K_equals_H3": True,
                    "R_equals_H4": True,
                    "H_equals_KR_equals_RK": True,
                    "K_analysis": ka,
                    "R_analysis": ra,
                },
                "axis_type": "DERIVED_QUOTIENT_AXIS_NOT_PRIMITIVE",
            })
            return base
    if geometry and geometry.get("sealed") and geometry.get("d") == 3 and geometry.get("q") == 4 and order == 12:
        p = permutation_power(mapping, 9)
        r = permutation_power(mapping, 4)
        pa = analyze_permutation(p, graph, geometry)
        ra = analyze_permutation(r, graph, geometry)
        if (
            pa.get("order") == 4
            and pa.get("preserves_directions")
            and ra.get("order") == 3
            and ra.get("direction_order") == 3
            and compose_permutations(p, r) == mapping
        ):
            base.update({
                "verdict": "TRANSFORM_EXTEND_C4",
                "new_transform": p,
                "rotation": r,
                "self_decomposition": {
                    "P_equals_H9": True,
                    "R_equals_H4": True,
                    "H_equals_PR_equals_RP": compose_permutations(r, p) == mapping,
                    "P_analysis": pa,
                    "R_analysis": ra,
                },
            })
            return base
    base["verdict"] = "STABLE_AUTOMORPHISM_OTHER"
    return base


def _fit_gf2_length_rule(orbit_lengths: Sequence[int], targets: Sequence[int]) -> dict[str, Any] | None:
    unique = sorted(set(map(int, orbit_lengths)))
    names = ["1"] + [f"I_len_{x}" for x in unique[:-1]]
    features = [[1] + [int(length == x) for x in unique[:-1]] for length in orbit_lengths]
    for coeff in itertools.product([0, 1], repeat=len(names)):
        pred = [sum(c * x for c, x in zip(coeff, row)) % 2 for row in features]
        if pred == list(map(int, targets)):
            return {
                "feature_names": names,
                "coefficients": list(coeff),
                "active_terms": [name for name, c in zip(names, coeff) if c],
            }
    return None


def discover_fiber_from_streams(
    sessions: Sequence[Mapping[str, Any]], loop: Mapping[str, Any]
) -> dict[str, Any]:
    if not loop.get("sealed") or "mapping" not in loop:
        return {"verdict": "NO_LOOP_FOR_FIBER"}
    mapping = list(map(int, loop["mapping"]))
    selected = list(map(int, loop.get("consensus_cluster_session_indices", [])))
    fiber_sessions = [i for i in selected if sessions[i].get("fiber") is not None]
    if len(fiber_sessions) < 3:
        return {
            "verdict": "NO_FIBER_DATA",
            "fiber_session_count": len(fiber_sessions),
        }
    orbits = permutation_orbits(mapping)
    replicate_holonomies: list[list[int]] = []
    replicate_edge_labels: list[list[int]] = []
    replicate_min_votes: list[int] = []
    for i in fiber_sessions:
        states = sessions[i]["states"]
        fiber = sessions[i]["fiber"]
        assert fiber is not None
        votes: list[list[int]] = [[] for _ in mapping]
        for t, (a, b) in enumerate(zip(states, states[1:])):
            if b == mapping[a]:
                votes[a].append(int(fiber[t]) ^ int(fiber[t + 1]))
        labels: list[int] = []
        counts: list[int] = []
        complete = True
        for values in votes:
            counts.append(len(values))
            if len(values) < 3:
                complete = False
                labels.append(0)
            else:
                labels.append(int(sum(values) * 2 >= len(values)))
        if not complete:
            continue
        hol = [sum(labels[v] for v in orbit) % 2 for orbit in orbits]
        replicate_holonomies.append(hol)
        replicate_edge_labels.append(labels)
        replicate_min_votes.append(min(counts))
    if len(replicate_holonomies) < 3:
        return {
            "verdict": "INCONCLUSIVE_FIBER",
            "complete_fiber_replicates": len(replicate_holonomies),
            "required": 3,
        }
    mode_holonomy: list[int] = []
    consistencies: list[float] = []
    for orbit_i in range(len(orbits)):
        values = [rep[orbit_i] for rep in replicate_holonomies]
        ones = sum(values)
        mode = int(ones * 2 >= len(values))
        mode_holonomy.append(mode)
        consistencies.append(max(ones, len(values) - ones) / len(values))
    stable = min(consistencies) >= 0.8
    out: dict[str, Any] = {
        "fiber_session_count": len(fiber_sessions),
        "complete_fiber_replicates": len(replicate_holonomies),
        "minimum_edge_vote_count": min(replicate_min_votes),
        "orbit_lengths": list(map(len, orbits)),
        "replicate_holonomies": replicate_holonomies,
        "mode_holonomy": mode_holonomy,
        "minimum_orbit_consistency": min(consistencies),
    }
    if not stable:
        out["verdict"] = "NO_STABLE_COCYCLE"
        return out
    if not any(mode_holonomy):
        any_nonzero_edge = any(any(labels) for labels in replicate_edge_labels)
        out.update({
            "verdict": "RETURN_GAUGE" if any_nonzero_edge else "RETURN_ZERO",
            "new_axis_required": False,
            "gauge_removable_by_zero_holonomy": True,
        })
        return out
    rule = _fit_gf2_length_rule(list(map(len, orbits)), mode_holonomy)
    if rule is None:
        out.update({
            "verdict": "MEMORIZATION_REJECTED",
            "new_axis_required": False,
            "reason": "STABLE_BUT_NOT_TRANSFERABLE_IN_FROZEN_ORBIT_LANGUAGE",
        })
        return out
    lifted_orders = [length * (2 if hol else 1) for length, hol in zip(map(len, orbits), mode_holonomy)]
    out.update({
        "verdict": "HOLONOMY_EXTEND_Z2",
        "new_axis_required": True,
        "fiber_order": 2,
        "orbit_rule": rule,
        "base_loop_order": permutation_order(mapping),
        "lifted_global_order": math.lcm(*lifted_orders),
        "lifted_orbit_orders": lifted_orders,
    })
    return out


def evaluate_world(world: Mapping[str, Any]) -> dict[str, Any]:
    sessions, public_tokens = _encode_world_states(world)
    node_count = len(public_tokens)
    classification = classify_sessions(sessions, node_count)
    bed = recover_relational_bed(sessions, node_count, classification)
    loop = discover_stable_loop(sessions, node_count, classification, bed)
    fiber = discover_fiber_from_streams(sessions, loop)
    geometry = bed.get("geometry", {"sealed": False, "reason": "NO_STABLE_BED"})
    if not bed.get("sealed"):
        overall = "INSUFFICIENT_RELATIONAL_BED"
    elif not geometry.get("sealed"):
        overall = "STABLE_NONCODE_RELATION"
    elif int(geometry.get("d", -1)) != 3 or int(geometry.get("q", -1)) != 4:
        overall = "OTHER_FACTORISED_CODE"
    elif loop.get("verdict") == "SELF_DECOMPOSED_DUAL_HELIX_LOOP":
        overall = fiber.get("verdict", "CODE_WITH_LOOP")
    else:
        overall = loop.get("verdict", "CODE_GEOMETRY_ONLY")
    return {
        "world_id": world.get("world_id"),
        "schema": world.get("schema"),
        "observed_state_count": node_count,
        "session_count": len(sessions),
        "session_classification": classification,
        "relational_bed": bed,
        "geometry": geometry,
        "loop": loop,
        "fiber": fiber,
        "overall_verdict": overall,
    }
