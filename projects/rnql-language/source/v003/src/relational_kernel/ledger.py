"""Exact additive ledgers for conserved integer-valued quantities."""
from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping


@dataclass(frozen=True, slots=True)
class ExactLedger:
    entries: Mapping[str, int]

    def __post_init__(self) -> None:
        if not all(isinstance(name, str) and isinstance(value, int) for name, value in self.entries.items()):
            raise TypeError("ledger entries must be str -> int")
        object.__setattr__(self, "entries", MappingProxyType(dict(self.entries)))

    @property
    def total(self) -> int:
        return sum(self.entries.values())

    @property
    def is_closed(self) -> bool:
        return self.total == 0

    def require_closed(self) -> None:
        if not self.is_closed:
            raise ValueError(f"unclosed ledger: total={self.total}")
