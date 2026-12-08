"""Exact quotient compiler and set-valued decompiler."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from .canonical import fingerprint
from .contracts import FiniteLayerContract
from .model import Compiled, Fiber, History, Imprint, Token


@dataclass(frozen=True, slots=True)
class Compiler:
    contract: FiniteLayerContract

    def compile(self, history: History) -> Compiled:
        body = self.contract.observe(history)
        token_id = fingerprint(
            {
                "contract": self.contract.contract_fingerprint,
                "body": body,
            }
        )
        token = Token(
            contract_id=self.contract.contract_id,
            contract_version=self.contract.version,
            layer=self.contract.layer,
            body=body,
            token_id=token_id,
        )
        imprint = Imprint(
            history_id=history.history_id,
            ordered_imprint=history.ordered_imprint,
            event_ids=tuple(event.event_id for event in history.events),
        )
        return Compiled(token=token, imprint=imprint)

    def compile_many(self, histories: tuple[History, ...]) -> tuple[Compiled, ...]:
        return tuple(self.compile(history) for history in histories)


@dataclass(slots=True)
class Decompiler:
    """Registry-backed inverse: returns all known witnesses, never one guess."""

    compiler: Compiler
    _histories: dict[str, dict[str, History]] = field(default_factory=dict)

    def register(self, history: History) -> Compiled:
        compiled = self.compiler.compile(history)
        bucket = self._histories.setdefault(compiled.token.token_id, {})
        bucket[history.history_id] = history
        return compiled

    def register_many(self, histories: tuple[History, ...]) -> tuple[Compiled, ...]:
        return tuple(self.register(history) for history in histories)

    def decompile(self, token: Token) -> Fiber:
        histories = tuple(
            sorted(
                self._histories.get(token.token_id, {}).values(),
                key=lambda history: history.history_id,
            )
        )
        return Fiber(token=token, histories=histories)
