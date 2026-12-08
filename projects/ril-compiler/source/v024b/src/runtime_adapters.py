from __future__ import annotations

from copy import deepcopy
from typing import Any

import numpy as np

from .interpreter import TypeBlockedError
from .ril_types import AdapterDescriptor, EvidenceLevel, GeneratorSpec


CHARTS: dict[str, dict[str, Any]] = {
    "IDENTITY": {"scale": 1.0, "offset": [0.0, 0.0], "swap": False},
    "AFFINE": {"scale": 1.75, "offset": [3.0, -2.0], "swap": False},
    "SWAP_AXES": {"scale": 1.0, "offset": [0.0, 0.0], "swap": True},
    "AFFINE_SWAP": {"scale": 0.65, "offset": [-1.5, 4.0], "swap": True},
}


def _evidence(value: str) -> EvidenceLevel:
    try:
        return EvidenceLevel(value)
    except ValueError:
        return EvidenceLevel.OPEN


class FiniteCompiledAdapter:
    def __init__(self, compiled: dict[str, Any]):
        if compiled["kind"] != "finite_machine":
            raise ValueError("not finite machine")
        self.compiled = compiled
        machine = compiled["machine"]
        generators: list[GeneratorSpec] = []
        self.symbol_map: dict[str, tuple[str, str, str]] = {}
        for action in machine["actions"]:
            for source in machine["states"]:
                target = machine["transitions"][action][source]
                symbol = f"{action}__AT__{source}"
                generators.append(GeneratorSpec(symbol, source, target, action))
                self.symbol_map[symbol] = (action, source, target)
        self.descriptor = AdapterDescriptor(
            adapter_id=compiled["adapter_id"] + "__RUNTIME",
            pillar=compiled["pillar"],
            version="1.0",
            ports=tuple(machine["states"]),
            generators=tuple(generators),
            observers=("state", "output", "constant"),
            writes=(),
            recharts=("RENAME_VIEW",),
            maximum_cell_level=1,
            evidence_level=_evidence(compiled["evidence_level"]),
            claims_boundary=compiled["claims_boundary"],
        )

    def state(self, semantic_state: str | None = None, chart: str = "canonical") -> dict[str, Any]:
        value = semantic_state or self.compiled["machine"]["initial_state"]
        if value not in self.compiled["machine"]["states"]:
            raise ValueError(value)
        return {"semantic_state": value, "chart": str(chart)}

    def port(self, state: dict[str, Any]) -> str:
        return str(state["semantic_state"])

    def route(self, state: dict[str, Any], symbol: str, payload: dict[str, Any]) -> dict[str, Any]:
        _action, source, target = self.symbol_map[symbol]
        if self.port(state) != source:
            raise TypeBlockedError(f"{symbol} requires {source}")
        return self.state(target, str(state["chart"]))

    def write(self, state: dict[str, Any], symbol: str, payload: dict[str, Any]) -> dict[str, Any]:
        raise KeyError(symbol)

    def rechart(self, state: dict[str, Any], symbol: str, payload: dict[str, Any]) -> dict[str, Any]:
        if symbol != "RENAME_VIEW":
            raise KeyError(symbol)
        return self.state(self.port(state), str(payload.get("chart", "opaque")))

    def observe(self, state: dict[str, Any], observer: str) -> Any:
        semantic = self.port(state)
        if observer == "state":
            return semantic
        if observer == "output":
            return self.compiled["machine"]["outputs"][semantic]
        if observer == "constant":
            return 0
        raise KeyError(observer)

    def semantic_key(self, state: dict[str, Any]) -> Any:
        return self.port(state)

    def encode(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"adapter_id": self.descriptor.adapter_id, "state": deepcopy(state)}

    def decode(self, encoded: dict[str, Any]) -> dict[str, Any]:
        if encoded.get("adapter_id") != self.descriptor.adapter_id:
            raise ValueError("wrong adapter")
        return self.state(encoded["state"]["semantic_state"], encoded["state"]["chart"])

    def instruction_symbol(self, action: str, semantic_state: str) -> str:
        symbol = f"{action}__AT__{semantic_state}"
        if symbol not in self.symbol_map:
            raise KeyError(symbol)
        return symbol


class StreamCompiledAdapter:
    def __init__(self, compiled: dict[str, Any]):
        if compiled["kind"] != "relational_stream":
            raise ValueError("not stream")
        self.compiled = compiled
        ports = tuple(compiled["ports"])
        generators = tuple(
            GeneratorSpec(f"{source}_TO_{target}", source, target, "observed_ordered_transition")
            for source in ports for target in ports
        )
        self.descriptor = AdapterDescriptor(
            adapter_id=compiled["adapter_id"] + "__RUNTIME",
            pillar=compiled["pillar"],
            version="1.0",
            ports=ports,
            generators=generators,
            observers=("port", "coordinates", "constant"),
            writes=("PULSE_0", "PULSE_1"),
            recharts=tuple(CHARTS),
            maximum_cell_level=1,
            evidence_level=_evidence(compiled["evidence_level"]),
            measured_source=f"sha256:{compiled['source']['sha256']}",
            claims_boundary=compiled["claims_boundary"],
        )

    @staticmethod
    def _apply_chart(canonical: np.ndarray, chart: dict[str, Any]) -> np.ndarray:
        value = canonical.copy()
        if bool(chart["swap"]):
            value = value[[1, 0]]
        return float(chart["scale"]) * value + np.asarray(chart["offset"], dtype=float)

    @staticmethod
    def _invert_chart(representation: np.ndarray, chart: dict[str, Any]) -> np.ndarray:
        value = (representation - np.asarray(chart["offset"], dtype=float)) / float(chart["scale"])
        if bool(chart["swap"]):
            value = value[[1, 0]]
        return value

    def state_from_normalized(self, coordinates: list[float] | np.ndarray, sequence_id: str, position: int, chart_id: str = "IDENTITY") -> dict[str, Any]:
        canonical = np.asarray(coordinates, dtype=float)
        if canonical.shape != (2,) or not np.all(np.isfinite(canonical)):
            raise ValueError("expected two finite coordinates")
        chart = deepcopy(CHARTS[chart_id])
        return {
            "representation": self._apply_chart(canonical, chart).tolist(),
            "chart": chart,
            "chart_id": chart_id,
            "sequence_id": str(sequence_id),
            "position": int(position),
        }

    def canonical(self, state: dict[str, Any]) -> np.ndarray:
        return self._invert_chart(np.asarray(state["representation"], dtype=float), state["chart"])

    def port(self, state: dict[str, Any]) -> str:
        value = self.canonical(state)
        index = int(value[0] >= 0.0) * 2 + int(value[1] >= 0.0)
        return self.compiled["ports"][index]

    def route(self, state: dict[str, Any], symbol: str, payload: dict[str, Any]) -> dict[str, Any]:
        next_state = deepcopy(payload["next_state"])
        expected = f"{self.port(state)}_TO_{self.port(next_state)}"
        if symbol != expected:
            raise TypeBlockedError(f"payload realizes {expected}, not {symbol}")
        if str(next_state["sequence_id"]) != str(state["sequence_id"]):
            raise TypeBlockedError("ROUTE cannot cross sequence boundary")
        if int(next_state["position"]) <= int(state["position"]):
            raise TypeBlockedError("ROUTE requires increasing position")
        return next_state

    def write(self, state: dict[str, Any], symbol: str, payload: dict[str, Any]) -> dict[str, Any]:
        coordinate = 0 if symbol == "PULSE_0" else 1 if symbol == "PULSE_1" else None
        if coordinate is None:
            raise KeyError(symbol)
        canonical = self.canonical(state)
        canonical[coordinate] += float(payload.get("delta", 2.0))
        return self.state_from_normalized(canonical, state["sequence_id"], int(state["position"]), str(state["chart_id"]))

    def rechart(self, state: dict[str, Any], symbol: str, payload: dict[str, Any]) -> dict[str, Any]:
        if symbol not in CHARTS:
            raise KeyError(symbol)
        return self.state_from_normalized(self.canonical(state), state["sequence_id"], int(state["position"]), symbol)

    def observe(self, state: dict[str, Any], observer: str) -> Any:
        if observer == "port":
            return self.port(state)
        if observer == "coordinates":
            return self.canonical(state).tolist()
        if observer == "constant":
            return 0
        raise KeyError(observer)

    def semantic_key(self, state: dict[str, Any]) -> Any:
        return {
            "coordinates": [float(value) for value in self.canonical(state)],
            "sequence_id": str(state["sequence_id"]),
            "position": int(state["position"]),
        }

    def encode(self, state: dict[str, Any]) -> dict[str, Any]:
        return {"adapter_id": self.descriptor.adapter_id, "state": deepcopy(state)}

    def decode(self, encoded: dict[str, Any]) -> dict[str, Any]:
        if encoded.get("adapter_id") != self.descriptor.adapter_id:
            raise ValueError("wrong adapter")
        state = deepcopy(encoded["state"])
        _ = self.canonical(state)
        return state

    def instruction_symbol(self, left: dict[str, Any], right: dict[str, Any]) -> str:
        return f"{self.port(left)}_TO_{self.port(right)}"
