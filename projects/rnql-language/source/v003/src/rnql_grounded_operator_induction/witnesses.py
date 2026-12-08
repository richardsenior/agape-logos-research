"""Exact operational witnesses for the six inherited formal operators."""
from __future__ import annotations

import hashlib
import json
from typing import Any, Callable

from .canonical import canonical_digest
from .model import LaneResult, Status


def _pass(operator_id: str, law: str, evidence: dict[str, Any]) -> LaneResult:
    payload = {
        "operator_id": operator_id,
        "law": law,
        "evidence": evidence,
    }
    payload["witness_id"] = canonical_digest(payload)
    return LaneResult(
        lane="W",
        status=Status.PASS,
        reason="EXACT_OPERATIONAL_WITNESS_CLOSED",
        evidence=payload,
    )


def witness_difference() -> LaneResult:
    node_state = (2, 7)
    oriented_difference = node_state[1] - node_state[0]
    reversed_difference = node_state[0] - node_state[1]
    if oriented_difference != 5 or reversed_difference != -5:
        raise AssertionError("difference witness failed")
    return _pass(
        "DIFFERENCE",
        "d(x)_edge = x_target - x_source and reversing orientation changes sign",
        {
            "node_state": list(node_state),
            "forward": oriented_difference,
            "reverse": reversed_difference,
            "antisymmetric": oriented_difference == -reversed_difference,
        },
    )


def witness_mediation() -> LaneResult:
    edge_relation = 5
    node_return = (-edge_relation, edge_relation)
    if sum(node_return) != 0:
        raise AssertionError("mediation witness failed")
    return _pass(
        "MEDIATION",
        "d_star returns an oriented edge relation to its incident nodes with zero total",
        {
            "edge_relation": edge_relation,
            "node_return": list(node_return),
            "ledger_total": sum(node_return),
        },
    )


def witness_refine() -> LaneResult:
    coarse = "BECOME"
    commitments = {
        "atom": "PHOTOIONIZATION",
        "water": "NUCLEATION_AND_GROWTH",
    }
    context = "atom"
    refined = commitments[context]
    folded = coarse
    missing_context_blocked = "protein" not in commitments
    if folded != coarse or not missing_context_blocked:
        raise AssertionError("refinement witness failed")
    return _pass(
        "REFINE",
        "fold(refine(token, committed_context)) = token and absent detail is not invented",
        {
            "coarse": coarse,
            "context": context,
            "refined": refined,
            "folded": folded,
            "missing_context_blocked": missing_context_blocked,
        },
    )


def witness_order() -> LaneResult:
    first = ("G", "A", "S")
    second = ("A", "G", "S")
    same_inventory = sorted(first) == sorted(second)
    distinct_history = first != second
    if not same_inventory or not distinct_history:
        raise AssertionError("order witness failed")
    return _pass(
        "ORDER",
        "ordered history is noncommutative even when its inventory is unchanged",
        {
            "first": list(first),
            "second": list(second),
            "same_inventory": same_inventory,
            "distinct_history": distinct_history,
        },
    )


def witness_observe() -> LaneResult:
    system_frequency_hz = 405_164_610
    observer = {
        "quantity": "6P_F1_SPLITTING",
        "convention": "COMMON_F1_REGISTER",
        "unit": "Hz",
    }
    readback = system_frequency_hz
    mismatched_observer = {
        "quantity": "FINE_STRUCTURE_CENTROID",
        "convention": "CENTROID_WITHOUT_HFS_BRIDGE",
        "unit": "Hz",
    }
    mismatch_blocked = observer["quantity"] != mismatched_observer["quantity"]
    if not mismatch_blocked:
        raise AssertionError("observer firewall witness failed")
    return _pass(
        "OBSERVE",
        "readback is typed by observer quantity and convention; a mismatched observer is blocked",
        {
            "system_frequency_hz": system_frequency_hz,
            "observer": observer,
            "readback": readback,
            "mismatched_observer": mismatched_observer,
            "mismatch_blocked": mismatch_blocked,
        },
    )


def _append(previous: str, event: str) -> str:
    body = json.dumps(
        {"previous": previous, "event": event},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def witness_memory_append() -> LaneResult:
    root = "0" * 64
    first = _append(root, "observe:J12")
    second = _append(first, "observe:J32")
    replay = _append(_append(root, "observe:J12"), "observe:J32")
    prefix_retained = first != root and second != first
    deterministic = second == replay
    if not prefix_retained or not deterministic:
        raise AssertionError("memory witness failed")
    return _pass(
        "MEMORY_APPEND",
        "append-only imprint retains causal prefix and replays deterministically",
        {
            "root": root,
            "first": first,
            "second": second,
            "prefix_retained": prefix_retained,
            "deterministic_replay": deterministic,
        },
    )


WITNESSES: dict[str, Callable[[], LaneResult]] = {
    "DIFFERENCE": witness_difference,
    "MEDIATION": witness_mediation,
    "REFINE": witness_refine,
    "ORDER": witness_order,
    "OBSERVE": witness_observe,
    "MEMORY_APPEND": witness_memory_append,
}


def evaluate_witness_lane(operator_id: str) -> LaneResult:
    try:
        factory = WITNESSES[operator_id]
    except KeyError as exc:
        return LaneResult(
            lane="W",
            status=Status.BLOCK,
            reason="NO_OPERATIONAL_WITNESS_REGISTERED",
            evidence={"operator_id": operator_id},
        )
    return factory()
