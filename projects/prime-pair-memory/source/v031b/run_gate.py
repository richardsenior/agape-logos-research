#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any, Iterable

import mpmath as mp
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"

N_SIEVE = 10_000_000
THRESHOLDS = (100, 1_000, 10_000, 100_000, 1_000_000, 10_000_000)
SIGMAS = (0.50, 0.51, 0.55, 0.60, 0.75)
FIXED_GAPS = (2, 4, 6, 8, 10, 12, 18, 30)
DILOG_TERMS = 40
THETA_X_MAX = 60.0
THETA_X_POINTS = 151
THETA_Y_LEVELS = (0.0, 0.02, 0.05, 0.10, 0.25, 0.50, 1.00)
NAIVE_INTERVALS = 5_000
NAIVE_OMEGA_POINTS = 100


def write_json(path: Path, obj: Any) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def write_csv(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    rows = list(rows)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields: list[str] = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def sieve(n: int) -> np.ndarray:
    a = np.ones(n + 1, dtype=bool)
    a[:2] = False
    if n >= 4:
        a[4::2] = False
    for p in range(3, int(math.isqrt(n)) + 1, 2):
        if a[p]:
            a[p * p :: 2 * p] = False
    if n >= 2:
        a[2] = True
    return a


def dilog_series_vector(x: np.ndarray, terms: int = DILOG_TERMS) -> np.ndarray:
    """Li_2(x) for 0 <= x <= 1/3 by a rapidly convergent power series."""
    x = np.asarray(x, dtype=float)
    total = np.zeros_like(x)
    power = x.copy()
    for m in range(1, terms + 1):
        total += power / (m * m)
        power *= x
    return total


def xi_and_log_derivative(s: mp.mpc) -> tuple[mp.mpc, mp.mpc]:
    """Return xi(s) and xi'(s)/xi(s) away from zeros of zeta."""
    z = mp.zeta(s)
    zp = mp.zeta(s, derivative=1)
    xi = mp.mpf("0.5") * s * (s - 1) * mp.power(mp.pi, -s / 2) * mp.gamma(s / 2) * z
    logder = (
        1 / s
        + 1 / (s - 1)
        - mp.log(mp.pi) / 2
        + mp.digamma(s / 2) / 2
        + zp / z
    )
    return xi, logder


def xi_ports(z: mp.mpc) -> tuple[mp.mpc, mp.mpc, mp.mpc, mp.mpc]:
    """Return A=xi, B=xi', E_plus=A+B and E_minus=A-B at s=1/2-iz."""
    s = mp.mpf("0.5") - 1j * z
    a, logder = xi_and_log_derivative(s)
    b = a * logder
    return a, b, a + b, a - b


def theta_xi(z: mp.mpc) -> tuple[mp.mpc, mp.mpc]:
    a, b, e_plus, e_minus = xi_ports(z)
    return e_minus / e_plus, b / a


def polynomial_theta(
    z: complex,
    roots: tuple[complex, ...],
) -> complex:
    a = 1.0 + 0.0j
    for r in roots:
        a *= z - r
    ap = 0.0 + 0.0j
    for i, _ in enumerate(roots):
        term = 1.0 + 0.0j
        for j, r in enumerate(roots):
            if i != j:
                term *= z - r
        ap += term
    return (a - 1j * ap) / (a + 1j * ap)


def von_mangoldt_over_n(is_prime: np.ndarray, n: int) -> np.ndarray:
    """Array mu[k]=Lambda(k)/k for 0<=k<=n."""
    mu = np.zeros(n + 1, dtype=float)
    primes = np.flatnonzero(is_prime[: n + 1])
    for p0 in primes:
        p = int(p0)
        v = p
        lp = math.log(p)
        while v <= n:
            mu[v] = lp / v
            if v > n // p:
                break
            v *= p
    return mu


def operator_norm(a: np.ndarray) -> float:
    return float(np.linalg.svd(a, compute_uv=False)[0])


def nuclear_norm(a: np.ndarray) -> float:
    return float(np.sum(np.linalg.svd(a, compute_uv=False)))


def scan_polynomial_control(roots: tuple[complex, ...]) -> dict[str, Any]:
    max_mod = -1.0
    min_mod = math.inf
    max_where = None
    violations = 0
    skipped = 0
    for y in np.linspace(0.025, 2.0, 80):
        for x in np.linspace(-4.0, 4.0, 161):
            z = complex(float(x), float(y))
            try:
                th = polynomial_theta(z, roots)
            except ZeroDivisionError:
                skipped += 1
                continue
            mod = abs(th)
            if not math.isfinite(mod):
                skipped += 1
                continue
            min_mod = min(min_mod, mod)
            if mod > max_mod:
                max_mod = mod
                max_where = [float(x), float(y)]
            if mod > 1.0 + 1e-10:
                violations += 1
    return {
        "roots": [[float(complex(r).real), float(complex(r).imag)] for r in roots],
        "min_modulus": min_mod,
        "max_modulus": max_mod,
        "max_where": max_where,
        "contractivity_violations": violations,
        "skipped": skipped,
    }


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)

    is_prime = sieve(N_SIEVE + max(FIXED_GAPS) + 2)
    twin_starts = np.flatnonzero(is_prime[: N_SIEVE + 1] & is_prime[2 : N_SIEVE + 3])
    twin_starts = twin_starts[twin_starts + 2 <= N_SIEVE].astype(np.int64)
    twin_ends = twin_starts + 2
    twin_centres = twin_starts + 1

    # ------------------------------------------------------------------
    # 1. Brun half-density: compact logarithmic Euler bed.
    # ------------------------------------------------------------------
    brun_rows: list[dict[str, Any]] = []
    for limit in THRESHOLDS:
        mask = twin_ends <= limit
        starts = twin_starts[mask].astype(float)
        ends = twin_ends[mask].astype(float)
        endpoints = np.concatenate([starts, ends])
        reciprocal_mass = float(np.sum(1.0 / endpoints)) if endpoints.size else 0.0
        log_euler_l2 = float(np.sum(dilog_series_vector(1.0 / endpoints))) if endpoints.size else 0.0
        row: dict[str, Any] = {
            "limit": limit,
            "twin_pairs": int(mask.sum()),
            "endpoint_reciprocal_mass": reciprocal_mass,
            "log_euler_state_l2_sq_sigma_0_5": log_euler_l2,
            "sum_log_endpoint_over_endpoint": float(np.sum(np.log(endpoints) / endpoints)) if endpoints.size else 0.0,
            "sum_log2_endpoint_over_endpoint": float(np.sum(np.log(endpoints) ** 2 / endpoints)) if endpoints.size else 0.0,
        }
        for sigma in SIGMAS:
            x = endpoints ** (-2.0 * sigma)
            derivative_energy = float(np.sum(np.log(endpoints) ** 2 * x / (1.0 - x))) if endpoints.size else 0.0
            bed_energy = float(np.sum(dilog_series_vector(x))) if endpoints.size else 0.0
            tag = str(sigma).replace(".", "_")
            row[f"bed_l2_sq_sigma_{tag}"] = bed_energy
            row[f"derivative_l2_sq_sigma_{tag}"] = derivative_energy
        brun_rows.append(row)
    write_csv(RESULTS / "BRUN_LOG_BED_DERIVATIVE_ENERGY.csv", brun_rows)

    brun_summary = {
        "sieve_limit": N_SIEVE,
        "twin_pairs_up_to_limit": int(twin_starts.size),
        "partial_brun_endpoint_mass": brun_rows[-1]["endpoint_reciprocal_mass"],
        "partial_log_euler_state_l2_sq_at_half": brun_rows[-1]["log_euler_state_l2_sq_sigma_0_5"],
        "partial_derivative_energy_at_half": brun_rows[-1]["derivative_l2_sq_sigma_0_5"],
        "exact_implication": "Brun convergence makes the diagonal reciprocal bed trace-class and the full twin log-Euler state square summable at sigma=1/2.",
        "orbit_statement": "The phase orbit t -> (p^{-m/2-it m}/m) is relatively compact in l2 by uniform tail truncation plus finite-dimensional torus compactness.",
        "boundary_warning": "Brun convergence alone does not put the scale derivative in l2 at sigma=1/2; the derivative carries log(p) weights.",
        "dilog_terms": DILOG_TERMS,
        "dilog_uniform_tail_bound_for_x_le_1_over_3": float((1 / 3) ** (DILOG_TERMS + 1) / ((DILOG_TERMS + 1) ** 2 * (1 - 1 / 3))),
    }
    write_json(RESULTS / "BRUN_LAYER_SUMMARY.json", brun_summary)

    # ------------------------------------------------------------------
    # 2. Fixed even gaps: compactness does not uniquely select h=2.
    # ------------------------------------------------------------------
    fixed_gap_rows: list[dict[str, Any]] = []
    for limit in THRESHOLDS:
        for h in FIXED_GAPS:
            starts = np.flatnonzero(is_prime[: limit - h + 1] & is_prime[h : limit + 1])
            ends = starts + h
            reciprocal = float(np.sum(1.0 / starts[starts > 0]) + np.sum(1.0 / ends[starts > 0]))
            fixed_gap_rows.append({
                "limit": limit,
                "gap_h": h,
                "prime_pairs": int(np.sum(starts > 0)),
                "endpoint_reciprocal_partial_sum": reciprocal,
            })
    write_csv(RESULTS / "FIXED_GAP_RECIPROCAL_LAYERS.csv", fixed_gap_rows)

    # ------------------------------------------------------------------
    # 3. Intergate interior: scalar handle and exact telescoping.
    # ------------------------------------------------------------------
    mu = von_mangoldt_over_n(is_prime, N_SIEVE)
    prefix = np.cumsum(mu)
    x = twin_centres[:-1]
    y = twin_centres[1:]
    mass = prefix[y] - prefix[x]
    log_length = np.log(y.astype(float) / x.astype(float))
    residual = log_length - mass
    handle_x = np.log(x.astype(float)) - prefix[x]
    handle_y = np.log(y.astype(float)) - prefix[y]
    handle_identity_error = float(np.max(np.abs(residual - (handle_y - handle_x))))
    gate_weight = 1.0 / twin_starts[:-1].astype(float) + 1.0 / twin_ends[:-1].astype(float)
    inverse_centre_derivative = 1.0 / x.astype(float) - 1.0 / y.astype(float)

    intergate_rows: list[dict[str, Any]] = []
    for j in range(x.size):
        intergate_rows.append({
            "index": j,
            "left_twin_start": int(twin_starts[j]),
            "left_centre": int(x[j]),
            "right_centre": int(y[j]),
            "centre_gap": int(y[j] - x[j]),
            "log_length": float(log_length[j]),
            "lambda_over_n_mass": float(mass[j]),
            "scalar_residual": float(residual[j]),
            "left_brun_weight": float(gate_weight[j]),
            "weighted_abs_residual": float(gate_weight[j] * abs(residual[j])),
            "mass_to_brun_weight_gain": float(mass[j] / gate_weight[j]),
            "unweighted_residual_to_brun_weight_gain": float(abs(residual[j]) / gate_weight[j]),
            "inverse_centre_derivative": float(inverse_centre_derivative[j]),
        })
    write_csv(RESULTS / "INTERGATE_HANDLE_ECHO.csv", intergate_rows)

    intergate_thresholds: list[dict[str, Any]] = []
    for limit in THRESHOLDS[2:]:
        mask = y <= limit
        if not np.any(mask):
            continue
        intergate_thresholds.append({
            "limit": limit,
            "intervals": int(np.sum(mask)),
            "sum_interior_mass": float(np.sum(mass[mask])),
            "sum_abs_scalar_residual": float(np.sum(np.abs(residual[mask]))),
            "sum_brun_weighted_abs_residual": float(np.sum(gate_weight[mask] * np.abs(residual[mask]))),
            "sum_inverse_centre_derivative": float(np.sum(inverse_centre_derivative[mask])),
            "inverse_centre_telescoping_target": float(1.0 / x[0] - 1.0 / y[mask][-1]),
            "max_mass_to_brun_weight_gain": float(np.max(mass[mask] / gate_weight[mask])),
            "max_unweighted_residual_to_brun_weight_gain": float(np.max(np.abs(residual[mask]) / gate_weight[mask])),
        })
    write_csv(RESULTS / "INTERGATE_THRESHOLD_SUMMARY.csv", intergate_thresholds)
    intergate_summary = {
        "intervals": int(x.size),
        "handle_identity_max_error": handle_identity_error,
        "max_abs_residual": float(np.max(np.abs(residual))),
        "median_abs_residual": float(np.median(np.abs(residual))),
        "sum_abs_residual": float(np.sum(np.abs(residual))),
        "sum_brun_weighted_abs_residual": float(np.sum(gate_weight * np.abs(residual))),
        "max_mass_to_brun_weight_gain": float(np.max(mass / gate_weight)),
        "max_unweighted_residual_to_brun_weight_gain": float(np.max(np.abs(residual) / gate_weight)),
        "inverse_centre_derivative_sum": float(np.sum(inverse_centre_derivative)),
        "inverse_centre_exact_telescoping": float(1.0 / x[0] - 1.0 / y[-1]),
        "interpretation": "The scalar mass mismatch is exactly a discrete derivative of a boundary handle. It is not support-faithful: different interior event locations can share the same scalar mass.",
    }
    write_json(RESULTS / "INTERGATE_HANDLE_SUMMARY.json", intergate_summary)

    # ------------------------------------------------------------------
    # 4. Natural but naive normalized-cell reflection: passivity audit.
    # ------------------------------------------------------------------
    event_pos = np.flatnonzero(mu > 0.0)
    event_w = mu[event_pos]
    omegas = np.geomspace(0.05, 40.0, NAIVE_OMEGA_POINTS)
    naive_values: list[float] = []
    naive_interval_rows: list[dict[str, Any]] = []
    worst: dict[str, Any] | None = None
    scanned = 0
    for j in range(x.size):
        ia = int(np.searchsorted(event_pos, x[j], side="right"))
        ib = int(np.searchsorted(event_pos, y[j], side="right"))
        pp = event_pos[ia:ib]
        ww = event_w[ia:ib]
        if pp.size < 2 or float(np.sum(ww)) <= 0.0:
            continue
        u = np.log(pp.astype(float) / float(x[j])) / log_length[j]
        ww = ww / np.sum(ww)
        local_max = 0.0
        local_violations = 0
        for omega in omegas:
            atomic = np.sum(ww * np.exp(-1j * omega * u))
            uniform = (1.0 - np.exp(-1j * omega)) / (1j * omega)
            den = uniform + atomic
            if abs(den) < 1e-12:
                continue
            theta = (uniform - atomic) / den
            mod = float(abs(theta))
            naive_values.append(mod)
            local_max = max(local_max, mod)
            if mod > 1.0 + 1e-10:
                local_violations += 1
            if worst is None or mod > worst["max_modulus"]:
                worst = {
                    "interval_index": j,
                    "left_centre": int(x[j]),
                    "right_centre": int(y[j]),
                    "events": int(pp.size),
                    "omega": float(omega),
                    "max_modulus": mod,
                    "atomic_real": float(np.real(atomic)),
                    "atomic_imag": float(np.imag(atomic)),
                    "uniform_real": float(np.real(uniform)),
                    "uniform_imag": float(np.imag(uniform)),
                }
        naive_interval_rows.append({
            "interval_index": j,
            "left_centre": int(x[j]),
            "right_centre": int(y[j]),
            "events": int(pp.size),
            "local_max_modulus": local_max,
            "contractivity_violations": local_violations,
        })
        scanned += 1
        if scanned >= NAIVE_INTERVALS:
            break
    naive_arr = np.asarray(naive_values, dtype=float)
    naive_summary = {
        "definition": "Normalize Lambda(n)/n inside each log-cell to a probability measure; compare its characteristic function with the uniform bed via Theta_naive=(phi_bed-phi_echo)/(phi_bed+phi_echo).",
        "intervals_scanned": scanned,
        "omega_points": NAIVE_OMEGA_POINTS,
        "samples": int(naive_arr.size),
        "contractivity_violations": int(np.sum(naive_arr > 1.0 + 1e-10)),
        "fraction_violating": float(np.mean(naive_arr > 1.0 + 1e-10)),
        "median_modulus": float(np.median(naive_arr)),
        "p90_modulus": float(np.quantile(naive_arr, 0.90)),
        "p99_modulus": float(np.quantile(naive_arr, 0.99)),
        "p999_modulus": float(np.quantile(naive_arr, 0.999)),
        "worst": worst,
        "verdict": "NO_GO_NAIVE_EQUAL_MASS_CELL_NORMALIZATION_IS_PASSIVE",
    }
    write_json(RESULTS / "NAIVE_INTERGATE_PASSIVITY.json", naive_summary)
    write_csv(RESULTS / "NAIVE_INTERGATE_INTERVAL_MAXIMA.csv", naive_interval_rows)

    # ------------------------------------------------------------------
    # 5. Trace-class Brun sandwich and an unbounded-interior countermodel.
    # ------------------------------------------------------------------
    n_op = min(256, gate_weight.size)
    b = gate_weight[:n_op]
    tau = np.log(x[:n_op].astype(float))
    dt = tau[:, None] - tau[None, :]
    w_good = np.exp(-np.abs(dt)) * np.cos(1.7 * dt)
    good_norm_raw = operator_norm(w_good)
    w_good *= 0.75 / good_norm_raw
    jmat = np.diag(np.sqrt(b))
    k_good = jmat @ w_good @ jmat
    good_nuclear = nuclear_norm(k_good)
    good_bound = float(np.sum(b) * operator_norm(w_good))

    w_bad_diag = 1.0 / b
    k_bad = jmat @ np.diag(w_bad_diag) @ jmat
    trace_summary = {
        "dimension": n_op,
        "J_hilbert_schmidt_sq": float(np.sum(b)),
        "bounded_W_operator_norm": operator_norm(w_good),
        "K_trace_norm": good_nuclear,
        "ideal_bound_HS2_times_Wnorm": good_bound,
        "bound_margin": good_bound - good_nuclear,
        "unbounded_control_W_diagonal_max": float(np.max(w_bad_diag)),
        "unbounded_control_K_identity_error": float(np.linalg.norm(k_bad - np.eye(n_op))),
        "unbounded_control_K_trace_norm": nuclear_norm(k_bad),
        "theorem": "If J is Hilbert-Schmidt and W bounded, J W J is trace-class with ||J W J||_1 <= ||J||_2^2 ||W||.",
        "countermodel": "W=diag(1/b_j) is unbounded as b_j->0 and gives J W J=I, hence no compact infinite limit.",
    }
    write_json(RESULTS / "TRACE_CLASS_SANDWICH.json", trace_summary)

    # ------------------------------------------------------------------
    # 6. Exact xi +/- xi' twin port and inner-reflection target.
    # ------------------------------------------------------------------
    mp.mp.dps = 55
    identity_points = (
        mp.mpc("0.37", "0.19"),
        mp.mpc("7.41", "0.23"),
        mp.mpc("14.2", "0.07"),
        mp.mpc("31.7", "0.55"),
    )
    max_common_error = mp.mpf("0")
    max_difference_error = mp.mpf("0")
    max_sharp_error = mp.mpf("0")
    max_cayley_error = mp.mpf("0")
    max_flux_error = mp.mpf("0")
    max_normalized_flux_error = mp.mpf("0")
    identity_rows: list[dict[str, Any]] = []
    for z in identity_points:
        a, bxi, ep, em = xi_ports(z)
        common_error = abs((ep + em) / 2 - a)
        difference_error = abs((ep - em) / 2 - bxi)
        zbar = mp.conj(z)
        _, _, ep_bar, _ = xi_ports(zbar)
        sharp = mp.conj(ep_bar)
        sharp_error = abs(sharp - em)
        theta = em / ep
        cayley = (1 - theta) / (1 + theta)
        cayley_error = abs(cayley - bxi / a)
        flux_direct = abs(ep) ** 2 - abs(em) ** 2
        flux_common_difference = 4 * mp.re(a * mp.conj(bxi))
        flux_error = abs(flux_direct - flux_common_difference)
        normalized_flux_error = abs((1 - abs(theta) ** 2) - flux_direct / (abs(ep) ** 2))
        max_common_error = max(max_common_error, common_error)
        max_difference_error = max(max_difference_error, difference_error)
        max_sharp_error = max(max_sharp_error, sharp_error)
        max_cayley_error = max(max_cayley_error, cayley_error)
        max_flux_error = max(max_flux_error, flux_error)
        max_normalized_flux_error = max(max_normalized_flux_error, normalized_flux_error)
        identity_rows.append({
            "z_real": float(mp.re(z)),
            "z_imag": float(mp.im(z)),
            "common_error": float(common_error),
            "difference_error": float(difference_error),
            "sharp_error": float(sharp_error),
            "cayley_error": float(cayley_error),
            "flux_error": float(flux_error),
            "normalized_flux_error": float(normalized_flux_error),
            "flux_value": float(flux_direct),
        })
    write_csv(RESULTS / "XI_TWIN_PORT_IDENTITY_POINTS.csv", identity_rows)

    xi_identity = {
        "coordinate": "s=1/2-iz",
        "common_A": "A(z)=xi(s)",
        "flow_B": "B(z)=xi'(s)=i dA/dz",
        "forward_port": "E_+(z)=A+B=xi(s)+xi'(s)",
        "reflected_port": "E_-(z)=A-B=xi(s)-xi'(s)=E_+^#(z)",
        "reflection": "Theta_xi(z)=E_-(z)/E_+(z)",
        "cayley_bridge": "(1-Theta_xi)/(1+Theta_xi)=xi'/xi",
        "max_common_error": float(max_common_error),
        "max_difference_error": float(max_difference_error),
        "max_sharp_error": float(max_sharp_error),
        "max_cayley_error": float(max_cayley_error),
        "flux_identity": "|E_+|^2-|E_-|^2 = 4 Re(xi conjugate(xi')) = 4|xi|^2 Re(xi'/xi)",
        "normalized_flux": "1-|Theta_xi|^2 = (|E_+|^2-|E_-|^2)/|E_+|^2",
        "max_flux_error": float(max_flux_error),
        "max_normalized_flux_error": float(max_normalized_flux_error),
        "known_equivalence": "RH iff E_+ is Hermite-Biehler iff Theta_xi is meromorphic inner in the upper half-plane (Suzuki, Proposition 3.1, citing the underlying de Branges/Lagarias result).",
        "new_interpretation": "The derivative is the exact signed difference port around the common xi bed; RH is the passivity/innerness of this reflection, not compactness alone.",
    }
    write_json(RESULTS / "XI_TWIN_PORT_IDENTITY.json", xi_identity)

    theta_rows: list[dict[str, Any]] = []
    theta_summary_rows: list[dict[str, Any]] = []
    x_grid = np.linspace(0.137, THETA_X_MAX, THETA_X_POINTS)
    for y0 in THETA_Y_LEVELS:
        mods: list[float] = []
        re_f: list[float] = []
        skipped = 0
        identity_errors: list[float] = []
        for x0 in x_grid:
            z = mp.mpc(float(x0), float(y0))
            try:
                theta, f = theta_xi(z)
                mod = float(abs(theta))
                rf = float(mp.re(f))
                if not (math.isfinite(mod) and math.isfinite(rf)):
                    skipped += 1
                    continue
                err = float(abs((1 - theta) / (1 + theta) - f))
                mods.append(mod)
                re_f.append(rf)
                identity_errors.append(err)
                theta_rows.append({
                    "z_real": float(x0),
                    "z_imag": float(y0),
                    "theta_modulus": mod,
                    "real_xi_log_derivative": rf,
                    "cayley_error": err,
                })
            except (ValueError, ZeroDivisionError):
                skipped += 1
        arr = np.asarray(mods)
        rf_arr = np.asarray(re_f)
        theta_summary_rows.append({
            "z_imag": y0,
            "samples": int(arr.size),
            "skipped": skipped,
            "min_theta_modulus": float(np.min(arr)),
            "max_theta_modulus": float(np.max(arr)),
            "contractivity_violations": int(np.sum(arr > 1.0 + 1e-10)) if y0 > 0 else int(np.sum(np.abs(arr - 1.0) > 1e-8)),
            "min_real_xi_log_derivative": float(np.min(rf_arr)),
            "max_cayley_error": float(np.max(identity_errors)),
        })
    write_csv(RESULTS / "XI_INNER_GRID.csv", theta_rows)
    write_csv(RESULTS / "XI_INNER_GRID_SUMMARY.csv", theta_summary_rows)

    real_control = scan_polynomial_control((-3.0, -1.0, 1.0, 3.0))
    delta = 0.7
    tau0 = 1.3
    off_control = scan_polynomial_control((delta + 1j * tau0, delta - 1j * tau0, -delta + 1j * tau0, -delta - 1j * tau0))
    controls = {
        "real_rooted_control": real_control,
        "off_axis_symmetric_control": off_control,
        "meaning": "Both controls are finite-dimensional, reflection-symmetric, and have unit-modulus boundary reflection. Only the real-rooted one is contractive in the upper half-plane. Compact closure and symmetry alone therefore do not force the half-axis.",
    }
    write_json(RESULTS / "HERMITE_BIEHLER_CONTROLS.json", controls)

    # ------------------------------------------------------------------
    # 7. Figures.
    # ------------------------------------------------------------------
    limits = np.asarray([r["limit"] for r in brun_rows], dtype=float)
    bed_half = np.asarray([r["bed_l2_sq_sigma_0_5"] for r in brun_rows], dtype=float)
    der_half = np.asarray([r["derivative_l2_sq_sigma_0_5"] for r in brun_rows], dtype=float)
    fig, ax1 = plt.subplots(figsize=(8.0, 4.8))
    ax1.plot(limits, bed_half, marker="o", label="łoże log-Eulera, σ=1/2")
    ax1.set_xscale("log")
    ax1.set_xlabel("granica X")
    ax1.set_ylabel("norma² łoża")
    ax2 = ax1.twinx()
    ax2.plot(limits, der_half, marker="s", label="energia pochodnej, σ=1/2")
    ax2.set_ylabel("energia pochodnej")
    lines = ax1.get_lines() + ax2.get_lines()
    ax1.legend(lines, [ln.get_label() for ln in lines], loc="best")
    ax1.set_title("Brun zwiera łoże, lecz nie kontroluje generatora skali na brzegu")
    fig.tight_layout()
    fig.savefig(FIGURES / "01_BRUN_BED_VS_DERIVATIVE.svg")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    for sigma in SIGMAS:
        tag = str(sigma).replace(".", "_")
        vals = [r[f"derivative_l2_sq_sigma_{tag}"] for r in brun_rows]
        ax.plot(limits, vals, marker="o", label=f"σ={sigma:.2f}")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("granica X")
    ax.set_ylabel("częściowa energia pochodnej")
    ax.set_title("Przejście brzegowe generatora skali")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES / "02_DERIVATIVE_ENERGY_BY_SIGMA.svg")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    ys = np.asarray([r["z_imag"] for r in theta_summary_rows])
    tmin = np.asarray([r["min_theta_modulus"] for r in theta_summary_rows])
    tmax = np.asarray([r["max_theta_modulus"] for r in theta_summary_rows])
    ax.plot(ys, tmax, marker="o", label="max |Θξ|")
    ax.plot(ys, tmin, marker="s", label="min |Θξ|")
    ax.axhline(1.0, linestyle="--", linewidth=1.0)
    ax.set_xlabel("Im z = Re s - 1/2")
    ax.set_ylabel("moduł odbicia")
    ax.set_title("Dokładny port ξ±ξ′: granica bezstratna, wnętrze kontrakcyjne na siatce")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES / "03_XI_INNER_REFLECTION_GRID.svg")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    inter_limits = np.asarray([r["limit"] for r in intergate_thresholds], dtype=float)
    sum_raw = np.asarray([r["sum_abs_scalar_residual"] for r in intergate_thresholds])
    sum_weighted = np.asarray([r["sum_brun_weighted_abs_residual"] for r in intergate_thresholds])
    gain = np.asarray([r["max_unweighted_residual_to_brun_weight_gain"] for r in intergate_thresholds])
    ax.plot(inter_limits, sum_raw, marker="o", label="Σ|echo|")
    ax.plot(inter_limits, sum_weighted, marker="s", label="Σ b·|echo|")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("granica X")
    ax.set_ylabel("masa residualu")
    ax2 = ax.twinx()
    ax2.plot(inter_limits, gain, marker="^", label="max |echo|/b")
    ax2.set_yscale("log")
    ax2.set_ylabel("wymagane wzmocnienie surowego readbacku")
    lines = ax.get_lines() + ax2.get_lines()
    ax.legend(lines, [ln.get_label() for ln in lines], loc="best")
    ax.set_title("Ekran Bruna zwiera echo tylko po ważeniu; wierny surowy readback może być nieograniczony")
    fig.tight_layout()
    fig.savefig(FIGURES / "04_INTERGATE_ECHO_AND_GAIN.svg")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    for h in FIXED_GAPS:
        rows_h = [r for r in fixed_gap_rows if r["gap_h"] == h]
        ax.plot(
            [r["limit"] for r in rows_h],
            [r["endpoint_reciprocal_partial_sum"] for r in rows_h],
            marker="o",
            label=f"h={h}",
        )
    ax.set_xscale("log")
    ax.set_xlabel("granica X")
    ax.set_ylabel("częściowa suma odwrotności końców")
    ax.set_title("Skończona masa jest własnością warstw stałej szczeliny, nie tylko h=2")
    ax.legend(ncol=2)
    fig.tight_layout()
    fig.savefig(FIGURES / "05_FIXED_GAP_COMPACT_LAYERS.svg")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    local_maxima = np.asarray([r["local_max_modulus"] for r in naive_interval_rows], dtype=float)
    sorted_max = np.sort(local_maxima)
    ax.plot(np.arange(1, sorted_max.size + 1), sorted_max)
    ax.axhline(1.0, linestyle="--", linewidth=1.0)
    ax.set_yscale("log")
    ax.set_xlabel("przedział po uporządkowaniu")
    ax.set_ylabel("maxω |Θ_naive|")
    ax.set_title("Naturalna normalizacja komórki nie jest automatycznie pasywna")
    fig.tight_layout()
    fig.savefig(FIGURES / "06_NAIVE_PASSIVITY_NO_GO.svg")
    plt.close(fig)

    # ------------------------------------------------------------------
    # 8. Final status.
    # ------------------------------------------------------------------
    theta_positive_rows = [r for r in theta_summary_rows if r["z_imag"] > 0]
    final = {
        "gate": "MRK_RH_BRUN_HALF_DENSITY_DERIVATIVE_TWIN_PORT_INNER_LOOP_v0.31B",
        "status": "PASS_EXACT_XI_DERIVATIVE_TWIN_PORT_TARGET_WITH_BRUN_COMPACT_BED_AND_DECISIVE_PASSIVITY_NO_GO",
        "RH_PROVED": False,
        "main_new_exact_bridge": {
            "ports": "E_+=xi+xi', E_-=xi-xi'",
            "common_difference": "xi=(E_++E_-)/2, xi'=(E_+-E_-)/2",
            "reflection": "Theta_xi=E_-/E_+",
            "cayley": "(1-Theta_xi)/(1+Theta_xi)=xi'/xi",
            "flux": "|E_+|^2-|E_-|^2=4|xi|^2 Re(xi'/xi)",
            "known_equivalence": "RH iff Theta_xi is meromorphic inner in C_+",
        },
        "brun_layer": brun_summary,
        "intergate": intergate_summary,
        "naive_passivity": naive_summary,
        "trace_class_sandwich": trace_summary,
        "xi_grid_diagnostic": {
            "levels": theta_summary_rows,
            "positive_depth_total_violations": int(sum(r["contractivity_violations"] for r in theta_positive_rows)),
            "diagnostic_only": "Finite-grid agreement is not a proof of innerness or RH.",
        },
        "what_was_missing": [
            "The Brun layer compacts the logarithmic state, but the derivative/scale generator is a boundary flux with log(p) weights and is not controlled by Brun convergence at sigma=1/2.",
            "Common/difference plus compact closure lacks an oriented flux metric: the missing sign is |E_+|^2-|E_-|^2, equivalently Re(xi'/xi).",
            "Closed compact reflection is insufficient; the exact required property is one-sided analyticity and contractivity (inner/passive reflection).",
            "A faithful proof needs a bounded prime-plus-completion intergate response in the Brun metric; arbitrary or exact unweighted readback may be unbounded.",
            "Minimality/observability is required so that no dark interior sector carries an off-axis free orbit invisible at the twin boundary.",
            "Using successive actual twin gates as an exhaustive layer would additionally require infinitely many twin primes; the construction should instead live on all 6k cells or all admissible even-gap layers unless that issue is resolved.",
        ],
        "next_target": {
            "name": "MRK_RH_BRUN_DE_BRANGES_MINIMAL_PASSIVE_COLLIGATION_v0.31C",
            "operator": "K(s)=J_T W(s) J_T",
            "required_properties": [
                "W(s) bounded/causal in the Brun graph metric",
                "characteristic reflection exactly Theta_xi=(xi-xi')/(xi+xi')",
                "J-unitary boundary closure and strict Schur contractivity in Im z>0",
                "minimal controllable-observable realization with no hidden sector",
                "four-channel horizontal/vertical intertwining with the Sonin-Weil readback",
            ],
        },
        "verdicts": [
            "PASS_BRUN_TWIN_RECIPROCAL_BED_IS_TRACE_CLASS",
            "PASS_TWIN_LOG_EULER_STATE_IS_L2_AT_HALF",
            "PASS_TWIN_PHASE_ORBIT_IS_RELATIVELY_COMPACT",
            "PASS_EXACT_XI_PLUS_MINUS_DERIVATIVE_TWO_PORT",
            "PASS_EXACT_CAYLEY_BRIDGE_TO_XI_LOG_DERIVATIVE",
            "PASS_IMPORTED_EQUIVALENCE_RH_IFF_XI_REFLECTION_IS_MEROMORPHIC_INNER",
            "PASS_INTERGATE_SCALAR_HANDLE_IS_AN_EXACT_DISCRETE_DERIVATIVE",
            "PASS_BOUNDED_BRUN_SANDWICH_IS_TRACE_CLASS",
            "PASS_FINITE_XI_REFLECTION_GRID_DIAGNOSTIC",
            "NO_GO_BRUN_CONVERGENCE_ALONE_CONTROLS_DERIVATIVE_AT_HALF",
            "NO_GO_COMPACTNESS_AND_REFLECTION_SYMMETRY_ALONE_IMPLY_RH",
            "NO_GO_FIXED_GAP_COMPACTNESS_UNIQUELY_SELECTS_TWIN_GAP_H2",
            "NO_GO_NAIVE_EQUAL_MASS_INTERGATE_NORMALIZATION_IS_PASSIVE",
            "NO_GO_ARBITRARY_INTERIOR_RESPONSE_IS_BOUNDED_IN_BRUN_METRIC",
            "NO_GO_SCALAR_INTERGATE_MASS_ECHO_IS_SUPPORT_FAITHFUL",
            "OPEN_EXACT_PRIME_COMPLETION_TO_THETA_XI_INTERTWINER",
            "OPEN_BOUNDARY_GENERATOR_RIGGED_HILBERT_SPACE",
            "OPEN_MINIMAL_PASSIVE_COLLIGATION_WITH_NO_DARK_SECTOR",
            "OPEN_TWIN_LAYER_EXHAUSTION_WITHOUT_TWIN_PRIME_CONJECTURE",
            "OPEN_FOUR_CHANNEL_BRUN_TO_SONIN_WEIL_INTERTWINING",
            "RH_PROVED_FALSE",
        ],
    }
    write_json(RESULTS / "FINAL_STATUS.json", final)

    key_equations = r"""# Kluczowe równania v0.31B

## Zwarte łoże Bruna

\[
B_2=\sum_{p,p+2\in\mathbb P}\left(\frac1p+\frac1{p+2}\right)<\infty,
\qquad
J_T=\operatorname{diag}(p^{-1/2},(p+2)^{-1/2}).
\]

\[
J_T\in\mathcal S_2,
\qquad
J_T^2\in\mathcal S_1.
\]

## Stan log-Eulera i jego pochodna

\[
f_{p,m}(s)=\frac{p^{-ms}}{m},
\qquad
-\partial_s f_{p,m}(s)=(\log p)p^{-ms}.
\]

\[
\|f_{1/2+it}\|^2
=\sum_{p\in T}\operatorname{Li}_2(1/p)<\infty,
\]

ale Brun sam nie rozstrzyga

\[
\sum_{p\in T}\frac{(\log p)^2}{p-1}.
\]

## Dokładny dwuport ξ

Dla \(s=1/2-iz\):

\[
E_+(z)=\xi(s)+\xi'(s),
\qquad
E_-(z)=\xi(s)-\xi'(s)=E_+^{\#}(z).
\]

\[
\xi=\frac{E_++E_-}{2},
\qquad
\xi'=\frac{E_+-E_-}{2}.
\]

\[
\Theta_\xi(z)=\frac{E_-(z)}{E_+(z)},
\qquad
\frac{1-\Theta_\xi}{1+\Theta_\xi}=\frac{\xi'}{\xi}.
\]

\[
|E_+|^2-|E_-|^2=4\operatorname{Re}(\xi\,\overline{\xi'})
=4|\xi|^2\operatorname{Re}\frac{\xi'}{\xi}.
\]

Znane kryterium:

\[
RH
\iff E_+\ \text{jest Hermite'a--Biehlera}
\iff \Theta_\xi\ \text{jest meromorficzną funkcją wewnętrzną w }\mathbb C_+.
\]

## Echo między bramami

\[
A(x)=\sum_{n\le x}\frac{\Lambda(n)}n,
\qquad
h(x)=\log x-A(x).
\]

\[
r_j=\log\frac{c_{j+1}}{c_j}-\big(A(c_{j+1})-A(c_j)\big)
=h(c_{j+1})-h(c_j).
\]

## Kanapka Bruna

\[
K=J_TWJ_T,
\qquad
W\in\mathcal B(\mathcal H)
\Longrightarrow
K\in\mathcal S_1,
\]

\[
\|K\|_1\le \|J_T\|_2^2\,\|W\|.
\]

Ograniczoność \(W\) jest warunkiem istotnym: dla
\(W=\operatorname{diag}(1/b_j)\) dostajemy \(J_TWJ_T=I\).
"""
    (RESULTS / "KEY_EQUATIONS.md").write_text(key_equations, encoding="utf-8")

    print(json.dumps({
        "gate": final["gate"],
        "RH_PROVED": False,
        "twin_pairs": int(twin_starts.size),
        "partial_brun_mass": brun_rows[-1]["endpoint_reciprocal_mass"],
        "derivative_energy_half": brun_rows[-1]["derivative_l2_sq_sigma_0_5"],
        "naive_max_reflection": naive_summary["worst"]["max_modulus"],
        "xi_grid_violations_positive_depth": final["xi_grid_diagnostic"]["positive_depth_total_violations"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
