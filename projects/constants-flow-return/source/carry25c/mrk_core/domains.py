from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Sequence

from .exact import (
    Matrix,
    Vector,
    as_matrix,
    as_vector,
    identity,
    inverse,
    matmul,
    matvec,
    matrix_power,
    shape,
    to_serializable,
    vstack,
)


@dataclass(frozen=True)
class RelationalDomain:
    """A relation-local residual state advanced once per complete return."""

    name: str
    transition: Matrix
    readout: Matrix
    meaning: str = ""

    def __post_init__(self) -> None:
        state_rows, state_cols = shape(self.transition)
        output_rows, output_cols = shape(self.readout)
        if state_rows == 0 or state_rows != state_cols:
            raise ValueError("transition must be a nonempty square matrix")
        if output_rows == 0 or output_cols != state_rows:
            raise ValueError("readout must be nonempty and match state width")

    @classmethod
    def from_dict(cls, value: dict[str, object]) -> "RelationalDomain":
        return cls(
            name=str(value["name"]),
            transition=as_matrix(value["transition"]),  # type: ignore[arg-type]
            readout=as_matrix(value["readout"]),  # type: ignore[arg-type]
            meaning=str(value.get("meaning", "")),
        )

    @property
    def raw_dimension(self) -> int:
        return shape(self.transition)[0]

    @property
    def output_dimension(self) -> int:
        return shape(self.readout)[0]

    def observability(self, horizon: int) -> Matrix:
        if horizon <= 0:
            return tuple()
        blocks: list[Matrix] = []
        for offset in range(int(horizon)):
            blocks.append(matmul(self.readout, matrix_power(self.transition, offset)))
        return vstack(blocks)

    def future(self, state: Sequence[int | Fraction], horizon: int) -> Vector:
        return matvec(self.observability(horizon), as_vector(state))

    def advance(self, state: Sequence[int | Fraction], steps: int = 1) -> Vector:
        return matvec(matrix_power(self.transition, int(steps)), as_vector(state))

    def rechart(self, chart: Matrix, chart_name: str) -> "RelationalDomain":
        chart_rows, chart_cols = shape(chart)
        if chart_rows != self.raw_dimension or chart_cols != self.raw_dimension:
            raise ValueError("chart dimension mismatch")
        chart_inverse = inverse(chart)
        transformed_transition = matmul(matmul(chart, self.transition), chart_inverse)
        transformed_readout = matmul(self.readout, chart_inverse)
        return RelationalDomain(
            name=f"{self.name}::{chart_name}",
            transition=transformed_transition,
            readout=transformed_readout,
            meaning=self.meaning,
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "meaning": self.meaning,
            "raw_dimension": self.raw_dimension,
            "output_dimension": self.output_dimension,
            "transition": to_serializable(self.transition),
            "readout": to_serializable(self.readout),
        }


def elementary_charts(dimension: int) -> list[tuple[str, Matrix]]:
    if dimension <= 0:
        raise ValueError("dimension must be positive")
    charts: list[tuple[str, Matrix]] = [("identity", identity(dimension))]
    if dimension == 1:
        charts.append(("orientation_flip", as_matrix([[-1]])))
        return charts

    reverse = [
        [1 if col == dimension - 1 - row else 0 for col in range(dimension)]
        for row in range(dimension)
    ]
    charts.append(("reverse", as_matrix(reverse)))

    shear = [list(row) for row in identity(dimension)]
    shear[0][1] += 1
    charts.append(("shear_01", as_matrix(shear)))

    cascade = [list(row) for row in identity(dimension)]
    for row in range(1, dimension):
        cascade[row][row - 1] += 1
    charts.append(("lower_cascade", as_matrix(cascade)))

    signed = [list(row) for row in identity(dimension)]
    signed[-1][-1] = Fraction(-1, 1)
    charts.append(("last_orientation_flip", as_matrix(signed)))
    return charts


def deterministic_states(dimension: int, radius: int, limit: int) -> tuple[Vector, ...]:
    if dimension <= 0 or radius < 0 or limit <= 0:
        raise ValueError("invalid state enumeration parameters")
    states: list[Vector] = []

    zero = tuple(Fraction(0, 1) for _ in range(dimension))
    states.append(zero)
    for index in range(dimension):
        positive = [Fraction(0, 1) for _ in range(dimension)]
        negative = [Fraction(0, 1) for _ in range(dimension)]
        positive[index] = Fraction(1, 1)
        negative[index] = Fraction(-1, 1)
        states.extend([tuple(positive), tuple(negative)])

    value_span = list(range(-radius, radius + 1))
    counter = 0
    total = len(value_span) ** dimension
    while len(states) < limit and counter < total:
        packed: list[int] = []
        remaining = counter
        for _ in range(dimension):
            packed.append(value_span[remaining % len(value_span)])
            remaining //= len(value_span)
        candidate = as_vector(packed)
        if candidate not in states:
            states.append(candidate)
        counter += 1
    return tuple(states[:limit])
