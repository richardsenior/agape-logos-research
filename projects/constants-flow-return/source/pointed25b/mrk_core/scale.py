from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import Iterable


@dataclass(frozen=True)
class TwoSlotLaw:
    """Causal two-slot update: (next,current) = [[a,b],[1,0]](current,previous)."""

    a: int
    b: int

    def matrix(self) -> tuple[tuple[int, int], tuple[int, int]]:
        return ((int(self.a), int(self.b)), (1, 0))

    def determinant(self) -> int:
        return -int(self.b)

    def atomic(self) -> bool:
        return isinstance(self.a, int) and isinstance(self.b, int) and self.a >= 0 and self.b >= 0

    def covers_sources(self) -> bool:
        return self.a >= 1 and self.b >= 1

    def exact_integer_readback(self) -> bool:
        return abs(self.determinant()) == 1

    def strict_growth_from_unit_seed(self) -> bool:
        next_value, _ = self.step(1, 1)
        return next_value > 1

    def legal_base(self) -> bool:
        return (
            self.atomic()
            and self.covers_sources()
            and self.exact_integer_readback()
            and self.strict_growth_from_unit_seed()
        )

    def synthesis_mass(self) -> int:
        return int(self.a + self.b)

    def excess_copies(self) -> int:
        if not self.covers_sources():
            return 10**9
        return int((self.a - 1) + (self.b - 1))

    def description_bits(self) -> int:
        return max(1, int(self.a).bit_length()) + max(1, int(self.b).bit_length())

    def selection_key(self) -> tuple[int, int, int, int, int, int]:
        return (
            0 if self.legal_base() else 1,
            self.excess_copies(),
            self.synthesis_mass(),
            self.description_bits(),
            self.a,
            self.b,
        )

    def step(self, current: int, previous: int) -> tuple[int, int]:
        return (self.a * int(current) + self.b * int(previous), int(current))

    def inverse_step(self, next_value: int, current_value: int) -> tuple[Fraction, Fraction]:
        if self.b == 0:
            raise ZeroDivisionError("law has no exact previous-slot readback")
        previous = Fraction(int(next_value) - self.a * int(current_value), self.b)
        return Fraction(int(current_value), 1), previous

    def iterate(self, current: int, previous: int, steps: int) -> list[tuple[int, int]]:
        if steps < 0:
            raise ValueError("steps must be nonnegative")
        states = [(int(current), int(previous))]
        left, right = int(current), int(previous)
        for _ in range(int(steps)):
            left, right = self.step(left, right)
            states.append((left, right))
        return states

    def to_dict(self) -> dict[str, object]:
        value = asdict(self)
        value.update(
            {
                "matrix": [list(row) for row in self.matrix()],
                "determinant": self.determinant(),
                "atomic": self.atomic(),
                "covers_sources": self.covers_sources(),
                "exact_integer_readback": self.exact_integer_readback(),
                "strict_growth": self.strict_growth_from_unit_seed(),
                "legal_base": self.legal_base(),
                "synthesis_mass": self.synthesis_mass(),
                "excess_copies": self.excess_copies(),
                "description_bits": self.description_bits(),
                "selection_key": list(self.selection_key()),
            }
        )
        return value


def enumerate_two_slot_laws(max_coefficient: int) -> list[TwoSlotLaw]:
    if max_coefficient < 0:
        raise ValueError("max_coefficient must be nonnegative")
    return [
        TwoSlotLaw(a, b)
        for a in range(max_coefficient + 1)
        for b in range(max_coefficient + 1)
    ]


def select_minimal_law(candidates: Iterable[TwoSlotLaw]) -> TwoSlotLaw:
    candidates = list(candidates)
    legal = [item for item in candidates if item.legal_base()]
    if not legal:
        raise ValueError("no legal two-slot law")
    return min(legal, key=lambda item: item.selection_key())


def uniqueness_certificate(max_coefficient: int) -> dict[str, object]:
    candidates = enumerate_two_slot_laws(max_coefficient)
    selected = select_minimal_law(candidates)
    legal = sorted((item for item in candidates if item.legal_base()), key=lambda item: item.selection_key())
    ties = [item for item in legal if item.selection_key() == selected.selection_key()]
    return {
        "search_max_coefficient": int(max_coefficient),
        "candidate_count": len(candidates),
        "legal_count": len(legal),
        "selected": selected.to_dict(),
        "tie_count": len(ties),
        "general_argument": {
            "source_coverage_implies": "a>=1 and b>=1",
            "integer_readback_implies": "b=1 because det=-b",
            "minimum_synthesis_mass_implies": "a=1",
            "unique_law": [[1, 1], [1, 0]],
        },
    }


def ratio_rows(law: TwoSlotLaw, depth: int, current: int = 1, previous: int = 1) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    states = law.iterate(current, previous, depth)
    for level, (left, right) in enumerate(states):
        ratio = None if right == 0 else float(Fraction(left, right))
        preserved = None if left == 0 else float(Fraction(right, left))
        residual = None if left == 0 else float(Fraction(left - right, left))
        rows.append(
            {
                "level": level,
                "current": left,
                "previous": right,
                "ratio": ratio,
                "preserved_fraction": preserved,
                "residual_fraction": residual,
                "fraction_sum": None if preserved is None else preserved + residual,
            }
        )
    return rows
