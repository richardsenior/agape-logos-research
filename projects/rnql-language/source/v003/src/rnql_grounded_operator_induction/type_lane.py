"""Exact type-unification lane."""
from __future__ import annotations

from .model import LaneResult, LexicalSenseRule, FormalOperator, Status


def evaluate_type_lane(rule: LexicalSenseRule, operator: FormalOperator) -> LaneResult:
    if rule.operator_id != operator.operator_id:
        return LaneResult(
            lane="T",
            status=Status.BLOCK,
            reason="OPERATOR_ID_MISMATCH",
            evidence={"rule": rule.operator_id, "operator": operator.operator_id},
        )
    if rule.signature == operator.signature:
        return LaneResult(
            lane="T",
            status=Status.PASS,
            reason="EXACT_SIGNATURE_UNIFICATION",
            evidence={
                "sense_signature": rule.signature.canonical,
                "operator_signature": operator.signature.canonical,
            },
        )
    return LaneResult(
        lane="T",
        status=Status.BLOCK,
        reason="LEXICAL_FRAME_DENOTES_A_RESULT_OR_PREDICATE_NOT_THE_OPERATOR",
        evidence={
            "sense_signature": rule.signature.canonical,
            "operator_signature": operator.signature.canonical,
        },
    )
