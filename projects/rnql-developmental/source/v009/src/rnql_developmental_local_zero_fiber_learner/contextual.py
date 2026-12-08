"""Learn context-dependent semantics inside one coarse motor relation."""
from __future__ import annotations

from collections import defaultdict
from math import gcd

from relational_kernel.decision import Decision

from .atlas import coordinate_delta
from .model import (
    ContextualActionModel,
    ContextualRule,
    FiberSplit,
    PartialAtlas,
    StateQuotient,
    TransitionRecord,
)


def _delta_order(delta: tuple[int, ...], lengths: tuple[int, ...]) -> int:
    order = 1
    for step, length in zip(delta, lengths, strict=True):
        component = length // gcd(step, length) if step else 1
        order = order * component // gcd(order, component)
    return order


def learn_contextual_action(
    records: tuple[TransitionRecord, ...],
    quotient: StateQuotient,
    split: FiberSplit,
    atlas: PartialAtlas,
) -> ContextualActionModel:
    if (
        quotient.status is not Decision.PASS
        or split.status is not Decision.PASS
        or atlas.status is not Decision.PASS
        or split.split_parent_id is None
    ):
        return ContextualActionModel(
            status=Decision.ROUTE,
            parent_action_id=split.split_parent_id or "",
            rules=(),
            unseen_context_levels=(),
            reasons=("SPLIT_FIBER_AND_PRODUCT_ATLAS_REQUIRED",),
        )
    parent = next(item for item in split.coarse_actions if item.action_id == split.split_parent_id)
    mapping = dict(quotient.observation_to_cluster)
    coordinates = dict(atlas.coordinates)
    lengths = tuple(item.order for item in atlas.action_orders)

    sources_by_delta: dict[tuple[int, ...], set[tuple[int, ...]]] = defaultdict(set)
    for record in records:
        if record.coarse_signature != parent.signature:
            continue
        source = coordinates[mapping[record.before.observation_id]]
        target = coordinates[mapping[record.after.observation_id]]
        sources_by_delta[coordinate_delta(source, target, lengths)].add(source)
    if len(sources_by_delta) < 2:
        return ContextualActionModel(
            status=Decision.ROUTE,
            parent_action_id=parent.action_id,
            rules=(),
            unseen_context_levels=(),
            reasons=("COARSE_RELATION_HAS_NO_OBSERVED_CONTEXTUAL_EFFECT_SPLIT",),
        )

    return_to_variant = {
        item.return_period: item.variant_id
        for item in split.variants
        if item.parent_action_id == parent.action_id
    }
    delta_to_variant: dict[tuple[int, ...], str] = {}
    for delta in sources_by_delta:
        period = _delta_order(delta, lengths)
        if period not in return_to_variant:
            return ContextualActionModel(
                status=Decision.BLOCK,
                parent_action_id=parent.action_id,
                rules=(),
                unseen_context_levels=(),
                reasons=("OBSERVED_CONTEXTUAL_EFFECT_HAS_NO_MATCHING_PREDICTIVE_RETURN",),
            )
        delta_to_variant[delta] = return_to_variant[period]

    candidate_axes: list[int] = []
    for axis, length in enumerate(lengths):
        level_sets = [
            {source[axis] for source in sources}
            for sources in sources_by_delta.values()
        ]
        disjoint = all(
            not left.intersection(right)
            for index, left in enumerate(level_sets)
            for right in level_sets[index + 1 :]
        )
        if disjoint and set().union(*level_sets) == set(range(length)):
            candidate_axes.append(axis)
    if len(candidate_axes) != 1:
        return ContextualActionModel(
            status=Decision.ROUTE,
            parent_action_id=parent.action_id,
            rules=(),
            unseen_context_levels=(),
            reasons=("CONTEXTUAL_SPLIT_DOES_NOT_HAVE_ONE_MINIMAL_STATE_AXIS",),
        )
    context_axis = candidate_axes[0]
    rules = tuple(
        sorted(
            (
                ContextualRule(
                    variant_id=delta_to_variant[delta],
                    coordinate_axis=context_axis,
                    accepted_levels=tuple(sorted({source[context_axis] for source in sources})),
                    delta=delta,
                )
                for delta, sources in sources_by_delta.items()
            ),
            key=lambda item: (item.accepted_levels, item.delta),
        )
    )
    covered = set(level for rule in rules for level in rule.accepted_levels)
    unseen = tuple(sorted(set(range(lengths[context_axis])) - covered))
    if unseen:
        return ContextualActionModel(
            status=Decision.ROUTE,
            parent_action_id=parent.action_id,
            rules=rules,
            unseen_context_levels=unseen,
            reasons=("CONTEXT_AXIS_CONTAINS_UNSEEN_LEVELS",),
        )
    return ContextualActionModel(
        status=Decision.PASS,
        parent_action_id=parent.action_id,
        rules=rules,
        unseen_context_levels=(),
        reasons=(
            "ONE_COARSE_RELATION_SPLITS_INTERNALLY_BY_PREDICTIVE_RETURN",
            "THE_SPLIT_IS_THEN_GROUNDED_BY_ONE_MINIMAL_CONTEXT_AXIS",
            "NO_HIDDEN_VARIANT_LABEL_IS_USED",
        ),
    )


def rule_for_coordinate(
    model: ContextualActionModel,
    coordinate: tuple[int, ...],
) -> ContextualRule | None:
    if model.status is not Decision.PASS:
        return None
    matches = tuple(
        rule
        for rule in model.rules
        if coordinate[rule.coordinate_axis] in rule.accepted_levels
    )
    return matches[0] if len(matches) == 1 else None


__all__ = ["learn_contextual_action", "rule_for_coordinate"]
