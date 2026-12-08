#!/usr/bin/env python3
"""Core algorithms for MRK Boundary-Only Active Memory Tomograph v0.29I.

The tomograph never receives the hidden coupling matrix B, hidden memory matrix
H/R, branch coordinates, or branch labels.  Its public objects are boundary
impulse responses under chosen probes, scales, and interventions.

The gate studies four distinct objects:
  1. endpoint/DC flash,
  2. minimal boundary memory (block-Hankel/McMillan rank),
  3. multiscale genealogy visible at the boundary,
  4. interventional equivalence classes of hidden genealogies.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Any, Iterable, Sequence

import numpy as np

SQRT2 = float(np.sqrt(2.0))
# Columns: common A, difference A, common B, difference B.
CD_TO_RAW = np.array(
    [
        [1 / SQRT2, 1 / SQRT2, 0.0, 0.0],
        [1 / SQRT2, -1 / SQRT2, 0.0, 0.0],
        [0.0, 0.0, 1 / SQRT2, 1 / SQRT2],
        [0.0, 0.0, 1 / SQRT2, -1 / SQRT2],
    ],
    dtype=float,
)
RAW_TO_CD = CD_TO_RAW.T


@dataclass(frozen=True)
class Thresholds:
    endpoint_cluster: float = 1.0e-9
    response_separation: float = 1.0e-8
    hankel_relative: float = 1.0e-8
    hankel_absolute: float = 1.0e-11
    probe_regularizer: float = 1.0e-8
    probe_role_balance: float = 0.30
    probe_role_purity: float = 20.0


def common_difference_basis() -> dict[str, np.ndarray]:
    return {
        "A_COMMON": CD_TO_RAW[:, 0].copy(),
        "A_DIFFERENCE": CD_TO_RAW[:, 1].copy(),
        "B_COMMON": CD_TO_RAW[:, 2].copy(),
        "B_DIFFERENCE": CD_TO_RAW[:, 3].copy(),
    }


def view_embeddings() -> dict[str, np.ndarray]:
    """Columns embed reduced public roles into the four raw boundary ports."""
    family_forgotten = CD_TO_RAW @ np.array(
        [
            [1 / SQRT2, 0.0],
            [0.0, 1 / SQRT2],
            [1 / SQRT2, 0.0],
            [0.0, 1 / SQRT2],
        ],
        dtype=float,
    )
    return {
        "FULL_COMMON_AND_DIFFERENCE": CD_TO_RAW.copy(),
        "COMMON_ONLY": CD_TO_RAW[:, [0, 2]].copy(),
        "DIFFERENCE_ONLY": CD_TO_RAW[:, [1, 3]].copy(),
        "FAMILY_IDENTITY_FORGOTTEN": family_forgotten,
        "FAMILY_A": CD_TO_RAW[:, [0, 1]].copy(),
        "FAMILY_B": CD_TO_RAW[:, [2, 3]].copy(),
    }


def relative_distance(a: np.ndarray, b: np.ndarray) -> float:
    den = max(float(np.linalg.norm(a)), float(np.linalg.norm(b)), 1.0e-30)
    return float(np.linalg.norm(a - b) / den)


def select_identity_aware_probes(
    probe_vectors: dict[str, np.ndarray],
    count: int = 4,
    thresholds: Thresholds = Thresholds(),
) -> dict[str, Any]:
    """Greedy D-optimal design with an identity-role term.

    The public boundary exposes two paired families.  Their swap involutions
    define four representation-independent roles: common/difference in A and
    common/difference in B.  The design rewards both full rank and pure access
    to all four roles.  It does not use any hidden-state information.
    """
    roles = list(common_difference_basis().values())
    chosen: list[str] = []
    gram = thresholds.probe_regularizer * np.eye(4)
    exposure = np.full(4, thresholds.probe_regularizer, dtype=float)
    trace: list[dict[str, Any]] = []

    for step in range(count):
        best: tuple[float, int, str, np.ndarray, np.ndarray] | None = None
        for order, (probe_id, u0) in enumerate(probe_vectors.items()):
            if probe_id in chosen:
                continue
            u = np.asarray(u0, dtype=float)
            u = u / np.linalg.norm(u)
            role_power = np.array([abs(float(np.dot(r, u))) ** 2 for r in roles])
            new_gram = gram + np.outer(u, u)
            new_exposure = exposure + role_power
            sign, logdet = np.linalg.slogdet(new_gram)
            if sign <= 0:
                continue
            purity = float(np.sum(role_power**2))
            score = float(
                logdet
                + thresholds.probe_role_balance * np.sum(np.log(new_exposure))
                + thresholds.probe_role_purity * purity
            )
            candidate = (score, -order, probe_id, u, role_power)
            if best is None or candidate[:2] > best[:2]:
                best = candidate
        if best is None:
            raise RuntimeError("No admissible probe remained")
        score, _, probe_id, u, role_power = best
        chosen.append(probe_id)
        gram = gram + np.outer(u, u)
        exposure = exposure + role_power
        trace.append(
            {
                "step": step + 1,
                "probe_id": probe_id,
                "objective": score,
                "role_power": role_power.tolist(),
                "gram_condition": float(np.linalg.cond(gram)),
            }
        )

    selected_matrix = np.column_stack([probe_vectors[x] for x in chosen])
    return {
        "selected_probe_ids": chosen,
        "probe_matrix": selected_matrix,
        "gram": gram,
        "role_exposure": exposure,
        "condition_number": float(np.linalg.cond(selected_matrix)),
        "trace": trace,
    }


def reconstruct_markov(
    responses_by_probe: Sequence[np.ndarray],
    probe_matrix: np.ndarray,
) -> np.ndarray:
    """Reconstruct Markov matrices from boundary impulse experiments.

    responses_by_probe[j] has shape (horizon, output_dim), and
        Y_k = M_k U.
    The selected probe matrix U is square and invertible in this gate.
    """
    responses = np.asarray(responses_by_probe, dtype=float)
    if responses.ndim != 3:
        raise ValueError("responses must have shape (probe,horizon,output)")
    # horizon x output x probe
    y = np.transpose(responses, (1, 2, 0))
    inv = np.linalg.inv(np.asarray(probe_matrix, dtype=float))
    return np.einsum("top,pq->toq", y, inv)


def project_markov(markov: np.ndarray, embedding: np.ndarray) -> np.ndarray:
    """Restrict a boundary response to a public role subspace."""
    return np.einsum("ai,tij,jb->tab", embedding.T, markov, embedding)


def block_hankel(markov: np.ndarray, block_rows: int = 5) -> np.ndarray:
    p = int(markov.shape[1])
    q = int(block_rows)
    needed = 2 * q
    if markov.shape[0] < needed:
        raise ValueError(f"Need at least {needed} Markov samples")
    out = np.zeros((p * q, p * q), dtype=float)
    # Direct term M_0 is omitted.  H_ij = M_{i+j+1}.
    for i in range(q):
        for j in range(q):
            out[i * p : (i + 1) * p, j * p : (j + 1) * p] = markov[i + j + 1]
    return out


def estimate_memory_order(
    markov: np.ndarray,
    thresholds: Thresholds = Thresholds(),
    block_rows: int = 5,
) -> dict[str, Any]:
    h = block_hankel(markov, block_rows)
    singular = np.linalg.svd(h, compute_uv=False)
    cutoff = max(
        thresholds.hankel_absolute,
        thresholds.hankel_relative * float(singular[0] if singular.size else 0.0),
    )
    rank = int(np.sum(singular > cutoff))
    return {
        "order": rank,
        "singular_values": singular.tolist(),
        "cutoff": float(cutoff),
        "hankel_shape": list(h.shape),
    }


def cluster_endpoint_matrices(
    matrices: dict[str, np.ndarray],
    tolerance: float,
) -> list[list[str]]:
    clusters: list[list[str]] = []
    representatives: list[np.ndarray] = []
    for world_id in sorted(matrices):
        x = matrices[world_id]
        placed = False
        for i, rep in enumerate(representatives):
            if relative_distance(x, rep) <= tolerance:
                clusters[i].append(world_id)
                placed = True
                break
        if not placed:
            clusters.append([world_id])
            representatives.append(x)
    return clusters


def pair_list(n: int) -> list[tuple[int, int]]:
    return list(combinations(range(n), 2))


def response_coverage_mask(
    responses: Sequence[np.ndarray],
    threshold: float,
) -> int:
    pairs = pair_list(len(responses))
    bits = 0
    for k, (i, j) in enumerate(pairs):
        if relative_distance(np.asarray(responses[i]), np.asarray(responses[j])) > threshold:
            bits |= 1 << k
    return bits


def union_mask(items: Iterable[int]) -> int:
    out = 0
    for x in items:
        out |= int(x)
    return out


def minimal_cover_subsets(
    universe_mask: int,
    cover_by_label: dict[str, int],
) -> list[tuple[str, ...]]:
    if universe_mask == 0:
        return [tuple()]
    labels = sorted(cover_by_label)
    for size in range(1, len(labels) + 1):
        solutions: list[tuple[str, ...]] = []
        for subset in combinations(labels, size):
            if union_mask(cover_by_label[x] for x in subset) & universe_mask == universe_mask:
                solutions.append(subset)
        if solutions:
            return solutions
    return []


def essential_labels(minimal_sets: Sequence[Sequence[str]]) -> list[str]:
    if not minimal_sets:
        return []
    common = set(minimal_sets[0])
    for x in minimal_sets[1:]:
        common.intersection_update(x)
    return sorted(common)


def deduplicate_experiments(
    experiments: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Keep a canonical cheapest representative of every coverage mask."""
    by_mask: dict[int, dict[str, Any]] = {}
    for e in experiments:
        mask = int(e["coverage_mask"])
        if mask == 0:
            continue
        cost_key = (
            float(e.get("cost", 1.0)),
            0 if e.get("intervention_id") == "NONE" else 1,
            int(e.get("scale", 0)),
            str(e.get("probe_id", "")),
        )
        old = by_mask.get(mask)
        if old is None:
            by_mask[mask] = dict(e)
        else:
            old_key = (
                float(old.get("cost", 1.0)),
                0 if old.get("intervention_id") == "NONE" else 1,
                int(old.get("scale", 0)),
                str(old.get("probe_id", "")),
            )
            if cost_key < old_key:
                by_mask[mask] = dict(e)
    return sorted(by_mask.values(), key=lambda e: (float(e.get("cost", 1.0)), str(e.get("experiment_id"))))


def exact_minimal_experiment_sets(
    universe_mask: int,
    experiments: Sequence[dict[str, Any]],
    max_size: int = 8,
) -> list[tuple[str, ...]]:
    if universe_mask == 0:
        return [tuple()]
    unique = deduplicate_experiments(experiments)
    limit = min(max_size, len(unique))
    for size in range(1, limit + 1):
        solutions: list[tuple[str, ...]] = []
        for subset in combinations(unique, size):
            if union_mask(int(x["coverage_mask"]) for x in subset) & universe_mask == universe_mask:
                solutions.append(tuple(str(x["experiment_id"]) for x in subset))
        if solutions:
            return solutions
    return []


def greedy_experiment_design(
    universe_mask: int,
    experiments: Sequence[dict[str, Any]],
) -> list[str]:
    unresolved = int(universe_mask)
    chosen: list[str] = []
    remaining = list(deduplicate_experiments(experiments))
    while unresolved:
        best: tuple[float, int, str, dict[str, Any]] | None = None
        for e in remaining:
            newly = int(e["coverage_mask"]) & unresolved
            count = newly.bit_count()
            if count == 0:
                continue
            score = count / max(float(e.get("cost", 1.0)), 1.0e-12)
            candidate = (score, count, str(e["experiment_id"]), e)
            if best is None or candidate[:3] > best[:3]:
                best = candidate
        if best is None:
            break
        e = best[3]
        chosen.append(str(e["experiment_id"]))
        unresolved &= ~int(e["coverage_mask"])
        remaining = [x for x in remaining if x["experiment_id"] != e["experiment_id"]]
    return chosen


def fingerprint_from_markov(markovs: Sequence[np.ndarray], embedding: np.ndarray | None = None) -> np.ndarray:
    chunks: list[np.ndarray] = []
    for m in markovs:
        x = project_markov(m, embedding) if embedding is not None else m
        chunks.append(np.asarray(x).ravel())
    return np.concatenate(chunks) if chunks else np.zeros(0, dtype=float)


def pairwise_separable_count(
    fingerprints: Sequence[np.ndarray],
    threshold: float,
) -> int:
    return sum(
        relative_distance(fingerprints[i], fingerprints[j]) > threshold
        for i, j in pair_list(len(fingerprints))
    )


def canonical_cluster_id(world_ids: Sequence[str]) -> str:
    import hashlib

    text = "|".join(sorted(world_ids)).encode("utf-8")
    return hashlib.sha256(text).hexdigest()[:12]
