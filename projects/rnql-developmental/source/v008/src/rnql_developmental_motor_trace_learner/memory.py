"""Memory of one minimal relation and recursive internal-generator witnesses."""
from __future__ import annotations

from relational_kernel.decision import Decision

from .actions import commutator, identity_permutation, inverse_permutation, compose
from .model import MotorTraceModel, RelationMemory
from .quotient import episode_clusters


def build_relation_memory(model: MotorTraceModel) -> RelationMemory:
    if model.algebra.status is not Decision.PASS or not model.algebra.primitive_action_ids:
        return RelationMemory(
            relation_id="UNAVAILABLE",
            core_transition="UNAVAILABLE",
            occurrence_count=0,
            context_counts=(),
            direct_context_count=0,
            generated_context_count=0,
            conjugation_formula="UNAVAILABLE",
            internal_generator_ids=(),
        )
    first_id, second_id = model.algebra.primitive_action_ids
    action_by_id = {item.action_id: item for item in model.vocabulary.actions}
    first = action_by_id[first_id]
    second = action_by_id[second_id]
    coordinate_by_state = dict(model.algebra.normal_form_coordinates)
    episode_state = {episode_id: (before, after) for episode_id, before, after in episode_clusters(model.segmentation, model.quotient)}
    matching_episodes = [
        episode
        for episode in model.segmentation.episodes
        if episode.signature == first.signature
    ]
    contexts: list[tuple[int, int, int]] = []
    snapshots: list[tuple[int, int]] = []
    checkpoints = {1, 5, 25, 125, len(matching_episodes)}
    for index, episode in enumerate(matching_episodes, start=1):
        before, _ = episode_state[episode.episode_id]
        coordinate = coordinate_by_state[before]
        contexts.append((coordinate[1], coordinate[2], coordinate[3]))
        if index in checkpoints:
            snapshots.append((index, len(set(contexts))))
    derived_c = model.algebra.derived_generators[0].permutation
    conjugated_first = compose(compose(inverse_permutation(second.permutation), first.permutation), second.permutation)
    expected_conjugated = compose(first.permutation, derived_c)
    if conjugated_first != expected_conjugated:
        raise AssertionError("conjugation witness does not expose the first internal generator")
    return RelationMemory(
        relation_id=first_id,
        core_transition="q --P2--> P2(q)",
        occurrence_count=len(matching_episodes),
        context_counts=tuple(snapshots),
        direct_context_count=len(set(contexts)),
        generated_context_count=len(coordinate_by_state),
        conjugation_formula="P3^-1 P2 P3 = P2 P5; P2^-1(P3^-1 P2 P3)=P5",
        internal_generator_ids=tuple(item.generator_id for item in model.algebra.derived_generators),
    )


def single_generator_creates_independent_direction(model: MotorTraceModel) -> Decision:
    if model.algebra.status is not Decision.PASS or not model.algebra.primitive_action_ids:
        return Decision.ROUTE
    action_by_id = {item.action_id: item for item in model.vocabulary.actions}
    first = action_by_id[model.algebra.primitive_action_ids[0]].permutation
    unit = identity_permutation(len(first))
    # All powers of one cyclic generator commute, so their commutators are unit.
    for exponent in range(1, 5):
        power = first
        for _ in range(exponent - 1):
            power = compose(power, first)
        if commutator(first, power) != unit:
            return Decision.BLOCK
    return Decision.PASS


__all__ = ["build_relation_memory", "single_generator_creates_independent_direction"]
