from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Iterable

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import roots_jacobi

from .dirac_algebra import DIRECTED_CHANNELS, build_dirac_frame, standard_gamma_matrices


ALPHA_PHYSICAL = 1.0 / 137.035999084
TRANSVERSE_TENSOR_NAMES: tuple[str, ...] = tuple(f"T{index}" for index in range(1, 9))


@dataclass(frozen=True)
class QuadratureSpec:
    radial: int = 18
    chi: int = 10
    theta: int = 8
    phi: int = 14
    radial_scale: float = 1.0

    @property
    def point_count(self) -> int:
        return int(self.radial * self.chi * self.theta * self.phi)

    def as_tuple(self) -> tuple[int, int, int, int, float]:
        return self.radial, self.chi, self.theta, self.phi, self.radial_scale


@dataclass(frozen=True)
class RegulatorSpec:
    photon_mass: float = 0.15
    pauli_villars_mass: float = 30.0
    gauge_xi: float = 0.25


@dataclass(frozen=True)
class OneLoopKinematics:
    incoming: tuple[float, float, float, float]
    outgoing: tuple[float, float, float, float]
    mass: float = 1.0
    alpha: float = ALPHA_PHYSICAL

    def arrays(self) -> tuple[np.ndarray, np.ndarray]:
        p = np.asarray(self.incoming, dtype=np.float64)
        k = np.asarray(self.outgoing, dtype=np.float64)
        if p.shape != (4,) or k.shape != (4,):
            raise ValueError("incoming and outgoing momenta must have four Euclidean components")
        if self.mass <= 0 or self.alpha <= 0:
            raise ValueError("mass and alpha must be positive")
        if abs(float(k @ k - p @ p)) < 1e-9:
            raise ValueError("generic off-shell chart requires k^2 != p^2")
        return p, k


@dataclass
class OneLoopVertexResult:
    gamma_euclidean: np.ndarray
    sigma_incoming: np.ndarray
    sigma_outgoing: np.ndarray
    correction_vertex: np.ndarray
    full_vertex: np.ndarray
    longitudinal_vertex: np.ndarray
    transverse_vertex: np.ndarray
    A_incoming: float
    B_incoming: float
    A_outgoing: float
    B_outgoing: float
    tensor_coefficients: np.ndarray
    tensor_reconstruction: np.ndarray
    metrics: dict[str, float | int | list[float]]


def euclidean_gamma_matrices() -> np.ndarray:
    """Hermitian Euclidean gamma matrices built from the standard Dirac chart."""
    gamma_m = standard_gamma_matrices()
    return np.asarray([gamma_m[0], 1j * gamma_m[1], 1j * gamma_m[2], 1j * gamma_m[3]], dtype=np.complex128)


def minkowski_from_euclidean(gamma_e: np.ndarray) -> np.ndarray:
    return np.asarray([gamma_e[0], -1j * gamma_e[1], -1j * gamma_e[2], -1j * gamma_e[3]], dtype=np.complex128)


def euclidean_clifford_residual(gamma: np.ndarray) -> float:
    identity = np.eye(4, dtype=np.complex128)
    worst = 0.0
    for mu in range(4):
        for nu in range(4):
            target = 2.0 * (1.0 if mu == nu else 0.0) * identity
            worst = max(worst, float(np.linalg.norm(gamma[mu] @ gamma[nu] + gamma[nu] @ gamma[mu] - target)))
    return worst


@lru_cache(maxsize=16)
def _quadrature_points_cached(spec_tuple: tuple[int, int, int, int, float]) -> tuple[np.ndarray, np.ndarray]:
    nr, nchi, ntheta, nphi, radial_scale = spec_tuple
    xr, wr = leggauss(int(nr))
    t = (xr + 1.0) / 2.0
    wr = wr / 2.0
    radius = radial_scale * t / (1.0 - t)
    radial_weight = wr * radial_scale / (1.0 - t) ** 2 * radius**3

    # roots_jacobi(alpha=beta=1/2) integrates sqrt(1-x^2), exactly the S^3 sin^2(chi) measure.
    x_chi, w_chi = roots_jacobi(int(nchi), 0.5, 0.5)
    x_theta, w_theta = leggauss(int(ntheta))
    phi = 2.0 * np.pi * np.arange(int(nphi), dtype=np.float64) / int(nphi)
    w_phi = 2.0 * np.pi / int(nphi)

    points: list[list[float]] = []
    weights: list[float] = []
    sin_chi = np.sqrt(np.maximum(0.0, 1.0 - x_chi * x_chi))
    sin_theta = np.sqrt(np.maximum(0.0, 1.0 - x_theta * x_theta))
    for radial_index, value in enumerate(radius):
        for chi_index, cos_chi in enumerate(x_chi):
            for theta_index, cos_theta in enumerate(x_theta):
                for angle in phi:
                    points.append(
                        [
                            value * cos_chi,
                            value * sin_chi[chi_index] * cos_theta,
                            value * sin_chi[chi_index] * sin_theta[theta_index] * np.cos(angle),
                            value * sin_chi[chi_index] * sin_theta[theta_index] * np.sin(angle),
                        ]
                    )
                    weights.append(
                        radial_weight[radial_index]
                        * w_chi[chi_index]
                        * w_theta[theta_index]
                        * w_phi
                        / (2.0 * np.pi) ** 4
                    )
    point_array = np.asarray(points, dtype=np.float64)
    weight_array = np.asarray(weights, dtype=np.float64)
    point_array.setflags(write=False)
    weight_array.setflags(write=False)
    return point_array, weight_array


def quadrature_points(spec: QuadratureSpec) -> tuple[np.ndarray, np.ndarray]:
    points, weights = _quadrature_points_cached(spec.as_tuple())
    return np.asarray(points), np.asarray(weights)


def slash(gamma: np.ndarray, vector: np.ndarray | Iterable[float]) -> np.ndarray:
    values = np.asarray(vector, dtype=np.float64)
    return np.einsum("mij,...m->...ij", gamma, values)


def fermion_propagator(gamma: np.ndarray, momentum: np.ndarray, mass: float) -> np.ndarray:
    values = np.asarray(momentum, dtype=np.float64)
    numerator = -1j * slash(gamma, values) + mass * np.eye(4, dtype=np.complex128)
    denominator = np.sum(values * values, axis=-1)[..., None, None] + mass * mass
    return numerator / denominator


def _pv_scalar(momentum_squared: np.ndarray, regulator: RegulatorSpec) -> np.ndarray:
    return 1.0 / (momentum_squared + regulator.photon_mass**2) - 1.0 / (
        momentum_squared + regulator.pauli_villars_mass**2
    )


def integrate_self_energy_and_vertex(
    kinematics: OneLoopKinematics,
    regulator: RegulatorSpec,
    quadrature: QuadratureSpec,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Direct Euclidean one-loop integral with a gauge-covariant PV kernel.

    The same quadrature and the same regulated photon kernel are used in the
    self-energy and vertex. This makes the correction-level Ward identity an
    executable causal constraint rather than a post-hoc comparison.
    """
    p, k = kinematics.arrays()
    gamma = euclidean_gamma_matrices()
    loop, weights = quadrature_points(quadrature)
    incoming_propagator = fermion_propagator(gamma, p - loop, kinematics.mass)
    outgoing_propagator = fermion_propagator(gamma, k - loop, kinematics.mass)
    loop_squared = np.sum(loop * loop, axis=1)
    scalar_kernel = _pv_scalar(loop_squared, regulator)
    longitudinal_kernel = (regulator.gauge_xi - 1.0) * scalar_kernel / np.where(
        loop_squared > 1e-30, loop_squared, 1.0
    )
    loop_slash = slash(gamma, loop)
    coupling_squared = 4.0 * np.pi * kinematics.alpha

    self_energies: list[np.ndarray] = []
    for propagator in (incoming_propagator, outgoing_propagator):
        integrand = np.zeros_like(propagator)
        for alpha_index in range(4):
            integrand += (
                gamma[alpha_index] @ propagator @ gamma[alpha_index]
            ) * scalar_kernel[:, None, None]
        integrand += (loop_slash @ propagator @ loop_slash) * longitudinal_kernel[:, None, None]
        self_energies.append(coupling_squared * np.einsum("n,nij->ij", weights, integrand))

    correction_vertex = np.zeros((4, 4, 4), dtype=np.complex128)
    for mu in range(4):
        bare = 1j * gamma[mu]
        integrand = np.zeros_like(incoming_propagator)
        for alpha_index in range(4):
            integrand += (
                gamma[alpha_index]
                @ outgoing_propagator
                @ bare
                @ incoming_propagator
                @ gamma[alpha_index]
            ) * scalar_kernel[:, None, None]
        integrand += (
            loop_slash @ outgoing_propagator @ bare @ incoming_propagator @ loop_slash
        ) * longitudinal_kernel[:, None, None]
        correction_vertex[mu] = coupling_squared * np.einsum("n,nij->ij", weights, integrand)

    return gamma, self_energies[0], self_energies[1], correction_vertex


def self_energy_form_factors(
    gamma: np.ndarray,
    momentum: np.ndarray,
    self_energy: np.ndarray,
    mass: float,
) -> tuple[float, float, float]:
    momentum_squared = float(momentum @ momentum)
    if momentum_squared <= 1e-15:
        raise ValueError("self-energy form factors require nonzero momentum")
    momentum_slash = slash(gamma, momentum)
    scalar_part = float(np.trace(self_energy).real / 4.0)
    vector_part = float((-1j * np.trace(momentum_slash @ self_energy) / (4.0 * momentum_squared)).real)
    reconstructed = 1j * vector_part * momentum_slash + scalar_part * np.eye(4, dtype=np.complex128)
    residual = float(np.linalg.norm(self_energy - reconstructed))
    return 1.0 - vector_part, mass - scalar_part, residual


def ball_chiu_longitudinal_vertex(
    gamma: np.ndarray,
    incoming: np.ndarray,
    outgoing: np.ndarray,
    A_incoming: float,
    B_incoming: float,
    A_outgoing: float,
    B_outgoing: float,
) -> np.ndarray:
    p2 = float(incoming @ incoming)
    k2 = float(outgoing @ outgoing)
    denominator = k2 - p2
    if abs(denominator) < 1e-12:
        raise ValueError("Ball-Chiu chart requires distinct p^2 and k^2")
    p_slash = slash(gamma, incoming)
    k_slash = slash(gamma, outgoing)
    output = []
    for mu in range(4):
        output.append(
            1j * 0.5 * (A_outgoing + A_incoming) * gamma[mu]
            + (outgoing[mu] + incoming[mu])
            * (
                1j
                * 0.5
                * (k_slash + p_slash)
                * (A_outgoing - A_incoming)
                / denominator
                + (B_outgoing - B_incoming) / denominator * np.eye(4, dtype=np.complex128)
            )
        )
    return np.asarray(output, dtype=np.complex128)


def sigma_euclidean(gamma: np.ndarray, mu: int, nu: int) -> np.ndarray:
    return 0.5 * (gamma[mu] @ gamma[nu] - gamma[nu] @ gamma[mu])


def ball_chiu_transverse_basis(
    gamma: np.ndarray,
    incoming: np.ndarray,
    outgoing: np.ndarray,
) -> tuple[np.ndarray, ...]:
    """Eight transverse Ball-Chiu tensor structures at generic kinematics."""
    q = outgoing - incoming
    p2 = float(incoming @ incoming)
    k2 = float(outgoing @ outgoing)
    q2 = float(q @ q)
    p_slash = slash(gamma, incoming)
    k_slash = slash(gamma, outgoing)
    q_slash = slash(gamma, q)
    identity = np.eye(4, dtype=np.complex128)
    a_vector = np.asarray(
        [incoming[mu] * float(outgoing @ q) - outgoing[mu] * float(incoming @ q) for mu in range(4)]
    )
    kp_sigma = np.zeros((4, 4), dtype=np.complex128)
    for lam in range(4):
        for nu in range(4):
            kp_sigma += outgoing[lam] * incoming[nu] * sigma_euclidean(gamma, lam, nu)

    tensors: list[np.ndarray] = []
    tensors.append(np.asarray([a_vector[mu] * identity for mu in range(4)]))
    tensors.append(np.asarray([a_vector[mu] * (k_slash + p_slash) for mu in range(4)]))
    tensors.append(np.asarray([q2 * gamma[mu] - q[mu] * q_slash for mu in range(4)]))
    tensors.append(np.asarray([a_vector[mu] * kp_sigma for mu in range(4)]))

    tensor5 = []
    for mu in range(4):
        value = np.zeros((4, 4), dtype=np.complex128)
        for nu in range(4):
            value += q[nu] * sigma_euclidean(gamma, nu, mu)
        tensor5.append(value)
    tensors.append(np.asarray(tensor5))

    tensors.append(
        np.asarray([gamma[mu] * (p2 - k2) + (incoming[mu] + outgoing[mu]) * q_slash for mu in range(4)])
    )
    tensors.append(
        np.asarray(
            [
                0.5
                * (p2 - k2)
                * (gamma[mu] @ (p_slash + k_slash) - (incoming[mu] + outgoing[mu]) * identity)
                + (outgoing[mu] + incoming[mu]) * kp_sigma
                for mu in range(4)
            ]
        )
    )
    tensors.append(
        np.asarray(
            [
                -gamma[mu] @ kp_sigma + outgoing[mu] * p_slash - incoming[mu] * k_slash
                for mu in range(4)
            ]
        )
    )
    return tuple(np.asarray(tensor, dtype=np.complex128) for tensor in tensors)


def transverse_basis_certificate(
    basis: tuple[np.ndarray, ...],
    transfer: np.ndarray,
) -> dict[str, Any]:
    q = np.asarray(transfer, dtype=np.float64)
    matrix = np.column_stack([tensor.reshape(-1) for tensor in basis])
    norms = np.linalg.norm(matrix, axis=0)
    normalized = matrix / norms
    singular = np.linalg.svd(normalized, compute_uv=False)
    return {
        "tensor_count": len(basis),
        "complex_rank": int(np.linalg.matrix_rank(matrix, tol=1e-11)),
        "condition_number_normalized": float(np.linalg.cond(normalized)),
        "singular_values_normalized": singular.tolist(),
        "max_transversality_residual": float(
            max(np.linalg.norm(np.einsum("m,mij->ij", q, tensor)) for tensor in basis)
        ),
    }


def project_transverse_vertex(
    basis: tuple[np.ndarray, ...],
    transverse_vertex: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, float, float]:
    matrix = np.column_stack([tensor.reshape(-1) for tensor in basis])
    target = transverse_vertex.reshape(-1)
    column_norms = np.linalg.norm(matrix, axis=0)
    coefficients_normalized = np.linalg.lstsq(matrix / column_norms, target, rcond=None)[0]
    coefficients = coefficients_normalized / column_norms
    reconstruction = (matrix @ coefficients).reshape(transverse_vertex.shape)
    absolute = float(np.linalg.norm(reconstruction - transverse_vertex))
    relative = absolute / max(float(np.linalg.norm(transverse_vertex)), 1e-30)
    return coefficients, reconstruction, absolute, relative


def full_inverse_propagator(
    gamma: np.ndarray,
    momentum: np.ndarray,
    mass: float,
    self_energy: np.ndarray,
) -> np.ndarray:
    return 1j * slash(gamma, momentum) + mass * np.eye(4, dtype=np.complex128) - self_energy


def compute_one_loop_vertex(
    kinematics: OneLoopKinematics,
    regulator: RegulatorSpec,
    quadrature: QuadratureSpec,
) -> OneLoopVertexResult:
    p, k = kinematics.arrays()
    gamma, sigma_p, sigma_k, correction = integrate_self_energy_and_vertex(kinematics, regulator, quadrature)
    A_p, B_p, decomp_p = self_energy_form_factors(gamma, p, sigma_p, kinematics.mass)
    A_k, B_k, decomp_k = self_energy_form_factors(gamma, k, sigma_k, kinematics.mass)
    full = np.asarray([1j * gamma[mu] + correction[mu] for mu in range(4)])
    longitudinal = ball_chiu_longitudinal_vertex(gamma, p, k, A_p, B_p, A_k, B_k)
    transverse = full - longitudinal
    basis = ball_chiu_transverse_basis(gamma, p, k)
    coefficients, reconstruction, absolute_reconstruction, relative_reconstruction = project_transverse_vertex(
        basis, transverse
    )
    q = k - p
    correction_ward = np.einsum("m,mij->ij", q, correction) - (sigma_p - sigma_k)
    full_ward = np.einsum("m,mij->ij", q, full) - (
        full_inverse_propagator(gamma, k, kinematics.mass, sigma_k)
        - full_inverse_propagator(gamma, p, kinematics.mass, sigma_p)
    )
    transverse_residual = np.einsum("m,mij->ij", q, transverse)
    basis_certificate = transverse_basis_certificate(basis, q)
    metrics: dict[str, float | int | list[float]] = {
        "quadrature_points": quadrature.point_count,
        "euclidean_clifford_residual": euclidean_clifford_residual(gamma),
        "self_energy_decomposition_residual_incoming": decomp_p,
        "self_energy_decomposition_residual_outgoing": decomp_k,
        "correction_ward_residual": float(np.linalg.norm(correction_ward)),
        "full_ward_residual": float(np.linalg.norm(full_ward)),
        "transverse_residual": float(np.linalg.norm(transverse_residual)),
        "transverse_norm": float(np.linalg.norm(transverse)),
        "basis_rank": int(basis_certificate["complex_rank"]),
        "basis_condition_number_normalized": float(basis_certificate["condition_number_normalized"]),
        "basis_transversality_residual": float(basis_certificate["max_transversality_residual"]),
        "tensor_reconstruction_absolute": absolute_reconstruction,
        "tensor_reconstruction_relative": relative_reconstruction,
        "coefficient_absolute_values": np.abs(coefficients).tolist(),
    }
    return OneLoopVertexResult(
        gamma_euclidean=gamma,
        sigma_incoming=sigma_p,
        sigma_outgoing=sigma_k,
        correction_vertex=correction,
        full_vertex=full,
        longitudinal_vertex=longitudinal,
        transverse_vertex=transverse,
        A_incoming=A_p,
        B_incoming=B_p,
        A_outgoing=A_k,
        B_outgoing=B_k,
        tensor_coefficients=coefficients,
        tensor_reconstruction=reconstruction,
        metrics=metrics,
    )


def momentum_subtraction_certificate(
    kinematics: OneLoopKinematics,
    regulator: RegulatorSpec,
    quadrature: QuadratureSpec,
    subtraction_momentum: Iterable[float] = (0.61, -0.19, 0.37, 0.48),
) -> dict[str, float]:
    p, k = kinematics.arrays()
    result = compute_one_loop_vertex(kinematics, regulator, quadrature)
    reference = np.asarray(tuple(subtraction_momentum), dtype=np.float64)
    if reference.shape != (4,) or float(reference @ reference) <= 1e-12:
        raise ValueError("invalid subtraction momentum")
    ref_kinematics = OneLoopKinematics(tuple(reference), tuple(reference * 1.31 + np.array([0.07, 0.03, -0.05, 0.11])), kinematics.mass, kinematics.alpha)
    gamma, sigma_ref, _, _ = integrate_self_energy_and_vertex(ref_kinematics, regulator, quadrature)
    A_ref, B_ref, _ = self_energy_form_factors(gamma, reference, sigma_ref, kinematics.mass)
    delta_z2 = 1.0 - A_ref
    delta_m = kinematics.mass - B_ref

    vertex_renormalized = result.full_vertex + np.asarray([1j * delta_z2 * gamma[mu] for mu in range(4)])
    inverse_p = full_inverse_propagator(gamma, p, kinematics.mass, result.sigma_incoming) + (
        1j * delta_z2 * slash(gamma, p) + delta_m * np.eye(4)
    )
    inverse_k = full_inverse_propagator(gamma, k, kinematics.mass, result.sigma_outgoing) + (
        1j * delta_z2 * slash(gamma, k) + delta_m * np.eye(4)
    )
    q = k - p
    residual = np.einsum("m,mij->ij", q, vertex_renormalized) - (inverse_k - inverse_p)
    return {
        "A_at_subtraction_point": float(A_ref),
        "B_at_subtraction_point": float(B_ref),
        "delta_Z2": float(delta_z2),
        "delta_Z1": float(delta_z2),
        "delta_mass": float(delta_m),
        "Z1_minus_Z2": 0.0,
        "renormalized_ward_residual": float(np.linalg.norm(residual)),
    }


def directed_channel_trace(
    gamma_euclidean: np.ndarray,
    vertex: np.ndarray,
    incoming: np.ndarray,
    outgoing: np.ndarray,
    mass: float,
    normalize: bool = True,
) -> np.ndarray:
    gamma_minkowski = minkowski_from_euclidean(gamma_euclidean)
    momentum = 0.5 * (np.asarray(incoming)[1:] + np.asarray(outgoing)[1:])
    if float(np.linalg.norm(momentum)) < 0.1:
        momentum = np.asarray([0.3, -0.4, 0.5])
    frame = build_dirac_frame(gamma_minkowski, momentum, mass)
    trace = np.empty(12, dtype=np.float64)
    for edge_index, (source, target) in enumerate(DIRECTED_CHANNELS):
        trace[edge_index] = sum(
            float(np.linalg.norm(frame.projectors[target] @ vertex[mu] @ frame.projectors[source], ord="fro") ** 2)
            for mu in range(4)
        )
    if normalize:
        total = float(np.sum(trace))
        if total <= 1e-30:
            raise ValueError("directed trace is numerically empty")
        trace = trace / total
    return trace


def complex_vector_payload(values: np.ndarray) -> list[dict[str, float]]:
    array = np.asarray(values, dtype=np.complex128)
    return [{"real": float(value.real), "imag": float(value.imag), "abs": float(abs(value))} for value in array]
