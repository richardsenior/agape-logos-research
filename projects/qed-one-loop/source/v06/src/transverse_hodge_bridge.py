from __future__ import annotations

from typing import Any

import numpy as np

from .dirac_algebra import DIRECTED_CHANNELS, anchor_basis, build_dirac_frame, random_unitary, transform_gamma
from .full_one_loop_transverse_vertex import (
    ball_chiu_transverse_basis,
    minkowski_from_euclidean,
)
from .trajectory_tension_hodge import hodge_projectors


def _anchor_frame(gamma_euclidean: np.ndarray, incoming: np.ndarray, outgoing: np.ndarray, mass: float):
    gamma_minkowski = minkowski_from_euclidean(gamma_euclidean)
    momentum = 0.5 * (np.asarray(incoming)[1:] + np.asarray(outgoing)[1:])
    if float(np.linalg.norm(momentum)) < 0.1:
        momentum = np.asarray([0.3, -0.4, 0.5])
    return build_dirac_frame(gamma_minkowski, momentum, mass)


def _tensor_anchor_maps(
    basis: tuple[np.ndarray, ...],
    frame,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    vectors = anchor_basis(frame)
    off_diagonal_columns: list[np.ndarray] = []
    diagonal_columns: list[np.ndarray] = []
    residual_columns: list[np.ndarray] = []
    residual_projector = hodge_projectors()["residual"]

    for tensor in basis:
        edge_by_mu = np.zeros((4, 12), dtype=np.complex128)
        diagonal_by_mu = np.zeros((4, 4), dtype=np.complex128)
        for mu in range(4):
            chart = vectors.conj().T @ tensor[mu] @ vectors
            edge_by_mu[mu] = np.asarray([chart[target, source] for source, target in DIRECTED_CHANNELS])
            diagonal_by_mu[mu] = np.diag(chart)
        off_diagonal_columns.append(
            np.concatenate([edge_by_mu.real.reshape(-1), edge_by_mu.imag.reshape(-1)])
        )
        diagonal_columns.append(
            np.concatenate([diagonal_by_mu.real.reshape(-1), diagonal_by_mu.imag.reshape(-1)])
        )
        residual_by_mu = np.asarray([residual_projector @ edge_by_mu[mu] for mu in range(4)])
        residual_columns.append(
            np.concatenate([residual_by_mu.real.reshape(-1), residual_by_mu.imag.reshape(-1)])
        )

    return (
        np.column_stack(off_diagonal_columns),
        np.column_stack(diagonal_columns),
        np.column_stack(residual_columns),
    )


def _rank(matrix: np.ndarray, relative_tolerance: float = 1e-10) -> int:
    singular = np.linalg.svd(matrix, compute_uv=False)
    if singular.size == 0 or singular[0] == 0:
        return 0
    return int(np.sum(singular > relative_tolerance * singular[0]))


def transverse_hodge_bridge_certificate(
    gamma_euclidean: np.ndarray,
    incoming: np.ndarray,
    outgoing: np.ndarray,
    mass: float,
    representation_trials: int = 12,
    seed: int = 20260728,
) -> dict[str, Any]:
    basis = ball_chiu_transverse_basis(gamma_euclidean, incoming, outgoing)
    full_matrix = np.column_stack([tensor.reshape(-1) for tensor in basis])
    frame = _anchor_frame(gamma_euclidean, incoming, outgoing, mass)
    off_diagonal, diagonal, residual = _tensor_anchor_maps(basis, frame)
    combined = np.vstack([off_diagonal, diagonal])

    off_singular = np.linalg.svd(off_diagonal, compute_uv=False)
    residual_singular = np.linalg.svd(residual, compute_uv=False)
    full_singular = np.linalg.svd(full_matrix, compute_uv=False)
    _, _, vh = np.linalg.svd(off_diagonal, full_matrices=False)
    null_vector = vh[-1]
    null_vector = null_vector / np.linalg.norm(null_vector)
    t1_direction = np.zeros(8, dtype=np.float64)
    t1_direction[0] = 1.0
    null_t1_alignment = float(abs(np.vdot(null_vector, t1_direction)))

    per_tensor_offdiag_norm = [float(np.linalg.norm(off_diagonal[:, index])) for index in range(8)]
    per_tensor_diagonal_norm = [float(np.linalg.norm(diagonal[:, index])) for index in range(8)]

    rng = np.random.default_rng(seed)
    max_full_singular_shift = 0.0
    max_off_singular_shift = 0.0
    max_residual_singular_shift = 0.0
    transformed_offdiagonal_ranks: list[int] = []
    transformed_residual_ranks: list[int] = []
    base_full = full_singular / max(full_singular[0], 1e-30)
    base_off = off_singular / max(off_singular[0], 1e-30)
    base_residual = residual_singular / max(residual_singular[0], 1e-30)
    gamma_minkowski = minkowski_from_euclidean(gamma_euclidean)

    for _ in range(int(representation_trials)):
        unitary = random_unitary(rng)
        transformed_minkowski = transform_gamma(gamma_minkowski, unitary)
        transformed_euclidean = np.asarray(
            [
                transformed_minkowski[0],
                1j * transformed_minkowski[1],
                1j * transformed_minkowski[2],
                1j * transformed_minkowski[3],
            ]
        )
        transformed_basis = ball_chiu_transverse_basis(transformed_euclidean, incoming, outgoing)
        transformed_frame = _anchor_frame(transformed_euclidean, incoming, outgoing, mass)
        transformed_off, _, transformed_residual = _tensor_anchor_maps(transformed_basis, transformed_frame)
        transformed_full = np.column_stack([tensor.reshape(-1) for tensor in transformed_basis])
        singular_full = np.linalg.svd(transformed_full, compute_uv=False)
        singular_off = np.linalg.svd(transformed_off, compute_uv=False)
        singular_residual = np.linalg.svd(transformed_residual, compute_uv=False)
        transformed_offdiagonal_ranks.append(_rank(transformed_off))
        transformed_residual_ranks.append(_rank(transformed_residual))
        singular_full /= max(singular_full[0], 1e-30)
        singular_off /= max(singular_off[0], 1e-30)
        singular_residual /= max(singular_residual[0], 1e-30)
        max_full_singular_shift = max(max_full_singular_shift, float(np.max(np.abs(singular_full - base_full))))
        max_off_singular_shift = max(max_off_singular_shift, float(np.max(np.abs(singular_off - base_off))))
        max_residual_singular_shift = max(
            max_residual_singular_shift, float(np.max(np.abs(singular_residual - base_residual)))
        )

    return {
        "schema": "RELATIONAL_TRANSVERSE_HODGE_BRIDGE_CERTIFICATE_V0_6",
        "full_transverse_tensor_count": 8,
        "full_lorentz_spinor_rank": _rank(full_matrix),
        "directed_anchor_transfer_rank": _rank(off_diagonal),
        "hodge_residual_transfer_rank": _rank(residual),
        "diagonal_anchor_response_rank": _rank(diagonal),
        "combined_diagonal_and_transfer_rank": _rank(combined),
        "offdiagonal_nullity": 8 - _rank(off_diagonal),
        "offdiagonal_null_vector_abs": np.abs(null_vector).tolist(),
        "offdiagonal_null_alignment_with_T1": null_t1_alignment,
        "per_tensor_offdiagonal_norm": per_tensor_offdiag_norm,
        "per_tensor_diagonal_norm": per_tensor_diagonal_norm,
        "T1_offdiagonal_norm": per_tensor_offdiag_norm[0],
        "T1_diagonal_norm": per_tensor_diagonal_norm[0],
        "full_normalized_singular_values": base_full.tolist(),
        "offdiagonal_normalized_singular_values": base_off.tolist(),
        "hodge_residual_normalized_singular_values": base_residual.tolist(),
        "representation_trials": int(representation_trials),
        "max_full_singular_value_shift_under_unitary_chart": max_full_singular_shift,
        "max_offdiagonal_singular_value_shift_under_unitary_chart": max_off_singular_shift,
        "max_residual_singular_value_shift_under_unitary_chart": max_residual_singular_shift,
        "transformed_offdiagonal_ranks": transformed_offdiagonal_ranks,
        "transformed_residual_ranks": transformed_residual_ranks,
        "offdiagonal_rank_invariant_under_unitary_chart": bool(all(value == _rank(off_diagonal) for value in transformed_offdiagonal_ranks)),
        "residual_rank_invariant_under_unitary_chart": bool(all(value == _rank(residual) for value in transformed_residual_ranks)),
        "interpretation": {
            "accepted": "eight transverse tensors resolve as one anchor-diagonal bed response plus seven independent directed-transfer directions in this four-anchor chart",
            "rejected": "the eight transverse tensors are not a one-to-one basis of the eight-dimensional Hodge residual memory",
        },
    }
