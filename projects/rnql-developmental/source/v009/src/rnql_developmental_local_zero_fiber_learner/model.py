"""Immutable objects for the local-zero/fiber-splitting gate."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import TypeAlias

from relational_kernel.decision import Decision

MotorPoint: TypeAlias = tuple[int, int]
DirectionWord: TypeAlias = tuple[int, ...]
Vector: TypeAlias = tuple[int, ...]
MultiView: TypeAlias = tuple[Vector, ...]
Coordinate: TypeAlias = tuple[int, ...]


@dataclass(frozen=True, slots=True)
class TraceSample:
    tick: int
    motor: MotorPoint
    views: MultiView
    source_id: str

    def __post_init__(self) -> None:
        if self.tick < 0 or not self.source_id:
            raise ValueError("invalid sample identity")
        if len(self.motor) != 2:
            raise ValueError("motor trace must be two-dimensional")
        if len(self.views) < 2:
            raise ValueError("at least two observer views are required")
        widths = {len(view) for view in self.views}
        if len(widths) != 1 or not next(iter(widths)):
            raise ValueError("observer views must share one nonzero width")


@dataclass(frozen=True, slots=True)
class TraceStream:
    source_id: str
    samples: tuple[TraceSample, ...]

    def __post_init__(self) -> None:
        if not self.source_id or len(self.samples) < 6:
            raise ValueError("trace stream is too short")
        if any(sample.source_id != self.source_id for sample in self.samples):
            raise ValueError("source mismatch")
        ticks = tuple(sample.tick for sample in self.samples)
        if any(right <= left for left, right in zip(ticks, ticks[1:])):
            raise ValueError("ticks must be strictly increasing")


@dataclass(frozen=True, slots=True)
class LocalZeroCell:
    anchor_tick: Fraction
    anchor_position: tuple[Fraction, Fraction]
    tangent_direction: int
    incoming_energy_current: int
    outgoing_energy_current: int
    energy_margin: int
    local_frame_id: str
    status: Decision
    reason: str


@dataclass(frozen=True, slots=True)
class MotorEpisode:
    episode_id: str
    source_id: str
    start_sample: int
    end_sample: int
    start_tick: int
    end_tick: int
    signature: DirectionWord
    orientation: int
    winding: int
    sample_count: int
    before_views: MultiView
    after_views: MultiView
    same_state_view_pairs: tuple[tuple[MultiView, MultiView], ...]
    zero_cell: LocalZeroCell


@dataclass(frozen=True, slots=True)
class DirectionAtlas:
    status: Decision
    axis_diagonal_cut: Fraction
    low_ratio_max: Fraction
    high_ratio_min: Fraction
    direction_count: int
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SegmentationResult:
    status: Decision
    direction_atlas: DirectionAtlas
    episodes: tuple[MotorEpisode, ...]
    signature_count: int
    unique_zero_positions: int
    zero_cell_count: int
    min_motor_step_linf: int
    common_rest_point_found: bool
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Observation:
    observation_id: str
    views: MultiView
    source_id: str


@dataclass(frozen=True, slots=True)
class TransitionRecord:
    record_id: str
    coarse_signature: DirectionWord
    before: Observation
    after: Observation
    source_id: str


@dataclass(frozen=True, slots=True)
class StateCluster:
    cluster_id: int
    observation_ids: tuple[str, ...]
    center_views: MultiView


@dataclass(frozen=True, slots=True)
class StateQuotient:
    status: Decision
    within_radius: int
    center_radius: int
    state_change_floor: int
    clusters: tuple[StateCluster, ...]
    observation_to_cluster: tuple[tuple[str, int], ...]
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class CoarseAction:
    action_id: str
    signature: DirectionWord
    observed_edges: int
    return_periods: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class ActionVariant:
    variant_id: str
    parent_action_id: str
    signature: DirectionWord
    return_period: int
    observed_edges: tuple[tuple[int, int], ...]
    role: str


@dataclass(frozen=True, slots=True)
class FiberSplit:
    status: Decision
    coarse_actions: tuple[CoarseAction, ...]
    variants: tuple[ActionVariant, ...]
    split_parent_id: str | None
    split_periods: tuple[int, ...]
    initial_fiber_size: int
    terminal_fiber_count: int
    partition_rounds: int
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ActionOrder:
    action_id: str
    order: int
    witnessed_cycle_count: int


@dataclass(frozen=True, slots=True)
class PartialAtlas:
    status: Decision
    action_orders: tuple[ActionOrder, ...]
    coordinates: tuple[tuple[int, Coordinate], ...]
    observed_state_count: int
    full_state_count: int
    missing_coordinates: tuple[Coordinate, ...]
    observed_primitive_edges: int
    full_primitive_edges: int
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ContextualRule:
    variant_id: str
    coordinate_axis: int
    accepted_levels: tuple[int, ...]
    delta: Coordinate


@dataclass(frozen=True, slots=True)
class ContextualActionModel:
    status: Decision
    parent_action_id: str
    rules: tuple[ContextualRule, ...]
    unseen_context_levels: tuple[int, ...]
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ViewChart:
    view_index: int
    interaction_order: int
    output_coefficients: tuple[tuple[Fraction, ...], ...]
    training_fit_count: int
    training_fit_total: int


@dataclass(frozen=True, slots=True)
class ObserverChart:
    status: Decision
    interaction_order: int
    views: tuple[ViewChart, ...]
    predicted_centers: tuple[tuple[Coordinate, MultiView], ...]
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class LearnedModel:
    segmentation: SegmentationResult
    quotient: StateQuotient
    split: FiberSplit
    atlas: PartialAtlas
    contextual_action: ContextualActionModel
    chart: ObserverChart
    pre_unblind_fingerprint: str


@dataclass(frozen=True, slots=True)
class HoldoutResult:
    status: Decision
    segmented_episodes: int
    expected_episodes: int
    decoded_endpoints: int
    total_endpoints: int
    legal_transitions: int
    total_transitions: int
    missing_centers_exact: int
    missing_centers_total: int
    contextual_variants_correct: int
    contextual_variants_total: int
    reasons: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RealSignalDiagnostic:
    source_id: str
    source_kind: str
    status: Decision
    sample_rate: int
    channel_count: int
    sample_count: int
    local_zero_candidates: int
    repeated_curvature_words: int
    predictive_split_candidates: int
    reason: str


@dataclass(frozen=True, slots=True)
class ControlResult:
    control_id: str
    status: Decision
    observed: object
    reason: str


@dataclass(frozen=True, slots=True)
class HiddenTruth:
    phase_counts: tuple[int, ...]
    missing_coordinates: tuple[Coordinate, ...]
    observation_to_coordinate: tuple[tuple[str, Coordinate], ...]
    signature_to_hidden_name: tuple[tuple[DirectionWord, str], ...]
    contextual_variant_by_coordinate: tuple[tuple[Coordinate, str], ...]
    full_centers: tuple[tuple[Coordinate, MultiView], ...]


@dataclass(frozen=True, slots=True)
class WorldBundle:
    train_streams: tuple[TraceStream, ...]
    holdout_streams: tuple[TraceStream, ...]
    truth: HiddenTruth


__all__ = [
    "ActionOrder", "ActionVariant", "CoarseAction", "ContextualActionModel",
    "ContextualRule", "ControlResult", "Coordinate", "DirectionAtlas",
    "DirectionWord", "FiberSplit", "HiddenTruth", "HoldoutResult",
    "LearnedModel", "LocalZeroCell", "MotorEpisode", "MotorPoint",
    "MultiView", "Observation", "ObserverChart", "PartialAtlas",
    "RealSignalDiagnostic", "SegmentationResult", "StateCluster",
    "StateQuotient", "TraceSample", "TraceStream", "TransitionRecord",
    "Vector", "ViewChart", "WorldBundle",
]
