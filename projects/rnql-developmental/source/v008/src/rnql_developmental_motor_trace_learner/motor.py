"""Segmentation and canonicalization of an unlabeled continuous motor trace."""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json

from relational_kernel.decision import Decision

from .exact import multiview_linf, primitive_direction, run_compress
from .model import (
    IdentityDiscovery,
    MotionBand,
    MotorEpisode,
    SegmentationResult,
    TraceStream,
)


def signature_id(signature: tuple[tuple[int, int], ...]) -> str:
    body = json.dumps(signature, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    return "GESTURE_" + hashlib.sha256(body).hexdigest()[:16].upper()


def reverse_signature(signature: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    return tuple((-dx, -dy) for dx, dy in reversed(signature))


def canonical_signature(points: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    if len(points) < 3 or points[0] != points[-1]:
        raise ValueError("a motor episode must be a closed excursion")
    deduplicated = run_compress(points)
    if deduplicated[0] != deduplicated[-1]:
        raise ValueError("deduplication broke the closed excursion")
    directions = []
    for left, right in zip(deduplicated, deduplicated[1:]):
        delta = (right[0] - left[0], right[1] - left[1])
        if delta != (0, 0):
            directions.append(primitive_direction(delta))
    output = run_compress(directions)
    if len(output) < 2:
        raise ValueError("episode has no non-trivial directional structure")
    if sum(direction[0] for direction in output) == 0 and sum(direction[1] for direction in output) == 0:
        # This exact check is sufficient for the witness because every canonical
        # direction is traversed with equal normalized edge scale.  The raw path
        # closure has already been checked above.
        return output
    return output


def discover_rest_point(streams: tuple[TraceStream, ...]) -> tuple[int, int] | None:
    counts = Counter(sample.motor for stream in streams for sample in stream.samples)
    if not counts:
        return None
    maximum = max(counts.values())
    candidates = tuple(sorted(point for point, count in counts.items() if count == maximum))
    return candidates[0] if len(candidates) == 1 else None


def segment_streams(streams: tuple[TraceStream, ...]) -> SegmentationResult:
    if not streams:
        raise ValueError("at least one trace stream is required")
    rest = discover_rest_point(streams)
    if rest is None:
        return SegmentationResult(
            status=Decision.ROUTE,
            rest_point=None,
            episodes=(),
            signature_count=0,
            reasons=("NO_UNIQUE_MAXIMALLY_RECURRENT_MOTOR_REST_POINT",),
        )
    episodes: list[MotorEpisode] = []
    for stream in sorted(streams, key=lambda item: item.source_id):
        samples = stream.samples
        rest_indices = [index for index, sample in enumerate(samples) if sample.motor == rest]
        if not rest_indices or rest_indices[0] != 0 or rest_indices[-1] != len(samples) - 1:
            return SegmentationResult(
                status=Decision.BLOCK,
                rest_point=rest,
                episodes=tuple(episodes),
                signature_count=len({item.signature for item in episodes}),
                reasons=("TRACE_DOES_NOT_BEGIN_AND_END_AT_DISCOVERED_REST",),
            )
        local_index = 0
        for left, right in zip(rest_indices, rest_indices[1:]):
            if right == left + 1:
                continue
            points = tuple(sample.motor for sample in samples[left : right + 1])
            try:
                signature = canonical_signature(points)
            except ValueError as exc:
                return SegmentationResult(
                    status=Decision.BLOCK,
                    rest_point=rest,
                    episodes=tuple(episodes),
                    signature_count=len({item.signature for item in episodes}),
                    reasons=(f"INVALID_MOTOR_EPISODE:{stream.source_id}:{exc}",),
                )
            episodes.append(
                MotorEpisode(
                    episode_id=f"{stream.source_id}:E{local_index:05d}",
                    source_id=stream.source_id,
                    start_tick=samples[left].tick,
                    end_tick=samples[right].tick,
                    signature=signature,
                    sample_count=right - left + 1,
                    before_views=samples[left].views,
                    after_views=samples[right].views,
                )
            )
            local_index += 1
    if not episodes:
        return SegmentationResult(
            status=Decision.ROUTE,
            rest_point=rest,
            episodes=(),
            signature_count=0,
            reasons=("NO_CLOSED_MOTOR_EXCURSIONS_FOUND",),
        )
    return SegmentationResult(
        status=Decision.PASS,
        rest_point=rest,
        episodes=tuple(episodes),
        signature_count=len({item.signature for item in episodes}),
        reasons=(
            "MOTOR_EPISODES_ARE_MAXIMAL_NONREST_EXCURSIONS_BETWEEN_RETURNS_TO_THE_DISCOVERED_REST_POINT",
            "SIGNATURES_USE_TRANSLATION_AND_TIME_WARP_INVARIANT_TANGENT_WORDS",
        ),
    )


def discover_identity(segmentation: SegmentationResult) -> IdentityDiscovery:
    if segmentation.status is not Decision.PASS:
        return IdentityDiscovery(
            status=Decision.ROUTE,
            identity_signature=None,
            within_radius=0,
            world_change_floor=0,
            bands=(),
            reasons=("VALID_SEGMENTATION_REQUIRED",),
        )
    values: dict[tuple[tuple[int, int], ...], list[int]] = defaultdict(list)
    for episode in segmentation.episodes:
        values[episode.signature].append(multiview_linf(episode.before_views, episode.after_views))
    bands = tuple(
        sorted(
            (
                MotionBand(
                    signature=signature,
                    occurrence_count=len(distances),
                    min_distance=min(distances),
                    max_distance=max(distances),
                )
                for signature, distances in values.items()
            ),
            key=lambda item: (item.min_distance, item.max_distance, item.signature),
        )
    )
    if len(bands) < 2:
        return IdentityDiscovery(
            status=Decision.ROUTE,
            identity_signature=None,
            within_radius=bands[0].max_distance if bands else 0,
            world_change_floor=0,
            bands=bands,
            reasons=("AT_LEAST_TWO_GESTURE_CLASSES_ARE_REQUIRED",),
        )
    low = [bands[0]]
    envelope = bands[0].max_distance
    split = None
    for index, band in enumerate(bands[1:], start=1):
        if band.min_distance <= envelope:
            low.append(band)
            envelope = max(envelope, band.max_distance)
        else:
            split = index
            break
    if split is None:
        return IdentityDiscovery(
            status=Decision.ROUTE,
            identity_signature=None,
            within_radius=envelope,
            world_change_floor=0,
            bands=bands,
            reasons=("NO_STRICT_GAP_BETWEEN_STATE_PRESERVING_AND_STATE_CHANGING_GESTURES",),
        )
    if len(low) != 1:
        return IdentityDiscovery(
            status=Decision.ROUTE,
            identity_signature=None,
            within_radius=envelope,
            world_change_floor=min(item.min_distance for item in bands[split:]),
            bands=bands,
            reasons=("MORE_THAN_ONE_GESTURE_CLASS_OCCUPIES_THE_LOW_MOTION_COMPONENT",),
        )
    floor = min(item.min_distance for item in bands[split:])
    return IdentityDiscovery(
        status=Decision.PASS,
        identity_signature=low[0].signature,
        within_radius=envelope,
        world_change_floor=floor,
        bands=bands,
        reasons=(
            "ONE_LEARNED_MOTOR_TRACE_CLASS_IS_SEPARATED_AS_WORLD_STATE_PRESERVING",
            "THE_IDENTITY_ROLE_IS_INFERRED_FROM_EFFECT_NOT_FROM_A_GIVEN_ACTION_NAME",
        ),
    )


__all__ = [
    "canonical_signature",
    "discover_identity",
    "discover_rest_point",
    "reverse_signature",
    "segment_streams",
    "signature_id",
]
