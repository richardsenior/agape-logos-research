from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Iterable

import numpy as np


METRIC = np.diag([1.0, -1.0, -1.0, -1.0])
ANCHOR_LABELS: tuple[str, ...] = (
    "PARTICLE_HELICITY_PLUS",
    "PARTICLE_HELICITY_MINUS",
    "ANTIPARTICLE_HELICITY_PLUS",
    "ANTIPARTICLE_HELICITY_MINUS",
)
ANCHOR_QUANTUM_NUMBERS: tuple[tuple[int, int], ...] = ((+1, +1), (+1, -1), (-1, +1), (-1, -1))
DIRECTED_CHANNELS: tuple[tuple[int, int], ...] = tuple((source, target) for source in range(4) for target in range(4) if source != target)
CHANNEL_NAMES: tuple[str, ...] = tuple(
    f"{ANCHOR_LABELS[source]}__TO__{ANCHOR_LABELS[target]}" for source, target in DIRECTED_CHANNELS
)


@dataclass(frozen=True)
class DiracFrame:
    gamma: np.ndarray
    momentum: np.ndarray
    mass: float
    energy: float
    hamiltonian: np.ndarray
    helicity: np.ndarray
    projectors: tuple[np.ndarray, ...]


def standard_gamma_matrices() -> np.ndarray:
    identity2 = np.eye(2, dtype=np.complex128)
    zero2 = np.zeros((2, 2), dtype=np.complex128)
    sigma1 = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    sigma2 = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
    sigma3 = np.array([[1, 0], [0, -1]], dtype=np.complex128)
    gamma0 = np.block([[identity2, zero2], [zero2, -identity2]])
    spatial = [np.block([[zero2, sigma], [-sigma, zero2]]) for sigma in (sigma1, sigma2, sigma3)]
    return np.asarray([gamma0, *spatial], dtype=np.complex128)


def random_unitary(rng: np.random.Generator, dimension: int = 4) -> np.ndarray:
    raw = rng.normal(size=(dimension, dimension)) + 1j * rng.normal(size=(dimension, dimension))
    q, r = np.linalg.qr(raw)
    diagonal = np.diag(r)
    phases = np.ones_like(diagonal)
    nonzero = np.abs(diagonal) > 0
    phases[nonzero] = diagonal[nonzero] / np.abs(diagonal[nonzero])
    return q @ np.diag(np.conjugate(phases))


def transform_gamma(gamma: np.ndarray, unitary: np.ndarray) -> np.ndarray:
    return np.asarray([unitary @ matrix @ unitary.conj().T for matrix in gamma], dtype=np.complex128)


def clifford_residual(gamma: np.ndarray) -> float:
    identity = np.eye(4, dtype=np.complex128)
    worst = 0.0
    for mu, nu in product(range(4), repeat=2):
        lhs = gamma[mu] @ gamma[nu] + gamma[nu] @ gamma[mu]
        rhs = 2.0 * METRIC[mu, nu] * identity
        worst = max(worst, float(np.linalg.norm(lhs - rhs, ord="fro")))
    return worst


def gamma5(gamma: np.ndarray) -> np.ndarray:
    return 1j * gamma[0] @ gamma[1] @ gamma[2] @ gamma[3]


def alpha_matrices(gamma: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return tuple(gamma[0] @ gamma[index] for index in range(1, 4))  # type: ignore[return-value]


def spin_matrices(gamma: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    output: list[np.ndarray] = []
    positive = {(0, 1, 2), (1, 2, 0), (2, 0, 1)}
    negative = {(0, 2, 1), (2, 1, 0), (1, 0, 2)}
    for i in range(3):
        matrix = np.zeros((4, 4), dtype=np.complex128)
        for j, k in product(range(3), repeat=2):
            epsilon = 1 if (i, j, k) in positive else -1 if (i, j, k) in negative else 0
            matrix += 0.5j * epsilon * gamma[j + 1] @ gamma[k + 1]
        output.append(matrix)
    return tuple(output)  # type: ignore[return-value]


def slash(gamma: np.ndarray, four_vector: Iterable[float]) -> np.ndarray:
    vector = np.asarray(tuple(four_vector), dtype=np.float64)
    if vector.shape != (4,):
        raise ValueError("four_vector must have shape (4,)")
    return gamma[0] * vector[0] - sum(gamma[index] * vector[index] for index in range(1, 4))


def build_dirac_frame(gamma: np.ndarray, momentum: Iterable[float], mass: float) -> DiracFrame:
    momentum_array = np.asarray(tuple(momentum), dtype=np.float64)
    if momentum_array.shape != (3,):
        raise ValueError("momentum must have shape (3,)")
    momentum_norm = float(np.linalg.norm(momentum_array))
    if momentum_norm <= 1e-12:
        raise ValueError("helicity chart requires non-zero momentum")
    if mass <= 0:
        raise ValueError("mass must be positive")
    alpha = alpha_matrices(gamma)
    hamiltonian = mass * gamma[0] + sum(momentum_array[index] * alpha[index] for index in range(3))
    energy = float(np.sqrt(mass * mass + float(momentum_array @ momentum_array)))
    spin = spin_matrices(gamma)
    direction = momentum_array / momentum_norm
    helicity = sum(direction[index] * spin[index] for index in range(3))
    identity = np.eye(4, dtype=np.complex128)
    projectors: list[np.ndarray] = []
    for energy_sign, helicity_sign in ANCHOR_QUANTUM_NUMBERS:
        projector = 0.25 * (identity + energy_sign * hamiltonian / energy) @ (
            identity + helicity_sign * helicity
        )
        projector = 0.5 * (projector + projector.conj().T)
        projectors.append(projector)
    return DiracFrame(
        gamma=np.asarray(gamma, dtype=np.complex128),
        momentum=momentum_array,
        mass=float(mass),
        energy=energy,
        hamiltonian=hamiltonian,
        helicity=helicity,
        projectors=tuple(projectors),
    )


def frame_certificate(frame: DiracFrame) -> dict[str, float | list[float]]:
    identity = np.eye(4, dtype=np.complex128)
    projector_sum = sum(frame.projectors)
    orthogonality = 0.0
    for a, projector_a in enumerate(frame.projectors):
        orthogonality = max(orthogonality, float(np.linalg.norm(projector_a @ projector_a - projector_a)))
        for b, projector_b in enumerate(frame.projectors):
            if a != b:
                orthogonality = max(orthogonality, float(np.linalg.norm(projector_a @ projector_b)))
    return {
        "clifford_residual": clifford_residual(frame.gamma),
        "hamiltonian_square_residual": float(
            np.linalg.norm(frame.hamiltonian @ frame.hamiltonian - frame.energy**2 * identity)
        ),
        "helicity_square_residual": float(np.linalg.norm(frame.helicity @ frame.helicity - identity)),
        "hamiltonian_helicity_commutator": float(
            np.linalg.norm(frame.hamiltonian @ frame.helicity - frame.helicity @ frame.hamiltonian)
        ),
        "projector_partition_residual": float(np.linalg.norm(projector_sum - identity)),
        "projector_orthogonality_residual": orthogonality,
        "projector_traces": [float(np.trace(projector).real) for projector in frame.projectors],
    }


def projector_vector(projector: np.ndarray) -> np.ndarray:
    eigenvalues, eigenvectors = np.linalg.eigh(0.5 * (projector + projector.conj().T))
    vector = eigenvectors[:, int(np.argmax(eigenvalues))]
    return vector / np.linalg.norm(vector)


def anchor_basis(frame: DiracFrame) -> np.ndarray:
    return np.column_stack([projector_vector(projector) for projector in frame.projectors])


def random_channel_operator(
    frame: DiracFrame,
    source: int,
    target: int,
    rng: np.random.Generator,
) -> np.ndarray:
    raw = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4))
    operator = frame.projectors[target] @ raw @ frame.projectors[source]
    norm = float(np.linalg.norm(operator, ord="fro"))
    if norm <= 1e-14:
        return random_channel_operator(frame, source, target, rng)
    return operator / norm


def channel_block_weights(frame: DiracFrame, operator: np.ndarray) -> np.ndarray:
    values = np.empty(12, dtype=np.float64)
    for index, (source, target) in enumerate(DIRECTED_CHANNELS):
        block = frame.projectors[target] @ operator @ frame.projectors[source]
        values[index] = float(np.linalg.norm(block, ord="fro") ** 2)
    return values


def classify_channel(frame: DiracFrame, operator: np.ndarray) -> tuple[int, np.ndarray]:
    weights = channel_block_weights(frame, operator)
    return int(np.argmax(weights)), weights


def fixed_component_classifier(operator: np.ndarray) -> int:
    values = np.asarray([abs(operator[target, source]) ** 2 for source, target in DIRECTED_CHANNELS])
    return int(np.argmax(values))


def _coarse_classifier(frame: DiracFrame, operator: np.ndarray, kind: str) -> int:
    identity = np.eye(4, dtype=np.complex128)
    if kind == "energy":
        coarse = ((identity + frame.hamiltonian / frame.energy) / 2, (identity - frame.hamiltonian / frame.energy) / 2)
        signs = (+1, -1)
        quantum_index = 0
    elif kind == "helicity":
        coarse = ((identity + frame.helicity) / 2, (identity - frame.helicity) / 2)
        signs = (+1, -1)
        quantum_index = 1
    else:
        raise ValueError(kind)
    best_score = -1.0
    best_source_sign = 1
    best_target_sign = 1
    for source_index, source_projector in enumerate(coarse):
        for target_index, target_projector in enumerate(coarse):
            score = float(np.linalg.norm(target_projector @ operator @ source_projector, ord="fro") ** 2)
            if score > best_score:
                best_score = score
                best_source_sign = signs[source_index]
                best_target_sign = signs[target_index]
    candidates = [
        index
        for index, (source, target) in enumerate(DIRECTED_CHANNELS)
        if ANCHOR_QUANTUM_NUMBERS[source][quantum_index] == best_source_sign
        and ANCHOR_QUANTUM_NUMBERS[target][quantum_index] == best_target_sign
    ]
    return int(min(candidates))


def energy_only_classifier(frame: DiracFrame, operator: np.ndarray) -> int:
    return _coarse_classifier(frame, operator, "energy")


def helicity_only_classifier(frame: DiracFrame, operator: np.ndarray) -> int:
    return _coarse_classifier(frame, operator, "helicity")


def bilinear_basis(gamma: np.ndarray) -> list[tuple[str, np.ndarray]]:
    identity = np.eye(4, dtype=np.complex128)
    g5 = gamma5(gamma)
    rows: list[tuple[str, np.ndarray]] = [("SCALAR_I", identity)]
    rows.extend((f"VECTOR_GAMMA_{mu}", gamma[mu]) for mu in range(4))
    for mu in range(4):
        for nu in range(mu + 1, 4):
            sigma = 0.5j * (gamma[mu] @ gamma[nu] - gamma[nu] @ gamma[mu])
            rows.append((f"TENSOR_SIGMA_{mu}{nu}", sigma))
    rows.extend((f"AXIAL_GAMMA5_GAMMA_{mu}", g5 @ gamma[mu]) for mu in range(4))
    rows.append(("PSEUDOSCALAR_GAMMA5", g5))
    return rows


def bilinear_span_certificate(frame: DiracFrame) -> dict[str, int | float | list[str]]:
    basis = bilinear_basis(frame.gamma)
    flattened = np.column_stack([matrix.reshape(-1) for _, matrix in basis])
    anchor = anchor_basis(frame)
    off_diagonal_rows: list[np.ndarray] = []
    for _, matrix in basis:
        chart = anchor.conj().T @ matrix @ anchor
        off_diagonal_rows.append(np.asarray([chart[target, source] for source, target in DIRECTED_CHANNELS]))
    off_diagonal = np.asarray(off_diagonal_rows, dtype=np.complex128)
    electromagnetic = off_diagonal[1:5]
    return {
        "bilinear_count": len(basis),
        "full_dirac_algebra_complex_rank": int(np.linalg.matrix_rank(flattened)),
        "offdiagonal_channel_complex_rank_all_bilinears": int(np.linalg.matrix_rank(off_diagonal)),
        "offdiagonal_channel_complex_rank_gamma_mu_only": int(np.linalg.matrix_rank(electromagnetic)),
        "basis_names": [name for name, _ in basis],
        "offdiagonal_dimension": len(DIRECTED_CHANNELS),
    }


def representation_covariance_audit(seed: int = 314159, trials: int = 24) -> dict[str, float | int]:
    rng = np.random.default_rng(seed)
    gamma = standard_gamma_matrices()
    worst_projector = 0.0
    worst_channel_weight = 0.0
    worst_frame = 0.0
    for _ in range(trials):
        momentum = rng.normal(size=3)
        momentum *= rng.uniform(0.2, 2.5) / np.linalg.norm(momentum)
        mass = float(rng.uniform(0.2, 2.0))
        frame = build_dirac_frame(gamma, momentum, mass)
        source, target = DIRECTED_CHANNELS[int(rng.integers(len(DIRECTED_CHANNELS)))]
        operator = random_channel_operator(frame, source, target, rng)
        unitary = random_unitary(rng)
        transformed_gamma = transform_gamma(gamma, unitary)
        transformed_frame = build_dirac_frame(transformed_gamma, momentum, mass)
        transformed_operator = unitary @ operator @ unitary.conj().T
        for original, transformed in zip(frame.projectors, transformed_frame.projectors):
            worst_projector = max(
                worst_projector,
                float(np.linalg.norm(transformed - unitary @ original @ unitary.conj().T)),
            )
        worst_channel_weight = max(
            worst_channel_weight,
            float(np.max(np.abs(channel_block_weights(frame, operator) - channel_block_weights(transformed_frame, transformed_operator)))),
        )
        worst_frame = max(worst_frame, float(frame_certificate(transformed_frame)["clifford_residual"]))
    return {
        "trials": trials,
        "max_projector_covariance_residual": worst_projector,
        "max_channel_weight_invariance_residual": worst_channel_weight,
        "max_transformed_clifford_residual": worst_frame,
    }


def ward_takahashi_audit(seed: int = 271828, trials: int = 40) -> dict[str, float | int]:
    rng = np.random.default_rng(seed)
    base_gamma = standard_gamma_matrices()
    worst_tree = 0.0
    worst_on_shell = 0.0
    worst_dirac_equation = 0.0
    for _ in range(trials):
        unitary = random_unitary(rng)
        gamma = transform_gamma(base_gamma, unitary)
        mass = float(rng.uniform(0.25, 2.0))
        p = rng.normal(size=3)
        p *= rng.uniform(0.2, 2.0) / np.linalg.norm(p)
        p2 = rng.normal(size=3)
        p2 *= rng.uniform(0.2, 2.0) / np.linalg.norm(p2)
        energy = float(np.sqrt(mass * mass + p @ p))
        energy2 = float(np.sqrt(mass * mass + p2 @ p2))
        four_p = np.array([energy, *p])
        four_p2 = np.array([energy2, *p2])
        q = four_p2 - four_p
        inverse_p = slash(gamma, four_p) - mass * np.eye(4)
        inverse_p2 = slash(gamma, four_p2) - mass * np.eye(4)
        worst_tree = max(worst_tree, float(np.linalg.norm(slash(gamma, q) - (inverse_p2 - inverse_p))))

        frame = build_dirac_frame(gamma, p, mass)
        frame2 = build_dirac_frame(gamma, p2, mass)
        helicity_index = int(rng.integers(2))
        u = projector_vector(frame.projectors[helicity_index])
        u2 = projector_vector(frame2.projectors[helicity_index])
        worst_dirac_equation = max(
            worst_dirac_equation,
            float(np.linalg.norm(inverse_p @ u)),
            float(np.linalg.norm(inverse_p2 @ u2)),
        )
        bar_u2 = u2.conj().T @ gamma[0]
        current_residual = complex(bar_u2 @ slash(gamma, q) @ u)
        worst_on_shell = max(worst_on_shell, abs(current_residual))
    return {
        "trials": trials,
        "max_tree_level_ward_residual": worst_tree,
        "max_on_shell_current_conservation_residual": worst_on_shell,
        "max_on_shell_dirac_equation_residual": worst_dirac_equation,
    }


def gamma_vertex_channel_atlas(
    seed: int = 161803,
    samples: int = 120,
) -> tuple[list[dict[str, float | str]], dict[str, int | float]]:
    rng = np.random.default_rng(seed)
    base_gamma = standard_gamma_matrices()
    accumulators: dict[str, np.ndarray] = {}
    maxima: dict[str, np.ndarray] = {}
    basis_names: list[str] | None = None
    for _ in range(samples):
        direction = rng.normal(size=3)
        direction *= rng.uniform(0.1, 3.0) / np.linalg.norm(direction)
        mass = float(rng.uniform(0.2, 2.0))
        unitary = random_unitary(rng)
        gamma = transform_gamma(base_gamma, unitary)
        frame = build_dirac_frame(gamma, direction, mass)
        basis = bilinear_basis(gamma)
        if basis_names is None:
            basis_names = [name for name, _ in basis]
            accumulators = {name: np.zeros(12, dtype=np.float64) for name in basis_names}
            maxima = {name: np.zeros(12, dtype=np.float64) for name in basis_names}
        for name, operator in basis:
            weights = channel_block_weights(frame, operator)
            accumulators[name] += weights
            maxima[name] = np.maximum(maxima[name], weights)
    rows: list[dict[str, float | str]] = []
    assert basis_names is not None
    for name in basis_names:
        for channel_index, channel_name in enumerate(CHANNEL_NAMES):
            rows.append(
                {
                    "bilinear": name,
                    "channel_index": float(channel_index),
                    "channel": channel_name,
                    "mean_block_weight": float(accumulators[name][channel_index] / samples),
                    "max_block_weight": float(maxima[name][channel_index]),
                }
            )
    gamma_support = np.zeros(12, dtype=bool)
    for mu in range(4):
        gamma_support |= maxima[f"VECTOR_GAMMA_{mu}"] > 1e-12
    summary = {
        "samples": samples,
        "all_twelve_channels_seen_by_electromagnetic_gamma_family": int(np.sum(gamma_support)),
        "full_bilinear_span_rank": int(bilinear_span_certificate(build_dirac_frame(base_gamma, [0.4, 0.7, 1.1], 0.8))["offdiagonal_channel_complex_rank_all_bilinears"]),
        "gamma_family_span_rank": int(bilinear_span_certificate(build_dirac_frame(base_gamma, [0.4, 0.7, 1.1], 0.8))["offdiagonal_channel_complex_rank_gamma_mu_only"]),
    }
    return rows, summary
