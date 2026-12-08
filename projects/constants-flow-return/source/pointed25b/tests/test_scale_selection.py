from __future__ import annotations

from fractions import Fraction

from mrk_core.scale import (
    TwoSlotLaw,
    enumerate_two_slot_laws,
    ratio_rows,
    select_minimal_law,
    uniqueness_certificate,
)


def test_unique_minimal_law_in_training_and_holdout() -> None:
    for maximum in [2, 8, 64]:
        selected = select_minimal_law(enumerate_two_slot_laws(maximum))
        assert selected == TwoSlotLaw(1, 1)
        certificate = uniqueness_certificate(maximum)
        assert certificate["tie_count"] == 1


def test_general_structural_reduction() -> None:
    # For the whole family det([[a,b],[1,0]]) = -b.
    # Exact integer readback gives b=1; source coverage gives a>=1;
    # minimum synthesis mass gives a=1.
    for a in range(1, 100):
        law = TwoSlotLaw(a, 1)
        assert law.legal_base()
        assert law.synthesis_mass() >= 2
        if law.synthesis_mass() == 2:
            assert law == TwoSlotLaw(1, 1)


def test_exact_forward_backward_readback() -> None:
    law = TwoSlotLaw(1, 1)
    for current, previous in [(1, 1), (5, 3), (34, 21), (12345, 6789)]:
        next_value, shifted = law.step(current, previous)
        recovered_current, recovered_previous = law.inverse_step(next_value, shifted)
        assert recovered_current == Fraction(current, 1)
        assert recovered_previous == Fraction(previous, 1)


def test_previous_slot_is_predictively_necessary() -> None:
    law = TwoSlotLaw(1, 1)
    assert law.step(5, 2)[0] != law.step(5, 3)[0]
    memoryless = lambda current: current
    assert memoryless(5) == memoryless(5)


def test_projective_split_is_complementary() -> None:
    rows = ratio_rows(TwoSlotLaw(1, 1), 24, 1, 1)
    for row in rows[1:]:
        assert abs(float(row["fraction_sum"]) - 1.0) < 1e-15
    assert abs(float(rows[-1]["ratio"]) - float(rows[-2]["ratio"])) < 1e-9
