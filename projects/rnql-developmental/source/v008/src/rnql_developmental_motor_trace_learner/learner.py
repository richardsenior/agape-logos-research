"""End-to-end learner and pre-unblind holdout prediction."""
from __future__ import annotations

from dataclasses import replace

from relational_kernel.canonical import fingerprint
from relational_kernel.decision import Decision

from .actions import apply_word, build_motor_vocabulary, infer_noncommutative_algebra
from .exact import multiview_linf
from .model import (
    HiddenTruth,
    HoldoutResult,
    HoldoutWordResult,
    MotorTraceModel,
    StateQuotient,
    TraceStream,
)
from .motor import discover_identity, segment_streams
from .quotient import build_state_quotient


def learn(train_streams: tuple[TraceStream, ...]) -> MotorTraceModel:
    segmentation = segment_streams(train_streams)
    identity = discover_identity(segmentation)
    quotient = build_state_quotient(segmentation, identity)
    vocabulary = build_motor_vocabulary(segmentation, identity, quotient)
    algebra = infer_noncommutative_algebra(vocabulary, quotient)
    body = {
        "segmentation": segmentation,
        "identity": identity,
        "quotient": quotient,
        "vocabulary": vocabulary,
        "algebra": algebra,
    }
    return MotorTraceModel(
        segmentation=segmentation,
        identity=identity,
        quotient=quotient,
        vocabulary=vocabulary,
        algebra=algebra,
        pre_unblind_fingerprint=fingerprint(body),
    )


def decode_views(views: tuple[tuple[int, ...], ...], quotient: StateQuotient, radius: int) -> int | None:
    matches = [
        cluster.cluster_id
        for cluster in quotient.clusters
        if multiview_linf(views, cluster.representative_views) <= radius
    ]
    return matches[0] if len(matches) == 1 else None


def predict_holdout(
    model: MotorTraceModel,
    streams: tuple[TraceStream, ...],
) -> tuple[tuple[str, tuple[str, ...], int | None, int | None], ...]:
    """Return source, learned action word, predicted cluster, observed cluster.

    This function does not accept hidden labels or hidden states.
    """
    if (
        model.segmentation.status is not Decision.PASS
        or model.identity.status is not Decision.PASS
        or model.quotient.status is not Decision.PASS
        or model.vocabulary.status is not Decision.PASS
        or model.algebra.status is not Decision.PASS
    ):
        return ()
    action_by_signature = {item.signature: item for item in model.vocabulary.actions}
    action_by_id = {item.action_id: item for item in model.vocabulary.actions}
    output: list[tuple[str, tuple[str, ...], int | None, int | None]] = []
    for stream in sorted(streams, key=lambda item: item.source_id):
        segmented = segment_streams((stream,))
        if segmented.status is not Decision.PASS or not segmented.episodes:
            output.append((stream.source_id, (), None, None))
            continue
        learned_word: list[str] = []
        unknown = False
        for episode in segmented.episodes:
            action = action_by_signature.get(episode.signature)
            if action is None:
                unknown = True
                break
            learned_word.append(action.action_id)
        start = decode_views(segmented.episodes[0].before_views, model.quotient, model.identity.within_radius)
        observed = decode_views(segmented.episodes[-1].after_views, model.quotient, model.identity.within_radius)
        if unknown or start is None:
            predicted = None
        else:
            predicted = apply_word(start, tuple(action_by_id[action_id].permutation for action_id in learned_word))
        output.append((stream.source_id, tuple(learned_word), predicted, observed))
    return tuple(output)


def score_holdout(
    model: MotorTraceModel,
    streams: tuple[TraceStream, ...],
    truth: HiddenTruth,
) -> HoldoutResult:
    predictions = predict_holdout(model, streams)
    expected_by_source = dict(truth.holdout_expected_names)
    hidden_name_by_signature = dict(truth.gesture_name_by_signature)
    action_by_id = {item.action_id: item for item in model.vocabulary.actions}
    word_results: list[HoldoutWordResult] = []
    episode_correct = 0
    episode_total = 0
    endpoint_correct = 0
    endpoint_total = 0
    for source_id, learned_word, predicted, observed in predictions:
        expected_names = expected_by_source[source_id]
        learned_names = tuple(hidden_name_by_signature[action_by_id[action_id].signature] for action_id in learned_word)
        episode_correct += sum(left == right for left, right in zip(learned_names, expected_names, strict=True))
        episode_total += len(expected_names)
        endpoint_total += 1
        endpoint_correct += int(predicted is not None and predicted == observed)
        status = Decision.PASS if predicted is not None and predicted == observed else Decision.BLOCK
        word_results.append(
            HoldoutWordResult(
                probe_id=source_id,
                word_length=len(expected_names),
                predicted_cluster=predicted,
                observed_cluster=observed,
                status=status,
                reason=(
                    "UNLABELED_TIME_WARPED_MOTOR_WORD_PREDICTS_THE_OBSERVED_WORLD_ENDPOINT"
                    if status is Decision.PASS
                    else "MOTOR_WORD_COULD_NOT_BE_CLASSIFIED_OR_PREDICTED"
                ),
            )
        )
    status = (
        Decision.PASS
        if episode_correct == episode_total and endpoint_correct == endpoint_total and endpoint_total == len(streams)
        else Decision.BLOCK
    )
    return HoldoutResult(
        status=status,
        episode_classification_correct=episode_correct,
        episode_classification_total=episode_total,
        endpoint_predictions_correct=endpoint_correct,
        endpoint_predictions_total=endpoint_total,
        word_results=tuple(word_results),
        reasons=(
            "HOLDOUT_USES_UNSEEN_TIME_WARPS_AND_UNSEEN_COMPOSITE_WORDS",
            "ENDPOINTS_ARE_PREDICTED_BEFORE_HIDDEN_GESTURE_NAMES_ARE_READ",
        ),
    )


__all__ = ["decode_views", "learn", "predict_holdout", "score_holdout"]
