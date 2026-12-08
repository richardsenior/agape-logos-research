from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

from .exact import Vector, as_vector


def parse_fraction(value: int | str | Fraction) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    return Fraction(str(value))


@dataclass(frozen=True)
class Edge:
    name: str
    left: int
    right: int
    strength: Fraction

    @classmethod
    def from_dict(cls, raw: dict[str, object]) -> "Edge":
        return cls(
            name=str(raw["name"]),
            left=int(raw["left"]),
            right=int(raw["right"]),
            strength=parse_fraction(raw["strength"]),  # type: ignore[arg-type]
        )


def q_shear(state: Sequence[int | Fraction], ring_count: int, amount: Fraction) -> Vector:
    values = list(as_vector(state))
    for ring in range(int(ring_count)):
        values[2 * ring] += amount * values[2 * ring + 1]
    return tuple(values)


def p_shear(state: Sequence[int | Fraction], ring_count: int, amount: Fraction) -> Vector:
    values = list(as_vector(state))
    for ring in range(int(ring_count)):
        values[2 * ring + 1] += amount * values[2 * ring]
    return tuple(values)


def linear_edge_kick(state: Sequence[int | Fraction], edge: Edge, scale: Fraction) -> Vector:
    values = list(as_vector(state))
    delta = values[2 * edge.right] - values[2 * edge.left]
    impulse = edge.strength * scale * delta
    values[2 * edge.left + 1] += impulse
    values[2 * edge.right + 1] -= impulse
    return tuple(values)


def apply_all_edges(state: Sequence[int | Fraction], edges: Sequence[Edge], scale: Fraction) -> Vector:
    current = as_vector(state)
    for edge in edges:
        current = linear_edge_kick(current, edge, scale)
    return current


def quarter_return(
    state: Sequence[int | Fraction],
    ring_count: int,
    edges: Sequence[Edge],
    refinement: int,
) -> Vector:
    """Exact bare quarter-return built from three local shears.

    Each shear is divided into `refinement` source-once pieces. Relational
    kicks are distributed between the pieces. At zero coupling the three
    stages compose to the local orientation operator whose fourth power is
    identity.
    """

    pieces = int(refinement)
    if pieces <= 0:
        raise ValueError("refinement must be positive")
    current = as_vector(state)
    edge_scale = Fraction(1, 3 * pieces)
    stages = (("q", Fraction(-1, pieces)), ("p", Fraction(1, pieces)), ("q", Fraction(-1, pieces)))
    for kind, amount in stages:
        for _ in range(pieces):
            if kind == "q":
                current = q_shear(current, ring_count, amount)
            else:
                current = p_shear(current, ring_count, amount)
            current = apply_all_edges(current, edges, edge_scale)
    return current


def full_return(
    state: Sequence[int | Fraction],
    ring_count: int,
    edges: Sequence[Edge],
    refinement: int,
) -> Vector:
    current = as_vector(state)
    for _ in range(4):
        current = quarter_return(current, ring_count, edges, refinement)
    return current


def grouped_returns(
    state: Sequence[int | Fraction],
    ring_count: int,
    edges: Sequence[Edge],
    refinement: int,
    count: int,
) -> Vector:
    current = as_vector(state)
    for _ in range(int(count)):
        current = full_return(current, ring_count, edges, refinement)
    return current
