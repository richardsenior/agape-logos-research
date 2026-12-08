from __future__ import annotations

import itertools
import math
import random
from collections import Counter
from typing import Any, Sequence

import networkx as nx
import numpy as np

from .core import compose_permutations, permutation_orbits, permutation_order


def hamming_states(d: int, q: int) -> list[tuple[int, ...]]:
    return list(itertools.product(range(q), repeat=d))


def hamming_graph_data(d: int, q: int) -> tuple[list[tuple[int, ...]], list[tuple[int, int]], list[list[int]]]:
    states = hamming_states(d, q)
    edges: list[tuple[int, int]] = []
    adjacency = [[] for _ in states]
    for i, a in enumerate(states):
        for j in range(i + 1, len(states)):
            b = states[j]
            if sum(x != y for x, y in zip(a, b)) == 1:
                edges.append((i, j))
                adjacency[i].append(j)
                adjacency[j].append(i)
    return states, edges, adjacency


def adjacency_from_graph(graph: nx.Graph) -> list[list[int]]:
    return [sorted(map(int, graph.neighbors(i))) for i in range(graph.number_of_nodes())]


def tuple_transform(d: int, q: int, coordinate_source: Sequence[int], symbol_maps: Sequence[Sequence[int]]) -> list[int]:
    states = hamming_states(d, q)
    index = {state: i for i, state in enumerate(states)}
    result: list[int] = []
    for state in states:
        output = tuple(
            int(symbol_maps[target][state[int(coordinate_source[target])]])
            for target in range(d)
        )
        result.append(index[output])
    return result


def coordinate_rotation(d: int, q: int, shift: int = 1) -> list[int]:
    return tuple_transform(d, q, [((target + shift) % d) for target in range(d)], [list(range(q)) for _ in range(d)])


def uniform_symbol_map(d: int, q: int, symbol_map: Sequence[int]) -> list[int]:
    return tuple_transform(d, q, list(range(d)), [list(symbol_map) for _ in range(d)])


def permutation_power(permutation: Sequence[int], exponent: int) -> list[int]:
    result = list(range(len(permutation)))
    base = list(map(int, permutation))
    while exponent:
        if exponent & 1:
            result = compose_permutations(base, result)
        base = compose_permutations(base, base)
        exponent >>= 1
    return result


def random_gauge_cocycle(loop: Sequence[int], base: Sequence[int], rng: random.Random) -> list[int]:
    potential = [rng.randrange(2) for _ in loop]
    return [int(base[x]) ^ potential[x] ^ potential[int(loop[x])] for x in range(len(loop))]


def cocycle_from_orbit_holonomy(loop: Sequence[int], holonomies: Sequence[int]) -> list[int]:
    labels = [0] * len(loop)
    for orbit, hol in zip(permutation_orbits(loop), holonomies):
        labels[min(orbit)] = int(hol)
    return labels


def generate_local_session(
    adjacency: Sequence[Sequence[int]], length: int, rng: random.Random, jump_probability: float
) -> tuple[list[int], list[int]]:
    n = len(adjacency)
    current = rng.randrange(n)
    states = [current]
    fiber = [rng.randrange(2)]
    z = fiber[0]
    for _ in range(length - 1):
        if rng.random() < jump_probability:
            nxt = rng.randrange(n)
        else:
            nxt = rng.choice(adjacency[current])
        if rng.random() < 0.5:
            z ^= 1
        states.append(nxt)
        fiber.append(z)
        current = nxt
    return states, fiber


def generate_noise_session(n: int, length: int, rng: random.Random) -> tuple[list[int], list[int]]:
    states = [rng.randrange(n) for _ in range(length)]
    fiber = [rng.randrange(2) for _ in range(length)]
    return states, fiber


def generate_loop_session(
    loop: Sequence[int],
    cocycle: Sequence[int] | None,
    length: int,
    rng: random.Random,
    restart_probability: float,
    fiber_observation_noise: float,
) -> tuple[list[int], list[int] | None]:
    n = len(loop)
    current = rng.randrange(n)
    latent_z = rng.randrange(2)
    states = [current]
    observed_fiber = [latent_z ^ int(rng.random() < fiber_observation_noise)] if cocycle is not None else None
    for _ in range(length - 1):
        if rng.random() < restart_probability:
            nxt = rng.randrange(n)
            latent_z = rng.randrange(2)
        else:
            nxt = int(loop[current])
            if cocycle is not None:
                latent_z ^= int(cocycle[current])
        states.append(nxt)
        if observed_fiber is not None:
            observed_fiber.append(latent_z ^ int(rng.random() < fiber_observation_noise))
        current = nxt
    return states, observed_fiber


def anonymize_sessions(sessions: list[dict[str, Any]], n: int, rng: random.Random) -> tuple[list[dict[str, Any]], list[int]]:
    opaque = rng.sample(range(100000, 999999), n)
    public: list[dict[str, Any]] = []
    for i, session in enumerate(sessions):
        public.append({
            "session_id": f"S{i:03d}",
            "states": [opaque[int(x)] for x in session["states"]],
            "fiber": session.get("fiber"),
        })
    rng.shuffle(public)
    for i, session in enumerate(public):
        session["session_id"] = f"S{i:03d}"
    return public, opaque


def make_world(
    world_id: str,
    rng: random.Random,
    *,
    d: int = 3,
    q: int = 4,
    graph_kind: str = "hamming",
    local_session_count: int = 8,
    local_length: int = 2600,
    local_jump_probability: float = 0.012,
    loop_kind: str = "dual6",
    loop_session_count: int = 5,
    loop_length: int = 3800,
    loop_restart_probability: float = 0.05,
    cocycle_kind: str = "gauge",
    fiber_noise: float = 0.004,
    noise_session_count: int = 2,
    noise_length: int = 1800,
    state_observation_noise: float = 0.003,
) -> tuple[dict[str, Any], dict[str, Any]]:
    states, h_edges, h_adjacency = hamming_graph_data(d, q)
    n = len(states)
    if graph_kind == "hamming":
        graph = nx.Graph()
        graph.add_nodes_from(range(n))
        graph.add_edges_from(h_edges)
    elif graph_kind == "rewired":
        graph = nx.Graph()
        graph.add_nodes_from(range(n))
        graph.add_edges_from(h_edges)
        nx.double_edge_swap(graph, nswap=max(3, n // 3), max_tries=10000, seed=rng.randrange(1 << 30))
    elif graph_kind == "random_regular":
        degree = d * (q - 1)
        graph = nx.random_regular_graph(degree, n, seed=rng.randrange(1 << 30))
    else:
        raise ValueError(graph_kind)
    adjacency = adjacency_from_graph(graph)

    loop: list[int] | None
    if loop_kind == "none":
        loop = None
    else:
        if d != 3 or q != 4:
            # Generic coordinate rotation is still a stable automorphism for controls.
            loop = coordinate_rotation(d, q, 1) if d >= 2 else list(range(n))
        elif loop_kind == "dual6":
            rotation = coordinate_rotation(3, 4, 1)
            complement = uniform_symbol_map(3, 4, [1, 0, 3, 2])
            loop = compose_permutations(complement, rotation)
        elif loop_kind == "dual6_inverse":
            rotation = coordinate_rotation(3, 4, 2)
            complement = uniform_symbol_map(3, 4, [1, 0, 3, 2])
            loop = compose_permutations(complement, rotation)
        elif loop_kind == "order12":
            rotation = coordinate_rotation(3, 4, 1)
            c4 = uniform_symbol_map(3, 4, [1, 2, 3, 0])
            loop = compose_permutations(c4, rotation)
        elif loop_kind == "rotation3":
            loop = coordinate_rotation(3, 4, 1)
        else:
            raise ValueError(loop_kind)

    sessions: list[dict[str, Any]] = []
    for _ in range(local_session_count):
        st, fb = generate_local_session(adjacency, local_length, rng, local_jump_probability)
        sessions.append({"states": st, "fiber": fb})

    base_holonomy: list[int] | None = None
    if loop is not None:
        orbit_lengths = list(map(len, permutation_orbits(loop)))
        if cocycle_kind in {"none", "no_data"}:
            base_holonomy = [0] * len(orbit_lengths)
        elif cocycle_kind in {"gauge", "zero"}:
            base_holonomy = [0] * len(orbit_lengths)
        elif cocycle_kind == "long":
            base_holonomy = [int(length == max(orbit_lengths)) for length in orbit_lengths]
        elif cocycle_kind == "short":
            base_holonomy = [int(length == min(orbit_lengths)) for length in orbit_lengths]
        elif cocycle_kind == "memorize":
            by_length: dict[int, list[int]] = {}
            for i, length in enumerate(orbit_lengths):
                by_length.setdefault(length, []).append(i)
            base_holonomy = [0] * len(orbit_lengths)
            # Ensure at least one same-length class contains both bits.
            target_group = max(by_length.values(), key=len)
            for j, orbit_i in enumerate(target_group):
                base_holonomy[orbit_i] = j % 2
            if not any(base_holonomy):
                base_holonomy[target_group[0]] = 1
        elif cocycle_kind == "unstable":
            base_holonomy = None
        else:
            raise ValueError(cocycle_kind)

        loops_to_use = [loop] * loop_session_count
        if loop_kind == "unstable_pair":
            raise ValueError("use make_unstable_loop_world")
        for _ in range(loop_session_count):
            if cocycle_kind == "no_data":
                cocycle = None
            else:
                hol = [rng.randrange(2) for _ in orbit_lengths] if cocycle_kind == "unstable" else list(base_holonomy or [])
                base = cocycle_from_orbit_holonomy(loop, hol)
                if cocycle_kind == "zero":
                    cocycle = base
                else:
                    cocycle = random_gauge_cocycle(loop, base, rng)
            st, fb = generate_loop_session(loop, cocycle, loop_length, rng, loop_restart_probability, fiber_noise)
            sessions.append({"states": st, "fiber": fb})

    for _ in range(noise_session_count):
        st, fb = generate_noise_session(n, noise_length, rng)
        sessions.append({"states": st, "fiber": fb})

    if state_observation_noise > 0:
        for session in sessions:
            session["states"] = [
                rng.randrange(n) if rng.random() < state_observation_noise else int(state)
                for state in session["states"]
            ]

    public_sessions, opaque = anonymize_sessions(sessions, n, rng)
    world = {
        "schema": "opaque-raw-transition-stream-v1",
        "world_id": world_id,
        "sessions": public_sessions,
    }
    truth = {
        "world_id": world_id,
        "latent_state_count": n,
        "graph_kind": graph_kind,
        "latent_d": d,
        "latent_q": q,
        "loop_kind": loop_kind,
        "loop_order": permutation_order(loop) if loop is not None else None,
        "cocycle_kind": cocycle_kind if loop is not None else "none",
        "local_session_count": local_session_count,
        "loop_session_count": loop_session_count if loop is not None else 0,
        "noise_session_count": noise_session_count,
        "state_observation_noise": state_observation_noise,
        "fiber_observation_noise": fiber_noise,
    }
    return world, truth


def make_unstable_loop_world(world_id: str, rng: random.Random, **kwargs: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    # Build local/noise bed first without loop, then append equal evidence for H and H^{-1}.
    world, truth = make_world(
        world_id,
        rng,
        loop_kind="none",
        loop_session_count=0,
        cocycle_kind="none",
        **kwargs,
    )
    # Decode opaque labels back only by rebuilding canonical sessions is inconvenient; create complete world directly.
    # Re-run a canonical generator with the same structural parameters in a separate local construction.
    d = int(kwargs.get("d", 3)); q = int(kwargs.get("q", 4))
    _, edges, adjacency = hamming_graph_data(d, q)
    n = q ** d
    sessions: list[dict[str, Any]] = []
    for _ in range(int(kwargs.get("local_session_count", 8))):
        st, fb = generate_local_session(adjacency, int(kwargs.get("local_length", 2600)), rng, float(kwargs.get("local_jump_probability", 0.012)))
        sessions.append({"states": st, "fiber": fb})
    r1 = coordinate_rotation(3, 4, 1); r2 = coordinate_rotation(3, 4, 2)
    k = uniform_symbol_map(3, 4, [1, 0, 3, 2])
    h1 = compose_permutations(k, r1); h2 = compose_permutations(k, r2)
    count = int(kwargs.get("loop_session_count", 6))
    for j in range(count):
        h = h1 if j % 2 == 0 else h2
        base = cocycle_from_orbit_holonomy(h, [0] * len(permutation_orbits(h)))
        cocycle = random_gauge_cocycle(h, base, rng)
        st, fb = generate_loop_session(h, cocycle, int(kwargs.get("loop_length", 3800)), rng, float(kwargs.get("loop_restart_probability", 0.05)), float(kwargs.get("fiber_noise", 0.004)))
        sessions.append({"states": st, "fiber": fb})
    for _ in range(int(kwargs.get("noise_session_count", 2))):
        st, fb = generate_noise_session(n, int(kwargs.get("noise_length", 1800)), rng)
        sessions.append({"states": st, "fiber": fb})
    state_noise = float(kwargs.get("state_observation_noise", 0.003))
    if state_noise > 0:
        for session in sessions:
            session["states"] = [rng.randrange(n) if rng.random() < state_noise else int(state) for state in session["states"]]
    public, _ = anonymize_sessions(sessions, n, rng)
    return {
        "schema": "opaque-raw-transition-stream-v1",
        "world_id": world_id,
        "sessions": public,
    }, {
        "world_id": world_id,
        "latent_state_count": n,
        "graph_kind": "hamming",
        "latent_d": 3,
        "latent_q": 4,
        "loop_kind": "unstable_pair",
        "loop_order": 6,
        "cocycle_kind": "gauge",
        "local_session_count": int(kwargs.get("local_session_count", 8)),
        "loop_session_count": count,
        "noise_session_count": int(kwargs.get("noise_session_count", 2)),
    }
