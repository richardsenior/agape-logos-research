"""Finite observer/layer contracts.

A layer is defined by its legal actions and an explicit readback. The kernel
never invents a readback and never treats an adapter callback as universal law.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Mapping

from .canonical import canonical_data, deep_freeze, fingerprint
from .model import History

Readback = Callable[[History], Any]


@dataclass(frozen=True, slots=True)
class FiniteLayerContract:
    contract_id: str
    version: str
    layer: str
    legal_actions: tuple[str, ...]
    readback_id: str
    readback_spec: Mapping[str, Any]
    readback: Readback

    def __post_init__(self) -> None:
        for value, name in (
            (self.contract_id, "contract_id"),
            (self.version, "version"),
            (self.layer, "layer"),
            (self.readback_id, "readback_id"),
        ):
            if not value:
                raise ValueError(f"{name} must be non-empty")
        if len(set(self.legal_actions)) != len(self.legal_actions):
            raise ValueError("legal_actions must be unique")
        canonical_data(self.readback_spec)
        object.__setattr__(self, "readback_spec", deep_freeze(self.readback_spec))
        if not callable(self.readback):
            raise TypeError("readback must be callable")

    @property
    def contract_fingerprint(self) -> str:
        return fingerprint(
            {
                "contract_id": self.contract_id,
                "version": self.version,
                "layer": self.layer,
                "legal_actions": self.legal_actions,
                "readback_id": self.readback_id,
                "readback_spec": self.readback_spec,
            }
        )

    def validate(self, history: History) -> None:
        if history.initial_port.layer != self.layer:
            raise ValueError("history initial port belongs to another layer")
        for event in history.events:
            if event.source.layer != self.layer or event.target.layer != self.layer:
                raise ValueError("event crosses layer without an explicit adapter")
            if event.action not in self.legal_actions:
                raise ValueError(f"illegal action for contract: {event.action}")

    def observe(self, history: History) -> Any:
        self.validate(history)
        body = self.readback(history)
        canonical_data(body)
        return body
