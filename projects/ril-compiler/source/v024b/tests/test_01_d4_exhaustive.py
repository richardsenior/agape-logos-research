from __future__ import annotations

from itertools import product

import pytest

from src.bisimulation import exact_blind_bisimulation, minimize_machine
from src.formal_challenges import d4_elements, d4_label, d4_mul

ELEMENTS = d4_elements()


@pytest.mark.parametrize("left,middle,right", list(product(ELEMENTS, repeat=3)))
def test_d4_associativity_exhaustive(left, middle, right):
    assert d4_mul(d4_mul(left, middle), right) == d4_mul(left, d4_mul(middle, right))


@pytest.mark.parametrize("value", ELEMENTS)
def test_d4_identity(value):
    identity = (0, 0)
    assert d4_mul(identity, value) == value
    assert d4_mul(value, identity) == value


@pytest.mark.parametrize("value", ELEMENTS)
def test_d4_inverse_exists(value):
    identity = (0, 0)
    inverses = [candidate for candidate in ELEMENTS if d4_mul(value, candidate) == identity and d4_mul(candidate, value) == identity]
    assert len(inverses) == 1


@pytest.mark.parametrize("value", ELEMENTS)
def test_d4_labels_unique(value):
    assert [d4_label(item) for item in ELEMENTS].count(d4_label(value)) == 1


@pytest.mark.parametrize("state,action,generator", [
    (state, "ROTATE", (1, 0)) for state in ELEMENTS
] + [
    (state, "REFLECT", (0, 1)) for state in ELEMENTS
])
def test_reference_transition_matches_group_product(compiled, state, action, generator):
    machine = compiled["formal_reference_d4"]["machine"]
    assert machine["transitions"][action][d4_label(state)] == d4_label(d4_mul(state, generator))


def test_reference_machine_is_minimal(compiled):
    minimized = minimize_machine(compiled["formal_reference_d4"])
    assert minimized["minimal_class_count"] == 8
    assert minimized["unresolved_pair_count"] == 0
    assert minimized["congruence_violation_count"] == 0


def test_opaque_exact_is_bisimilar_without_disclosing_key(compiled):
    result = exact_blind_bisimulation(compiled["formal_reference_d4"], compiled["formal_opaque_exact"], disclose_mapping=False)
    assert result["pass"] is True
    assert result["classification"] == "EXACT_ROOTED_BLIND_BISIMULATION"
    assert result["relation_size"] == 8
    assert "state_map" not in result
    assert "action_map" not in result


def test_single_edge_near_miss_is_rejected(compiled):
    result = exact_blind_bisimulation(compiled["formal_reference_d4"], compiled["formal_opaque_near_miss"], disclose_mapping=False)
    assert result["pass"] is False
    assert result["classification"] == "NO_ROOTED_BISIMULATION"
    assert result["source_minimal_classes"] == 8
    assert result["target_minimal_classes"] == 8
