"""Append-only runtime with port continuity and hash-chain integrity."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from .canonical import canonical_data, deep_freeze, fingerprint
from .ledger import ExactLedger
from .model import Port


@dataclass(frozen=True, slots=True)
class RuntimeRecord:
    index: int
    previous_hash: str
    input_port: Port
    output_port: Port
    action: str
    payload: Mapping[str, Any]
    ledger: ExactLedger
    record_hash: str


@dataclass(slots=True)
class AppendOnlyRuntime:
    initial_port: Port
    _records: list[RuntimeRecord] = field(default_factory=list)

    @property
    def records(self) -> tuple[RuntimeRecord, ...]:
        return tuple(self._records)

    @property
    def current_port(self) -> Port:
        return self._records[-1].output_port if self._records else self.initial_port

    @property
    def head_hash(self) -> str:
        return self._records[-1].record_hash if self._records else "GENESIS"

    def commit(
        self,
        *,
        input_port: Port,
        output_port: Port,
        action: str,
        payload: Mapping[str, Any],
        ledger: ExactLedger,
        require_closed_ledger: bool = True,
    ) -> RuntimeRecord:
        if input_port != self.current_port:
            raise ValueError("runtime port discontinuity")
        if not action:
            raise ValueError("runtime action must be non-empty")
        canonical_data(payload)
        if require_closed_ledger:
            ledger.require_closed()
        index = len(self._records)
        previous_hash = self.head_hash
        body = {
            "index": index,
            "previous_hash": previous_hash,
            "input_port": input_port,
            "output_port": output_port,
            "action": action,
            "payload": payload,
            "ledger": ledger,
        }
        record = RuntimeRecord(
            index=index,
            previous_hash=previous_hash,
            input_port=input_port,
            output_port=output_port,
            action=action,
            payload=deep_freeze(payload),
            ledger=ledger,
            record_hash=fingerprint(body),
        )
        self._records.append(record)
        return record

    def verify(self) -> bool:
        current_port = self.initial_port
        previous_hash = "GENESIS"
        for index, record in enumerate(self._records):
            if record.index != index:
                return False
            if record.previous_hash != previous_hash:
                return False
            if record.input_port != current_port:
                return False
            body = {
                "index": record.index,
                "previous_hash": record.previous_hash,
                "input_port": record.input_port,
                "output_port": record.output_port,
                "action": record.action,
                "payload": record.payload,
                "ledger": record.ledger,
            }
            if fingerprint(body) != record.record_hash:
                return False
            current_port = record.output_port
            previous_hash = record.record_hash
        return True
