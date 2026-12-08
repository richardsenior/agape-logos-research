from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from .network import LinearReturnNetwork, Port
from .primitives import parse_fraction


@dataclass(frozen=True)
class Tangent:
    value: float
    gradient: np.ndarray

    @classmethod
    def constant(cls, value: float, dimension: int) -> "Tangent":
        return cls(float(value), np.zeros(int(dimension), dtype=float))

    def _lift(self, other: float | "Tangent") -> "Tangent":
        return other if isinstance(other, Tangent) else Tangent.constant(float(other), len(self.gradient))

    def __add__(self, other: float | "Tangent") -> "Tangent":
        right = self._lift(other)
        return Tangent(self.value + right.value, self.gradient + right.gradient)

    __radd__ = __add__

    def __neg__(self) -> "Tangent":
        return Tangent(-self.value, -self.gradient)

    def __sub__(self, other: float | "Tangent") -> "Tangent":
        return self + (-self._lift(other))

    def __rsub__(self, other: float | "Tangent") -> "Tangent":
        return self._lift(other) - self

    def __mul__(self, other: float | "Tangent") -> "Tangent":
        right = self._lift(other)
        return Tangent(
            self.value * right.value,
            self.value * right.gradient + right.value * self.gradient,
        )

    __rmul__ = __mul__


def _q_shear(state: Sequence[Tangent], ring_count: int, amount: float) -> list[Tangent]:
    values = list(state)
    for ring in range(int(ring_count)):
        values[2 * ring] = values[2 * ring] + amount * values[2 * ring + 1]
    return values


def _p_shear(state: Sequence[Tangent], ring_count: int, amount: float) -> list[Tangent]:
    values = list(state)
    for ring in range(int(ring_count)):
        values[2 * ring + 1] = values[2 * ring + 1] + amount * values[2 * ring]
    return values


def _cubic_kick(
    state: Sequence[Tangent],
    left: int,
    right: int,
    strength: float,
    scale: float,
) -> list[Tangent]:
    values = list(state)
    delta = values[2 * right] - values[2 * left]
    impulse = strength * scale * delta * delta * delta
    values[2 * left + 1] = values[2 * left + 1] + impulse
    values[2 * right + 1] = values[2 * right + 1] - impulse
    return values


def _quarter(
    state: Sequence[Tangent],
    ring_count: int,
    left: int,
    right: int,
    strength: float,
    refinement: int,
) -> list[Tangent]:
    pieces = int(refinement)
    edge_scale = 1.0 / float(3 * pieces)
    stages = (("q", -1.0 / pieces), ("p", 1.0 / pieces), ("q", -1.0 / pieces))
    current = list(state)
    for kind, amount in stages:
        for _ in range(pieces):
            current = _q_shear(current, ring_count, amount) if kind == "q" else _p_shear(current, ring_count, amount)
            current = _cubic_kick(current, left, right, strength, edge_scale)
    return current


def _full_return(
    state: Sequence[Tangent],
    ring_count: int,
    left: int,
    right: int,
    strength: float,
    refinement: int,
) -> list[Tangent]:
    current = list(state)
    for _ in range(4):
        current = _quarter(current, ring_count, left, right, strength, refinement)
    return current


def _port_value(state: Sequence[Tangent], port: Port) -> Tangent:
    dimension = len(state[0].gradient)
    total = Tangent.constant(0.0, dimension)
    for term in port.terms:
        offset = 0 if term.kind == "q_difference" else 1
        total = total + float(term.coefficient) * (
            state[2 * term.right + offset] - state[2 * term.left + offset]
        )
    return total


def local_future_jacobian(
    ring_count: int,
    left: int,
    right: int,
    strength: float,
    port: Port,
    anchor: Sequence[int | float],
    horizon: int,
    refinement: int = 1,
) -> np.ndarray:
    dimension = 2 * int(ring_count)
    eye = np.eye(dimension, dtype=float)
    state = [Tangent(float(value), eye[index].copy()) for index, value in enumerate(anchor)]
    rows: list[np.ndarray] = []
    for _ in range(int(horizon)):
        state = _full_return(state, ring_count, left, right, strength, refinement)
        rows.append(_port_value(state, port).gradient.copy())
    return np.asarray(rows, dtype=float)


def _numeric_rank(value: np.ndarray, multiplier: float = 1.0) -> int:
    if value.size == 0:
        return 0
    singular = np.linalg.svd(value, compute_uv=False)
    if singular.size == 0 or singular[0] == 0.0:
        return 0
    tolerance = multiplier * np.finfo(float).eps * max(value.shape) * singular[0]
    return int(np.sum(singular > tolerance))


def run_local_probe(raw: dict[str, object], refinement: int) -> list[dict[str, object]]:
    ring_count = int(raw["ring_count"])
    edge = raw["edge"]  # type: ignore[assignment]
    left = int(edge["left"])  # type: ignore[index]
    right = int(edge["right"])  # type: ignore[index]
    strength = float(parse_fraction(edge["strength"]))  # type: ignore[index,arg-type]
    port = Port.from_dict(raw["port"])  # type: ignore[arg-type]
    orientation_exact = LinearReturnNetwork(
        name="local_probe_orientation",
        role="",
        ring_count=ring_count,
        edges=tuple(),
        ports=(port,),
    ).orientation()
    orientation = np.asarray([[float(value) for value in row] for row in orientation_exact], dtype=float)
    records: list[dict[str, object]] = []
    for anchor_raw in raw["anchors"]:  # type: ignore[index]
        anchor_name = str(anchor_raw["name"])
        anchor = tuple(float(value) for value in anchor_raw["state"])
        for horizon_value in raw["horizons"]:  # type: ignore[index]
            horizon = int(horizon_value)
            jacobian = local_future_jacobian(
                ring_count,
                left,
                right,
                strength,
                port,
                anchor,
                horizon,
                refinement,
            )
            singular = np.linalg.svd(jacobian, compute_uv=False)
            ranks = [_numeric_rank(jacobian, multiplier) for multiplier in (1.0, 16.0, 256.0)]
            stacked = np.vstack([jacobian, jacobian @ orientation])
            stacked_ranks = [_numeric_rank(stacked, multiplier) for multiplier in (1.0, 16.0, 256.0)]
            scalar = ranks[0]
            closed = len(set(ranks)) == 1 and len(set(stacked_ranks)) == 1 and stacked_ranks[0] == scalar
            records.append(
                {
                    "probe": str(raw["name"]),
                    "anchor": anchor_name,
                    "state": list(anchor),
                    "horizon": horizon,
                    "scalar_rank": scalar,
                    "rank_across_tolerances": ranks,
                    "orientation_augmented_rank_across_tolerances": stacked_ranks,
                    "singular_values": [float(value) for value in singular],
                    "orientation_closed": closed,
                    "oriented_module_rank": scalar // 2 if closed and scalar % 2 == 0 else None,
                    "numeric_diagnostic_only": True,
                }
            )
    return records
