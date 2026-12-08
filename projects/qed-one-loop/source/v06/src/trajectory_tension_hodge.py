from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

import numpy as np
from scipy.optimize import linprog

from .dirac_algebra import ANCHOR_LABELS, CHANNEL_NAMES, DIRECTED_CHANNELS


@dataclass(frozen=True)
class HodgeDecomposition:
    trace: np.ndarray
    divergence: np.ndarray
    gradient: np.ndarray
    cycle: np.ndarray
    common_cycle: np.ndarray
    residual_cycle: np.ndarray
    public_readback: np.ndarray


def incidence_matrix() -> np.ndarray:
    """Oriented incidence for the complete directed graph on four anchors.

    Each channel source->target has -1 at source and +1 at target.
    """
    matrix = np.zeros((4, 12), dtype=np.float64)
    for edge_index, (source, target) in enumerate(DIRECTED_CHANNELS):
        matrix[source, edge_index] = -1.0
        matrix[target, edge_index] = +1.0
    return matrix


def helmert_contrast_matrix() -> np.ndarray:
    """Three orthonormal contrasts spanning the zero-sum node subspace."""
    return np.asarray(
        [
            [1.0, -1.0, 0.0, 0.0],
            [1.0, 1.0, -2.0, 0.0],
            [1.0, 1.0, 1.0, -3.0],
        ],
        dtype=np.float64,
    ) / np.asarray([[np.sqrt(2.0)], [np.sqrt(6.0)], [np.sqrt(12.0)]])


def public_readback_matrix() -> np.ndarray:
    """Map 12 edge tensions to 1 common activity + 3 node imbalances.

    The kernel has dimension 8 and is exactly the hidden cycle-memory sector.
    """
    common = np.ones((1, 12), dtype=np.float64) / np.sqrt(12.0)
    imbalances = helmert_contrast_matrix() @ incidence_matrix()
    return np.vstack([common, imbalances])


def hodge_projectors() -> dict[str, np.ndarray]:
    b = incidence_matrix()
    laplacian = b @ b.T
    cut = b.T @ np.linalg.pinv(laplacian) @ b
    identity = np.eye(12, dtype=np.float64)
    cycle = identity - cut
    unit = np.ones(12, dtype=np.float64) / np.sqrt(12.0)
    common = np.outer(unit, unit)
    residual = cycle - common
    return {"cut": cut, "cycle": cycle, "common": common, "residual": residual}


def decompose_trace(trace: Iterable[float]) -> HodgeDecomposition:
    vector = np.asarray(tuple(trace), dtype=np.float64)
    if vector.shape != (12,):
        raise ValueError("trace must have shape (12,)")
    projectors = hodge_projectors()
    b = incidence_matrix()
    gradient = projectors["cut"] @ vector
    cycle = projectors["cycle"] @ vector
    common = projectors["common"] @ vector
    residual = projectors["residual"] @ vector
    return HodgeDecomposition(
        trace=vector,
        divergence=b @ vector,
        gradient=gradient,
        cycle=cycle,
        common_cycle=common,
        residual_cycle=residual,
        public_readback=public_readback_matrix() @ vector,
    )


def channel_index(source: int, target: int) -> int:
    try:
        return DIRECTED_CHANNELS.index((source, target))
    except ValueError as exc:
        raise ValueError(f"invalid directed channel {source}->{target}") from exc


def history_from_path(path: Iterable[int]) -> np.ndarray:
    nodes = list(path)
    if len(nodes) < 2:
        raise ValueError("path must contain at least two anchors")
    if any(node not in range(4) for node in nodes):
        raise ValueError("anchor indices must be 0..3")
    trace = np.zeros(12, dtype=np.float64)
    for source, target in zip(nodes[:-1], nodes[1:]):
        if source == target:
            raise ValueError("self transitions are not one of the twelve channels")
        trace[channel_index(source, target)] += 1.0
    return trace


def add_random_closed_cycles(
    trace: np.ndarray,
    rng: np.random.Generator,
    count: int,
    minimum_length: int = 2,
    maximum_length: int = 6,
) -> np.ndarray:
    output = np.asarray(trace, dtype=np.float64).copy()
    for _ in range(int(count)):
        start = int(rng.integers(4))
        length = int(rng.integers(minimum_length, maximum_length + 1))
        nodes = [start]
        current = start
        for _ in range(max(1, length - 1)):
            choices = [node for node in range(4) if node != current]
            current = int(rng.choice(choices))
            nodes.append(current)
        if nodes[-1] == start:
            previous = nodes[-2] if len(nodes) >= 2 else start
            choices = [node for node in range(4) if node != start and node != previous]
            if not choices:
                choices = [node for node in range(4) if node != start]
            nodes[-1] = int(rng.choice(choices))
        nodes.append(start)
        output += history_from_path(nodes)
    return output


def endpoint_from_divergence(trace: Iterable[float], tolerance: float = 1e-8) -> tuple[int, int]:
    divergence = incidence_matrix() @ np.asarray(tuple(trace), dtype=np.float64)
    source = int(np.argmin(divergence))
    target = int(np.argmax(divergence))
    expected = np.zeros(4, dtype=np.float64)
    expected[source] = divergence[source]
    expected[target] = divergence[target]
    if source == target or abs(divergence[source]) < tolerance or abs(divergence[target]) < tolerance:
        raise ValueError("trace has no resolved open source-target endpoint")
    return source, target


def native_endpoint_class(trace: Iterable[float]) -> int:
    source, target = endpoint_from_divergence(trace)
    return channel_index(source, target)


def minimal_nonnegative_completion(
    trace: Iterable[float],
    costs: Iterable[float] | None = None,
) -> dict[str, Any]:
    vector = np.asarray(tuple(trace), dtype=np.float64)
    if vector.shape != (12,):
        raise ValueError("trace must have shape (12,)")
    b = incidence_matrix()
    if costs is None:
        cost_vector = np.ones(12, dtype=np.float64)
    else:
        cost_vector = np.asarray(tuple(costs), dtype=np.float64)
        if cost_vector.shape != (12,) or np.any(cost_vector <= 0):
            raise ValueError("costs must be 12 positive numbers")
    result = linprog(
        c=cost_vector,
        A_eq=b,
        b_eq=-(b @ vector),
        bounds=[(0.0, None)] * 12,
        method="highs",
    )
    if not result.success:
        raise RuntimeError(f"readback completion failed: {result.message}")
    continuation = np.asarray(result.x, dtype=np.float64)
    closed = vector + continuation
    return {
        "continuation": continuation,
        "closed_trace": closed,
        "completion_cost": float(cost_vector @ continuation),
        "initial_divergence": b @ vector,
        "final_divergence": b @ closed,
        "final_residual": float(np.linalg.norm(b @ closed)),
        "solver_status": str(result.message),
    }


def generate_endpoint_dataset(
    samples_per_class: int,
    seed: int,
    cycle_noise_min: int,
    cycle_noise_max: int,
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    rows: list[np.ndarray] = []
    labels: list[int] = []
    for label, (source, target) in enumerate(DIRECTED_CHANNELS):
        for _ in range(samples_per_class):
            # The open displacement can itself contain a detour. Closed cycles are then added
            # and may dominate raw edge counts without changing the endpoint readback.
            if rng.random() < 0.5:
                base = history_from_path([source, target])
            else:
                middle = int(rng.choice([node for node in range(4) if node not in (source, target)]))
                base = history_from_path([source, middle, target])
            cycles = int(rng.integers(cycle_noise_min, cycle_noise_max + 1))
            row = add_random_closed_cycles(base, rng, cycles)
            # Positive per-edge dwell time leaves a directional tension trace.
            row *= rng.lognormal(mean=0.0, sigma=0.12, size=12)
            # Restore exact endpoint class after dwell-time modulation by adding the smallest
            # corrective open edge. This keeps the task about hidden cycles, not label noise.
            divergence = incidence_matrix() @ row
            correction = np.zeros(12, dtype=np.float64)
            target_divergence = np.zeros(4, dtype=np.float64)
            target_divergence[source] = -1.0
            target_divergence[target] = +1.0
            delta = target_divergence - divergence
            # Least-norm signed correction, shifted into a nonnegative pair flow.
            signed = incidence_matrix().T @ np.linalg.pinv(incidence_matrix() @ incidence_matrix().T) @ delta
            correction += signed
            minimum = float(np.min(row + correction))
            if minimum < 0:
                # Adding uniform circulation changes no divergence and restores nonnegativity.
                correction += (-minimum + 1e-8) * np.ones(12)
            row += correction
            rows.append(row)
            labels.append(label)
    permutation = rng.permutation(len(labels))
    return np.asarray(rows, dtype=np.float64)[permutation], np.asarray(labels, dtype=np.int64)[permutation]


def hodge_structure_certificate(seed: int = 20260728) -> dict[str, Any]:
    b = incidence_matrix()
    public = public_readback_matrix()
    projectors = hodge_projectors()
    identity = np.eye(12)
    rng = np.random.default_rng(seed)

    history_a = history_from_path([0, 1, 3])
    history_b = history_from_path([0, 2, 0, 1, 3])
    decomposition_a = decompose_trace(history_a)
    decomposition_b = decompose_trace(history_b)
    completion = minimal_nonnegative_completion(history_b)

    # A repeated choice creates a directed trace. Readback closes endpoint imbalance, while
    # the closed cycle memory remains as a distinct residual.
    repeated = np.zeros(12)
    repeated[channel_index(0, 1)] = 9.0
    repeated[channel_index(1, 2)] = 4.0
    repeated[channel_index(2, 0)] = 3.0
    repeated_decomposition = decompose_trace(repeated)
    repeated_completion = minimal_nonnegative_completion(repeated)

    random_vector = rng.normal(size=12)
    decomposition_random = decompose_trace(random_vector)
    reconstruction = (
        decomposition_random.gradient
        + decomposition_random.common_cycle
        + decomposition_random.residual_cycle
    )

    return {
        "schema": "TWELVE_TRAJECTORY_HODGE_CERTIFICATE_V0_4",
        "anchor_labels": list(ANCHOR_LABELS),
        "channel_names": list(CHANNEL_NAMES),
        "incidence_rank": int(np.linalg.matrix_rank(b)),
        "edge_dimension": 12,
        "cut_imbalance_dimension": int(np.linalg.matrix_rank(projectors["cut"])),
        "cycle_dimension": int(np.linalg.matrix_rank(projectors["cycle"])),
        "common_cycle_dimension": int(np.linalg.matrix_rank(projectors["common"])),
        "hidden_cycle_memory_dimension": int(np.linalg.matrix_rank(projectors["residual"])),
        "public_readback_rank": int(np.linalg.matrix_rank(public)),
        "public_readback_kernel_dimension": int(12 - np.linalg.matrix_rank(public)),
        "projector_partition_residual": float(
            np.linalg.norm(projectors["cut"] + projectors["common"] + projectors["residual"] - identity)
        ),
        "projector_pairwise_orthogonality_residual": float(
            max(
                np.linalg.norm(projectors["cut"] @ projectors["common"]),
                np.linalg.norm(projectors["cut"] @ projectors["residual"]),
                np.linalg.norm(projectors["common"] @ projectors["residual"]),
            )
        ),
        "random_reconstruction_residual": float(np.linalg.norm(random_vector - reconstruction)),
        "same_endpoints_example": {
            "history_a": history_a.tolist(),
            "history_b": history_b.tolist(),
            "divergence_a": decomposition_a.divergence.tolist(),
            "divergence_b": decomposition_b.divergence.tolist(),
            "same_divergence": bool(np.allclose(decomposition_a.divergence, decomposition_b.divergence)),
            "hidden_memory_distance": float(
                np.linalg.norm(decomposition_a.residual_cycle - decomposition_b.residual_cycle)
            ),
        },
        "readback_completion_example": {
            "initial_trace": history_b.tolist(),
            "continuation": completion["continuation"].tolist(),
            "final_divergence": completion["final_divergence"].tolist(),
            "final_residual": completion["final_residual"],
            "interpretation": "future continuation closes public imbalance without erasing the prior trace",
        },
        "repeated_use_example": {
            "trace": repeated.tolist(),
            "public_readback": repeated_decomposition.public_readback.tolist(),
            "gradient_norm": float(np.linalg.norm(repeated_decomposition.gradient)),
            "common_activity_norm": float(np.linalg.norm(repeated_decomposition.common_cycle)),
            "hidden_memory_norm": float(np.linalg.norm(repeated_decomposition.residual_cycle)),
            "continuation": repeated_completion["continuation"].tolist(),
            "closed_residual": repeated_completion["final_residual"],
        },
        "canonical_decomposition": "12 = 3 endpoint imbalance + 1 common circulation/activity + 8 hidden cycle-memory",
    }
