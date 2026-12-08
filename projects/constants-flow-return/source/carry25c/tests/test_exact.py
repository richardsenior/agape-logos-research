from __future__ import annotations

from fractions import Fraction

from mrk_core.exact import (
    as_matrix,
    determinant,
    factor_through_row_basis,
    identity,
    inverse,
    matmul,
    rank,
)


def test_exact_rank_and_inverse() -> None:
    value = as_matrix([[1, 2, 3], [2, 4, 6], [0, 1, 1]])
    assert rank(value) == 2
    chart = as_matrix([[1, 1], [0, 1]])
    assert determinant(chart) == 1
    assert matmul(chart, inverse(chart)) == identity(2)


def test_exact_row_factorization() -> None:
    value = as_matrix([[1, 0, 0], [1, 1, 0], [1, 2, 1], [2, 3, 1]])
    decoder, basis = factor_through_row_basis(value)
    assert len(basis) == 3
    assert matmul(decoder, basis) == value
    assert all(isinstance(entry, Fraction) for row in decoder for entry in row)
