#!/usr/bin/env python3
"""Core algorithms for MRK Unknown-Family Derivative-Domain Tomograph v0.29J.

The public port labels are anonymous.  No pairing, family assignment, common/
difference basis, hidden state matrix, or private genealogy is supplied to the
evaluator.  The algorithm discovers a nested hierarchy from boundary responses:

    raw ports -> two-port microdomains -> two macro-families ->
    derivative/quadrature global braid.

The implementation deliberately separates:
  * a geometric domain score (who belongs together),
  * an identity score (who remains who while the basis changes),
  * a derivative score (whether one family predicts the change of the other),
  * a boundary memory rank (how much public memory is minimally required).
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Any, Iterable, Sequence

import numpy as np


@dataclass(frozen=True)
class Thresholds:
    matching_margin: float = 0.10
    macro_margin: float = 0.12
    derivative_recurrence: float = 0.075
    derivative_equal_diagonal: float = 0.10
    derivative_antisymmetry: float = 0.12
    derivative_discriminant: float = -1.0e-3
    family_balance: float = 0.18
    hierarchy_stability: float = 0.75
    hankel_relative: float = 1.0e-2
    hankel_absolute: float = 5.0e-5
    response_distance: float = 1.5e-2
    clamp_partner_margin: float = 1.35
    max_pair_clamps: int = 3
    max_total_queries: int = 32


def relative_distance(a: np.ndarray, b: np.ndarray) -> float:
    den = max(float(np.linalg.norm(a)), float(np.linalg.norm(b)), 1.0e-30)
    return float(np.linalg.norm(np.asarray(a) - np.asarray(b)) / den)


def canonical_pair(pair: Sequence[int]) -> tuple[int, int]:
    a, b = (int(pair[0]), int(pair[1]))
    return (a, b) if a < b else (b, a)


def canonical_matching(matching: Sequence[Sequence[int]]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(canonical_pair(x) for x in matching))


def perfect_matchings(items: Sequence[int]) -> list[tuple[tuple[int, int], ...]]:
    items = tuple(int(x) for x in items)

    def rec(xs: tuple[int, ...]) -> Iterable[tuple[tuple[int, int], ...]]:
        if not xs:
            yield tuple()
            return
        a = xs[0]
        for j in range(1, len(xs)):
            b = xs[j]
            rest = xs[1:j] + xs[j + 1 :]
            for tail in rec(rest):
                yield canonical_matching(((a, b),) + tail)

    return sorted(set(rec(items)))


def macro_partitions(pair_count: int = 4) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """All unordered 2+2 partitions for four microdomains."""
    if pair_count != 4:
        raise ValueError("This gate uses four microdomains")
    out: list[tuple[tuple[int, ...], tuple[int, ...]]] = []
    all_idx = set(range(pair_count))
    for partner in range(1, pair_count):
        a = tuple(sorted((0, partner)))
        b = tuple(sorted(all_idx - set(a)))
        out.append((a, b))
    return out


def canonical_macro_groups(
    matching: Sequence[Sequence[int]],
    partition: Sequence[Sequence[int]],
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    m = canonical_matching(matching)
    groups: list[tuple[int, ...]] = []
    for indices in partition:
        groups.append(tuple(sorted(p for q in indices for p in m[int(q)])))
    return tuple(sorted(groups))  # type: ignore[return-value]


def pair_basis(matching: Sequence[Sequence[int]], port_count: int = 8) -> tuple[list[np.ndarray], list[np.ndarray]]:
    matching = canonical_matching(matching)
    common: list[np.ndarray] = []
    difference: list[np.ndarray] = []
    for i, j in matching:
        c = np.zeros(port_count, dtype=float)
        d = np.zeros(port_count, dtype=float)
        c[i] = c[j] = 1.0 / np.sqrt(2.0)
        d[i] = 1.0 / np.sqrt(2.0)
        d[j] = -1.0 / np.sqrt(2.0)
        common.append(c)
        difference.append(d)
    return common, difference


def pair_role_matrix(matching: Sequence[Sequence[int]], common_first: bool = True) -> np.ndarray:
    c, d = pair_basis(matching)
    columns = c + d if common_first else [x for pair in zip(c, d) for x in pair]
    out = np.column_stack(columns)
    if not np.allclose(out.T @ out, np.eye(out.shape[1]), atol=1.0e-12):
        raise RuntimeError("Pair role basis is not orthonormal")
    return out


def macro_role_matrix(
    matching: Sequence[Sequence[int]],
    partition: Sequence[Sequence[int]],
) -> np.ndarray:
    """Columns are A_common, A_difference, B_common, B_difference.

    The sign of each pair-difference vector is fixed canonically by raw port
    order.  A simultaneous sign flip inside one family is a gauge choice; the
    derivative classifier is insensitive to that flip.
    """
    c, d = pair_basis(matching)
    a_idx, b_idx = partition
    c_a = (c[int(a_idx[0])] + c[int(a_idx[1])]) / np.sqrt(2.0)
    d_a = (d[int(a_idx[0])] + d[int(a_idx[1])]) / np.sqrt(2.0)
    c_b = (c[int(b_idx[0])] + c[int(b_idx[1])]) / np.sqrt(2.0)
    d_b = (d[int(b_idx[0])] + d[int(b_idx[1])]) / np.sqrt(2.0)
    return np.column_stack([c_a, d_a, c_b, d_b])


def reconstruct_markov(responses: Sequence[np.ndarray], probes: np.ndarray) -> np.ndarray:
    """Least-squares reconstruction of M_k from Y_k=M_k U."""
    y = np.asarray(responses, dtype=float)
    if y.ndim != 3:
        raise ValueError("responses must have shape (probe,horizon,output)")
    # horizon x output x probe
    y = np.transpose(y, (1, 2, 0))
    return np.einsum("top,pq->toq", y, np.linalg.pinv(np.asarray(probes, dtype=float)))


def project_markov(markov: np.ndarray, basis: np.ndarray) -> np.ndarray:
    return np.einsum("ai,tij,jb->tab", basis.T, markov, basis)


def pair_affinity(markov: np.ndarray, lag_limit: int = 12) -> np.ndarray:
    """Energy-normalised off-diagonal memory affinity between raw ports."""
    dynamic = np.asarray(markov[1 : min(lag_limit + 1, len(markov))], dtype=float)
    p = dynamic.shape[1]
    diag = np.array([np.sum(dynamic[:, i, i] ** 2) for i in range(p)], dtype=float)
    out = np.zeros((p, p), dtype=float)
    for i in range(p):
        for j in range(i + 1, p):
            num = float(np.sum(dynamic[:, i, j] ** 2) + np.sum(dynamic[:, j, i] ** 2))
            den = float(np.sqrt((diag[i] + 1.0e-15) * (diag[j] + 1.0e-15)))
            out[i, j] = out[j, i] = num / max(den, 1.0e-15)
    return out


def rank_matchings(markov: np.ndarray) -> list[dict[str, Any]]:
    p = int(markov.shape[1])
    w = pair_affinity(markov)
    ranked: list[dict[str, Any]] = []
    for matching in perfect_matchings(range(p)):
        edge_scores = [float(w[i, j]) for i, j in matching]
        ranked.append(
            {
                "matching": matching,
                "score": float(sum(edge_scores)),
                "weakest_edge": float(min(edge_scores)),
                "edge_scores": edge_scores,
            }
        )
    ranked.sort(key=lambda x: (x["score"], x["weakest_edge"], x["matching"]), reverse=True)
    if ranked:
        best = max(abs(float(ranked[0]["score"])), 1.0e-15)
        second = float(ranked[1]["score"]) if len(ranked) > 1 else 0.0
        ranked[0]["relative_margin"] = float((float(ranked[0]["score"]) - second) / best)
    return ranked


def macro_affinity(markov: np.ndarray, matching: Sequence[Sequence[int]], lag_limit: int = 14) -> np.ndarray:
    c, d = pair_basis(matching, int(markov.shape[1]))
    dynamic = np.asarray(markov[1 : min(lag_limit + 1, len(markov))], dtype=float)
    out = np.zeros((4, 4), dtype=float)
    for i in range(4):
        for j in range(i + 1, 4):
            cross = 0.0
            for u in (c[i], d[i]):
                for v in (c[j], d[j]):
                    seq = np.array([float(u @ mk @ v) for mk in dynamic])
                    cross += float(np.dot(seq, seq))
            self_i = 0.0
            self_j = 0.0
            for u in (c[i], d[i]):
                seq = np.array([float(u @ mk @ u) for mk in dynamic])
                self_i += float(np.dot(seq, seq))
            for v in (c[j], d[j]):
                seq = np.array([float(v @ mk @ v) for mk in dynamic])
                self_j += float(np.dot(seq, seq))
            out[i, j] = out[j, i] = cross / max(np.sqrt(self_i * self_j), 1.0e-15)
    return out


def rank_macro_partitions(markov: np.ndarray, matching: Sequence[Sequence[int]]) -> list[dict[str, Any]]:
    w = macro_affinity(markov, matching)
    ranked: list[dict[str, Any]] = []
    for partition in macro_partitions(4):
        a, b = partition
        score_a = float(w[a[0], a[1]])
        score_b = float(w[b[0], b[1]])
        ranked.append(
            {
                "partition": partition,
                "macro_groups": canonical_macro_groups(matching, partition),
                "score": score_a + score_b,
                "weakest_family": min(score_a, score_b),
            }
        )
    ranked.sort(key=lambda x: (x["score"], x["weakest_family"], x["macro_groups"]), reverse=True)
    if ranked:
        best = max(abs(float(ranked[0]["score"])), 1.0e-15)
        second = float(ranked[1]["score"]) if len(ranked) > 1 else 0.0
        ranked[0]["relative_margin"] = float((float(ranked[0]["score"]) - second) / best)
    return ranked


def fit_derivative_braid(delta_projected: np.ndarray) -> dict[str, Any]:
    """Fit a constant two-channel recurrence to the family-difference block.

    The tested relation is a damped quadrature pair.  In a suitable positive
    diagonal gauge, the recurrence must have equal diagonals and opposite
    off-diagonals:

        [a -b]
        [b  a]

    so each channel predicts the discrete change of the other while the joint
    radius decays smoothly.  Correlation alone gives real eigenvalues and fails
    the discriminant/antisymmetry tests.
    """
    x = np.asarray(delta_projected, dtype=float)
    if x.ndim != 3 or x.shape[1:] != (4, 4):
        raise ValueError("delta_projected must have shape (lag,4,4)")
    k = x[1:, [1, 3]][:, :, [1, 3]]
    if len(k) < 3:
        raise ValueError("Need at least three dynamic lags")
    xx = np.concatenate([k[n] for n in range(len(k) - 1)], axis=1)
    yy = np.concatenate([k[n + 1] for n in range(len(k) - 1)], axis=1)
    transition = yy @ np.linalg.pinv(xx)
    recurrence = float(np.linalg.norm(yy - transition @ xx) / max(np.linalg.norm(yy), 1.0e-15))
    a, b = float(transition[0, 0]), float(transition[0, 1])
    c, d = float(transition[1, 0]), float(transition[1, 1])
    determinant = float(np.linalg.det(transition))
    discriminant = float(np.trace(transition) ** 2 - 4.0 * determinant)
    equal_diagonal = abs(a - d) / max(float(np.linalg.norm(transition)), 1.0e-15)
    scaled = transition.copy()
    if b * c < 0.0:
        ratio = float(np.sqrt(-c / b))
        gauge = np.diag([ratio, 1.0])
        scaled = gauge @ transition @ np.linalg.inv(gauge)
        antisymmetry = abs(float(scaled[0, 1] + scaled[1, 0])) / max(float(np.linalg.norm(scaled)), 1.0e-15)
    else:
        antisymmetry = float("inf")
    radius = float(np.sqrt(max(determinant, 0.0)))
    phase = float(np.arctan2(scaled[1, 0], scaled[0, 0])) if np.isfinite(antisymmetry) else 0.0
    first = k[0]
    energy_a = float(np.linalg.norm(first[:, 0]))
    energy_b = float(np.linalg.norm(first[:, 1]))
    balance = min(energy_a, energy_b) / max(energy_a, energy_b, 1.0e-15)
    derivative_residual_a = float(
        np.linalg.norm(yy[0] - (scaled[0, 0] * xx[0] + scaled[0, 1] * xx[1]))
        / max(np.linalg.norm(yy[0]), 1.0e-15)
    )
    derivative_residual_b = float(
        np.linalg.norm(yy[1] - (scaled[1, 0] * xx[0] + scaled[1, 1] * xx[1]))
        / max(np.linalg.norm(yy[1]), 1.0e-15)
    )
    return {
        "transition": transition.tolist(),
        "gauge_normalized_transition": scaled.tolist(),
        "recurrence_residual": recurrence,
        "equal_diagonal_residual": float(equal_diagonal),
        "antisymmetry_residual": float(antisymmetry),
        "discriminant": discriminant,
        "determinant": determinant,
        "radius": radius,
        "phase_abs": abs(phase),
        "phase_signed_in_canonical_gauge": phase,
        "family_balance": float(balance),
        "derivative_residual_A_from_B": derivative_residual_a,
        "derivative_residual_B_from_A": derivative_residual_b,
    }


def derivative_pass(fit: dict[str, Any], thresholds: Thresholds = Thresholds()) -> bool:
    return bool(
        fit["recurrence_residual"] <= thresholds.derivative_recurrence
        and fit["equal_diagonal_residual"] <= thresholds.derivative_equal_diagonal
        and fit["antisymmetry_residual"] <= thresholds.derivative_antisymmetry
        and fit["discriminant"] <= thresholds.derivative_discriminant
        and fit["family_balance"] >= thresholds.family_balance
    )


def block_hankel(markov: np.ndarray, block_rows: int = 5) -> np.ndarray:
    x = np.asarray(markov, dtype=float)
    p = int(x.shape[1])
    q = int(block_rows)
    if x.shape[0] < 2 * q:
        raise ValueError("Not enough Markov samples")
    out = np.zeros((p * q, p * q), dtype=float)
    for i in range(q):
        for j in range(q):
            out[i * p : (i + 1) * p, j * p : (j + 1) * p] = x[i + j + 1]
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
    order = int(np.sum(singular > cutoff))
    lower_order = int(np.sum(singular > 1.20 * cutoff))
    upper_order = int(np.sum(singular > 0.80 * cutoff))
    return {
        "order": order,
        "lower_order": lower_order,
        "upper_order": upper_order,
        "singular_values": singular.tolist(),
        "cutoff": float(cutoff),
        "shape": list(h.shape),
    }


def matching_overlap(a: Sequence[Sequence[int]], b: Sequence[Sequence[int]]) -> float:
    sa = set(canonical_matching(a))
    sb = set(canonical_matching(b))
    return len(sa & sb) / max(len(sa), 1)


def macro_overlap(
    matching: Sequence[Sequence[int]],
    a: Sequence[Sequence[int]],
    b: Sequence[Sequence[int]],
) -> float:
    ga = set(canonical_macro_groups(matching, a))
    gb = set(canonical_macro_groups(matching, b))
    return len(ga & gb) / max(len(ga), 1)


def choose_entropy_port(
    candidates: Sequence[Sequence[Sequence[int]]],
    resolved_ports: set[int] | None = None,
) -> int:
    """Choose a raw port whose possible partner distribution has max entropy."""
    resolved_ports = set() if resolved_ports is None else set(resolved_ports)
    all_ports = sorted({p for m in candidates for pair in m for p in pair})
    best: tuple[float, int] | None = None
    for p in all_ports:
        if p in resolved_ports:
            continue
        counts: dict[int, int] = {}
        for matching in candidates:
            cm = canonical_matching(matching)
            partner = next(j if i == p else i for i, j in cm if i == p or j == p)
            counts[partner] = counts.get(partner, 0) + 1
        probs = np.asarray(list(counts.values()), dtype=float)
        probs /= probs.sum()
        entropy = float(-np.sum(probs * np.log(probs + 1.0e-30)))
        candidate = (entropy, -p)
        if best is None or candidate > best:
            best = candidate
    if best is None:
        raise RuntimeError("No unresolved port remains")
    return -best[1]


def infer_partner_from_clamp(
    baseline_markov: np.ndarray,
    clamped_response: np.ndarray,
    probe: np.ndarray,
    clamped_port: int,
) -> dict[str, Any]:
    baseline = np.einsum("tij,j->ti", baseline_markov, probe)
    delta = np.asarray(clamped_response) - baseline
    score = np.sqrt(np.sum(delta[1:] ** 2, axis=0))
    score[int(clamped_port)] = -np.inf
    order = np.argsort(score)[::-1]
    partner = int(order[0])
    second = float(score[order[1]]) if len(order) > 1 else 0.0
    margin = float(score[partner] / max(second, 1.0e-15))
    return {
        "partner": partner,
        "scores": [None if not np.isfinite(x) else float(x) for x in score],
        "margin_ratio": margin,
    }


def fingerprint_prediction(prediction: dict[str, Any]) -> np.ndarray:
    """Representation-independent numerical fingerprint used for group audits."""
    matching = canonical_matching(prediction.get("matching", [])) if prediction.get("matching") else tuple()
    flat_pairs = [x for pair in matching for x in pair]
    macro = prediction.get("macro_groups") or []
    flat_macro = [x for group in macro for x in group]
    derivative = prediction.get("derivative", {})
    memory = prediction.get("memory_order_profile", [])
    values = (
        flat_pairs
        + flat_macro
        + [
            float(derivative.get("radius", 0.0)),
            float(derivative.get("phase_abs", 0.0)),
            float(derivative.get("recurrence_residual", 1.0)),
            float(derivative.get("family_balance", 0.0)),
        ]
        + [float(x) for x in memory]
    )
    return np.asarray(values, dtype=float)


def pairwise_separable_count(fingerprints: Sequence[np.ndarray], threshold: float) -> int:
    count = 0
    for i, j in combinations(range(len(fingerprints)), 2):
        if relative_distance(fingerprints[i], fingerprints[j]) > threshold:
            count += 1
    return count
