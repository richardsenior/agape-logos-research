from __future__ import annotations

import random

from src.core import compose_permutations, evaluate_world, permutation_power
from src.generation import make_unstable_loop_world, make_world


def test_target_relation_and_loop_are_recovered_from_streams() -> None:
    world, _ = make_world("T", random.Random(1), cocycle_kind="long")
    result = evaluate_world(world)
    assert result["relational_bed"]["verdict"] == "STABLE_RELATIONAL_BED"
    assert (result["geometry"]["d"], result["geometry"]["q"]) == (3, 4)
    assert result["loop"]["verdict"] == "SELF_DECOMPOSED_DUAL_HELIX_LOOP"
    h = result["loop"]["mapping"]
    k = permutation_power(h, 3)
    r = permutation_power(h, 4)
    assert compose_permutations(k, r) == h
    assert compose_permutations(r, k) == h


def test_holonomy_classes() -> None:
    expected = {
        "gauge": "RETURN_GAUGE",
        "zero": "RETURN_ZERO",
        "long": "HOLONOMY_EXTEND_Z2",
        "short": "HOLONOMY_EXTEND_Z2",
        "memorize": "MEMORIZATION_REJECTED",
        "unstable": "NO_STABLE_COCYCLE",
        "no_data": "NO_FIBER_DATA",
    }
    for i, (kind, verdict) in enumerate(expected.items()):
        world, _ = make_world(kind, random.Random(10 + i), cocycle_kind=kind)
        assert evaluate_world(world)["overall_verdict"] == verdict


def test_other_factorisations_are_not_target_code() -> None:
    for i, (d, q) in enumerate([(2, 8), (6, 2), (4, 3)]):
        world, _ = make_world(
            f"O{i}", random.Random(30 + i), d=d, q=q,
            loop_kind="none", loop_session_count=0, cocycle_kind="none",
        )
        result = evaluate_world(world)
        assert result["overall_verdict"] == "OTHER_FACTORISED_CODE"
        assert (result["geometry"]["d"], result["geometry"]["q"]) == (d, q)


def test_nonproduct_controls_are_rejected() -> None:
    for i, kind in enumerate(["rewired", "random_regular"]):
        world, _ = make_world(
            kind, random.Random(40 + i), graph_kind=kind,
            loop_kind="none", loop_session_count=0, cocycle_kind="none",
        )
        assert evaluate_world(world)["overall_verdict"] == "STABLE_NONCODE_RELATION"


def test_insufficient_bed_does_not_create_code() -> None:
    world, _ = make_world(
        "LOW", random.Random(50), local_session_count=2, local_length=450,
        cocycle_kind="long",
    )
    result = evaluate_world(world)
    assert result["overall_verdict"] == "INSUFFICIENT_RELATIONAL_BED"
    assert not result["relational_bed"]["sealed"]


def test_unstable_loop_is_not_promoted() -> None:
    world, _ = make_unstable_loop_world("U", random.Random(60))
    assert evaluate_world(world)["overall_verdict"] == "NO_STABLE_LOOP"


def test_order12_is_discovered_without_candidate_library() -> None:
    world, _ = make_world("C4", random.Random(70), loop_kind="order12", cocycle_kind="gauge")
    result = evaluate_world(world)
    assert result["overall_verdict"] == "TRANSFORM_EXTEND_C4"
    assert result["loop"]["self_decomposition"]["P_equals_H9"]
    assert result["loop"]["self_decomposition"]["R_equals_H4"]


def test_state_and_transition_noise_are_tolerated() -> None:
    world, _ = make_world(
        "N", random.Random(80), cocycle_kind="long",
        state_observation_noise=0.05,
        local_jump_probability=0.12,
        fiber_noise=0.05,
    )
    assert evaluate_world(world)["overall_verdict"] == "HOLONOMY_EXTEND_Z2"
