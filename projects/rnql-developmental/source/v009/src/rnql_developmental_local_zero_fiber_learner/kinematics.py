"""Recover local tangent loops and relation-specific zero cells."""
from __future__ import annotations

from fractions import Fraction
from hashlib import sha256
from itertools import pairwise

from relational_kernel.decision import Decision

from .exact import canonical_cycle_word, fraction_midpoint, signed_turn
from .model import (
    DirectionAtlas,
    LocalZeroCell,
    MotorEpisode,
    SegmentationResult,
    TraceStream,
)

DIRECTION_VECTORS = (
    (1, 0),
    (1, 1),
    (0, 1),
    (-1, 1),
    (-1, 0),
    (-1, -1),
    (0, -1),
    (1, -1),
)


def _displacements(stream: TraceStream) -> tuple[tuple[int, int], ...]:
    return tuple(
        (right.motor[0] - left.motor[0], right.motor[1] - left.motor[1])
        for left, right in pairwise(stream.samples)
    )


def learn_direction_atlas(streams: tuple[TraceStream, ...]) -> DirectionAtlas:
    ratios: set[Fraction] = set()
    for stream in streams:
        for dx, dy in _displacements(stream):
            ax, ay = abs(dx), abs(dy)
            major = max(ax, ay)
            if major == 0:
                continue
            ratios.add(Fraction(min(ax, ay), major))
    values = tuple(sorted(ratios))
    if len(values) < 2:
        return DirectionAtlas(
            status=Decision.ROUTE,
            axis_diagonal_cut=Fraction(0),
            low_ratio_max=Fraction(0),
            high_ratio_min=Fraction(0),
            direction_count=0,
            reasons=("MOTOR_TRACE_DOES_NOT_CONTAIN_TWO_SEPARABLE_DIRECTION_FAMILIES",),
        )
    gaps = tuple((right - left, left, right) for left, right in pairwise(values))
    largest = max(gap for gap, _, _ in gaps)
    winners = tuple((left, right) for gap, left, right in gaps if gap == largest)
    if len(winners) != 1:
        return DirectionAtlas(
            status=Decision.ROUTE,
            axis_diagonal_cut=Fraction(0),
            low_ratio_max=Fraction(0),
            high_ratio_min=Fraction(0),
            direction_count=0,
            reasons=("NO_UNIQUE_AXIS_DIAGONAL_RATIO_GAP",),
        )
    low, high = winners[0]
    return DirectionAtlas(
        status=Decision.PASS,
        axis_diagonal_cut=fraction_midpoint(low, high),
        low_ratio_max=low,
        high_ratio_min=high,
        direction_count=8,
        reasons=(
            "AXIS_AND_DIAGONAL_TANGENTS_ARE_SEPARATED_BY_THE_UNIQUE_LARGEST_RATIO_GAP",
            "THE_CUT_IS_INFERRED_FROM_THE_VISIBLE_MOTOR_TRACE",
        ),
    )


def quantize_direction(vector: tuple[int, int], atlas: DirectionAtlas) -> int:
    if atlas.status is not Decision.PASS:
        raise ValueError("direction atlas unavailable")
    x, y = vector
    if x == 0 and y == 0:
        raise ValueError("zero motor displacement has no direction")
    ax, ay = abs(x), abs(y)
    ratio = Fraction(min(ax, ay), max(ax, ay))
    if ratio < atlas.axis_diagonal_cut:
        if ax >= ay:
            return 0 if x > 0 else 4
        return 2 if y > 0 else 6
    if x > 0 and y > 0:
        return 1
    if x < 0 and y > 0:
        return 3
    if x < 0 and y < 0:
        return 5
    if x > 0 and y < 0:
        return 7
    # A component can be zero only for an axis-class vector.  Reaching this
    # branch means that the learned gap was inconsistent.
    raise ValueError("diagonal classification received a zero component")


def _compressed_directions(directions: tuple[int, ...]) -> tuple[int, ...]:
    output: list[int] = []
    for direction in directions:
        if not output or output[-1] != direction:
            output.append(direction)
    return tuple(output)


def _signature(directions: tuple[int, ...]) -> tuple[tuple[int, ...], int, int]:
    compressed = _compressed_directions(directions)
    if len(compressed) < 3 or compressed[0] != compressed[-1]:
        raise ValueError("episode is not a closed tangent loop")
    turns = tuple(signed_turn(left, right, 8) for left, right in pairwise(compressed))
    winding = sum(turns)
    orientation = 1 if winding > 0 else -1 if winding < 0 else 0
    # Rotation of the drawing is gauge; reversal is not.  The signed turn
    # word therefore preserves orientation in the action token.
    return canonical_cycle_word(turns), orientation, winding


def _zero_cell(
    stream: TraceStream,
    start_edge: int,
    end_edge: int,
    directions: tuple[int, ...],
) -> LocalZeroCell:
    displacements = _displacements(stream)[start_edge : end_edge + 1]
    energies = tuple(max(abs(dx), abs(dy)) ** 2 for dx, dy in displacements)
    peak = max(energies)
    peak_indices = tuple(index for index, value in enumerate(energies) if value == peak)
    if len(peak_indices) != 1:
        return LocalZeroCell(
            anchor_tick=Fraction(stream.samples[start_edge].tick),
            anchor_position=tuple(Fraction(value) for value in stream.samples[start_edge].motor),
            tangent_direction=directions[0],
            incoming_energy_current=0,
            outgoing_energy_current=0,
            energy_margin=0,
            local_frame_id="UNRESOLVED",
            status=Decision.ROUTE,
            reason="LOCAL_ENERGY_CURRENT_HAS_NO_UNIQUE_REVERSAL",
        )
    local = peak_indices[0]
    if local == 0 or local == len(energies) - 1:
        return LocalZeroCell(
            anchor_tick=Fraction(stream.samples[start_edge + local].tick),
            anchor_position=tuple(Fraction(value) for value in stream.samples[start_edge + local].motor),
            tangent_direction=directions[local],
            incoming_energy_current=0,
            outgoing_energy_current=0,
            energy_margin=0,
            local_frame_id="UNRESOLVED",
            status=Decision.ROUTE,
            reason="ENERGY_REVERSAL_LIES_ON_EPISODE_BOUNDARY",
        )
    incoming = energies[local] - energies[local - 1]
    outgoing = energies[local + 1] - energies[local]
    status = Decision.PASS if incoming > 0 and outgoing < 0 else Decision.ROUTE
    sample = stream.samples[start_edge + local]
    frame_payload = (
        stream.source_id,
        sample.tick,
        sample.motor,
        directions[local],
        incoming,
        outgoing,
    )
    frame_id = sha256(repr(frame_payload).encode("utf-8")).hexdigest()
    return LocalZeroCell(
        anchor_tick=Fraction(sample.tick),
        anchor_position=tuple(Fraction(value) for value in sample.motor),
        tangent_direction=directions[local],
        incoming_energy_current=incoming,
        outgoing_energy_current=outgoing,
        energy_margin=min(incoming, -outgoing) if status is Decision.PASS else 0,
        local_frame_id=frame_id,
        status=status,
        reason=(
            "RELATION_LOCAL_REFERENCE_IS_THE_UNIQUE_SIGN_REVERSAL_OF_DISCRETE_ENERGY_CURRENT"
            if status is Decision.PASS
            else "LOCAL_ENERGY_CURRENT_DOES_NOT_BREAK_BALANCE_TRANSVERSELY"
        ),
    )


def _segment_one(stream: TraceStream, atlas: DirectionAtlas) -> tuple[MotorEpisode, ...] | None:
    displacements = _displacements(stream)
    directions = tuple(quantize_direction(vector, atlas) for vector in displacements)
    episodes: list[MotorEpisode] = []
    start_edge = 0
    while start_edge < len(directions):
        start_direction = directions[start_edge]
        winding = 0
        end_edge = None
        for index in range(start_edge + 1, len(directions)):
            winding += signed_turn(directions[index - 1], directions[index], 8)
            if directions[index] == start_direction and abs(winding) == 8:
                end_edge = index
                break
        if end_edge is None:
            return None
        local_directions = directions[start_edge : end_edge + 1]
        signature, orientation, exact_winding = _signature(local_directions)
        zero = _zero_cell(stream, start_edge, end_edge, local_directions)
        if zero.status is not Decision.PASS:
            return None
        start_sample = start_edge
        end_sample = end_edge + 1
        pre_samples = stream.samples[start_sample:end_sample]
        if len(pre_samples) < 2:
            return None
        pairs = tuple(
            (left.views, right.views)
            for left, right in pairwise(pre_samples)
        )
        episodes.append(
            MotorEpisode(
                episode_id=f"{stream.source_id}:episode:{len(episodes)}",
                source_id=stream.source_id,
                start_sample=start_sample,
                end_sample=end_sample,
                start_tick=stream.samples[start_sample].tick,
                end_tick=stream.samples[end_sample].tick,
                signature=signature,
                orientation=orientation,
                winding=exact_winding,
                sample_count=end_sample - start_sample + 1,
                before_views=stream.samples[start_sample].views,
                after_views=stream.samples[end_sample].views,
                same_state_view_pairs=pairs,
                zero_cell=zero,
            )
        )
        start_edge = end_edge + 1
    return tuple(episodes)


def segment_streams(streams: tuple[TraceStream, ...]) -> SegmentationResult:
    atlas = learn_direction_atlas(streams)
    if atlas.status is not Decision.PASS:
        return SegmentationResult(
            status=Decision.ROUTE,
            direction_atlas=atlas,
            episodes=(),
            signature_count=0,
            unique_zero_positions=0,
            zero_cell_count=0,
            min_motor_step_linf=0,
            common_rest_point_found=False,
            reasons=atlas.reasons,
        )
    episodes: list[MotorEpisode] = []
    all_points: list[tuple[int, int]] = []
    step_sizes: list[int] = []
    for stream in sorted(streams, key=lambda item: item.source_id):
        all_points.extend(sample.motor for sample in stream.samples)
        step_sizes.extend(max(abs(dx), abs(dy)) for dx, dy in _displacements(stream))
        result = _segment_one(stream, atlas)
        if result is None:
            return SegmentationResult(
                status=Decision.ROUTE,
                direction_atlas=atlas,
                episodes=tuple(episodes),
                signature_count=len({item.signature for item in episodes}),
                unique_zero_positions=len({item.zero_cell.anchor_position for item in episodes}),
                zero_cell_count=len(episodes),
                min_motor_step_linf=min(step_sizes, default=0),
                common_rest_point_found=False,
                reasons=("UNINTERRUPTED_TRACE_COULD_NOT_BE_PARTITIONED_BY_CURVATURE_RETURN",),
            )
        episodes.extend(result)
    zero_positions = {episode.zero_cell.anchor_position for episode in episodes}
    common_points = len(all_points) != len(set(all_points))
    status = Decision.PASS if episodes and len(zero_positions) == len(episodes) and min(step_sizes) > 0 else Decision.BLOCK
    return SegmentationResult(
        status=status,
        direction_atlas=atlas,
        episodes=tuple(episodes),
        signature_count=len({item.signature for item in episodes}),
        unique_zero_positions=len(zero_positions),
        zero_cell_count=len(episodes),
        min_motor_step_linf=min(step_sizes),
        common_rest_point_found=common_points,
        reasons=(
            "EPISODES_CLOSE_IN_LOCAL_TANGENT_CURVATURE_SPACE_WITHOUT_A_SHARED_SPATIAL_REST_POINT",
            "EACH_EPISODE_RECEIVES_ITS_OWN_ENERGY_BALANCE_ZERO_CELL",
        ) if status is Decision.PASS else ("LOCAL_ZERO_CELLS_ARE_NOT_UNIQUE",),
    )


def segment_with_atlas(
    streams: tuple[TraceStream, ...],
    atlas: DirectionAtlas,
) -> SegmentationResult:
    """Apply the training-locked direction atlas to unseen traces."""
    if atlas.status is not Decision.PASS:
        return SegmentationResult(
            status=Decision.ROUTE,
            direction_atlas=atlas,
            episodes=(),
            signature_count=0,
            unique_zero_positions=0,
            zero_cell_count=0,
            min_motor_step_linf=0,
            common_rest_point_found=False,
            reasons=("TRAINING_DIRECTION_ATLAS_UNAVAILABLE",),
        )
    episodes: list[MotorEpisode] = []
    all_points: list[tuple[int, int]] = []
    step_sizes: list[int] = []
    for stream in sorted(streams, key=lambda item: item.source_id):
        all_points.extend(sample.motor for sample in stream.samples)
        step_sizes.extend(max(abs(dx), abs(dy)) for dx, dy in _displacements(stream))
        result = _segment_one(stream, atlas)
        if result is None:
            return SegmentationResult(
                status=Decision.ROUTE,
                direction_atlas=atlas,
                episodes=tuple(episodes),
                signature_count=len({item.signature for item in episodes}),
                unique_zero_positions=len({item.zero_cell.anchor_position for item in episodes}),
                zero_cell_count=len(episodes),
                min_motor_step_linf=min(step_sizes, default=0),
                common_rest_point_found=False,
                reasons=("UNSEEN_TRACE_FAILED_THE_TRAINING_LOCKED_CURVATURE_RETURN_CONTRACT",),
            )
        episodes.extend(result)
    zero_positions = {episode.zero_cell.anchor_position for episode in episodes}
    common_points = len(all_points) != len(set(all_points))
    passed = bool(episodes) and len(zero_positions) == len(episodes) and min(step_sizes, default=0) > 0
    return SegmentationResult(
        status=Decision.PASS if passed else Decision.BLOCK,
        direction_atlas=atlas,
        episodes=tuple(episodes),
        signature_count=len({item.signature for item in episodes}),
        unique_zero_positions=len(zero_positions),
        zero_cell_count=len(episodes),
        min_motor_step_linf=min(step_sizes, default=0),
        common_rest_point_found=common_points,
        reasons=(
            "UNSEEN_CONTINUOUS_TRACE_SEGMENTED_BY_THE_TRAINING_LOCKED_LOCAL_CURVATURE_ATLAS",
            "LOCAL_ZERO_CELLS_REMAIN_RELATION_SPECIFIC",
        ) if passed else ("UNSEEN_LOCAL_ZERO_CELLS_ARE_NOT_UNIQUE",),
    )


__all__ = [
    "DIRECTION_VECTORS", "learn_direction_atlas", "quantize_direction",
    "segment_streams", "segment_with_atlas",
]
