from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Protocol

from .io_utils import stable_hash
from .ril_types import AdapterDescriptor, ExtensionCertificate, Instruction, Primitive


class RILError(RuntimeError):
    pass


class TypeBlockedError(RILError):
    pass


class ExtendLockedError(RILError):
    pass


class UnknownInstructionError(RILError):
    pass


class AdapterProtocol(Protocol):
    descriptor: AdapterDescriptor

    def port(self, state: Any) -> str: ...
    def route(self, state: Any, symbol: str, payload: dict[str, Any]) -> Any: ...
    def write(self, state: Any, symbol: str, payload: dict[str, Any]) -> Any: ...
    def rechart(self, state: Any, symbol: str, payload: dict[str, Any]) -> Any: ...
    def observe(self, state: Any, observer: str) -> Any: ...
    def semantic_key(self, state: Any) -> Any: ...


@dataclass
class TraceRow:
    index: int
    instruction: dict[str, Any]
    port_before: str
    port_after: str
    semantic_before_sha256: str
    semantic_after_sha256: str


class RILInterpreter:
    """Unchanged MRK-RIL 1.0 reference executor inherited from v0.24A."""

    def __init__(self, adapter: AdapterProtocol, state: Any):
        errors = adapter.descriptor.validate()
        if errors:
            raise RILError("invalid adapter descriptor: " + "; ".join(errors))
        self.adapter = adapter
        self.state = deepcopy(state)
        self.trace: list[TraceRow] = []
        self._generators = adapter.descriptor.generator_map()

    def observe(self, observer: str) -> Any:
        if observer not in self.adapter.descriptor.observers:
            raise RILError(f"unknown observer {observer}")
        return self.adapter.observe(self.state, observer)

    def execute(self, instruction: Instruction, certificate: ExtensionCertificate | None = None) -> Any:
        before = deepcopy(self.state)
        port_before = self.adapter.port(before)
        semantic_before = self.adapter.semantic_key(before)

        if instruction.op is Primitive.ROUTE:
            spec = self._generators.get(instruction.symbol)
            if spec is None:
                raise UnknownInstructionError(f"unknown generator {instruction.symbol}")
            if spec.source != port_before:
                raise TypeBlockedError(f"{instruction.symbol} expects {spec.source}, current port is {port_before}")
            after = self.adapter.route(before, instruction.symbol, instruction.payload)
            port_after = self.adapter.port(after)
            if port_after != spec.target:
                raise TypeBlockedError(f"adapter returned {port_after}, generator {instruction.symbol} declares {spec.target}")
        elif instruction.op is Primitive.WRITE:
            if instruction.symbol not in self.adapter.descriptor.writes:
                raise UnknownInstructionError(f"unknown WRITE {instruction.symbol}")
            after = self.adapter.write(before, instruction.symbol, instruction.payload)
            port_after = self.adapter.port(after)
        elif instruction.op is Primitive.RECHART:
            if instruction.symbol not in self.adapter.descriptor.recharts:
                raise UnknownInstructionError(f"unknown RECHART {instruction.symbol}")
            after = self.adapter.rechart(before, instruction.symbol, instruction.payload)
            port_after = self.adapter.port(after)
        elif instruction.op is Primitive.EXTEND:
            if certificate is None or not certificate.authorizes:
                raise ExtendLockedError("EXTEND requires CLOSED ∧ FUTURE_DISTINGUISHABLE ∧ NONEXACT")
            after = deepcopy(before)
            port_after = port_before
        else:
            raise UnknownInstructionError(str(instruction.op))

        self.state = after
        self.trace.append(TraceRow(
            index=len(self.trace),
            instruction=instruction.to_dict(),
            port_before=port_before,
            port_after=port_after,
            semantic_before_sha256=stable_hash(semantic_before),
            semantic_after_sha256=stable_hash(self.adapter.semantic_key(after)),
        ))
        return deepcopy(after)

    def execute_all(self, instructions: list[Instruction]) -> Any:
        for instruction in instructions:
            self.execute(instruction)
        return deepcopy(self.state)

    def trace_rows(self) -> list[dict[str, Any]]:
        return [row.__dict__.copy() for row in self.trace]
