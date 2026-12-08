"""Construct the observer quotient from episode endpoint readbacks."""
from __future__ import annotations

from relational_kernel.decision import Decision

from .exact import flatten_views, multiview_linf
from .model import IdentityDiscovery, MotorEpisode, SegmentationResult, StateCluster, StateQuotient


def observation_id(episode: MotorEpisode, side: str) -> str:
    if side not in {"before", "after"}:
        raise ValueError("side must be before or after")
    return f"{episode.episode_id}:{side}"


def endpoint_observations(segmentation: SegmentationResult) -> tuple[tuple[str, tuple[tuple[int, ...], ...]], ...]:
    values: dict[str, tuple[tuple[int, ...], ...]] = {}
    for episode in segmentation.episodes:
        values[observation_id(episode, "before")] = episode.before_views
        values[observation_id(episode, "after")] = episode.after_views
    return tuple(sorted(values.items(), key=lambda item: (flatten_views(item[1]), item[0])))


def build_state_quotient(
    segmentation: SegmentationResult,
    identity: IdentityDiscovery,
) -> StateQuotient:
    if segmentation.status is not Decision.PASS or identity.status is not Decision.PASS:
        return StateQuotient(
            status=Decision.ROUTE,
            clusters=(),
            observation_to_cluster=(),
            cluster_count=0,
            reasons=("SEGMENTATION_AND_IDENTITY_DISCOVERY_ARE_REQUIRED",),
        )
    observations = endpoint_observations(segmentation)
    representatives: list[tuple[tuple[int, ...], ...]] = []
    members: list[list[str]] = []
    assignment: dict[str, int] = {}
    for obs_id, views in observations:
        candidates = [
            index
            for index, representative in enumerate(representatives)
            if multiview_linf(views, representative) <= identity.within_radius
        ]
        if len(candidates) > 1:
            return StateQuotient(
                status=Decision.ROUTE,
                clusters=(),
                observation_to_cluster=tuple(sorted(assignment.items())),
                cluster_count=len(representatives),
                reasons=("ONE_OBSERVATION_FITS_MULTIPLE_STATE_FIBERS",),
            )
        if candidates:
            cluster_id = candidates[0]
        else:
            cluster_id = len(representatives)
            representatives.append(views)
            members.append([])
        members[cluster_id].append(obs_id)
        assignment[obs_id] = cluster_id
    clusters = tuple(
        StateCluster(
            cluster_id=index,
            member_count=len(member_ids),
            representative_views=representatives[index],
        )
        for index, member_ids in enumerate(members)
    )
    return StateQuotient(
        status=Decision.PASS,
        clusters=clusters,
        observation_to_cluster=tuple(sorted(assignment.items())),
        cluster_count=len(clusters),
        reasons=(
            "STATE_IS_AN_EQUIVALENCE_CLASS_OF_ENDPOINT_READBACKS_WITHIN_THE_DISCOVERED_IDENTITY_RADIUS",
        ),
    )


def episode_clusters(segmentation: SegmentationResult, quotient: StateQuotient) -> tuple[tuple[str, int, int], ...]:
    mapping = dict(quotient.observation_to_cluster)
    return tuple(
        (
            episode.episode_id,
            mapping[observation_id(episode, "before")],
            mapping[observation_id(episode, "after")],
        )
        for episode in segmentation.episodes
    )


__all__ = ["build_state_quotient", "endpoint_observations", "episode_clusters", "observation_id"]
