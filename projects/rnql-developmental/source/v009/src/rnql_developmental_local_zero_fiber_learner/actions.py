"""Autonomous splitting of one coarse motor relation by predictive return."""
from __future__ import annotations

from collections import defaultdict
from hashlib import sha256

from relational_kernel.decision import Decision

from .model import (
    ActionVariant,
    CoarseAction,
    FiberSplit,
    StateQuotient,
    TransitionRecord,
)


def _action_id(signature: tuple[int, ...]) -> str:
    return "ACT_" + sha256(repr(signature).encode("utf-8")).hexdigest()[:12].upper()


def _partial_maps(
    records: tuple[TransitionRecord, ...],
    quotient: StateQuotient,
) -> dict[tuple[int, ...], dict[int, int]]:
    mapping = dict(quotient.observation_to_cluster)
    output: dict[tuple[int, ...], dict[int, int]] = defaultdict(dict)
    for record in records:
        source = mapping[record.before.observation_id]
        target = mapping[record.after.observation_id]
        previous = output[record.coarse_signature].get(source)
        if previous is not None and previous != target:
            raise ValueError("one coarse motor relation has conflicting targets from one state")
        output[record.coarse_signature][source] = target
    return dict(output)


def _closed_cycles(mapping: dict[int, int]) -> tuple[tuple[int, ...], ...]:
    cycles: set[tuple[int, ...]] = set()
    for start in sorted(mapping):
        local: dict[int, int] = {}
        path: list[int] = []
        current = start
        while current in mapping and current not in local:
            local[current] = len(path)
            path.append(current)
            current = mapping[current]
        if current not in local:
            continue
        cycle = path[local[current] :]
        rotations = tuple(tuple(cycle[index:] + cycle[:index]) for index in range(len(cycle)))
        cycles.add(min(rotations))
    return tuple(sorted(cycles))


def split_action_fibers(
    records: tuple[TransitionRecord, ...],
    quotient: StateQuotient,
) -> FiberSplit:
    if quotient.status is not Decision.PASS:
        return FiberSplit(
            status=Decision.ROUTE,
            coarse_actions=(),
            variants=(),
            split_parent_id=None,
            split_periods=(),
            initial_fiber_size=0,
            terminal_fiber_count=0,
            partition_rounds=0,
            reasons=("STATE_QUOTIENT_REQUIRED_BEFORE_PREDICTIVE_FIBER_SPLITTING",),
        )
    maps = _partial_maps(records, quotient)
    coarse: list[CoarseAction] = []
    variants: list[ActionVariant] = []
    split_parents: list[tuple[str, tuple[int, ...]]] = []
    initial_fiber = 0

    for signature, mapping in sorted(maps.items()):
        action_id = _action_id(signature)
        cycles = _closed_cycles(mapping)
        lengths = tuple(sorted({len(cycle) for cycle in cycles}))
        coarse.append(
            CoarseAction(
                action_id=action_id,
                signature=signature,
                observed_edges=len(mapping),
                return_periods=lengths,
            )
        )
        by_period: dict[int, set[int]] = defaultdict(set)
        for cycle in cycles:
            by_period[len(cycle)].update(cycle)
        if len(by_period) > 1:
            split_parents.append((action_id, lengths))
            initial_fiber = max(initial_fiber, len(mapping))
        for period, sources in sorted(by_period.items()):
            # A single-return coarse action keeps every observed edge, including
            # incomplete paths needed to connect a partial atlas.  Only a
            # genuinely split fiber is restricted to sources whose predictive
            # return certifies the variant.
            if len(by_period) == 1:
                edges = tuple(sorted(mapping.items()))
            else:
                edges = tuple(sorted((source, mapping[source]) for source in sources))
            role = "PRIMITIVE_RETURN_FAMILY" if period in (3, 4, 5) else "CONTEXTUAL_COMPOSITE_RETURN_FAMILY"
            variants.append(
                ActionVariant(
                    variant_id=f"{action_id}_RETURN_{period}",
                    parent_action_id=action_id,
                    signature=signature,
                    return_period=period,
                    observed_edges=edges,
                    role=role,
                )
            )

    if len(split_parents) != 1:
        return FiberSplit(
            status=Decision.ROUTE,
            coarse_actions=tuple(coarse),
            variants=tuple(variants),
            split_parent_id=split_parents[0][0] if split_parents else None,
            split_periods=split_parents[0][1] if split_parents else (),
            initial_fiber_size=initial_fiber,
            terminal_fiber_count=len(variants),
            partition_rounds=1 if split_parents else 0,
            reasons=("THE_GATE_REQUIRES_EXACTLY_ONE_COARSE_RELATION_WITH_MULTIPLE_PREDICTIVE_RETURNS",),
        )

    split_parent, split_periods = split_parents[0]
    return FiberSplit(
        status=Decision.PASS,
        coarse_actions=tuple(coarse),
        variants=tuple(sorted(variants, key=lambda item: (item.return_period, item.variant_id))),
        split_parent_id=split_parent,
        split_periods=split_periods,
        initial_fiber_size=initial_fiber,
        terminal_fiber_count=len(variants),
        partition_rounds=1,
        reasons=(
            "ONE_GEOMETRIC_MOTOR_RELATION_SPLITS_AUTONOMOUSLY_BECAUSE_ITS_OCCURRENCES_HAVE_DIFFERENT_PREDICTIVE_RETURNS",
            "NO_HIDDEN_CONTEXT_LABEL_OR_VARIANT_COUNT_IS_READ",
        ),
    )


def primitive_variants(split: FiberSplit) -> tuple[ActionVariant, ...]:
    candidates = tuple(
        variant
        for variant in split.variants
        if variant.return_period in (3, 4, 5)
    )
    orders = {variant.return_period for variant in candidates}
    if orders != {3, 4, 5}:
        return ()
    return tuple(sorted(candidates, key=lambda item: item.return_period))


__all__ = ["primitive_variants", "split_action_fibers"]
