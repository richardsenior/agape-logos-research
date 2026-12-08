"""Immutable relational objects: ports, events, histories, tokens and fibers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .canonical import canonical_data, deep_freeze, fingerprint


@dataclass(frozen=True, slots=True, order=True)
class Port:
    """A typed interface. Layer and name are part of its identity."""

    layer: str
    name: str

    def __post_init__(self) -> None:
        if not self.layer or not self.name:
            raise ValueError("port layer and name must be non-empty")


@dataclass(frozen=True, slots=True)
class Event:
    """One legal morphism between two explicit ports."""

    action: str
    source: Port
    target: Port
    payload: Mapping[str, Any]

    def __post_init__(self) -> None:
        if not self.action:
            raise ValueError("event action must be non-empty")
        # Validate now so an invalid value cannot hide until hashing time.
        canonical_data(self.payload)
        object.__setattr__(self, "payload", deep_freeze(self.payload))

    @property
    def event_id(self) -> str:
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class History:
    """An ordered, composable path of events."""

    initial_port: Port
    events: tuple[Event, ...]
    label: str = ""

    def __post_init__(self) -> None:
        current = self.initial_port
        for index, event in enumerate(self.events):
            if event.source != current:
                raise ValueError(
                    f"history discontinuity at event {index}: "
                    f"expected source {current!r}, got {event.source!r}"
                )
            current = event.target

    @property
    def terminal_port(self) -> Port:
        return self.events[-1].target if self.events else self.initial_port

    @property
    def history_id(self) -> str:
        return fingerprint(self)

    @property
    def ordered_imprint(self) -> str:
        return fingerprint(tuple(event.event_id for event in self.events))


@dataclass(frozen=True, slots=True)
class Token:
    """A layer-visible equivalence-class identifier plus its exact body."""

    contract_id: str
    contract_version: str
    layer: str
    body: Any
    token_id: str

    def __post_init__(self) -> None:
        canonical_data(self.body)
        object.__setattr__(self, "body", deep_freeze(self.body))


@dataclass(frozen=True, slots=True)
class Imprint:
    """Lineage retained after compilation, without changing token identity."""

    history_id: str
    ordered_imprint: str
    event_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Compiled:
    token: Token
    imprint: Imprint


@dataclass(frozen=True, slots=True)
class Fiber:
    """Known lower-layer histories compiling to one token."""

    token: Token
    histories: tuple[History, ...]
