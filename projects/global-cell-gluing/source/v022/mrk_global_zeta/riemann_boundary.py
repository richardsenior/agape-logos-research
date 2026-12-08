from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Sequence
import math
import mpmath as mp
import numpy as np


@dataclass(frozen=True)
class RiemannBoundaryResult:
    xi_functional_equation_max_relative_error: float
    raw_zeta_duality_min_relative_mismatch: float
    explicit_formula_rows: tuple[dict, ...]
    reconstruction_monotone: bool
    archimedean_cell_required: bool
    classical_rh_status: str
    finite_tests_can_prove_rh: bool

    def as_dict(self) -> dict:
        return asdict(self)


def xi(s: complex) -> complex:
    z = mp.mpc(s)
    return 0.5 * z * (z - 1) * mp.power(mp.pi, -z / 2) * mp.gamma(z / 2) * mp.zeta(z)


def _primes_up_to(n: int) -> list[int]:
    sieve = np.ones(n + 1, dtype=bool)
    sieve[:2] = False
    for p in range(2, int(n**0.5) + 1):
        if sieve[p]:
            sieve[p * p :: p] = False
    return np.flatnonzero(sieve).tolist()


def chebyshev_psi(x_values: np.ndarray) -> np.ndarray:
    max_x = int(np.max(x_values)) + 1
    primes = _primes_up_to(max_x)
    out = np.zeros_like(x_values, dtype=float)
    for p in primes:
        value = p
        while value <= max_x:
            out += (x_values >= value) * math.log(p)
            value *= p
    return out


def explicit_formula_psi(x_values: np.ndarray, positive_zeros: Sequence[float]) -> np.ndarray:
    x_values = np.asarray(x_values, dtype=float)
    result = x_values.astype(complex)
    for gamma in positive_zeros:
        rho = 0.5 + 1j * float(gamma)
        result -= 2.0 * np.real(np.power(x_values, rho) / rho)
    result -= math.log(2.0 * math.pi)
    result -= 0.5 * np.log(1.0 - x_values ** -2)
    return np.real(result)


def run_riemann_boundary(config: dict) -> RiemannBoundaryResult:
    mp.mp.dps = 50
    xi_errors = []
    raw_mismatches = []
    for real, imag in config["functional_equation_points"]:
        s = mp.mpc(real, imag)
        left = xi(s)
        right = xi(1 - s)
        xi_errors.append(float(abs(left - right) / max(abs(left), abs(right), mp.mpf("1e-50"))))
        zl, zr = mp.zeta(s), mp.zeta(1 - s)
        raw_mismatches.append(float(abs(zl - zr) / max(abs(zl), abs(zr), mp.mpf("1e-50"))))

    zero_counts = [int(v) for v in config["explicit_formula_zero_counts"]]
    max_zeros = max(zero_counts)
    zeros = [float(mp.im(mp.zetazero(k))) for k in range(1, max_zeros + 1)]
    xs = np.arange(
        float(config["explicit_formula_x_min"]),
        float(config["explicit_formula_x_max"]) + 0.5 * float(config["explicit_formula_x_step"]),
        float(config["explicit_formula_x_step"]),
    )
    truth = chebyshev_psi(xs)
    truth_fluct = truth - xs
    rows = []
    previous_rmse = float("inf")
    monotone = True
    for count in zero_counts:
        approximation = explicit_formula_psi(xs, zeros[:count])
        error = approximation - truth
        rmse = float(np.sqrt(np.mean(error**2)))
        approx_fluct = approximation - xs
        corr = float(np.corrcoef(truth_fluct, approx_fluct)[0, 1])
        ss_res = float(np.sum((truth_fluct - approx_fluct) ** 2))
        ss_tot = float(np.sum((truth_fluct - np.mean(truth_fluct)) ** 2))
        r2 = 1.0 - ss_res / ss_tot
        rows.append(
            {
                "positive_zeros_used": count,
                "psi_rmse": rmse,
                "fluctuation_correlation": corr,
                "fluctuation_r2": r2,
            }
        )
        if rmse >= previous_rmse:
            monotone = False
        previous_rmse = rmse

    return RiemannBoundaryResult(
        xi_functional_equation_max_relative_error=max(xi_errors),
        raw_zeta_duality_min_relative_mismatch=min(raw_mismatches),
        explicit_formula_rows=tuple(rows),
        reconstruction_monotone=monotone,
        archimedean_cell_required=max(xi_errors) < 1e-35 and min(raw_mismatches) > 1e-3,
        classical_rh_status="NO_GLOBAL_POLARIZATION_CERTIFICATE",
        finite_tests_can_prove_rh=False,
    )
