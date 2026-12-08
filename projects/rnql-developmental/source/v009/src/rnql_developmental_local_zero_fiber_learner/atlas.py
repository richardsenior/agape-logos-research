"""Recover a partial product atlas from split return families."""
from __future__ import annotations

from collections import deque
from itertools import product

from relational_kernel.decision import Decision

from .actions import primitive_variants
from .exact import advance
from .model import (
    ActionOrder,
    FiberSplit,
    PartialAtlas,
    StateQuotient,
)


def _assign_coordinates(
    state_count: int,
    variants,
) -> tuple[dict[int, tuple[int, ...]], tuple[str, ...]]:
    lengths = tuple(item.return_period for item in variants)
    adjacency: list[list[tuple[int, int, int]]] = [[] for _ in range(state_count)]
    for axis, variant in enumerate(variants):
        for source, target in variant.observed_edges:
            adjacency[source].append((target, axis, 1))
            adjacency[target].append((source, axis, -1))

    root = 0
    coordinates: dict[int, tuple[int, ...]] = {root: tuple(0 for _ in lengths)}
    queue: deque[int] = deque((root,))
    while queue:
        state = queue.popleft()
        for target, axis, step in adjacency[state]:
            proposed = list(coordinates[state])
            proposed[axis] = (proposed[axis] + step) % lengths[axis]
            value = tuple(proposed)
            previous = coordinates.get(target)
            if previous is None:
                coordinates[target] = value
                queue.append(target)
            elif previous != value:
                return {}, ("PRIMITIVE_RETURN_EQUATIONS_HAVE_NONZERO_HOLONOMY",)
    if len(coordinates) != state_count:
        return {}, ("PARTIAL_PRIMITIVE_ATLAS_IS_DISCONNECTED",)
    if len(set(coordinates.values())) != state_count:
        return {}, ("DISTINCT_STATE_FIBERS_COLLAPSE_TO_ONE_PRODUCT_COORDINATE",)
    return coordinates, ()


def recover_partial_atlas(split: FiberSplit, quotient: StateQuotient) -> PartialAtlas:
    variants = primitive_variants(split)
    if split.status is not Decision.PASS or quotient.status is not Decision.PASS or not variants:
        return PartialAtlas(
            status=Decision.ROUTE,
            action_orders=(),
            coordinates=(),
            observed_state_count=len(quotient.clusters),
            full_state_count=0,
            missing_coordinates=(),
            observed_primitive_edges=0,
            full_primitive_edges=0,
            reasons=("THREE_DISTINCT_PRIMITIVE_RETURN_FAMILIES_ARE_REQUIRED",),
        )
    coordinates, reasons = _assign_coordinates(len(quotient.clusters), variants)
    orders = tuple(
        ActionOrder(
            action_id=variant.variant_id,
            order=variant.return_period,
            witnessed_cycle_count=max(1, len(variant.observed_edges) // variant.return_period),
        )
        for variant in variants
    )
    if reasons:
        return PartialAtlas(
            status=Decision.ROUTE,
            action_orders=orders,
            coordinates=(),
            observed_state_count=len(quotient.clusters),
            full_state_count=0,
            missing_coordinates=(),
            observed_primitive_edges=sum(len(item.observed_edges) for item in variants),
            full_primitive_edges=0,
            reasons=reasons,
        )
    lengths = tuple(item.order for item in orders)
    all_coords = tuple(product(*(range(length) for length in lengths)))
    missing = tuple(sorted(set(all_coords) - set(coordinates.values())))
    full_count = 1
    for length in lengths:
        full_count *= length
    return PartialAtlas(
        status=Decision.PASS,
        action_orders=orders,
        coordinates=tuple(sorted(coordinates.items())),
        observed_state_count=len(quotient.clusters),
        full_state_count=full_count,
        missing_coordinates=missing,
        observed_primitive_edges=sum(len(item.observed_edges) for item in variants),
        full_primitive_edges=full_count * len(variants),
        reasons=(
            "LOCAL_RETURN_FAMILIES_DEFINE_ONE_ZERO_HOLONOMY_PRODUCT_ATLAS",
            "UNOBSERVED_STATES_REMAIN_EXPLICIT_HOLES_UNTIL_THE_OBSERVER_CHART_PREDICTS_THEIR READBACK".replace(" ","_"),
        ),
    )


def coordinate_delta(source: tuple[int, ...], target: tuple[int, ...], lengths: tuple[int, ...]) -> tuple[int, ...]:
    return tuple((right - left) % length for left, right, length in zip(source, target, lengths, strict=True))


__all__ = ["coordinate_delta", "recover_partial_atlas"]
