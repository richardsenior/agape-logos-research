from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Pair:
    """Element x + yJ of a two-dimensional oriented ring with J*J = -1."""

    x: float
    y: float

    @staticmethod
    def one() -> "Pair":
        return Pair(1.0, 0.0)

    def __mul__(self, other: "Pair") -> "Pair":
        return Pair(
            self.x * other.x - self.y * other.y,
            self.x * other.y + self.y * other.x,
        )

    def __add__(self, other: "Pair") -> "Pair":
        return Pair(self.x + other.x, self.y + other.y)

    def scale(self, value: float) -> "Pair":
        return Pair(self.x * value, self.y * value)

    def norm_sq(self) -> float:
        return self.x * self.x + self.y * self.y

    def inverse(self) -> "Pair":
        denom = self.norm_sq()
        if denom <= 0.0:
            raise ZeroDivisionError("Zero element has no inverse.")
        return Pair(self.x / denom, -self.y / denom)

    def normalized(self) -> "Pair":
        denom = self.norm_sq() ** 0.5
        if denom <= 0.0:
            raise ZeroDivisionError("Zero element cannot be normalized.")
        return Pair(self.x / denom, self.y / denom)

    def distance(self, other: "Pair") -> float:
        dx = self.x - other.x
        dy = self.y - other.y
        return (dx * dx + dy * dy) ** 0.5


def cayley_step(step: float) -> Pair:
    """Exact unit-norm local update built only from field operations."""

    half = 0.5 * float(step)
    denom = 1.0 + half * half
    return Pair((1.0 - half * half) / denom, (2.0 * half) / denom)


def power(base: Pair, count: int) -> Pair:
    if count < 0:
        return power(base.inverse(), -count)
    result = Pair.one()
    factor = base
    remaining = int(count)
    while remaining:
        if remaining & 1:
            result = factor * result
        factor = factor * factor
        remaining >>= 1
    return result


def scalar_compound(count: int) -> float:
    """Repeated unit-relative local increment with no named limit in runtime."""

    if count <= 0:
        raise ValueError("count must be positive")
    local = 1.0 + 1.0 / float(count)
    result = 1.0
    factor = local
    remaining = int(count)
    while remaining:
        if remaining & 1:
            result *= factor
        factor *= factor
        remaining >>= 1
    return float(result)
