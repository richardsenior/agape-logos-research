"""Exact integer and rational helpers."""
from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Iterable, TypeAlias

Vector = tuple[int, ...]
MultiView = tuple[Vector, ...]
Coordinate = tuple[int, ...]


def linf(left: Vector, right: Vector) -> int:
    if len(left) != len(right):
        raise ValueError("vector width mismatch")
    return max((abs(a - b) for a, b in zip(left, right, strict=True)), default=0)


def multiview_linf(left: MultiView, right: MultiView) -> int:
    if len(left) != len(right):
        raise ValueError("view count mismatch")
    return max((linf(a, b) for a, b in zip(left, right, strict=True)), default=0)


def midpoint_box(values: tuple[Vector, ...]) -> Vector:
    if not values:
        raise ValueError("values must be non-empty")
    width = len(values[0])
    if any(len(value) != width for value in values):
        raise ValueError("vector width mismatch")
    output: list[int] = []
    for index in range(width):
        lo = min(value[index] for value in values)
        hi = max(value[index] for value in values)
        if (lo + hi) % 2:
            raise ValueError("box midpoint is not integral")
        output.append((lo + hi) // 2)
    return tuple(output)


def advance(coordinate: Coordinate, axis: int, lengths: tuple[int, ...], step: int = 1) -> Coordinate:
    values = list(coordinate)
    values[axis] = (values[axis] + step) % lengths[axis]
    return tuple(values)


def all_coordinates(lengths: tuple[int, ...]) -> tuple[Coordinate, ...]:
    return tuple(product(*(range(length) for length in lengths)))


def dot_fraction(coefficients: tuple[Fraction, ...], row: Iterable[int]) -> Fraction:
    return sum((coefficient * value for coefficient, value in zip(coefficients, row, strict=True)), Fraction(0))


def rref_solve(rows: tuple[tuple[int, ...], ...], values: tuple[int, ...]) -> tuple[str, int, tuple[Fraction, ...]]:
    """Solve A x=b exactly. Return status, rank, one solution if unique."""
    if not rows or len(rows) != len(values):
        raise ValueError("non-empty aligned rows required")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("row width mismatch")
    matrix = [[Fraction(value) for value in row] + [Fraction(rhs)] for row, rhs in zip(rows, values, strict=True)]
    pivot_columns: list[int] = []
    pivot_row = 0
    for column in range(width):
        candidate = next((r for r in range(pivot_row, len(matrix)) if matrix[r][column]), None)
        if candidate is None:
            continue
        matrix[pivot_row], matrix[candidate] = matrix[candidate], matrix[pivot_row]
        pivot = matrix[pivot_row][column]
        matrix[pivot_row] = [value / pivot for value in matrix[pivot_row]]
        for r in range(len(matrix)):
            if r == pivot_row:
                continue
            factor = matrix[r][column]
            if factor:
                matrix[r] = [a - factor * b for a, b in zip(matrix[r], matrix[pivot_row], strict=True)]
        pivot_columns.append(column)
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    for row in matrix:
        if all(value == 0 for value in row[:width]) and row[width] != 0:
            return "BLOCK", len(pivot_columns), ()
    if len(pivot_columns) != width:
        return "ROUTE", len(pivot_columns), ()
    solution = [Fraction(0) for _ in range(width)]
    for r, column in enumerate(pivot_columns):
        solution[column] = matrix[r][width]
    return "PASS", len(pivot_columns), tuple(solution)


def signed_turn(previous: int, current: int, modulus: int = 8) -> int:
    raw = (current - previous) % modulus
    if raw > modulus // 2:
        raw -= modulus
    if raw == -modulus // 2:
        raw = modulus // 2
    return raw


def canonical_cycle_word(word: tuple[int, ...]) -> tuple[int, ...]:
    if not word:
        raise ValueError("cycle word must be non-empty")
    rotations = tuple(word[index:] + word[:index] for index in range(len(word)))
    return min(rotations)


def fraction_midpoint(left: Fraction, right: Fraction) -> Fraction:
    return (left + right) / 2


__all__ = [
    "Coordinate", "MultiView", "Vector", "advance", "all_coordinates",
    "canonical_cycle_word", "dot_fraction", "fraction_midpoint", "linf",
    "midpoint_box", "multiview_linf", "rref_solve", "signed_turn",
]
