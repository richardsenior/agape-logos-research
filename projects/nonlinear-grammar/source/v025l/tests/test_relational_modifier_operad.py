from __future__ import annotations

from fractions import Fraction

import pytest

from mrk_core.operadic_grammar import (
    GrammarRegistry,
    PolynomialLaw,
    compose_laws,
    operad_associativity_exact,
)


def laws():
    unary = PolynomialLaw.create(1, {(2,): Fraction(1, 2)})
    binary = PolynomialLaw.create(2, {(1, 1): Fraction(1, 3)})
    return unary, binary


def test_operad_composition_creates_expected_arity_and_degree():
    unary, binary = laws()
    composed = compose_laws(binary, 1, unary)
    assert composed.arity == 2
    assert composed.degree == 3
    assert composed.polynomial == {(1, 2): Fraction(1, 6)}


def test_operad_identity_left():
    unary, _ = laws()
    identity = PolynomialLaw.identity()
    assert compose_laws(identity, 0, unary).polynomial == unary.polynomial


def test_operad_identity_right():
    unary, _ = laws()
    identity = PolynomialLaw.identity()
    assert compose_laws(unary, 0, identity).polynomial == unary.polynomial


def test_operad_associativity_where_defined():
    unary, binary = laws()
    assert operad_associativity_exact(binary, binary, unary, 1, 1)


def test_operad_arity_law():
    unary, binary = laws()
    composed = compose_laws(binary, 0, binary)
    assert composed.arity == binary.arity + binary.arity - 1


def test_invalid_insertion_slot_is_refused():
    unary, binary = laws()
    with pytest.raises(ValueError):
        compose_laws(binary, 2, unary)


def test_registry_reuses_exact_composition_before_primitive_birth():
    unary, binary = laws()
    registry = GrammarRegistry()
    registry.register(unary, layer_index=1, scope_digest="u")
    registry.register(binary, layer_index=2, scope_digest="b")
    third = PolynomialLaw.create(2, {(1, 2): Fraction(1, 6)})
    stored = registry.register(third, layer_index=3, scope_digest="c")
    assert stored.expression.kind == "OPERAD_COMPOSED"
    assert len(registry.primitives) == 2
    assert len(registry.derived) == 1


def test_registry_births_new_primitive_when_closure_does_not_explain_residual():
    unary, binary = laws()
    registry = GrammarRegistry()
    registry.register(unary, layer_index=1, scope_digest="u")
    registry.register(binary, layer_index=2, scope_digest="b")
    new_law = PolynomialLaw.create(2, {(1, 2): Fraction(1, 5)})
    stored = registry.register(new_law, layer_index=3, scope_digest="n")
    assert stored.expression.kind == "PRIMITIVE_BORN"
    assert len(registry.primitives) == 3


def test_inverse_law_is_exact_subtraction():
    unary, _ = laws()
    inverse = unary.negate()
    value = Fraction(7, 5)
    assert unary.evaluate([value]) + inverse.evaluate([value]) == 0


def test_variable_permutation_preserves_extensional_law_under_relabeling():
    _, binary = laws()
    swapped = binary.permute_variables([1, 0])
    assert swapped.evaluate([Fraction(2), Fraction(5)]) == binary.evaluate([Fraction(5), Fraction(2)])


def test_main_campaign_reports_operad_contracts(operad_result):
    main = operad_result["main_operad_campaign"]
    assert main["operad_identity_left_exact"]
    assert main["operad_identity_right_exact"]
    assert main["operad_associativity_exact"]


def test_ordered_coordinate_updates_are_noncommutative(operad_result):
    assert operad_result["main_operad_campaign"]["ordered_layer_stack_noncommutative"]
