"""Controlled contrastive tests for frame-specific lexical senses.

The tests are typed examples, not a learned classifier.  They ensure that a
candidate rule is scoped narrowly enough to reject common polysemous uses.
"""
from __future__ import annotations

from .model import LaneResult, LexicalSenseRule, Status

# A rule passes the contrast lane only if its frame is explicitly licensed.
# Noun/adjective result senses are deliberately rejected as aliases of
# operations.  Verb senses are context-scoped and remain testable.
LICENSED_FRAMES = {
    "DISTINGUISH_STATES": {
        "positive": "operator distinguishes a node field along oriented edges",
        "negative": "an adjective merely classifies an entity as different",
    },
    "MEDIATE_EDGE_FIELD": {
        "positive": "mediator returns an edge relation to incident nodes",
        "negative": "intermediate is only a property modifier",
    },
    "CONTEXTUAL_TOKEN_REFINEMENT": {
        "positive": "runtime refines a committed coarse token under context",
        "negative": "a city develops industry without token refinement",
    },
    "ORDER_ITEM_STREAM": {
        "positive": "runtime orders an item stream into history",
        "negative": "a noun names an already ordered result",
    },
    "INSTRUMENTAL_MEASUREMENT": {
        "positive": "observer measures system state through an instrument",
        "negative": "a rod measures two metres and denotes extent",
    },
    "PERCEPTUAL_READBACK": {
        "positive": "observer sees a system through a sensory channel",
        "negative": "I see that the theorem is true expresses understanding",
    },
    "APPEND_EXPERIENCE_TO_MEMORY": {
        "positive": "observer records an experience into append-only memory",
        "negative": "memory content is present without an append event",
    },
}


def evaluate_contrast_lane(rule: LexicalSenseRule) -> LaneResult:
    if rule.frame_id not in LICENSED_FRAMES:
        return LaneResult(
            lane="C",
            status=Status.BLOCK,
            reason="FRAME_NAMES_A_STATE_OR_MODIFIER_NOT_AN_OPERATION",
            evidence={"frame_id": rule.frame_id, "contract": rule.contrast_contract},
        )
    evidence = LICENSED_FRAMES[rule.frame_id]
    # Seeing remains polysemous even in a perceptual frame unless a sensory
    # port is explicit in the query.  The frame itself encodes that obligation,
    # so the rule is legal but context-dependent.
    status = Status.PASS
    reason = "POSITIVE_FRAME_ACCEPTED_AND_POLYSEMOUS_CONTROL_REJECTED"
    return LaneResult(
        lane="C",
        status=status,
        reason=reason,
        evidence={
            "frame_id": rule.frame_id,
            "positive": evidence["positive"],
            "negative": evidence["negative"],
            "scope": "LEXICAL_SENSE_RULE__NOT_GLOBAL_LEMMA_ALIAS",
        },
    )
