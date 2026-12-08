"""Immutable types for four-lane lexical-sense grounding."""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction
from typing import Any, Mapping


class Status(StrEnum):
    PASS = "PASS"
    ROUTE = "ROUTE"
    BLOCK = "BLOCK"


@dataclass(frozen=True)
class Signature:
    input_type: str
    output_type: str

    @classmethod
    def parse(cls, value: str) -> "Signature":
        left, separator, right = value.partition("->")
        if not separator or not left or not right:
            raise ValueError(f"invalid signature: {value!r}")
        return cls(left, right)

    @property
    def canonical(self) -> str:
        return f"{self.input_type}->{self.output_type}"


@dataclass(frozen=True)
class FormalOperator:
    operator_id: str
    prime: int
    signature: Signature
    structural_role: str
    canonical_pl: str
    canonical_en: str


@dataclass(frozen=True)
class LexicalSenseRule:
    sense_id: str
    language: str
    lemma: str
    upos: str
    operator_id: str
    frame_id: str
    signature: Signature
    anchors: tuple[tuple[str, str], ...]
    contrasts: tuple[tuple[str, str], ...]
    contrast_contract: str

    @property
    def key(self) -> str:
        return f"{self.lemma}::{self.upos}"


@dataclass(frozen=True)
class Score:
    split: str
    channel: str
    key: str
    occurrences: int
    value: Fraction
    role: str


@dataclass(frozen=True)
class LaneResult:
    lane: str
    status: Status
    reason: str
    evidence: Mapping[str, Any]


@dataclass(frozen=True)
class GroundingDecision:
    sense_id: str
    operator_id: str
    prime: int
    lexical_key: str
    frame_id: str
    lanes: tuple[LaneResult, ...]
    status: Status
    reason: str
    promoted: bool
    token_id: str


@dataclass(frozen=True)
class RelationalFrame:
    operator_id: str
    roles: tuple[tuple[str, str], ...]
    source_text: str
    language: str = "en"

    @property
    def canonical_roles(self) -> tuple[tuple[str, str], ...]:
        return tuple(sorted(self.roles))


@dataclass(frozen=True)
class QueryFiber:
    surface: str
    frames: tuple[RelationalFrame, ...]
    status: Status
    reason: str
