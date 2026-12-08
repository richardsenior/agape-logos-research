from __future__ import annotations

from mrk_core.bridge import exact_refinement_bridge
from mrk_core.memory import MemoryKind, PointedMemory
from mrk_core.scale import TwoSlotLaw


def test_three_memory_routing_and_role_migration() -> None:
    state = PointedMemory("A")
    state = state.route(MemoryKind.OWN, "a")
    state = state.route(MemoryKind.REL, "ab")
    state = state.route(MemoryKind.SHARED, "world")
    state = state.route(MemoryKind.UNKNOWN, "x")
    lifted = state.lift_relation_to_center("C")
    assert lifted.shared == ("world",)
    assert lifted.own == ("ab",)
    assert lifted.relational == tuple()
    assert lifted.unknown == ("x",)


def test_exact_common_refinement_bridge() -> None:
    law = TwoSlotLaw(1, 1)
    for width in [1, 2, 5, 13, 31]:
        first = list(range(1, width + 1))
        second = list(reversed(first))
        result = exact_refinement_bridge(law, first, second)
        assert result.residual == 0
        assert result.coarse == result.projected_fine
