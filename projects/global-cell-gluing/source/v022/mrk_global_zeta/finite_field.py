from __future__ import annotations

from dataclasses import dataclass
from sympy import factorint
from sympy.core.random import seed as sympy_seed
from sympy.polys.domains import ZZ
from sympy.polys.galoistools import gf_irreducible
import numpy as np


@dataclass(frozen=True)
class FieldAudit:
    p: int
    degree: int
    size: int
    modulus_low: tuple[int, ...]
    primitive_element: int


class PrimeExtensionField:
    """Small GF(p^m) used only by the hidden direct-count generator.

    The observer receives only point-count streams. Polynomial-basis details stay
    on the audit side and may be changed without changing the result.
    """

    def __init__(self, p: int, degree: int, chart_seed: int | None = None) -> None:
        if p <= 2 or degree <= 0:
            raise ValueError("Odd prime characteristic and positive degree required")
        self.p = int(p)
        self.degree = int(degree)
        self.size = self.p ** self.degree
        sympy_seed(int(chart_seed) if chart_seed is not None else 100_003 * self.p + self.degree)
        desc = [int(c) % self.p for c in gf_irreducible(self.degree, self.p, ZZ)]
        self.modulus_low = tuple(reversed(desc))
        if self.modulus_low[-1] != 1:
            raise RuntimeError("Expected monic modulus")

        values = np.arange(self.size, dtype=np.int64)
        self._powers = np.array([self.p**k for k in range(self.degree)], dtype=np.int64)
        self._digits = np.stack(
            [((values // (self.p**k)) % self.p).astype(np.int16) for k in range(self.degree)],
            axis=1,
        )
        self.primitive = self._find_primitive_element()
        self.exp = np.empty(self.size - 1, dtype=np.int64)
        self.log = np.full(self.size, -1, dtype=np.int64)
        element = 1
        for k in range(self.size - 1):
            self.exp[k] = element
            self.log[element] = k
            element = self._mul_polynomial_basis(element, self.primitive)
        if element != 1 or np.unique(self.exp).size != self.size - 1:
            raise RuntimeError("Primitive element table did not close")

    @property
    def audit(self) -> FieldAudit:
        return FieldAudit(
            p=self.p,
            degree=self.degree,
            size=self.size,
            modulus_low=self.modulus_low,
            primitive_element=self.primitive,
        )

    def _mul_polynomial_basis(self, left: int, right: int) -> int:
        if left == 0 or right == 0:
            return 0
        a = self._digits[int(left)]
        b = self._digits[int(right)]
        tmp = [0] * (2 * self.degree - 1)
        for i, ai in enumerate(a):
            if not ai:
                continue
            for j, bj in enumerate(b):
                if bj:
                    tmp[i + j] = (tmp[i + j] + int(ai) * int(bj)) % self.p
        for power in range(2 * self.degree - 2, self.degree - 1, -1):
            coefficient = tmp[power] % self.p
            if not coefficient:
                continue
            for k in range(self.degree):
                tmp[power - self.degree + k] = (
                    tmp[power - self.degree + k] - coefficient * self.modulus_low[k]
                ) % self.p
        return int(sum((tmp[k] % self.p) * (self.p**k) for k in range(self.degree)))

    def pow_scalar(self, value: int, exponent: int) -> int:
        result = 1
        base = int(value)
        exponent = int(exponent)
        while exponent:
            if exponent & 1:
                result = self._mul_polynomial_basis(result, base)
            base = self._mul_polynomial_basis(base, base)
            exponent >>= 1
        return result

    def _find_primitive_element(self) -> int:
        group_order = self.size - 1
        prime_factors = tuple(factorint(group_order))
        for candidate in range(2, self.size):
            if all(self.pow_scalar(candidate, group_order // factor) != 1 for factor in prime_factors):
                return candidate
        raise RuntimeError("Could not find primitive element")

    def multiply_array(self, left: np.ndarray, right: np.ndarray) -> np.ndarray:
        left = np.asarray(left, dtype=np.int64)
        right = np.asarray(right, dtype=np.int64)
        shape = np.broadcast_shapes(left.shape, right.shape)
        a = np.broadcast_to(left, shape)
        b = np.broadcast_to(right, shape)
        out = np.zeros(shape, dtype=np.int64)
        mask = (a != 0) & (b != 0)
        out[mask] = self.exp[(self.log[a[mask]] + self.log[b[mask]]) % (self.size - 1)]
        return out

    def add_constant_array(self, values: np.ndarray, constant: int) -> np.ndarray:
        values = np.asarray(values, dtype=np.int64)
        constant %= self.p
        if constant == 0:
            return values.copy()
        digits = self._digits[values].copy()
        digits[..., 0] = (digits[..., 0] + constant) % self.p
        return (digits @ self._powers).astype(np.int64)

    def evaluate_base_polynomial_all(self, coefficients_low: list[int]) -> np.ndarray:
        x = np.arange(self.size, dtype=np.int64)
        result = np.full(self.size, int(coefficients_low[-1]) % self.p, dtype=np.int64)
        for coefficient in reversed(coefficients_low[:-1]):
            result = self.multiply_array(result, x)
            result = self.add_constant_array(result, int(coefficient))
        return result

    def quadratic_character_array(self, values: np.ndarray) -> np.ndarray:
        values = np.asarray(values, dtype=np.int64)
        character = np.zeros(values.shape, dtype=np.int8)
        mask = values != 0
        character[mask] = np.where(self.log[values[mask]] % 2 == 0, 1, -1)
        return character

    def count_short_weierstrass_points(self, a: int, b: int) -> int:
        rhs = self.evaluate_base_polynomial_all([b, a, 0, 1])
        return int(self.size + 1 + self.quadratic_character_array(rhs).sum())
