"""Training-only orchestration for the local-zero/fiber-splitting gate."""
from __future__ import annotations

from relational_kernel.canonical import fingerprint

from .actions import split_action_fibers
from .atlas import recover_partial_atlas
from .chart import learn_observer_chart
from .contextual import learn_contextual_action
from .kinematics import segment_streams
from .model import LearnedModel, TraceStream, TransitionRecord
from .quotient import records_from_episodes, recover_state_quotient


def learn(streams: tuple[TraceStream, ...]) -> tuple[LearnedModel, tuple[TransitionRecord, ...]]:
    segmentation = segment_streams(streams)
    records, observations, same_pairs = records_from_episodes(segmentation.episodes)
    quotient = recover_state_quotient(records, observations, same_pairs)
    split = split_action_fibers(records, quotient)
    atlas = recover_partial_atlas(split, quotient)
    contextual_action = learn_contextual_action(records, quotient, split, atlas)
    chart = learn_observer_chart(quotient, atlas)
    body = {
        "segmentation": segmentation,
        "quotient": quotient,
        "split": split,
        "atlas": atlas,
        "contextual_action": contextual_action,
        "chart": chart,
    }
    return LearnedModel(
        segmentation=segmentation,
        quotient=quotient,
        split=split,
        atlas=atlas,
        contextual_action=contextual_action,
        chart=chart,
        pre_unblind_fingerprint=fingerprint(body),
    ), records


__all__ = ["learn"]
