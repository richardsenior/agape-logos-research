"""Immutable language objects used by the native query layer."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Mapping

from relational_kernel.canonical import canonical_data, deep_freeze, fingerprint
from relational_kernel.decision import Decision


@dataclass(frozen=True, slots=True)
class OperatorSpec:
    """One typed primitive before or after canonical prime assignment."""

    operator_id: str
    input_types: tuple[str, ...]
    output_type: str
    structural_role: str
    canonical_pl: str
    canonical_en: str
    construction_depth: int = 0
    dependencies: tuple[str, ...] = ()
    prime: int | None = None

    def __post_init__(self) -> None:
        if not self.operator_id or not self.output_type or not self.structural_role:
            raise ValueError("operator fields must be non-empty")
        if self.construction_depth < 0:
            raise ValueError("construction_depth must be non-negative")
        if self.prime is not None and self.prime < 2:
            raise ValueError("operator prime must be >= 2")

    @property
    def signature(self) -> str:
        return f"{','.join(self.input_types)}->{self.output_type}"

    @property
    def structural_key(self) -> tuple[Any, ...]:
        return (
            self.construction_depth,
            self.dependencies,
            self.input_types,
            self.output_type,
            self.structural_role,
            self.operator_id,
        )


@dataclass(frozen=True, slots=True)
class TypedComposition:
    """Ordered application of unary operators, from input toward output."""

    application_order: tuple[int, ...]
    input_type: str
    output_type: str
    expression: str
    inventory: Mapping[str, int]

    def __post_init__(self) -> None:
        canonical_data(self.inventory)
        object.__setattr__(self, "inventory", deep_freeze(self.inventory))


@dataclass(frozen=True, slots=True)
class QueryIR:
    """Canonical, language-independent query representation."""

    kind: str
    payload: Mapping[str, Any]
    return_fields: tuple[str, ...] = (
        "VALUE",
        "STATUS",
        "CERTIFICATE",
        "IMPRINT",
        "DEBT",
    )

    def __post_init__(self) -> None:
        if not self.kind:
            raise ValueError("query kind must be non-empty")
        canonical_data(self.payload)
        object.__setattr__(self, "payload", deep_freeze(self.payload))

    @property
    def query_id(self) -> str:
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class ParseResult:
    decision: Decision
    query: QueryIR | None
    diagnostics: tuple[str, ...] = ()
    alternatives: tuple[QueryIR, ...] = ()


@dataclass(frozen=True, slots=True)
class QueryAnswer:
    decision: Decision
    query_id: str
    value: Any
    certificate: Mapping[str, Any]
    imprint: Mapping[str, Any]
    debt: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        canonical_data(self.value)
        canonical_data(self.certificate)
        canonical_data(self.imprint)
        object.__setattr__(self, "value", deep_freeze(self.value))
        object.__setattr__(self, "certificate", deep_freeze(self.certificate))
        object.__setattr__(self, "imprint", deep_freeze(self.imprint))


@dataclass(frozen=True, slots=True)
class WordProfile:
    word: str
    frequency: int
    document_frequency: int
    left_total: int
    right_total: int
    context_types: int
    bridge_pairs: int
    directionality: Fraction
    bridge_density: Fraction
    cross_split_stability: Fraction


@dataclass(frozen=True, slots=True)
class AliasCandidate:
    word: str
    score: Fraction
    frequency: int
    document_frequency: int
    evidence_count: int
