from __future__ import annotations

from fractions import Fraction

from mrk_core.primitives import full_return, quarter_return


def _seed(rings: int) -> tuple[Fraction, ...]:
    return tuple(Fraction(index + 1, 1) for index in range(2 * rings))


def test_bare_quarter_has_order_four_at_every_refinement() -> None:
    for refinement in (1, 2, 4, 8):
        state = _seed(3)
        current = state
        for _ in range(4):
            current = quarter_return(current, 3, tuple(), refinement)
        assert current == state
        assert full_return(state, 3, tuple(), refinement) == state
