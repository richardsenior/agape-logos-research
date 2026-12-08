from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

from .exact import Matrix, as_matrix, determinant, to_serializable


@dataclass(frozen=True)
class ModuleLift:
    """One whole plus a source-once FIFO basis of oriented carry objects."""

    module_rank: int

    def __post_init__(self) -> None:
        if self.module_rank < 0:
            raise ValueError("module_rank must be nonnegative")

    @property
    def dimension(self) -> int:
        return self.module_rank + 1

    def matrix(self) -> Matrix:
        if self.module_rank == 0:
            return as_matrix([[1]])
        rows: list[list[int]] = [[1 for _ in range(self.dimension)]]
        for row_index in range(1, self.dimension):
            row = [0 for _ in range(self.dimension)]
            row[row_index - 1] = 1
            rows.append(row)
        return as_matrix(rows)

    def determinant(self) -> int:
        return int(determinant(self.matrix()))

    def step(self, state: Sequence[int | Fraction]) -> tuple[Fraction, ...]:
        values = tuple(
            value if isinstance(value, Fraction) else Fraction(int(value), 1)
            for value in state
        )
        if len(values) != self.dimension:
            raise ValueError("state dimension mismatch")
        if self.module_rank == 0:
            return values
        return (sum(values, Fraction(0, 1)),) + values[:-1]

    def iterate_ratios(self, depth: int) -> list[dict[str, object]]:
        state = tuple(Fraction(1, 1) for _ in range(self.dimension))
        rows: list[dict[str, object]] = []
        previous_whole: Fraction | None = None
        for level in range(int(depth) + 1):
            ratio = None if previous_whole in {None, Fraction(0, 1)} else float(state[0] / previous_whole)
            rows.append(
                {
                    "level": level,
                    "whole": int(state[0]) if state[0].denominator == 1 else str(state[0]),
                    "ratio": ratio,
                }
            )
            previous_whole = state[0]
            state = self.step(state)
        return rows

    def to_dict(self) -> dict[str, object]:
        ratios = self.iterate_ratios(64)
        return {
            "module_rank": self.module_rank,
            "dimension": self.dimension,
            "matrix": to_serializable(self.matrix()),
            "determinant": self.determinant(),
            "full_lattice_readback": abs(self.determinant()) == 1,
            "final_ratio": ratios[-1]["ratio"],
            "ratio_rows": ratios,
        }
