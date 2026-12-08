from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .ring import Pair
from .scale import TwoSlotLaw


@dataclass(frozen=True)
class BridgeResult:
    coarse: tuple[int, int]
    projected_fine: tuple[int, int]
    residual: int


def project_subcells(first: Iterable[int], second: Iterable[int]) -> tuple[int, int]:
    return int(sum(first)), int(sum(second))


def apply_componentwise(
    law: TwoSlotLaw,
    first: list[int],
    second: list[int],
) -> tuple[list[int], list[int]]:
    if len(first) != len(second):
        raise ValueError("channel lengths must match")
    next_first: list[int] = []
    next_second: list[int] = []
    for current, previous in zip(first, second, strict=True):
        left, right = law.step(current, previous)
        next_first.append(left)
        next_second.append(right)
    return next_first, next_second


def exact_refinement_bridge(
    law: TwoSlotLaw,
    first: list[int],
    second: list[int],
) -> BridgeResult:
    coarse_input = project_subcells(first, second)
    coarse_output = law.step(*coarse_input)
    fine_output = apply_componentwise(law, first, second)
    projected = project_subcells(*fine_output)
    residual = abs(coarse_output[0] - projected[0]) + abs(coarse_output[1] - projected[1])
    return BridgeResult(coarse_output, projected, int(residual))


def pair_bridge_residual(coarse: Pair, fine: Pair) -> float:
    return coarse.distance(fine)
