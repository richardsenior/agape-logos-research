from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence
import numpy as np
import sympy as sp


@dataclass(frozen=True)
class RecurrenceModel:
    order: int
    coefficients: tuple[int, ...]
    initial_values: tuple[int, ...]

    def predict(self, count: int) -> list[int]:
        values = list(self.initial_values)
        while len(values) < count:
            values.append(int(sum(self.coefficients[j] * values[-j - 1] for j in range(self.order))))
        return values[:count]

    @property
    def characteristic_coefficients(self) -> tuple[int, ...]:
        return (1,) + tuple(-c for c in self.coefficients)

    @property
    def companion_matrix(self) -> np.ndarray:
        matrix = np.zeros((self.order, self.order), dtype=float)
        matrix[0, :] = np.asarray(self.coefficients, dtype=float)
        if self.order > 1:
            matrix[1:, :-1] = np.eye(self.order - 1)
        return matrix


def is_prime_power(value: int) -> bool:
    if value < 2:
        return False
    for p in range(2, value + 1):
        if any(p % d == 0 for d in range(2, int(math.sqrt(p)) + 1)):
            continue
        power = p
        while power < value:
            power *= p
        if power == value:
            return True
    return False


def infer_field_size(point_counts: Sequence[int], maximum_q: int = 32) -> dict:
    roots = np.array([max(int(N) - 1, 1) ** (1.0 / n) for n, N in enumerate(point_counts, start=1)])
    tail = roots[max(0, len(roots) // 2) :]
    candidates = [q for q in range(2, maximum_q + 1) if is_prime_power(q)]
    rows = []
    for q in candidates:
        rows.append(
            {
                "q": q,
                "log_error": float(np.median(np.abs(np.log(tail) - math.log(q)))),
                "relative_error": float(np.median(np.abs(tail - q) / q)),
            }
        )
    rows.sort(key=lambda row: (row["log_error"], row["q"]))
    return {"q": int(rows[0]["q"]), "root_estimates": roots.tolist(), "candidate_scores": rows}


def fit_minimal_integer_recurrence(sequence: Sequence[int], maximum_order: int = 12) -> RecurrenceModel | None:
    values = [int(v) for v in sequence]
    if not values:
        return None
    if all(v == 0 for v in values):
        return RecurrenceModel(0, (), ())
    maximum_order = min(maximum_order, len(values) // 2)
    for order in range(1, maximum_order + 1):
        rows, targets = [], []
        for idx in range(order, len(values)):
            rows.append([values[idx - j - 1] for j in range(order)])
            targets.append(values[idx])
        solutions = list(sp.linsolve((sp.Matrix(rows), sp.Matrix(targets))))
        if len(solutions) != 1:
            continue
        solution = solutions[0]
        if any(term.free_symbols for term in solution):
            continue
        if any(getattr(term, "q", 1) != 1 for term in solution):
            continue
        coefficients = tuple(int(term) for term in solution)
        if all(
            values[idx] == sum(coefficients[j] * values[idx - j - 1] for j in range(order))
            for idx in range(order, len(values))
        ):
            return RecurrenceModel(order, coefficients, tuple(values[:order]))
    return None


def roots_from_model(model: RecurrenceModel) -> np.ndarray:
    return np.roots(np.asarray(model.characteristic_coefficients, dtype=float))
