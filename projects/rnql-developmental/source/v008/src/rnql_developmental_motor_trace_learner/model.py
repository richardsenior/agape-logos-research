"""Immutable domain objects for the continuous motor-trace gate."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias

from relational_kernel.decision import Decision

MotorPoint: TypeAlias = tuple[int, int]
Direction: TypeAlias = tuple[int, int]
Vector: TypeAlias = tuple[int, ...]
MultiView: TypeAlias = tuple[Vector, ...]
Permutation: TypeAlias = tuple[int, ...]
Coordinate4: TypeAlias = tuple[int, int, int, int]


@dataclass(frozen=True, slots=True)
class TraceSample:
    tick: int
    motor: MotorPoint
    views: MultiView
    source_id: str

    def __post_init__(self) -> None:
        if self.tick < 0 or not self.source_id:
            raise ValueError("tick must be non-negative and source_id non-empty")
        if len(self.motor) != 2:
            raise ValueError("motor trace must be two-dimensional")
        if len(self.views) < 2:
            raise ValueError("at least two observer views are required")
        widths = {len(view) for view in self.views}
        if len(widths) != 1 or not next(iter(widths)):
            raise ValueError("observer views must share one non-zero width")


@dataclass(frozen=True, slots=True)
class TraceStream:
    source_id: str
    samples: tuple[TraceSample, ...]

    def __post_init__(self) -> None:
        if not self.source_id or len(self.samples) < 2:
            raise ValueError("trace stream must be non-empty")
        if any(sample.source_id != self.source_id for sample in self.samples):
            raise ValueError("all samples must share the stream source_id")
        ticks = tuple(sample.tick for sample in self.samples)
        if ticks != tuple(sorted(ticks)) or len(set(ticks)) != len(ticks):
            raise ValueError("ticks must be strictly increasing")


@dataclass(frozen=True, slots=True)
class MotorEpisode:
    episode_id: str
    source_id: str
    start_tick: int
    end_tick: int
    signature: tuple[Direction, ...]
    sample_count: int
    before_views: MultiView
    after_views: MultiView


@dataclass(frozen=True, slots=True)
class SegmentationResult:
    status: Decision
    rest_point: MotorPoint | None
    episodes: tuple[MotorEpisode, ...]
    signature_count: int
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class MotionBand:
    signature: tuple[Direction, ...]
    occurrence_count: int
    min_distance: int
    max_distance: int


@dataclass(frozen=True, slots=True)
class IdentityDiscovery:
    status: Decision
    identity_signature: tuple[Direction, ...] | None
    within_radius: int
    world_change_floor: int
    bands: tuple[MotionBand, ...]
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class StateCluster:
    cluster_id: int
    member_count: int
    representative_views: MultiView


@dataclass(frozen=True, slots=True)
class StateQuotient:
    status: Decision
    clusters: tuple[StateCluster, ...]
    observation_to_cluster: tuple[tuple[str, int], ...]
    cluster_count: int
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class GestureAction:
    action_id: str
    signature: tuple[Direction, ...]
    role: str
    inverse_action_id: str | None
    permutation: Permutation
    witnessed_edges: int


@dataclass(frozen=True, slots=True)
class MotorVocabulary:
    status: Decision
    rest_point: MotorPoint | None
    identity_action_id: str | None
    actions: tuple[GestureAction, ...]
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class DerivedGenerator:
    generator_id: str
    prime_address: int
    depth: int
    formula: str
    permutation: Permutation
    order: int
    nontrivial: bool


@dataclass(frozen=True, slots=True)
class NoncommutativeAlgebra:
    status: Decision
    identity_action_id: str | None
    primitive_action_ids: tuple[str, str] | tuple[()]
    inverse_action_ids: tuple[str, str] | tuple[()]
    derived_generators: tuple[DerivedGenerator, ...]
    normal_form_coordinates: tuple[tuple[int, Coordinate4], ...]
    normal_form_count: int
    state_count: int
    candidate_basis_count: int
    ab_ba_different_states: int
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class MotorTraceModel:
    segmentation: SegmentationResult
    identity: IdentityDiscovery
    quotient: StateQuotient
    vocabulary: MotorVocabulary
    algebra: NoncommutativeAlgebra
    pre_unblind_fingerprint: str


@dataclass(frozen=True, slots=True)
class HoldoutWordResult:
    probe_id: str
    word_length: int
    predicted_cluster: int | None
    observed_cluster: int | None
    status: Decision
    reason: str


@dataclass(frozen=True, slots=True)
class HoldoutResult:
    status: Decision
    episode_classification_correct: int
    episode_classification_total: int
    endpoint_predictions_correct: int
    endpoint_predictions_total: int
    word_results: tuple[HoldoutWordResult, ...]
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RelationMemory:
    relation_id: str
    core_transition: str
    occurrence_count: int
    context_counts: tuple[tuple[int, int], ...]
    direct_context_count: int
    generated_context_count: int
    conjugation_formula: str
    internal_generator_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ControlResult:
    control_id: str
    status: Decision
    observed: object
    reason: str


@dataclass(frozen=True, slots=True)
class HiddenTruth:
    gesture_name_by_signature: tuple[tuple[tuple[Direction, ...], str], ...]
    state_by_observation_id: tuple[tuple[str, tuple[int, ...]], ...]
    holdout_expected_names: tuple[tuple[str, tuple[str, ...]], ...]
    hidden_group_size: int


@dataclass(frozen=True, slots=True)
class WorldBundle:
    train_streams: tuple[TraceStream, ...]
    holdout_streams: tuple[TraceStream, ...]
    truth: HiddenTruth


__all__ = [
    "ControlResult",
    "Coordinate4",
    "DerivedGenerator",
    "Direction",
    "GestureAction",
    "HiddenTruth",
    "HoldoutResult",
    "HoldoutWordResult",
    "IdentityDiscovery",
    "MotionBand",
    "MotorEpisode",
    "MotorPoint",
    "MotorTraceModel",
    "MotorVocabulary",
    "MultiView",
    "NoncommutativeAlgebra",
    "Permutation",
    "RelationMemory",
    "SegmentationResult",
    "StateCluster",
    "StateQuotient",
    "TraceSample",
    "TraceStream",
    "Vector",
    "WorldBundle",
]
