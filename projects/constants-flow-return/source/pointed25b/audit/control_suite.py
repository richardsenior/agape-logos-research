from __future__ import annotations

import math
import random
from itertools import product
from typing import Any

from mrk_core.return_observer import ReturnObserver
from mrk_core.scale import TwoSlotLaw


def _det2(matrix: tuple[tuple[float, float], tuple[float, float]]) -> float:
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def generic_integer_matrix_control(max_entry: int = 5) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for values in product(range(max_entry + 1), repeat=4):
        matrix = ((values[0], values[1]), (values[2], values[3]))
        atomic = True
        causal_shift = matrix[1] == (1, 0)
        source_coverage = matrix[0][0] >= 1 and matrix[0][1] >= 1
        exact_readback = abs(round(_det2(matrix))) == 1
        strict_growth = matrix[0][0] + matrix[0][1] > 1
        legal = causal_shift and source_coverage and exact_readback and strict_growth
        synthesis_mass = matrix[0][0] + matrix[0][1]
        rows.append(
            {
                "matrix": [list(matrix[0]), list(matrix[1])],
                "atomic": atomic,
                "causal_shift": causal_shift,
                "source_coverage": source_coverage,
                "exact_readback": exact_readback,
                "strict_growth": strict_growth,
                "legal": legal,
                "synthesis_mass": synthesis_mass,
            }
        )
    legal_rows = [row for row in rows if row["legal"]]
    minimum = min(row["synthesis_mass"] for row in legal_rows)
    winners = [row for row in legal_rows if row["synthesis_mass"] == minimum]
    return {
        "max_entry": max_entry,
        "enumerated": len(rows),
        "legal": len(legal_rows),
        "minimum_synthesis_mass": minimum,
        "winner_count": len(winners),
        "winners": winners,
    }


def continuous_controls(seed: int = 2501, count: int = 2048) -> dict[str, Any]:
    rng = random.Random(seed)
    rows: list[dict[str, Any]] = []
    exact_atomic = 0
    exact_readback = 0
    both = 0
    for index in range(count):
        left = rng.uniform(0.05, 4.95)
        # Half of the controls are deliberately made exactly reversible
        # by fixing the carry coefficient to one. They still fail atomic
        # accounting unless the remaining coefficient is an integer.
        right = 1.0 if index % 2 == 0 else rng.uniform(0.05, 4.95)
        matrix = ((left, right), (1.0, 0.0))
        atomic = float(left).is_integer() and float(right).is_integer()
        readback = abs(abs(_det2(matrix)) - 1.0) < 1e-12
        exact_atomic += int(atomic)
        exact_readback += int(readback)
        both += int(atomic and readback)
        rows.append(
            {
                "left": left,
                "right": right,
                "determinant": _det2(matrix),
                "atomic": atomic,
                "exact_readback": readback,
            }
        )
    return {
        "seed": seed,
        "count": count,
        "exact_atomic_count": exact_atomic,
        "exact_readback_count": exact_readback,
        "both_count": both,
        "sample": rows[:12],
        "interpretation": "continuous coefficients can approximate many ratios but do not preserve exact atom accounting",
    }


def third_order_controls() -> dict[str, Any]:
    controls = [
        {
            "label": "three_source_sum",
            "matrix": [[1, 1, 1], [1, 0, 0], [0, 1, 0]],
            "memory_slots": 3,
            "synthesis_mass": 3,
            "determinant": 1,
        },
        {
            "label": "two_source_with_redundant_slot",
            "matrix": [[1, 1, 0], [1, 0, 0], [0, 1, 0]],
            "memory_slots": 3,
            "synthesis_mass": 2,
            "determinant": 0,
        },
        {
            "label": "duplicated_current_three_slot",
            "matrix": [[2, 1, 0], [1, 0, 0], [0, 1, 0]],
            "memory_slots": 3,
            "synthesis_mass": 3,
            "determinant": 0,
        },
    ]
    for row in controls:
        row["complexity_cost"] = row["memory_slots"] + row["synthesis_mass"]
        row["beats_two_slot_cost"] = row["complexity_cost"] < 4
    return {
        "two_slot_reference_cost": 4,
        "controls": controls,
        "any_control_beats_reference": any(row["beats_two_slot_cost"] for row in controls),
    }


def mirror_chart_control() -> dict[str, Any]:
    original = ((1, 1), (1, 0))
    swap = ((0, 1), (1, 0))

    def multiply(
        left: tuple[tuple[int, int], tuple[int, int]],
        right: tuple[tuple[int, int], tuple[int, int]],
    ) -> tuple[tuple[int, int], tuple[int, int]]:
        return (
            (
                left[0][0] * right[0][0] + left[0][1] * right[1][0],
                left[0][0] * right[0][1] + left[0][1] * right[1][1],
            ),
            (
                left[1][0] * right[0][0] + left[1][1] * right[1][0],
                left[1][0] * right[0][1] + left[1][1] * right[1][1],
            ),
        )

    mirrored = multiply(multiply(swap, original), swap)
    recovered = multiply(multiply(swap, mirrored), swap)
    return {
        "original": [list(row) for row in original],
        "mirrored": [list(row) for row in mirrored],
        "recovered": [list(row) for row in recovered],
        "chart_equivalent": recovered == original,
    }


def random_seed_holdout(seed: int = 9173, count: int = 128, depth: int = 36) -> dict[str, Any]:
    rng = random.Random(seed)
    law = TwoSlotLaw(1, 1)
    target = (1.0 + math.sqrt(5.0)) / 2.0
    errors: list[float] = []
    rows: list[dict[str, Any]] = []
    for _ in range(count):
        current = rng.randint(1, 10_000)
        previous = rng.randint(1, 10_000)
        states = law.iterate(current, previous, depth)
        left, right = states[-1]
        ratio = left / right
        error = abs(ratio - target)
        errors.append(error)
        if len(rows) < 12:
            rows.append(
                {
                    "seed_current": current,
                    "seed_previous": previous,
                    "final_ratio": ratio,
                    "error": error,
                }
            )
    return {
        "seed": seed,
        "count": count,
        "depth": depth,
        "max_error": max(errors),
        "mean_error": sum(errors) / len(errors),
        "all_below_1e_12": max(errors) < 1e-12,
        "sample": rows,
    }


def premature_lift_control(level: int = 8, closure_count: int = 4) -> dict[str, Any]:
    observer = ReturnObserver(1.0 / (2**level))
    observer.run_until_closures(closure_count)
    crossing_count = len(observer.events)
    true_carry_count = len(observer.closures)
    return {
        "level": level,
        "crossing_count": crossing_count,
        "true_carry_count": true_carry_count,
        "premature_if_each_crossing": crossing_count,
        "overproduction_factor": crossing_count / true_carry_count,
        "full_return_gate_required": crossing_count > true_carry_count,
    }


def run_controls() -> dict[str, Any]:
    return {
        "generic_integer_matrices": generic_integer_matrix_control(),
        "continuous_equal_parameter_budget": continuous_controls(),
        "third_order_memory": third_order_controls(),
        "mirror_chart": mirror_chart_control(),
        "random_seed_holdout": random_seed_holdout(),
        "premature_lift": premature_lift_control(),
    }
