#!/usr/bin/env python3
"""Independent mathematical audit for v0.4.5-dev.

This file intentionally does not import relational_dimension_birth_atlas or the
parent implementation.  It checks the mathematical identities used by the
model from first principles.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Sequence

TAU = 2.0 * math.pi


def canonical_frequency(value: float) -> float:
    return abs((value + 0.5) % 1.0 - 0.5)


def frequency_distance(left: float, right: float) -> float:
    return abs(canonical_frequency(left) - canonical_frequency(right))


def dot(left: Sequence[float], right: Sequence[float]) -> float:
    return sum(a * b for a, b in zip(left, right))


def norm(vector: Sequence[float]) -> float:
    return math.sqrt(dot(vector, vector))


def relative_error(left: Sequence[float], right: Sequence[float]) -> float:
    return norm([a - b for a, b in zip(left, right)]) / max(norm(left), 1e-30)


def profile(ratio: float, phase: float, samples: int = 257) -> list[float]:
    return [
        math.sin(TAU * ratio * index / (samples - 1) + phase)
        for index in range(samples)
    ]


def rotation(frequency: float, steps: int = 1) -> tuple[tuple[float, float], tuple[float, float]]:
    angle = TAU * frequency * steps
    c, s = math.cos(angle), math.sin(angle)
    return ((c, -s), (s, c))


def matmul(
    left: tuple[tuple[float, float], tuple[float, float]],
    right: tuple[tuple[float, float], tuple[float, float]],
) -> tuple[tuple[float, float], tuple[float, float]]:
    return (
        (
            left[0][0] * right[0][0] + left[0][1] * right[1][0],
            left[0][0] * right[0][1] + left[0][1] * right[1][1],
        ),
        (
            left[1][0] * right[0][0] + left[1][1] * right[1][0],
            left[1][0] * right[0][1] + left[1][1] * right[1][1],
        ),
    )


def matrix_error(
    left: tuple[tuple[float, float], tuple[float, float]],
    right: tuple[tuple[float, float], tuple[float, float]],
) -> float:
    return math.sqrt(
        sum((left[i][j] - right[i][j]) ** 2 for i in range(2) for j in range(2))
    )


def bounded_lattice_distance(target: float, basis: Sequence[float], order: int = 4) -> tuple[float, tuple[int, ...]]:
    if not basis:
        return math.inf, tuple()
    best = (math.inf, tuple(0 for _ in basis))

    def visit(prefix: tuple[int, ...]) -> None:
        nonlocal best
        if len(prefix) == len(basis):
            if not any(prefix):
                return
            generated = sum(value * base for value, base in zip(prefix, basis))
            distance = frequency_distance(target, generated)
            complexity = sum(abs(value) for value in prefix)
            best_complexity = sum(abs(value) for value in best[1])
            if distance < best[0] - 1e-15 or (
                abs(distance - best[0]) <= 1e-15 and complexity < best_complexity
            ):
                best = (distance, prefix)
            return
        for value in range(-order, order + 1):
            visit(prefix + (value,))

    visit(tuple())
    return best


def run_audit() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, **evidence: Any) -> None:
        checks.append({"name": name, "pass": bool(passed), **evidence})

    # A one-phase waveform, including all of its integer harmonics, repeats
    # exactly after one base cycle.
    samples = 257
    one_phase_0 = [
        math.sin(TAU * u) + 0.25 * math.sin(3.0 * TAU * u) + 0.08 * math.sin(5.0 * TAU * u + 0.2)
        for u in [index / (samples - 1) for index in range(samples)]
    ]
    one_phase_1 = [
        math.sin(TAU * (u + 1.0))
        + 0.25 * math.sin(3.0 * TAU * (u + 1.0))
        + 0.08 * math.sin(5.0 * TAU * (u + 1.0) + 0.2)
        for u in [index / (samples - 1) for index in range(samples)]
    ]
    add(
        "integer_harmonics_repeat_without_vertical_dimension",
        relative_error(one_phase_0, one_phase_1) < 1e-13,
        relative_error=relative_error(one_phase_0, one_phase_1),
    )

    ratio = math.sqrt(2.0)
    vertical_frequency = canonical_frequency(ratio)
    expected = math.sqrt(2.0) - 1.0
    add(
        "sqrt2_cell_rotation_frequency",
        abs(vertical_frequency - expected) < 1e-15,
        observed=vertical_frequency,
        expected=expected,
    )

    # The family sin(2π r u + φ_i) lies exactly in a two-vector shape span.
    u_values = [index / (samples - 1) for index in range(samples)]
    shape_sin = [math.sin(TAU * ratio * u) for u in u_values]
    shape_cos = [math.cos(TAU * ratio * u) for u in u_values]
    maximum_span_error = 0.0
    for cell in range(12):
        phase = 0.3 + TAU * ratio * cell
        actual = [math.sin(TAU * ratio * u + phase) for u in u_values]
        reconstructed = [
            math.cos(phase) * s + math.sin(phase) * c
            for s, c in zip(shape_sin, shape_cos)
        ]
        maximum_span_error = max(maximum_span_error, relative_error(actual, reconstructed))
    add(
        "one_hidden_phase_generates_two_shape_faces",
        maximum_span_error < 1e-13,
        maximum_relative_error=maximum_span_error,
    )

    integer_ratio_error = relative_error(profile(3.0, 0.4), profile(3.0, 0.4 + TAU * 3.0))
    add(
        "integer_ratio_is_locked_to_base_cell",
        integer_ratio_error < 1e-13,
        relative_error=integer_ratio_error,
    )

    f1 = math.sqrt(2.0) - 1.0
    f2 = 2.0 - math.sqrt(3.0)
    harmonic_distance, harmonic_coefficients = bounded_lattice_distance(canonical_frequency(2.0 * f1), [f1])
    add(
        "second_harmonic_is_in_frequency_lattice",
        harmonic_distance < 1e-12 and harmonic_coefficients in {(-2,), (2,)},
        distance=harmonic_distance,
        coefficients=list(harmonic_coefficients),
    )

    independent_distance, independent_coefficients = bounded_lattice_distance(f2, [f1])
    add(
        "sqrt2_and_sqrt3_modules_are_independent_at_low_order",
        independent_distance > 0.01,
        distance=independent_distance,
        closest_coefficients=list(independent_coefficients),
    )

    mixed = canonical_frequency(f1 - f2)
    mixed_distance, mixed_coefficients = bounded_lattice_distance(mixed, [f1, f2])
    add(
        "difference_frequency_is_mixed_child",
        mixed_distance < 1e-12 and sum(abs(value) for value in mixed_coefficients) == 2,
        distance=mixed_distance,
        coefficients=list(mixed_coefficients),
    )

    r1 = rotation(f1)
    r2 = rotation(f1, 2)
    add(
        "rotation_cocycle",
        matrix_error(matmul(r1, r1), r2) < 1e-14,
        residual=matrix_error(matmul(r1, r1), r2),
    )

    rf2 = rotation(f2)
    add(
        "independent_torus_rotations_commute",
        matrix_error(matmul(r1, rf2), matmul(rf2, r1)) < 1e-14,
        commutator_residual=matrix_error(matmul(r1, rf2), matmul(rf2, r1)),
    )

    # A mixed child changes no intrinsic rank once both parents are present.
    parent_rank = 2
    child_rank_increment = 0 if mixed_distance < 1e-12 else 1
    add(
        "lattice_child_does_not_increase_intrinsic_rank",
        parent_rank + child_rank_increment == 2,
        parent_rank=parent_rank,
        child_rank_increment=child_rank_increment,
    )

    passed = sum(bool(check["pass"]) for check in checks)
    return {
        "schema": "rnql-relational-dimension-birth-independent-audit/v0.4.5-dev",
        "checks": checks,
        "passed": passed,
        "total": len(checks),
        "status": "PASS" if passed == len(checks) else "BLOCK",
        "claim_boundary": "MATHEMATICAL IDENTITIES ONLY — NO EMPIRICAL OR PHYSICAL CLAIM",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = run_audit()
    text = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(f"INDEPENDENT AUDIT: {report['status']} — {report['passed']}/{report['total']} checks")
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
