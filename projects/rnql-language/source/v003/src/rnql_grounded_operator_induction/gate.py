"""Four-lane D+T+C+W promotion gate."""
from __future__ import annotations

from .canonical import canonical_digest
from .contrast_lane import evaluate_contrast_lane
from .dependency_lane import evaluate_dependency_lane
from .model import GroundingDecision, LaneResult, LexicalSenseRule, Status
from .registry import load_sense_rules, operator_map
from .type_lane import evaluate_type_lane
from .witnesses import evaluate_witness_lane


def decide(rule: LexicalSenseRule) -> GroundingDecision:
    operators = operator_map()
    try:
        operator = operators[rule.operator_id]
    except KeyError:
        lanes = (
            LaneResult("D", Status.BLOCK, "UNKNOWN_FORMAL_OPERATOR", {}),
            LaneResult("T", Status.BLOCK, "UNKNOWN_FORMAL_OPERATOR", {}),
            LaneResult("C", Status.BLOCK, "UNKNOWN_FORMAL_OPERATOR", {}),
            LaneResult("W", Status.BLOCK, "UNKNOWN_FORMAL_OPERATOR", {}),
        )
        status = Status.BLOCK
        reason = "FORMAL_OPERATOR_NOT_IN_FROZEN_REGISTRY"
        prime = 0
    else:
        lanes = (
            evaluate_dependency_lane(rule),
            evaluate_type_lane(rule, operator),
            evaluate_contrast_lane(rule),
            evaluate_witness_lane(rule.operator_id),
        )
        by_lane = {lane.lane: lane for lane in lanes}
        hard_block = any(by_lane[name].status is Status.BLOCK for name in ("T", "C", "W"))
        if hard_block:
            status = Status.BLOCK
            reason = "HARD_GROUNDING_LANE_BLOCKED"
        elif all(lane.status is Status.PASS for lane in lanes):
            status = Status.PASS
            reason = "D_T_C_W_ALL_PASS"
        else:
            status = Status.ROUTE
            reason = "GROUNDING_INCOMPLETE_WITHOUT_HARD_CONTRADICTION"
        prime = operator.prime
    identity = {
        "sense_id": rule.sense_id,
        "operator_id": rule.operator_id,
        "prime": prime,
        "lexical_key": rule.key,
        "frame_id": rule.frame_id,
        "lanes": [
            {
                "lane": lane.lane,
                "status": lane.status.value,
                "reason": lane.reason,
            }
            for lane in lanes
        ],
    }
    return GroundingDecision(
        sense_id=rule.sense_id,
        operator_id=rule.operator_id,
        prime=prime,
        lexical_key=rule.key,
        frame_id=rule.frame_id,
        lanes=lanes,
        status=status,
        reason=reason,
        promoted=status is Status.PASS,
        token_id=canonical_digest(identity),
    )


def all_decisions() -> tuple[GroundingDecision, ...]:
    return tuple(decide(rule) for rule in load_sense_rules())
