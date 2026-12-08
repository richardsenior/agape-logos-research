"""MRK v0.26A: Genesis 3+1 arithmetic meta-kernel.

The generator intentionally does not import or embed the familiar numerical
values of the three target invariants.  It starts from identity, integer
composition, finite search and convergence rules.  Familiar constants are
used only by external tests as independent witnesses.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product, permutations
from pathlib import Path
from typing import Iterable, Sequence
import ast
import numpy as np


Array = np.ndarray


# ---------------------------------------------------------------------------
# Minimal numerical primitives built from identity/composition
# ---------------------------------------------------------------------------

def sqrt_newton(x: float, iterations: int = 40) -> float:
    if x < 0:
        raise ValueError("sqrt_newton expects x >= 0")
    if x == 0:
        return 0.0
    y = x if x >= 1 else 1.0
    for _ in range(iterations):
        y = (y + x / y) / 2
    return y


def exp_series(x: float, terms: int = 42) -> float:
    """Real exponential from local power series plus repeated squaring."""
    if x == 0:
        return 1.0
    scale = 0
    y = x
    while abs(y) > 0.25:
        y /= 2
        scale += 1
    total = 1.0
    term = 1.0
    for k in range(1, terms + 1):
        term *= y / k
        total += term
    for _ in range(scale):
        total *= total
    return total


def complex_exp_series(z: complex, terms: int = 48) -> complex:
    if z == 0:
        return 1.0 + 0.0j
    scale = 0
    y = complex(z)
    while abs(y) > 0.25:
        y /= 2
        scale += 1
    total = 1.0 + 0.0j
    term = 1.0 + 0.0j
    for k in range(1, terms + 1):
        term *= y / k
        total += term
    for _ in range(scale):
        total *= total
    return total


def log_from_multiplicative_relation(x: float, terms: int = 80) -> float:
    """Compile the additive scale homomorphism from multiplication.

    Repeated square roots bring x close to identity.  Around identity we use
    the odd atanh series: log(x)=2(z+z^3/3+...), z=(x-1)/(x+1).
    """
    if x <= 0:
        raise ValueError("log expects x > 0")
    if x == 1:
        return 0.0
    roots = 0
    y = float(x)
    while abs(y - 1.0) > 0.08:
        y = sqrt_newton(y)
        roots += 1
    z = (y - 1.0) / (y + 1.0)
    z2 = z * z
    power = z
    acc = 0.0
    denominator = 1
    for _ in range(terms):
        acc += power / denominator
        power *= z2
        denominator += 2
    return (2 ** roots) * 2.0 * acc


def matrix_exp_series(a: Array, terms: int = 44) -> Array:
    """Matrix exponential by scaling, power series and squaring."""
    a = np.asarray(a, dtype=float)
    norm = float(np.linalg.norm(a, ord=np.inf))
    scale = 0
    b = a.copy()
    while norm > 0.25:
        b /= 2
        norm /= 2
        scale += 1
    out = np.eye(a.shape[0], dtype=float)
    term = np.eye(a.shape[0], dtype=float)
    for k in range(1, terms + 1):
        term = (term @ b) / k
        out = out + term
    for _ in range(scale):
        out = out @ out
    return out


# ---------------------------------------------------------------------------
# Genesis 3+1: identity + flow + closure + projective memory
# ---------------------------------------------------------------------------

def emerge_e_compound(n: int) -> float:
    if n <= 0:
        raise ValueError("n must be positive")
    return (1.0 + 1.0 / n) ** n


def emerge_e_series(terms: int) -> float:
    if terms < 0:
        raise ValueError("terms must be nonnegative")
    total = 1.0
    factorial = 1
    for k in range(1, terms + 1):
        factorial *= k
        total += 1.0 / factorial
    return total


def matrix_order(a: Array, max_order: int = 32, tol: float = 1e-12) -> int | None:
    a = np.asarray(a, dtype=float)
    p = np.eye(a.shape[0])
    for k in range(1, max_order + 1):
        p = p @ a
        if np.linalg.norm(p - np.eye(a.shape[0])) < tol:
            return k
    return None


def search_minimal_orientation_generators() -> list[Array]:
    """Find the smallest integer orientation cycles with two independent axes.

    Search space is all 2x2 matrices over {-1,0,1}.  Required: orthogonal,
    determinant +1, finite orbit of length at least 3, and the first two orbit
    vectors of e1 are linearly independent.  This excludes identity and the
    half-turn while leaving the quarter-turn pair.
    """
    found: list[tuple[int, int, tuple[int, ...], Array]] = []
    eye = np.eye(2)
    e1 = np.array([1.0, 0.0])
    for entries in product((-1, 0, 1), repeat=4):
        a = np.array(entries, dtype=float).reshape(2, 2)
        if not np.allclose(a.T @ a, eye):
            continue
        if not np.isclose(np.linalg.det(a), 1.0):
            continue
        order = matrix_order(a)
        if order is None or order < 3:
            continue
        if abs(np.linalg.det(np.column_stack([e1, a @ e1]))) < 0.5:
            continue
        cost = int(np.count_nonzero(a))
        found.append((cost, order, tuple(int(v) for v in entries), a))
    if not found:
        raise RuntimeError("no orientation generator found")
    best_key = min((c, o) for c, o, _, _ in found)
    return [a.astype(int) for c, o, _, a in found if (c, o) == best_key]


def first_positive_matrix_return(generator: Array, scan_step: float = 0.04) -> float:
    """First positive return of exp(tJ) to identity, found without angle constants."""
    j = np.asarray(generator, dtype=float)
    previous_t = scan_step
    previous_u = matrix_exp_series(previous_t * j)
    previous_y = float(previous_u[1, 0])
    t = previous_t + scan_step
    while t <= 10.0:
        u = matrix_exp_series(t * j)
        y = float(u[1, 0])
        if previous_y * y <= 0.0:
            lo, hi = previous_t, t
            for _ in range(70):
                mid = (lo + hi) / 2
                ym = float(matrix_exp_series(mid * j)[1, 0])
                if previous_y * ym <= 0.0:
                    hi = mid
                else:
                    lo = mid
                    previous_y = ym
            root = (lo + hi) / 2
            ur = matrix_exp_series(root * j)
            if root > 0.5 and float(np.trace(ur)) > 0.0:
                return root
        previous_t, previous_y = t, y
        t += scan_step
    raise RuntimeError("return not found")


def emerge_pi_from_closure() -> tuple[float, Array, float]:
    generators = search_minimal_orientation_generators()
    generator = sorted(generators, key=lambda x: tuple(x.flatten()))[0]
    period = first_positive_matrix_return(generator)
    return period / 2.0, generator, period


def wallis_half_turn(terms: int) -> float:
    if terms <= 0:
        raise ValueError("terms must be positive")
    log_product = 0.0
    for k in range(1, terms + 1):
        q = 4.0 * k * k
        log_product += log_from_multiplicative_relation(q / (q - 1.0), terms=26)
    return 2.0 * exp_series(log_product)


def wallis_extrapolated(terms: int) -> float:
    a = wallis_half_turn(terms)
    b = wallis_half_turn(2 * terms)
    return 2.0 * b - a


def _primitive_nonnegative_matrix(a: Array, max_power: int = 8) -> bool:
    p = np.eye(a.shape[0], dtype=int)
    for _ in range(max_power):
        p = p @ a
        if np.all(p > 0):
            return True
    return False


def search_minimal_projective_memory() -> tuple[Array, float, list[Array]]:
    """Search the smallest binary primitive unimodular two-state memory."""
    candidates: list[tuple[int, float, tuple[int, ...], Array]] = []
    for entries in product((0, 1), repeat=4):
        a = np.array(entries, dtype=int).reshape(2, 2)
        det = round(float(np.linalg.det(a)))
        if abs(det) != 1:
            continue
        if not _primitive_nonnegative_matrix(a):
            continue
        eig = np.linalg.eigvals(a.astype(float))
        rho = float(max(abs(v) for v in eig))
        if rho <= 1.0 + 1e-12:
            continue
        cost = int(a.sum())
        candidates.append((cost, rho, tuple(entries), a))
    if not candidates:
        raise RuntimeError("no projective memory found")
    min_cost = min(c[0] for c in candidates)
    minimal = [c for c in candidates if c[0] == min_cost]
    min_rho = min(c[1] for c in minimal)
    class_mats = [c[3] for c in minimal if abs(c[1] - min_rho) < 1e-12]
    canonical = sorted(class_mats, key=lambda x: tuple(x.flatten()))[0]
    return canonical, min_rho, class_mats


def emerge_phi_ratio(steps: int = 36) -> float:
    a, b = 1, 1
    for _ in range(steps):
        a, b = b, a + b
    return b / a


@dataclass(frozen=True)
class GenesisCertificate:
    external_return_error: float
    distinct_internal_states: int
    winding_nonzero: bool

    @property
    def passes(self) -> bool:
        return (
            self.external_return_error < 1e-10
            and self.distinct_internal_states > 1
            and self.winding_nonzero
        )


def genesis_certificate(generator: Array) -> GenesisCertificate:
    order = matrix_order(generator)
    if order is None:
        raise ValueError("generator has no finite return in search range")
    orbit: list[tuple[float, ...]] = []
    state = np.array([1.0, 0.0])
    for _ in range(order):
        orbit.append(tuple(np.round(state, 12)))
        state = generator @ state
    external = np.linalg.matrix_power(generator, order)
    return GenesisCertificate(
        external_return_error=float(np.linalg.norm(external - np.eye(2))),
        distinct_internal_states=len(set(orbit)),
        winding_nonzero=order > 1,
    )


# ---------------------------------------------------------------------------
# Compile the v0.25 four-port cell instead of inserting it
# ---------------------------------------------------------------------------

def compile_four_ports(generator: Array) -> Array:
    e1 = np.array([1, 0], dtype=int)
    ports = []
    state = e1.copy()
    for _ in range(4):
        ports.append(state.copy())
        state = generator @ state
    return np.array(ports, dtype=int)


def binary_product_group() -> list[tuple[int, int]]:
    return [(a, b) for a in (0, 1) for b in (0, 1)]


def character_table_c2xc2() -> Array:
    group = binary_product_group()
    table = np.empty((4, 4), dtype=float)
    for i, character in enumerate(group):
        for j, element in enumerate(group):
            parity = (character[0] * element[0] + character[1] * element[1]) % 2
            table[i, j] = 1.0 if parity == 0 else -1.0
    return table / 2.0


def hilbert_admissible_local_motifs() -> list[tuple[tuple[int, int], ...]]:
    cells = tuple(binary_product_group())
    motifs = []
    for path in permutations(cells):
        if all(abs(path[i][0] - path[i + 1][0]) + abs(path[i][1] - path[i + 1][1]) == 1 for i in range(3)):
            motifs.append(path)
    return motifs


def scale_order_interchange(radix: int, n: int) -> dict[str, int]:
    if radix <= 1:
        raise ValueError("radix must exceed one")
    scale_after_fine_order = radix * (n + 1)
    coarse_order_after_scale = radix * n + radix
    naive_order_after_scale = radix * n + 1
    return {
        "scale_after_fine_order": scale_after_fine_order,
        "coarse_order_after_scale": coarse_order_after_scale,
        "naive_order_after_scale": naive_order_after_scale,
        "commuting_error": scale_after_fine_order - coarse_order_after_scale,
        "naive_residual": scale_after_fine_order - naive_order_after_scale,
    }


# ---------------------------------------------------------------------------
# Arithmetic compiler: order, structure, spectrum
# ---------------------------------------------------------------------------

def derive_naturals(limit: int) -> list[int]:
    if limit < 0:
        raise ValueError("limit must be nonnegative")
    out = [0]
    while out[-1] < limit:
        out.append(out[-1] + 1)
    return out


def derive_primes(limit: int) -> list[int]:
    if limit < 2:
        return []
    primes: list[int] = []
    for n in range(2, limit + 1):
        irreducible = True
        for p in primes:
            if p * p > n:
                break
            if n % p == 0:
                irreducible = False
                break
        if irreducible:
            primes.append(n)
    return primes


def valuation_vector(n: int, primes: Sequence[int] | None = None) -> dict[int, int]:
    if n <= 0:
        raise ValueError("n must be positive")
    if primes is None:
        primes = derive_primes(n)
    residual = n
    out: dict[int, int] = {}
    for p in primes:
        exponent = 0
        while residual % p == 0:
            residual //= p
            exponent += 1
        if exponent:
            out[p] = exponent
        if residual == 1:
            break
    if residual != 1:
        out[residual] = out.get(residual, 0) + 1
    return out


def reconstruct_from_valuations(v: dict[int, int]) -> int:
    n = 1
    for p, exponent in v.items():
        n *= p ** exponent
    return n


def finite_euler_fold(primes: Sequence[int], exponent_cap: int, s: float) -> dict[str, float | int]:
    local_product = 1.0
    for p in primes:
        local_product *= sum(exp_series(-s * j * log_from_multiplicative_relation(float(p))) for j in range(exponent_cap + 1))
    global_sum = 0.0
    generated: set[int] = set()
    for exponents in product(range(exponent_cap + 1), repeat=len(primes)):
        n = 1
        for p, exponent in zip(primes, exponents):
            n *= p ** exponent
        if n in generated:
            raise AssertionError("factor-address collision")
        generated.add(n)
        global_sum += exp_series(-s * log_from_multiplicative_relation(float(n)))
    return {
        "local_product": local_product,
        "global_sum": global_sum,
        "absolute_error": abs(local_product - global_sum),
        "states": len(generated),
    }


def mobius_from_divisibility(n: int) -> int:
    if n == 1:
        return 1
    factors = valuation_vector(n)
    if any(e > 1 for e in factors.values()):
        return 0
    return -1 if len(factors) % 2 else 1


def divisors(n: int) -> list[int]:
    return [d for d in range(1, n + 1) if n % d == 0]


def mobius_inversion_residual(limit: int) -> int:
    maximum = 0
    for n in range(1, limit + 1):
        total = sum(mobius_from_divisibility(d) for d in divisors(n))
        target = 1 if n == 1 else 0
        maximum = max(maximum, abs(total - target))
    return maximum


def multiplicative_character(n: int, frequency: float) -> complex:
    phase = -frequency * log_from_multiplicative_relation(float(n))
    return complex_exp_series(1j * phase)


def character_multiplicativity_error(limit: int, frequency: float) -> float:
    maximum = 0.0
    for a in range(1, limit + 1):
        for b in range(1, limit + 1):
            lhs = multiplicative_character(a * b, frequency)
            rhs = multiplicative_character(a, frequency) * multiplicative_character(b, frequency)
            maximum = max(maximum, abs(lhs - rhs))
    return maximum


def prime_power_events(limit: int) -> list[tuple[int, int, int, float]]:
    events: list[tuple[int, int, int, float]] = []
    for p in derive_primes(limit):
        value = p
        winding = 1
        while value <= limit:
            events.append((value, p, winding, log_from_multiplicative_relation(float(p))))
            value *= p
            winding += 1
    return sorted(events)


# ---------------------------------------------------------------------------
# Archimedean mirror / theta control: precursor, not RH proof
# ---------------------------------------------------------------------------

def theta(t: float, half_turn: float, cutoff: int = 28) -> float:
    if t <= 0:
        raise ValueError("t must be positive")
    total = 1.0
    for n in range(1, cutoff + 1):
        total += 2.0 * exp_series(-half_turn * n * n * t)
    return total


def theta_mirror_residual(half_turn: float, t_values: Iterable[float], cutoff: int = 28) -> float:
    residuals = []
    for t in t_values:
        lhs = theta(t, half_turn, cutoff)
        rhs = theta(1.0 / t, half_turn, cutoff) / sqrt_newton(t)
        residuals.append(abs(lhs - rhs) / (abs(lhs) + abs(rhs) + 1e-15))
    return float(max(residuals))


# ---------------------------------------------------------------------------
# Minimal noncommutative extension: search, do not label it physical
# ---------------------------------------------------------------------------

def signed_permutation_matrices(n: int) -> Iterable[Array]:
    for perm in permutations(range(n)):
        for signs in product((-1, 1), repeat=n):
            a = np.zeros((n, n), dtype=int)
            for row, col in enumerate(perm):
                a[row, col] = signs[row]
            yield a


def search_second_anticommuting_complex_structure() -> tuple[Array, Array]:
    j2 = search_minimal_orientation_generators()[0]
    a = np.kron(j2, np.eye(2, dtype=int))
    identity = np.eye(4, dtype=int)
    candidates = []
    for b in signed_permutation_matrices(4):
        if np.array_equal(b, a) or np.array_equal(b, -a):
            continue
        if not np.array_equal(b @ b, -identity):
            continue
        if not np.array_equal(a @ b, -(b @ a)):
            continue
        candidates.append(b)
    if not candidates:
        raise RuntimeError("no anticommuting complex structure found")
    b = sorted(candidates, key=lambda x: tuple(x.flatten()))[0]
    return a, b


def quaternion_skeleton_errors() -> dict[str, float]:
    a, b = search_second_anticommuting_complex_structure()
    identity = np.eye(4)
    return {
        "a_square": float(np.linalg.norm(a @ a + identity)),
        "b_square": float(np.linalg.norm(b @ b + identity)),
        "anticommutator": float(np.linalg.norm(a @ b + b @ a)),
        "product_square": float(np.linalg.norm((a @ b) @ (a @ b) + identity)),
    }


# ---------------------------------------------------------------------------
# Hardcoding audit
# ---------------------------------------------------------------------------

def numeric_literal_audit(source_path: str | Path) -> dict[str, object]:
    path = Path(source_path)
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    attribute_hits: list[str] = []
    suspicious_literals: list[float] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            qualified = f"{node.value.id}.{node.attr}"
            if qualified in {"math.pi", "math.e", "np.pi", "numpy.pi"}:
                attribute_hits.append(qualified)
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            value = abs(float(node.value))
            # broad windows around familiar values; false positives are listed,
            # not silently accepted.
            if 3.0 < value < 3.3 or 2.6 < value < 2.9 or 1.55 < value < 1.7:
                suspicious_literals.append(float(node.value))
    return {
        "banned_attribute_hits": sorted(set(attribute_hits)),
        "suspicious_float_literals": sorted(set(suspicious_literals)),
        "passes": not attribute_hits and not suspicious_literals,
    }


def compile_summary() -> dict[str, object]:
    half_turn, generator, period = emerge_pi_from_closure()
    memory, projective, memory_class = search_minimal_projective_memory()
    e_comp = emerge_e_compound(500_000)
    e_ser = emerge_e_series(20)
    wallis = wallis_extrapolated(25_000)
    ports = compile_four_ports(generator)
    motifs = hilbert_admissible_local_motifs()
    characters = character_table_c2xc2()
    genesis = genesis_certificate(generator)
    euler = finite_euler_fold(derive_primes(13), 3, 1.37)
    theta_t = (0.4, 0.6, 0.8, 1.25, 1.7, 2.5)
    theta_good = theta_mirror_residual(half_turn, theta_t)
    wrong = {
        "low": theta_mirror_residual(half_turn * 0.9, theta_t),
        "high": theta_mirror_residual(half_turn * 1.1, theta_t),
        "integer_three": theta_mirror_residual(3.0, theta_t),
        "projective": theta_mirror_residual(projective, theta_t),
    }
    return {
        "genesis_3plus1": {
            "identity": 1,
            "flow_invariant_e_compound": e_comp,
            "flow_invariant_e_series": e_ser,
            "closure_half_turn": half_turn,
            "closure_period": period,
            "closure_wallis_witness": wallis,
            "projective_memory": projective,
            "projective_ratio_witness": emerge_phi_ratio(),
            "orientation_generator": generator.tolist(),
            "projective_memory_generator": memory.tolist(),
            "projective_equivalence_class_size": len(memory_class),
            "genesis_certificate": {
                "external_return_error": genesis.external_return_error,
                "distinct_internal_states": genesis.distinct_internal_states,
                "winding_nonzero": genesis.winding_nonzero,
                "passes": genesis.passes,
            },
        },
        "compiled_cell": {
            "ports": ports.tolist(),
            "child_count": len(binary_product_group()),
            "character_orthogonality_error": float(np.linalg.norm(characters @ characters.T - np.eye(4))),
            "hilbert_local_motif_count": len(motifs),
            "scale_order": scale_order_interchange(4, 17),
        },
        "arithmetic": {
            "derived_primes_to_100": derive_primes(100),
            "euler_fold": euler,
            "mobius_residual_to_200": mobius_inversion_residual(200),
            "character_error": character_multiplicativity_error(18, 0.73),
            "prime_power_event_count_to_1000": len(prime_power_events(1000)),
        },
        "theta_mirror": {
            "derived_half_turn_residual": theta_good,
            "controls": wrong,
            "best_control": min(wrong.values()),
        },
        "noncommutative_skeleton": quaternion_skeleton_errors(),
    }
