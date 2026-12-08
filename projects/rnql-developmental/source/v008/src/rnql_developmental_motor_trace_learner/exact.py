"""Small exact helpers.  The normative learner uses integers only."""
from __future__ import annotations

from math import gcd
from typing import Iterable, Sequence, TypeVar

T = TypeVar("T")


def flatten_views(views: tuple[tuple[int, ...], ...]) -> tuple[int, ...]:
    return tuple(value for view in views for value in view)


def linf(left: Sequence[int], right: Sequence[int]) -> int:
    if len(left) != len(right):
        raise ValueError("vectors must have equal width")
    return max((abs(a - b) for a, b in zip(left, right, strict=True)), default=0)


def multiview_linf(
    left: tuple[tuple[int, ...], ...],
    right: tuple[tuple[int, ...], ...],
) -> int:
    return linf(flatten_views(left), flatten_views(right))


def primitive_direction(delta: tuple[int, ...]) -> tuple[int, ...]:
    if not delta or all(value == 0 for value in delta):
        raise ValueError("direction must be non-zero")
    divisor = 0
    for value in delta:
        divisor = gcd(divisor, abs(value))
    return tuple(value // divisor for value in delta)


def run_compress(values: Iterable[T]) -> tuple[T, ...]:
    output: list[T] = []
    for value in values:
        if not output or output[-1] != value:
            output.append(value)
    return tuple(output)


def canonical_jsonable(value: object) -> object:
    if isinstance(value, dict):
        return {str(key): canonical_jsonable(item) for key, item in sorted(value.items(), key=lambda kv: str(kv[0]))}
    if isinstance(value, (tuple, list)):
        return [canonical_jsonable(item) for item in value]
    if isinstance(value, set):
        return [canonical_jsonable(item) for item in sorted(value, key=repr)]
    return value


__all__ = [
    "canonical_jsonable",
    "flatten_views",
    "linf",
    "multiview_linf",
    "primitive_direction",
    "run_compress",
]
