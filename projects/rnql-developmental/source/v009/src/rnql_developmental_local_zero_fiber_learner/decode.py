"""Decode unseen traces through the frozen local-zero, atlas and chart model."""
from __future__ import annotations

from collections import defaultdict

from relational_kernel.decision import Decision

from .atlas import coordinate_delta
from .contextual import rule_for_coordinate
from .exact import advance, multiview_linf
from .kinematics import segment_with_atlas
from .model import (
    ContextualActionModel,
    FiberSplit,
    HiddenTruth,
    HoldoutResult,
    LearnedModel,
    MultiView,
    ObserverChart,
    PartialAtlas,
    StateQuotient,
    TraceStream,
    TransitionRecord,
)
from .quotient import records_from_episodes


def decode_views(
    views: MultiView,
    chart: ObserverChart,
    *,
    center_radius: int,
    view_indices: tuple[int, ...] | None = None,
) -> tuple[int, ...] | None:
    """Return one atlas coordinate only when the selected views identify it."""
    if chart.status is not Decision.PASS:
        return None
    if view_indices is None:
        view_indices = tuple(range(len(views)))
    selected = tuple(views[index] for index in view_indices)
    candidates: list[tuple[int, tuple[int, ...]]] = []
    for coordinate, center in chart.predicted_centers:
        selected_center = tuple(center[index] for index in view_indices)
        distance = multiview_linf(selected, selected_center)
        if distance <= center_radius:
            candidates.append((distance, coordinate))
    if not candidates:
        return None
    best_distance = min(distance for distance, _ in candidates)
    best = tuple(sorted(coordinate for distance, coordinate in candidates if distance == best_distance))
    return best[0] if len(best) == 1 else None


def _gauge_translation(
    quotient: StateQuotient,
    atlas: PartialAtlas,
    truth: HiddenTruth,
) -> tuple[int, ...]:
    truth_map = dict(truth.observation_to_coordinate)
    cluster_map = dict(quotient.observation_to_cluster)
    model_coords = dict(atlas.coordinates)
    lengths = tuple(item.order for item in atlas.action_orders)
    translations: set[tuple[int, ...]] = set()
    for observation_id, cluster in cluster_map.items():
        hidden = truth_map.get(observation_id)
        if hidden is None:
            continue
        model = model_coords[cluster]
        translations.add(
            tuple((h - m) % length for h, m, length in zip(hidden, model, lengths, strict=True))
        )
    if len(translations) != 1:
        raise AssertionError("learned atlas is not related to hidden coordinates by one translation gauge")
    return next(iter(translations))


def _hidden_to_model(
    hidden: tuple[int, ...],
    translation: tuple[int, ...],
    lengths: tuple[int, ...],
) -> tuple[int, ...]:
    return tuple(
        (value - shift) % length
        for value, shift, length in zip(hidden, translation, lengths, strict=True)
    )


def _model_to_hidden(
    model: tuple[int, ...],
    translation: tuple[int, ...],
    lengths: tuple[int, ...],
) -> tuple[int, ...]:
    return tuple(
        (value + shift) % length
        for value, shift, length in zip(model, translation, lengths, strict=True)
    )


def _signature_deltas(
    records: tuple[TransitionRecord, ...],
    quotient: StateQuotient,
    atlas: PartialAtlas,
    split: FiberSplit,
) -> dict[tuple[int, ...], tuple[tuple[int, ...], ...]]:
    observation_to_cluster = dict(quotient.observation_to_cluster)
    coordinates = dict(atlas.coordinates)
    lengths = tuple(item.order for item in atlas.action_orders)
    values: dict[tuple[int, ...], set[tuple[int, ...]]] = defaultdict(set)
    for record in records:
        source = coordinates[observation_to_cluster[record.before.observation_id]]
        target = coordinates[observation_to_cluster[record.after.observation_id]]
        values[record.coarse_signature].add(coordinate_delta(source, target, lengths))
    return {signature: tuple(sorted(deltas)) for signature, deltas in values.items()}


def predict_target(
    source: tuple[int, ...],
    signature: tuple[int, ...],
    model: LearnedModel,
    training_records: tuple[TransitionRecord, ...],
) -> tuple[tuple[int, ...] | None, str | None]:
    lengths = tuple(item.order for item in model.atlas.action_orders)
    parent_signature = None
    if model.split.split_parent_id is not None:
        parent_signature = next(
            item.signature
            for item in model.split.coarse_actions
            if item.action_id == model.split.split_parent_id
        )
    if signature == parent_signature:
        rule = rule_for_coordinate(model.contextual_action, source)
        if rule is None:
            return None, None
        target = tuple(
            (value + step) % length
            for value, step, length in zip(source, rule.delta, lengths, strict=True)
        )
        return target, rule.variant_id
    deltas = _signature_deltas(
        training_records,
        model.quotient,
        model.atlas,
        model.split,
    ).get(signature, ())
    if len(deltas) != 1:
        return None, None
    delta = deltas[0]
    target = tuple(
        (value + step) % length
        for value, step, length in zip(source, delta, lengths, strict=True)
    )
    return target, None


def evaluate_holdout(
    model: LearnedModel,
    training_records: tuple[TransitionRecord, ...],
    holdout_streams: tuple[TraceStream, ...],
    truth: HiddenTruth,
) -> tuple[HoldoutResult, dict[str, object]]:
    if any(
        status is not Decision.PASS
        for status in (
            model.segmentation.status,
            model.quotient.status,
            model.split.status,
            model.atlas.status,
            model.contextual_action.status,
            model.chart.status,
        )
    ):
        return HoldoutResult(
            status=Decision.ROUTE,
            segmented_episodes=0,
            expected_episodes=len(holdout_streams),
            decoded_endpoints=0,
            total_endpoints=2 * len(holdout_streams),
            legal_transitions=0,
            total_transitions=len(holdout_streams),
            missing_centers_exact=0,
            missing_centers_total=len(model.atlas.missing_coordinates),
            contextual_variants_correct=0,
            contextual_variants_total=0,
            reasons=("TRAINING_MODEL_NOT_CLOSED",),
        ), {}

    segmentation = segment_with_atlas(holdout_streams, model.segmentation.direction_atlas)
    holdout_records, _, _ = records_from_episodes(segmentation.episodes)
    lengths = tuple(item.order for item in model.atlas.action_orders)
    translation = _gauge_translation(model.quotient, model.atlas, truth)
    hidden_by_observation = dict(truth.observation_to_coordinate)
    hidden_variant_by_coordinate = dict(truth.contextual_variant_by_coordinate)
    signature_to_hidden = dict(truth.signature_to_hidden_name)

    decoded_endpoints = 0
    legal_transitions = 0
    contextual_correct = 0
    contextual_total = 0
    rows: list[dict[str, object]] = []
    for record in holdout_records:
        source = decode_views(
            record.before.views,
            model.chart,
            center_radius=model.quotient.center_radius,
        )
        target = decode_views(
            record.after.views,
            model.chart,
            center_radius=model.quotient.center_radius,
        )
        expected_source_hidden = hidden_by_observation[record.before.observation_id]
        expected_target_hidden = hidden_by_observation[record.after.observation_id]
        expected_source = _hidden_to_model(expected_source_hidden, translation, lengths)
        expected_target = _hidden_to_model(expected_target_hidden, translation, lengths)
        decoded_endpoints += int(source == expected_source) + int(target == expected_target)
        predicted = None
        variant_id = None
        if source is not None:
            predicted, variant_id = predict_target(source, record.coarse_signature, model, training_records)
        legal = predicted == target == expected_target
        legal_transitions += int(legal)

        hidden_action = signature_to_hidden.get(record.coarse_signature)
        variant_match: bool | None = None
        if hidden_action == "A_CONTEXTUAL":
            contextual_total += 1
            expected_variant = hidden_variant_by_coordinate[expected_source_hidden]
            expected_period = 3 if expected_variant.endswith("3") else 12
            variant_match = variant_id is not None and variant_id.endswith(f"_{expected_period}")
            contextual_correct += int(variant_match)
        rows.append(
            {
                "record_id": record.record_id,
                "signature": record.coarse_signature,
                "hidden_action_post_unblind": hidden_action,
                "decoded_source": source,
                "decoded_target": target,
                "expected_source": expected_source,
                "expected_target": expected_target,
                "predicted_target": predicted,
                "variant_id": variant_id,
                "variant_match": variant_match,
                "legal": legal,
            }
        )

    predicted_centers = dict(model.chart.predicted_centers)
    true_centers = dict(truth.full_centers)
    missing_exact = 0
    missing_rows: list[dict[str, object]] = []
    for model_coordinate in model.atlas.missing_coordinates:
        hidden_coordinate = _model_to_hidden(model_coordinate, translation, lengths)
        predicted = predicted_centers[model_coordinate]
        expected = true_centers[hidden_coordinate]
        match = predicted == expected
        missing_exact += int(match)
        missing_rows.append(
            {
                "model_coordinate": model_coordinate,
                "hidden_coordinate_post_unblind": hidden_coordinate,
                "predicted_center": predicted,
                "expected_center": expected,
                "match": match,
            }
        )

    passed = (
        segmentation.status is Decision.PASS
        and len(holdout_records) == len(holdout_streams)
        and decoded_endpoints == 2 * len(holdout_records)
        and legal_transitions == len(holdout_records)
        and missing_exact == len(model.atlas.missing_coordinates)
        and contextual_correct == contextual_total
    )
    result = HoldoutResult(
        status=Decision.PASS if passed else Decision.BLOCK,
        segmented_episodes=len(holdout_records),
        expected_episodes=len(holdout_streams),
        decoded_endpoints=decoded_endpoints,
        total_endpoints=2 * len(holdout_records),
        legal_transitions=legal_transitions,
        total_transitions=len(holdout_records),
        missing_centers_exact=missing_exact,
        missing_centers_total=len(model.atlas.missing_coordinates),
        contextual_variants_correct=contextual_correct,
        contextual_variants_total=contextual_total,
        reasons=(
            "UNSEEN_MOVING_ZERO_TRACES_DECODED_WITH_THE_TRAINING_LOCKED_DIRECTION_ATLAS",
            "MISSING_STATE_CENTERS_AND_CONTEXTUAL_ACTION_VARIANTS_PREDICTED_BEFORE_UNBLIND",
        ) if passed else ("HELDOUT_LOCAL_ZERO_FIBER_PREDICTION_FAILED",),
    )
    return result, {
        "gauge_translation_post_unblind": translation,
        "segmentation": segmentation,
        "transition_rows": rows,
        "missing_center_rows": missing_rows,
    }


__all__ = ["decode_views", "evaluate_holdout", "predict_target"]
