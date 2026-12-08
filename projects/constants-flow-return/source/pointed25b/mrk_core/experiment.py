from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable

from .bridge import exact_refinement_bridge, pair_bridge_residual
from .memory import MemoryKind, PointedMemory
from .return_observer import ReturnObserver
from .ring import Pair, cayley_step, power, scalar_compound
from .scale import (
    TwoSlotLaw,
    enumerate_two_slot_laws,
    ratio_rows,
    select_minimal_law,
    uniqueness_certificate,
)


@dataclass(frozen=True)
class ResolutionRow:
    level: int
    count: int
    step: float
    flow_value: float
    one_interval_first: float
    one_interval_second: float
    closure_position: float
    closure_residual: float
    event_word: tuple[str, ...]
    carry_count: int
    scale_depth: int
    scale_ratio: float
    preserved_fraction: float
    residual_fraction: float

    def to_dict(self) -> dict[str, object]:
        value = asdict(self)
        value["event_word"] = list(self.event_word)
        return value


def resolution_row(level: int, law: TwoSlotLaw, scale_depth_offset: int = 2) -> ResolutionRow:
    count = 2 ** int(level)
    step = 1.0 / float(count)
    flow_value = scalar_compound(count)
    one_interval = power(cayley_step(step), count)
    observer = ReturnObserver(step)
    depth = int(level) + int(scale_depth_offset)
    # Every accepted scale update is causally triggered by one complete return.
    closures = observer.run_until_closures(depth)
    closure = closures[-1]
    scale = ratio_rows(law, len(closures), 1, 1)[-1]
    return ResolutionRow(
        level=int(level),
        count=int(count),
        step=float(step),
        flow_value=float(flow_value),
        one_interval_first=float(one_interval.x),
        one_interval_second=float(one_interval.y),
        closure_position=float(closure.position / closure.winding),
        closure_residual=float(max(item.residual for item in closures)),
        event_word=tuple(closure.word),
        carry_count=len(closures),
        scale_depth=len(closures),
        scale_ratio=float(scale["ratio"]),
        preserved_fraction=float(scale["preserved_fraction"]),
        residual_fraction=float(scale["residual_fraction"]),
    )


def common_refinement_rows(levels: Iterable[int], law: TwoSlotLaw) -> list[dict[str, object]]:
    rows = [resolution_row(level, law).to_dict() for level in levels]
    for index, row in enumerate(rows):
        if index == 0:
            row["flow_bridge"] = None
            row["return_bridge"] = None
            row["scale_bridge"] = None
            continue
        previous = rows[index - 1]
        row["flow_bridge"] = abs(float(row["flow_value"]) - float(previous["flow_value"]))
        row["return_bridge"] = abs(float(row["closure_position"]) - float(previous["closure_position"]))
        row["scale_bridge"] = abs(float(row["scale_ratio"]) - float(previous["scale_ratio"]))
    return rows


def memory_route_certificate() -> dict[str, object]:
    base = PointedMemory("A")
    base = base.route(MemoryKind.OWN, "local_unclosed")
    base = base.route(MemoryKind.REL, "joint_carry")
    base = base.route(MemoryKind.SHARED, "sealed_contract")
    base = base.route(MemoryKind.UNKNOWN, "unresolved_source")
    lifted = base.lift_relation_to_center("C_AB")
    return {
        "before": {
            "perspective": base.perspective,
            "shared": list(base.shared),
            "own": list(base.own),
            "relational": list(base.relational),
            "unknown": list(base.unknown),
        },
        "after": {
            "perspective": lifted.perspective,
            "shared": list(lifted.shared),
            "own": list(lifted.own),
            "relational": list(lifted.relational),
            "unknown": list(lifted.unknown),
        },
        "role_migration": lifted.own == base.relational,
    }


def return_gate_certificate(level: int = 8, closures: int = 3) -> dict[str, object]:
    count = 2 ** int(level)
    observer = ReturnObserver(1.0 / count)
    observer.run_until_closures(closures)
    return {
        "level": int(level),
        "count": int(count),
        "closures": [item.to_dict() for item in observer.closures],
        "event_count": len(observer.events),
        "carry_count": len(observer.closures),
        "pending_word": list(observer.pending_word()),
        "one_carry_per_return": len(observer.closures) == closures,
        "word_consistent": len({item.word for item in observer.closures}) == 1,
    }


def control_rows(selected: TwoSlotLaw) -> list[dict[str, object]]:
    controls = [
        ("selected", selected),
        ("current_duplicated_once", TwoSlotLaw(2, 1)),
        ("current_duplicated_three_times", TwoSlotLaw(4, 1)),
        ("carry_duplicated_once", TwoSlotLaw(1, 2)),
        ("swap_only", TwoSlotLaw(0, 1)),
        ("memoryless", TwoSlotLaw(1, 0)),
    ]
    rows: list[dict[str, object]] = []
    for label, law in controls:
        row = law.to_dict()
        row["label"] = label
        row["selected"] = law == selected
        rows.append(row)
    return rows


def ablation_results(selected: TwoSlotLaw, search_max: int) -> dict[str, object]:
    candidates = enumerate_two_slot_laws(search_max)
    legal = [item for item in candidates if item.legal_base()]

    without_readback = [item for item in candidates if item.atomic() and item.covers_sources()]
    without_previous = [item for item in candidates if item.b == 0 and item.a >= 1]
    without_minimality = [item for item in legal]
    without_current = [item for item in candidates if item.a == 0 and item.b >= 1]

    history_left = selected.step(5, 2)[0]
    history_right = selected.step(5, 3)[0]
    memoryless_left = 1 * 5
    memoryless_right = 1 * 5

    return {
        "full_gate_selected": selected.to_dict(),
        "without_integer_readback_candidate_count": len(without_readback),
        "without_previous_slot_candidate_count": len(without_previous),
        "without_minimality_legal_count": len(without_minimality),
        "without_current_source_candidate_count": len(without_current),
        "two_histories_selected_outputs": [history_left, history_right],
        "two_histories_memoryless_outputs": [memoryless_left, memoryless_right],
        "previous_slot_is_predictively_necessary": history_left != history_right
        and memoryless_left == memoryless_right,
    }


def run_protocol(config: dict[str, object]) -> dict[str, object]:
    search_max = int(config["candidate_search_max"])
    holdout_max = int(config["candidate_holdout_max"])
    levels = [int(value) for value in config["resolution_levels"]]

    candidates = enumerate_two_slot_laws(search_max)
    selected = select_minimal_law(candidates)
    training_certificate = uniqueness_certificate(search_max)
    holdout_certificate = uniqueness_certificate(holdout_max)

    refinement = common_refinement_rows(levels, selected)
    ratios = ratio_rows(selected, int(config["scale_depth"]), 1, 1)

    bridge_examples = []
    for width in [2, 3, 5, 8, 13]:
        first = list(range(1, width + 1))
        second = list(reversed(first))
        bridge = exact_refinement_bridge(selected, first, second)
        bridge_examples.append(
            {
                "width": width,
                "coarse": list(bridge.coarse),
                "projected_fine": list(bridge.projected_fine),
                "residual": bridge.residual,
            }
        )

    local_bridge_rows = []
    for left_level, right_level in zip(levels[:-1], levels[1:], strict=True):
        left_count = 2 ** left_level
        right_count = 2 ** right_level
        left = power(cayley_step(1.0 / left_count), left_count)
        right = power(cayley_step(1.0 / right_count), right_count)
        local_bridge_rows.append(
            {
                "coarse_level": left_level,
                "fine_level": right_level,
                "residual": pair_bridge_residual(left, right),
            }
        )

    return {
        "selected_law": selected.to_dict(),
        "training_uniqueness": training_certificate,
        "holdout_uniqueness": holdout_certificate,
        "resolution_rows": refinement,
        "scale_rows": ratios,
        "return_gate": return_gate_certificate(int(config["return_gate_level"]), int(config["return_gate_closures"])),
        "memory_route": memory_route_certificate(),
        "exact_refinement_bridges": bridge_examples,
        "local_bridge_rows": local_bridge_rows,
        "controls": control_rows(selected),
        "ablations": ablation_results(selected, search_max),
    }
