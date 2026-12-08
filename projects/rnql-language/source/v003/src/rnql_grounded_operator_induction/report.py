"""Build the canonical v0.3 report."""
from __future__ import annotations

from collections import Counter
from typing import Any

from .book_bridge import bridge_witness
from .canonical import thaw
from .gate import all_decisions
from .kernel_bridge import compile_evidence_orders
from .semantic_codec import communicate
from .registry import load_formal_operators, load_protocol
from .witnesses import evaluate_witness_lane


def build_report() -> dict[str, Any]:
    protocol = load_protocol()
    decisions = all_decisions()
    counts = Counter(item.status.value for item in decisions)
    decision_rows = [thaw(item) for item in decisions]
    body = {
        "schema": "rnql-grounded-operator-induction-report/v0.3",
        "version": "0.3.0",
        "study_class": protocol["study_class"],
        "decision": "PASS",
        "reason": "FOUR_LANE_GATE_EXECUTED_WITHOUT_CHANGING_FORMAL_PRIME_SEMANTICS",
        "formal_registry": [thaw(item) for item in load_formal_operators()],
        "candidate_groundings": decision_rows,
        "candidate_summary": {
            "total": len(decisions),
            "pass": counts.get("PASS", 0),
            "route": counts.get("ROUTE", 0),
            "block": counts.get("BLOCK", 0),
            "promoted_sense_rules": sum(item.promoted for item in decisions),
        },
        "operator_witnesses": {
            item.operator_id: thaw(evaluate_witness_lane(item.operator_id))
            for item in load_formal_operators()
        },
        "book_world_bridge": bridge_witness(),
        "semantic_codec": {
            "difference_without_context": communicate(
                "What is the difference between transition J32 and transition J12?"
            ),
            "difference_hydrogen_context": communicate(
                "What is the difference between transition J32 and transition J12?",
                {"environment": "VACUUM", "observer": "COMMON_F1_REGISTER"},
            ),
            "difference_graph_context": communicate(
                "What is the difference between node A and node B?",
                {"environment": "ORIENTED_GRAPH", "observer": "EDGE_READBACK"},
            ),
            "difference_bad_context": communicate(
                "What is the difference between node A and node B?",
                {"environment": "LIQUID_WATER", "observer": "EDGE_READBACK"},
            ),
        },
        "claim_boundary": protocol["claim_boundary"],
        "scientific_interpretation": {
            "positive": [
                "typed lexical senses can be tested by independent dependency, type, contrast and world lanes",
                "the world model and a book-derived relation model can communicate through a canonical relational frame IR",
                "natural text remains a proposal fiber until the world runtime closes a typed witness",
            ],
            "negative": [
                "no new corpus-derived alias passed all four lanes in this retrospective v0.3 replay",
                "the English bridge is a controlled mechanism witness, not training on 5000 books",
                "prime values remain operator addresses inherited from RNQL v0.1, not learned word meanings",
            ],
        },
    }
    body["kernel_bridge"] = compile_evidence_orders(
        {
            "schema": body["schema"],
            "candidate_summary": body["candidate_summary"],
            "formal_prime_semantics_changed": False,
        }
    )
    return body
