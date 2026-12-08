from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import factorial
from typing import Iterable, Sequence

from .exact import Matrix, as_matrix, determinant, to_serializable


@dataclass(frozen=True)
class RankPreservingLift:
    """One whole plus a FIFO basis of future-distinguishing relation-local carries."""

    carry_rank: int

    def __post_init__(self) -> None:
        if self.carry_rank < 0:
            raise ValueError("carry rank must be nonnegative")

    @property
    def dimension(self) -> int:
        return self.carry_rank + 1

    def matrix(self) -> Matrix:
        if self.carry_rank == 0:
            return as_matrix([[1]])
        size = self.dimension
        rows: list[list[int]] = [[1 for _ in range(size)]]
        for row in range(1, size):
            packed = [0 for _ in range(size)]
            packed[row - 1] = 1
            rows.append(packed)
        return as_matrix(rows)

    def determinant(self) -> int:
        return int(determinant(self.matrix()))

    def full_lattice_readback(self) -> bool:
        return abs(self.determinant()) == 1

    def source_once(self) -> bool:
        matrix = self.matrix()
        if self.carry_rank == 0:
            return matrix == as_matrix([[1]])
        return all(value == 1 for value in matrix[0]) and all(
            sum(abs(int(value)) for value in row) == 1 for row in matrix[1:]
        )

    def step(self, state: Sequence[int | Fraction]) -> tuple[Fraction, ...]:
        packed = tuple(value if isinstance(value, Fraction) else Fraction(int(value), 1) for value in state)
        if len(packed) != self.dimension:
            raise ValueError("state dimension mismatch")
        if self.carry_rank == 0:
            return packed
        next_whole = sum(packed, Fraction(0, 1))
        return (next_whole,) + packed[:-1]

    def inverse_step(self, next_state: Sequence[int | Fraction]) -> tuple[Fraction, ...]:
        packed = tuple(
            value if isinstance(value, Fraction) else Fraction(int(value), 1)
            for value in next_state
        )
        if len(packed) != self.dimension:
            raise ValueError("state dimension mismatch")
        if self.carry_rank == 0:
            return packed
        known = packed[1:]
        omitted = packed[0] - sum(known, Fraction(0, 1))
        return known + (omitted,)

    def iterate(self, state: Sequence[int | Fraction], steps: int) -> list[tuple[Fraction, ...]]:
        if steps < 0:
            raise ValueError("steps must be nonnegative")
        current = tuple(
            value if isinstance(value, Fraction) else Fraction(int(value), 1)
            for value in state
        )
        values = [current]
        for _ in range(int(steps)):
            current = self.step(current)
            values.append(current)
        return values

    def ratio_rows(self, depth: int) -> list[dict[str, object]]:
        seed = tuple(Fraction(1, 1) for _ in range(self.dimension))
        values = self.iterate(seed, depth)
        rows: list[dict[str, object]] = []
        for level, state in enumerate(values):
            ratio = None
            if level > 0 and values[level - 1][0] != 0:
                ratio = float(state[0] / values[level - 1][0])
            rows.append(
                {
                    "level": level,
                    "whole": int(state[0]) if state[0].denominator == 1 else str(state[0]),
                    "state": [int(value) if value.denominator == 1 else str(value) for value in state],
                    "ratio": ratio,
                }
            )
        return rows

    def characteristic_coefficients(self) -> tuple[int, ...]:
        if self.carry_rank == 0:
            return (1, -1)
        return (1,) + tuple(-1 for _ in range(self.dimension))

    def syntactic_source_once_routings(self) -> int:
        return factorial(self.dimension)

    def to_dict(self) -> dict[str, object]:
        return {
            "carry_rank": self.carry_rank,
            "dimension": self.dimension,
            "matrix": to_serializable(self.matrix()),
            "determinant": self.determinant(),
            "full_lattice_readback": self.full_lattice_readback(),
            "source_once": self.source_once(),
            "characteristic_coefficients": list(self.characteristic_coefficients()),
            "syntactic_source_once_routings": self.syntactic_source_once_routings(),
        }


@dataclass(frozen=True)
class CollapsedMultiplicityLaw:
    """Two-slot update with k indistinguishable copies of one aggregate carry."""

    multiplicity: int

    def __post_init__(self) -> None:
        if self.multiplicity < 0:
            raise ValueError("multiplicity must be nonnegative")

    def matrix(self) -> Matrix:
        return as_matrix([[1, self.multiplicity], [1, 0]])

    def determinant(self) -> int:
        return -self.multiplicity

    def injective(self) -> bool:
        return self.multiplicity > 0

    def full_lattice_readback(self) -> bool:
        return abs(self.determinant()) == 1

    def step(self, whole: int | Fraction, carry: int | Fraction) -> tuple[Fraction, Fraction]:
        left = whole if isinstance(whole, Fraction) else Fraction(int(whole), 1)
        right = carry if isinstance(carry, Fraction) else Fraction(int(carry), 1)
        return left + self.multiplicity * right, left

    def inverse_step(
        self,
        next_whole: int | Fraction,
        current_whole: int | Fraction,
    ) -> tuple[Fraction, Fraction]:
        if self.multiplicity == 0:
            raise ZeroDivisionError("collapsed law has no carry readback")
        left = next_whole if isinstance(next_whole, Fraction) else Fraction(int(next_whole), 1)
        current = current_whole if isinstance(current_whole, Fraction) else Fraction(int(current_whole), 1)
        carry = (left - current) / self.multiplicity
        return current, carry

    def integer_image_condition(self, next_whole: int, current_whole: int) -> bool:
        if self.multiplicity == 0:
            return next_whole == current_whole
        return (int(next_whole) - int(current_whole)) % self.multiplicity == 0

    def image_density(self) -> Fraction:
        if self.multiplicity == 0:
            return Fraction(0, 1)
        return Fraction(1, self.multiplicity)

    def congruence_tag_count(self) -> int:
        return max(1, self.multiplicity)

    def congruence_tag_bits(self) -> int:
        return max(0, (self.congruence_tag_count() - 1).bit_length())

    def iterate(self, whole: int, carry: int, steps: int) -> list[tuple[Fraction, Fraction]]:
        values: list[tuple[Fraction, Fraction]] = [(Fraction(whole, 1), Fraction(carry, 1))]
        left = Fraction(whole, 1)
        right = Fraction(carry, 1)
        for _ in range(int(steps)):
            left, right = self.step(left, right)
            values.append((left, right))
        return values

    def ratio_rows(self, depth: int) -> list[dict[str, object]]:
        values = self.iterate(1, 1, depth)
        rows: list[dict[str, object]] = []
        for level, (whole, carry) in enumerate(values):
            ratio = None if carry == 0 else float(whole / carry)
            rows.append(
                {
                    "level": level,
                    "whole": int(whole) if whole.denominator == 1 else str(whole),
                    "carry": int(carry) if carry.denominator == 1 else str(carry),
                    "ratio": ratio,
                }
            )
        return rows

    def characteristic_coefficients(self) -> tuple[int, int, int]:
        return 1, -1, -self.multiplicity

    def to_dict(self) -> dict[str, object]:
        return {
            "multiplicity": self.multiplicity,
            "matrix": to_serializable(self.matrix()),
            "determinant": self.determinant(),
            "injective": self.injective(),
            "full_lattice_readback": self.full_lattice_readback(),
            "image_density": str(self.image_density()),
            "congruence_tag_count": self.congruence_tag_count(),
            "congruence_tag_bits": self.congruence_tag_bits(),
            "characteristic_coefficients": list(self.characteristic_coefficients()),
        }


def rank_preserving_family(max_rank: int) -> list[RankPreservingLift]:
    return [RankPreservingLift(value) for value in range(int(max_rank) + 1)]


def collapsed_family(max_multiplicity: int) -> list[CollapsedMultiplicityLaw]:
    return [CollapsedMultiplicityLaw(value) for value in range(int(max_multiplicity) + 1)]
