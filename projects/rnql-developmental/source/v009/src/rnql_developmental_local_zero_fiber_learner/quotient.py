"""Build a state quotient from loop-internal repeated readbacks."""
from __future__ import annotations

from dataclasses import dataclass

from relational_kernel.decision import Decision

from .exact import midpoint_box, multiview_linf
from .model import (
    MotorEpisode,
    Observation,
    StateCluster,
    StateQuotient,
    TransitionRecord,
)


@dataclass(slots=True)
class _UnionFind:
    parent: dict[str, str]
    rank: dict[str, int]

    @classmethod
    def create(cls, values: tuple[str, ...]) -> "_UnionFind":
        return cls({value: value for value in values}, {value: 0 for value in values})

    def find(self, value: str) -> str:
        parent = self.parent[value]
        if parent != value:
            self.parent[value] = self.find(parent)
        return self.parent[value]

    def union(self, left: str, right: str) -> None:
        a, b = self.find(left), self.find(right)
        if a == b:
            return
        if self.rank[a] < self.rank[b]:
            a, b = b, a
        self.parent[b] = a
        if self.rank[a] == self.rank[b]:
            self.rank[a] += 1


def records_from_episodes(
    episodes: tuple[MotorEpisode, ...],
) -> tuple[tuple[TransitionRecord, ...], tuple[Observation, ...], tuple[tuple[str, str], ...]]:
    records: list[TransitionRecord] = []
    observations: dict[str, Observation] = {}
    same_pairs: list[tuple[str, str]] = []
    for episode in episodes:
        before_id = f"{episode.source_id}:{episode.start_tick}"
        after_id = f"{episode.source_id}:{episode.end_tick}"
        before = Observation(before_id, episode.before_views, episode.source_id)
        after = Observation(after_id, episode.after_views, episode.source_id)
        observations.setdefault(before_id, before)
        observations.setdefault(after_id, after)
        records.append(
            TransitionRecord(
                record_id=episode.episode_id,
                coarse_signature=episode.signature,
                before=before,
                after=after,
                source_id=episode.source_id,
            )
        )
        for index, (left_views, right_views) in enumerate(episode.same_state_view_pairs):
            left_id = f"{episode.episode_id}:same:{index}:L"
            right_id = f"{episode.episode_id}:same:{index}:R"
            left = Observation(left_id, left_views, episode.source_id)
            right = Observation(right_id, right_views, episode.source_id)
            observations[left_id] = left
            observations[right_id] = right
            same_pairs.append((left_id, right_id))
    return tuple(records), tuple(observations.values()), tuple(same_pairs)


def recover_state_quotient(
    records: tuple[TransitionRecord, ...],
    observations: tuple[Observation, ...],
    same_pairs: tuple[tuple[str, str], ...],
) -> StateQuotient:
    by_id = {item.observation_id: item for item in observations}
    if len(by_id) != len(observations):
        raise ValueError("observation ids must be unique")
    within = tuple(
        multiview_linf(by_id[left].views, by_id[right].views)
        for left, right in same_pairs
    )
    changes = tuple(multiview_linf(record.before.views, record.after.views) for record in records)
    if not within or not changes:
        return StateQuotient(
            status=Decision.ROUTE,
            within_radius=0,
            center_radius=0,
            state_change_floor=0,
            clusters=(),
            observation_to_cluster=(),
            reasons=("SAME_STATE_AND_STATE_CHANGE_WITNESSES_ARE_REQUIRED",),
        )
    within_radius = max(within)
    change_floor = min(changes)
    if within_radius >= change_floor or within_radius % 2:
        return StateQuotient(
            status=Decision.ROUTE,
            within_radius=within_radius,
            center_radius=within_radius // 2,
            state_change_floor=change_floor,
            clusters=(),
            observation_to_cluster=(),
            reasons=("NO_STRICT_EVEN_NUISANCE_GAP_BETWEEN_LOCAL_READBACK_AND_WORLD_CHANGE",),
        )

    ids = tuple(sorted(by_id))
    uf = _UnionFind.create(ids)
    for index, left_id in enumerate(ids):
        left = by_id[left_id].views
        for right_id in ids[index + 1 :]:
            if multiview_linf(left, by_id[right_id].views) <= within_radius:
                uf.union(left_id, right_id)

    groups: dict[str, list[Observation]] = {}
    for observation_id in ids:
        groups.setdefault(uf.find(observation_id), []).append(by_id[observation_id])

    preliminary: list[tuple[tuple[tuple[int, ...], ...], tuple[str, ...]]] = []
    for values in groups.values():
        view_count = len(values[0].views)
        center = tuple(
            midpoint_box(tuple(value.views[view] for value in values))
            for view in range(view_count)
        )
        preliminary.append((center, tuple(sorted(value.observation_id for value in values))))
    preliminary.sort()
    clusters = tuple(
        StateCluster(cluster_id=index, observation_ids=members, center_views=center)
        for index, (center, members) in enumerate(preliminary)
    )
    mapping = tuple(
        sorted(
            (observation_id, cluster.cluster_id)
            for cluster in clusters
            for observation_id in cluster.observation_ids
        )
    )
    mapping_dict = dict(mapping)
    for record in records:
        if mapping_dict[record.before.observation_id] == mapping_dict[record.after.observation_id]:
            return StateQuotient(
                status=Decision.BLOCK,
                within_radius=within_radius,
                center_radius=within_radius // 2,
                state_change_floor=change_floor,
                clusters=clusters,
                observation_to_cluster=mapping,
                reasons=("CURVATURE_CLOSED_MOTOR_LOOP_COLLAPSED_TO_A_WORLD_SELF_LOOP",),
            )
    return StateQuotient(
        status=Decision.PASS,
        within_radius=within_radius,
        center_radius=within_radius // 2,
        state_change_floor=change_floor,
        clusters=clusters,
        observation_to_cluster=mapping,
        reasons=(
            "SAME_STATE_NUISANCE_IS_INFERRED_FROM_LOOP_INTERIOR_WITHOUT_A_REOBSERVE_LABEL",
            "STATE_CHANGE_COMMITS_ONLY_AT_THE_LOCAL_PREDICTIVE_RETURN",
        ),
    )


__all__ = ["records_from_episodes", "recover_state_quotient"]
