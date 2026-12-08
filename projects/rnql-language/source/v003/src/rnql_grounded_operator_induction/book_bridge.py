"""A typed bridge between a relational book model and the world runtime.

The book side proposes canonical relation frames.  The world side validates
those frames against formal operator types and exact operational witnesses.
The bridge is deliberately many-to-many outside the grounded sublanguage:
parsing returns a fiber, not a guessed single meaning.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from importlib import resources
import json
import re
from typing import Any, Iterable

from .canonical import canonical_digest
from .model import QueryFiber, RelationalFrame, Status
from .registry import operator_map
from .witnesses import evaluate_witness_lane


PATTERNS: tuple[tuple[str, re.Pattern[str], tuple[str, ...]], ...] = (
    (
        "DIFFERENCE",
        re.compile(r"^what is the difference between (?P<source>.+?) and (?P<target>.+?)\??$", re.I),
        ("source", "target"),
    ),
    (
        "MEDIATION",
        re.compile(r"^(?P<mediator>.+?) mediates between (?P<source>.+?) and (?P<target>.+?)\.?$", re.I),
        ("mediator", "source", "target"),
    ),
    (
        "REFINE",
        re.compile(r"^refine (?P<input>.+?) in (?P<context>.+?)\.?$", re.I),
        ("input", "context"),
    ),
    (
        "ORDER",
        re.compile(r"^order (?P<first>.+?) before (?P<second>.+?)\.?$", re.I),
        ("first", "second"),
    ),
    (
        "OBSERVE",
        re.compile(r"^(?:observe|measure) (?P<input>.+?) through (?P<observer>.+?)\.?$", re.I),
        ("input", "observer"),
    ),
    (
        "MEMORY_APPEND",
        re.compile(r"^(?:record|append) (?P<input>.+?) (?:in|to) memory\.?$", re.I),
        ("input",),
    ),
)


def parse_controlled_english(surface: str) -> QueryFiber:
    frames: list[RelationalFrame] = []
    normalized = " ".join(surface.strip().split())
    for operator_id, pattern, role_names in PATTERNS:
        match = pattern.fullmatch(normalized)
        if match is None:
            continue
        roles = tuple((name, match.group(name).strip()) for name in role_names)
        frames.append(
            RelationalFrame(
                operator_id=operator_id,
                roles=roles,
                source_text=normalized,
                language="en",
            )
        )
    if len(frames) == 1:
        return QueryFiber(normalized, tuple(frames), Status.PASS, "UNIQUE_TYPED_CONTROLLED_PARSE")
    if len(frames) > 1:
        return QueryFiber(normalized, tuple(frames), Status.ROUTE, "MULTIPLE_LEGAL_RELATIONAL_FRAMES")
    return QueryFiber(normalized, (), Status.ROUTE, "OUTSIDE_GROUNDED_CONTROLLED_SUBLANGUAGE")


def render_frame(frame: RelationalFrame) -> str:
    roles = dict(frame.canonical_roles)
    templates = {
        "DIFFERENCE": lambda: f"What is the difference between {roles['source']} and {roles['target']}?",
        "MEDIATION": lambda: f"{roles['mediator']} mediates between {roles['source']} and {roles['target']}.",
        "REFINE": lambda: f"Refine {roles['input']} in {roles['context']}.",
        "ORDER": lambda: f"Order {roles['first']} before {roles['second']}.",
        "OBSERVE": lambda: f"Observe {roles['input']} through {roles['observer']}.",
        "MEMORY_APPEND": lambda: f"Record {roles['input']} in memory.",
    }
    try:
        return templates[frame.operator_id]()
    except (KeyError, TypeError) as exc:
        raise ValueError(f"cannot render frame {frame.operator_id}: {roles!r}") from exc


def frame_token(frame: RelationalFrame) -> dict[str, Any]:
    operators = operator_map()
    operator = operators[frame.operator_id]
    body = {
        "schema": "rnql-relational-interlingua-frame/v0.3",
        "operator_id": operator.operator_id,
        "prime": operator.prime,
        "signature": operator.signature.canonical,
        "roles": [list(item) for item in frame.canonical_roles],
    }
    body["frame_id"] = canonical_digest(body)
    return body


def execute_frame(frame: RelationalFrame) -> dict[str, Any]:
    witness = evaluate_witness_lane(frame.operator_id)
    return {
        "status": witness.status.value,
        "operator_id": frame.operator_id,
        "query_token": frame_token(frame),
        "witness": witness.evidence,
        "surface_answer": (
            f"The typed relation {frame.operator_id} is executable and its exact witness is closed."
            if witness.status is Status.PASS
            else f"The typed relation {frame.operator_id} is not executable."
        ),
    }


def round_trip(surface: str) -> dict[str, Any]:
    parsed = parse_controlled_english(surface)
    if parsed.status is not Status.PASS:
        return {
            "status": parsed.status.value,
            "reason": parsed.reason,
            "surface": parsed.surface,
            "frames": [],
        }
    frame = parsed.frames[0]
    rendered = render_frame(frame)
    reparsed = parse_controlled_english(rendered)
    exact = (
        reparsed.status is Status.PASS
        and len(reparsed.frames) == 1
        and frame_token(reparsed.frames[0]) == frame_token(frame)
    )
    return {
        "status": "PASS" if exact else "BLOCK",
        "reason": "PARSE_RENDER_PARSE_TOKEN_IDENTITY" if exact else "ROUND_TRIP_FAILED",
        "surface": parsed.surface,
        "rendered": rendered,
        "query_token": frame_token(frame),
        "execution": execute_frame(frame),
    }


def load_micro_books() -> tuple[dict[str, Any], ...]:
    text = resources.files("rnql_grounded_operator_induction.data").joinpath(
        "english_micro_books.jsonl"
    ).read_text(encoding="utf-8")
    return tuple(json.loads(line) for line in text.splitlines() if line.strip())


def build_frame_atlas(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    frame_counts: Counter[str] = Counter()
    role_counts: dict[str, Counter[str]] = defaultdict(Counter)
    books: set[str] = set()
    for row in rows:
        frame = str(row["frame"])
        frame_counts[frame] += 1
        books.add(str(row["book_id"]))
        for role in sorted(row.get("roles", {})):
            role_counts[frame][role] += 1
    body = {
        "schema": "rnql-book-relational-frame-atlas/v0.3",
        "books": len(books),
        "sentences": sum(frame_counts.values()),
        "frame_counts": dict(sorted(frame_counts.items())),
        "role_counts": {
            frame: dict(sorted(counts.items()))
            for frame, counts in sorted(role_counts.items())
        },
        "claim_boundary": "MECHANISM_WITNESS__NOT_A_MODEL_TRAINED_ON_5000_BOOKS",
    }
    body["atlas_id"] = canonical_digest(body)
    return body


def bridge_witness() -> dict[str, Any]:
    examples = (
        "What is the difference between transition J32 and transition J12?",
        "bridge M mediates between port A and port B.",
        "Refine token T in context C.",
        "Order residue A before residue B.",
        "Observe hydrogen through spectrometer O.",
        "Record event E in memory.",
    )
    trips = [round_trip(item) for item in examples]
    ambiguous = parse_controlled_english("The model develops a theory.")
    atlas = build_frame_atlas(load_micro_books())
    return {
        "schema": "rnql-world-book-bridge-witness/v0.3",
        "status": "PASS" if all(item["status"] == "PASS" for item in trips) else "BLOCK",
        "round_trips": trips,
        "unknown_natural_sentence": {
            "status": ambiguous.status.value,
            "reason": ambiguous.reason,
            "fiber_size": len(ambiguous.frames),
        },
        "micro_book_atlas": atlas,
        "laws": {
            "grounded_round_trip": "parse(render(query_token)) = query_token",
            "general_text": "parse(text) returns a fiber; it does not guess a world relation",
            "world_validation": "book frames propose; typed operational witnesses decide executability",
        },
    }
