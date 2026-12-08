from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from typing import Any


class MemoryKind(str, Enum):
    OWN = "OWN"
    REL = "REL"
    SHARED = "SHARED"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class PointedMemory:
    """Three memory locations viewed from one local return contract."""

    perspective: str
    shared: tuple[Any, ...] = tuple()
    own: tuple[Any, ...] = tuple()
    relational: tuple[Any, ...] = tuple()
    unknown: tuple[Any, ...] = tuple()

    def route(self, kind: MemoryKind, payload: Any) -> "PointedMemory":
        if kind is MemoryKind.OWN:
            return replace(self, own=self.own + (payload,))
        if kind is MemoryKind.REL:
            return replace(self, relational=self.relational + (payload,))
        if kind is MemoryKind.SHARED:
            return replace(self, shared=self.shared + (payload,))
        return replace(self, unknown=self.unknown + (payload,))

    def seal_shared(self, relational_index: int = 0) -> "PointedMemory":
        if not self.relational:
            raise ValueError("no relational item to seal")
        item = self.relational[relational_index]
        rest = self.relational[:relational_index] + self.relational[relational_index + 1 :]
        return replace(self, shared=self.shared + (item,), relational=rest)

    def lift_relation_to_center(self, new_perspective: str) -> "PointedMemory":
        """A relation-local trace becomes own memory of the lifted center."""

        return PointedMemory(
            perspective=new_perspective,
            shared=self.shared,
            own=self.relational,
            relational=tuple(),
            unknown=self.unknown,
        )
