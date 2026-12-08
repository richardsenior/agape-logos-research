from __future__ import annotations

from fractions import Fraction

from mrk_core.lift import CollapsedMultiplicityLaw, RankPreservingLift


def test_rank_preserving_family_is_unimodular_and_exact() -> None:
    for carry_rank in range(0, 9):
        law = RankPreservingLift(carry_rank)
        assert abs(law.determinant()) == 1
        assert law.full_lattice_readback()
        assert law.source_once()
        state = tuple(range(1, law.dimension + 1))
        assert law.inverse_step(law.step(state)) == state


def test_rank_one_recovers_previous_two_slot_law() -> None:
    law = RankPreservingLift(1)
    assert [[int(value) for value in row] for row in law.matrix()] == [[1, 1], [1, 0]]
    rows = law.ratio_rows(32)
    assert abs(float(rows[-1]["ratio"]) - float(rows[-2]["ratio"])) < 1e-12


def test_higher_rank_requires_expanded_state_not_coefficient_copy() -> None:
    for carry_rank in range(2, 7):
        expanded = RankPreservingLift(carry_rank)
        collapsed = CollapsedMultiplicityLaw(carry_rank)
        assert expanded.full_lattice_readback()
        assert not collapsed.full_lattice_readback()
        assert collapsed.injective()
        assert collapsed.congruence_tag_bits() > 0


def test_collapsed_law_is_exact_on_its_image() -> None:
    for multiplicity in range(1, 9):
        law = CollapsedMultiplicityLaw(multiplicity)
        for whole, carry in [(1, 1), (5, 3), (-2, 7)]:
            next_state = law.step(whole, carry)
            assert law.inverse_step(*next_state) == (Fraction(whole, 1), Fraction(carry, 1))
            assert law.integer_image_condition(int(next_state[0]), int(next_state[1]))
        assert law.image_density() == Fraction(1, multiplicity)


def test_collapsed_full_lattice_contract_selects_only_one() -> None:
    legal = [
        multiplicity
        for multiplicity in range(0, 32)
        if CollapsedMultiplicityLaw(multiplicity).full_lattice_readback()
    ]
    assert legal == [1]
