from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Primitive(str, Enum):
    ROUTE = "ROUTE"
    WRITE = "WRITE"
    RECHART = "RECHART"
    EXTEND = "EXTEND"


class EvidenceLevel(str, Enum):
    FORMAL = "FORMAL"
    EXHAUSTIVE = "EXHAUSTIVE"
    SYNTHETIC = "SYNTHETIC"
    MEASURED = "MEASURED"
    PROJECT_DERIVED = "PROJECT_DERIVED"
    OPEN = "OPEN"


@dataclass(frozen=True)
class GeneratorSpec:
    name: str
    source: str
    target: str
    role: str = "route"


@dataclass(frozen=True)
class Instruction:
    op: Primitive
    symbol: str
    payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["op"] = self.op.value
        return value


@dataclass(frozen=True)
class ExtensionCertificate:
    closed: bool
    future_distinguishable: bool
    nonexact_in_frozen_language: bool
    evidence_level: EvidenceLevel
    witness: str

    @property
    def authorizes(self) -> bool:
        return bool(self.closed and self.future_distinguishable and self.nonexact_in_frozen_language)


@dataclass(frozen=True)
class AdapterDescriptor:
    adapter_id: str
    pillar: str
    version: str
    ports: tuple[str, ...]
    generators: tuple[GeneratorSpec, ...]
    observers: tuple[str, ...]
    writes: tuple[str, ...]
    recharts: tuple[str, ...]
    maximum_cell_level: int
    evidence_level: EvidenceLevel
    measured_source: str | None = None
    claims_boundary: str = ""

    def generator_map(self) -> dict[str, GeneratorSpec]:
        return {item.name: item for item in self.generators}

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["evidence_level"] = self.evidence_level.value
        return value

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.adapter_id or not self.pillar or not self.version:
            errors.append("missing adapter identity")
        if not self.ports:
            errors.append("no ports")
        port_set = set(self.ports)
        if len(port_set) != len(self.ports):
            errors.append("duplicate ports")
        names: set[str] = set()
        for generator in self.generators:
            if generator.name in names:
                errors.append(f"duplicate generator {generator.name}")
            names.add(generator.name)
            if generator.source not in port_set or generator.target not in port_set:
                errors.append(f"generator {generator.name} references unknown port")
        if not self.observers:
            errors.append("no observers")
        if self.maximum_cell_level < 0:
            errors.append("invalid maximum_cell_level")
        return errors
