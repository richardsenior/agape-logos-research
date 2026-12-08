"""Bidirectional, fiber-preserving semantic codec.

Compression maps many surface utterances to one typed relational frame.  The
inverse does not reconstruct an authorial sentence.  It returns a canonical
rendering plus the fiber of legal world experiments compatible with the frame.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .book_bridge import frame_token, parse_controlled_english, render_frame
from .canonical import canonical_digest
from .model import RelationalFrame, Status
from .witnesses import evaluate_witness_lane


@dataclass(frozen=True)
class ExperimentRealization:
    realization_id: str
    operator_id: str
    environment: str
    observer: str
    ports: tuple[str, ...]


WORLD_REALIZATIONS: Mapping[str, tuple[ExperimentRealization, ...]] = {
    "DIFFERENCE": (
        ExperimentRealization(
            "GRAPH_EDGE_DIFFERENCE",
            "DIFFERENCE",
            "ORIENTED_GRAPH",
            "EDGE_READBACK",
            ("node_state", "orientation"),
        ),
        ExperimentRealization(
            "HYDROGEN_FREQUENCY_DIFFERENCE",
            "DIFFERENCE",
            "VACUUM",
            "COMMON_F1_REGISTER",
            ("J12", "J32"),
        ),
    ),
    "MEDIATION": (
        ExperimentRealization(
            "INCIDENCE_RETURN",
            "MEDIATION",
            "ORIENTED_GRAPH",
            "NODE_LEDGER",
            ("edge_relation", "incidence"),
        ),
    ),
    "REFINE": (
        ExperimentRealization(
            "CONTEXTUAL_TOKEN_OPEN",
            "REFINE",
            "COMMITTED_ENVIRONMENT_ROOT",
            "QUERY_CONTEXT",
            ("coarse_token", "detail_commitment"),
        ),
    ),
    "ORDER": (
        ExperimentRealization(
            "ORDERED_HISTORY_COMPILE",
            "ORDER",
            "APPEND_ONLY_RUNTIME",
            "HISTORY_READER",
            ("item_stream",),
        ),
    ),
    "OBSERVE": (
        ExperimentRealization(
            "TYPED_SPECTROSCOPY_READBACK",
            "OBSERVE",
            "VACUUM",
            "SPECTROMETER",
            ("system_state", "probe", "convention"),
        ),
    ),
    "MEMORY_APPEND": (
        ExperimentRealization(
            "APPEND_ONLY_IMPRINT",
            "MEMORY_APPEND",
            "CAUSAL_RUNTIME",
            "MEMORY_READER",
            ("experience", "previous_imprint"),
        ),
    ),
}


def compress_surface(surface: str) -> dict[str, Any]:
    parsed = parse_controlled_english(surface)
    if parsed.status is not Status.PASS:
        return {
            "status": parsed.status.value,
            "reason": parsed.reason,
            "surface": parsed.surface,
            "frame_fiber": [],
        }
    frame = parsed.frames[0]
    return {
        "status": "PASS",
        "reason": "SURFACE_QUOTIENTED_TO_TYPED_RELATIONAL_FRAME",
        "surface": parsed.surface,
        "frame": frame_token(frame),
        "canonical_surface": render_frame(frame),
    }


def unfold_frame(frame: RelationalFrame, context: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = dict(context or {})
    all_realizations = WORLD_REALIZATIONS.get(frame.operator_id, ())
    compatible = []
    for item in all_realizations:
        if context.get("environment") and context["environment"] != item.environment:
            continue
        if context.get("observer") and context["observer"] != item.observer:
            continue
        compatible.append(item)
    status = "PASS" if len(compatible) == 1 else "ROUTE" if compatible else "BLOCK"
    reason = {
        "PASS": "CONTEXT_SELECTS_ONE_WORLD_REALIZATION",
        "ROUTE": "FRAME_UNFOLDS_TO_MULTIPLE_WORLD_REALIZATIONS",
        "BLOCK": "NO_WORLD_REALIZATION_MATCHES_CONTEXT",
    }[status]
    return {
        "status": status,
        "reason": reason,
        "frame": frame_token(frame),
        "context": context,
        "realization_fiber": [
            {
                "realization_id": item.realization_id,
                "operator_id": item.operator_id,
                "environment": item.environment,
                "observer": item.observer,
                "ports": list(item.ports),
            }
            for item in compatible
        ],
    }


def communicate(surface: str, context: Mapping[str, str] | None = None) -> dict[str, Any]:
    parsed = parse_controlled_english(surface)
    if parsed.status is not Status.PASS:
        return {
            "status": parsed.status.value,
            "reason": parsed.reason,
            "surface": surface,
            "query_fiber": [frame_token(frame) for frame in parsed.frames],
        }
    frame = parsed.frames[0]
    world = unfold_frame(frame, context)
    if world["status"] != "PASS":
        return {
            "status": world["status"],
            "reason": world["reason"],
            "surface": surface,
            "query_token": frame_token(frame),
            "world": world,
        }
    witness = evaluate_witness_lane(frame.operator_id)
    answer = {
        "operator_id": frame.operator_id,
        "realization": world["realization_fiber"][0],
        "witness": witness.evidence,
    }
    answer["answer_token_id"] = canonical_digest(answer)
    canonical_surface = render_frame(frame)
    reparsed = parse_controlled_english(canonical_surface)
    round_trip = (
        reparsed.status is Status.PASS
        and frame_token(reparsed.frames[0]) == frame_token(frame)
    )
    return {
        "status": "PASS" if round_trip else "BLOCK",
        "reason": "BOOK_FRAME_AND_WORLD_REALIZATION_COHERENT" if round_trip else "SEMANTIC_CYCLE_FAILED",
        "surface": surface,
        "canonical_surface": canonical_surface,
        "query_token": frame_token(frame),
        "world": world,
        "answer": answer,
        "cycle_identity": round_trip,
    }
