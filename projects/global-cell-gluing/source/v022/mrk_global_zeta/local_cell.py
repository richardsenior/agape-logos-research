from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Sequence
import numpy as np
import sympy as sp

from .recurrence import RecurrenceModel, fit_minimal_integer_recurrence, roots_from_model


@dataclass(frozen=True)
class LocalCellMemory:
    anonymous_id: str
    q: int
    counts: tuple[int, ...]
    traces: tuple[int, ...]
    recurrence_order: int
    recurrence_coefficients: tuple[int, ...]
    predicted_counts: tuple[int, ...]
    holdout_max_relative_error: float
    frobenius_matrix: tuple[tuple[int, int], tuple[int, int]]
    zeta_numerator_low: tuple[int, int, int]
    roots: tuple[tuple[float, float], ...]
    duality_pair_error: float
    polarization_matrix: tuple[tuple[float, float], tuple[float, float]]
    polarization_min_eigenvalue: float
    polarization_invariance_error: float
    center_log_radius: float
    center_error: float

    def as_dict(self) -> dict:
        return asdict(self)

    def root_array(self) -> np.ndarray:
        return np.asarray([complex(r, i) for r, i in self.roots])

    def matrix_array(self) -> np.ndarray:
        return np.asarray(self.frobenius_matrix, dtype=float)

    def metric_array(self) -> np.ndarray:
        return np.asarray(self.polarization_matrix, dtype=float)


def companion_from_trace(trace: int, q: int) -> np.ndarray:
    return np.asarray([[0, -q], [1, trace]], dtype=int)


def exact_polarization(trace: int, q: int) -> np.ndarray:
    """Canonical invariant symmetric form for the normalized companion chart.

    For F=[[0,-q],[1,a]], U=F/sqrt(q),
    G=[[1,a/2],[a/2,q]] satisfies U^T G U=G.
    It is positive definite iff a^2<4q.
    """
    return np.asarray([[1.0, trace / 2.0], [trace / 2.0, float(q)]], dtype=float)


def compile_local_cell(
    anonymous_id: str,
    counts: Sequence[int],
    q: int,
    train_n: int,
) -> LocalCellMemory:
    counts = [int(v) for v in counts]
    traces = [q**n + 1 - counts[n - 1] for n in range(1, len(counts) + 1)]
    model = fit_minimal_integer_recurrence(traces[:train_n], maximum_order=6)
    if model is None or model.order != 2:
        raise RuntimeError(f"{anonymous_id}: local memory did not compile to order 2")
    predicted_traces = model.predict(len(counts))
    predicted_counts = [q**n + 1 - predicted_traces[n - 1] for n in range(1, len(counts) + 1)]
    holdout = range(train_n, len(counts))
    holdout_error = max(
        [abs(predicted_counts[i] - counts[i]) / max(abs(counts[i]), 1) for i in holdout] or [0.0]
    )

    # For an elliptic H^1 memory the recurrence must be u_n=a*u_{n-1}-q*u_{n-2}.
    trace = int(model.coefficients[0])
    if int(model.coefficients[1]) != -q:
        raise RuntimeError(f"{anonymous_id}: determinant is not the inferred field size")
    F = companion_from_trace(trace, q)
    roots = np.linalg.eigvals(F.astype(float))
    pairing_error = min(abs(roots[0] * roots[1] - q), abs(roots[1] * roots[0] - q)) / q
    G = exact_polarization(trace, q)
    U = F.astype(float) / np.sqrt(q)
    invariance = float(np.linalg.norm(U.T @ G @ U - G, ord=2))
    min_eig = float(np.min(np.linalg.eigvalsh(G)))
    radii = np.abs(roots)
    center = 0.5 * np.log(q)
    center_error = float(np.max(np.abs(np.log(radii) - center)))
    zeta_low = (1, -trace, q)
    return LocalCellMemory(
        anonymous_id=anonymous_id,
        q=q,
        counts=tuple(counts),
        traces=tuple(traces),
        recurrence_order=model.order,
        recurrence_coefficients=model.coefficients,
        predicted_counts=tuple(predicted_counts),
        holdout_max_relative_error=float(holdout_error),
        frobenius_matrix=(tuple(map(int, F[0])), tuple(map(int, F[1]))),
        zeta_numerator_low=zeta_low,
        roots=tuple((float(z.real), float(z.imag)) for z in roots),
        duality_pair_error=float(pairing_error),
        polarization_matrix=(tuple(map(float, G[0])), tuple(map(float, G[1]))),
        polarization_min_eigenvalue=min_eig,
        polarization_invariance_error=invariance,
        center_log_radius=float(center),
        center_error=center_error,
    )


def characteristic_polynomial_low(matrix: np.ndarray) -> tuple[int, ...]:
    x = sp.symbols("x")
    M = sp.Matrix(np.asarray(matrix, dtype=object).tolist())
    poly = sp.Poly(M.charpoly(x).as_expr(), x)
    # charpoly x^d + c1 x^(d-1)+...; det(I-TM) has reversed coefficients.
    desc = [int(c) for c in poly.all_coeffs()]
    degree = len(desc) - 1
    e = []
    for k, coefficient in enumerate(desc):
        # coefficient at x^(d-k) = (-1)^k e_k
        e.append(((-1) ** k) * coefficient)
    low = tuple(((-1) ** k) * e[k] for k in range(degree + 1))
    return low
