from __future__ import annotations

from fractions import Fraction
from typing import Iterable, Sequence


Scalar = int | Fraction
Vector = tuple[Fraction, ...]
Matrix = tuple[tuple[Fraction, ...], ...]


def as_fraction(value: Scalar) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(int(value), 1)


def as_matrix(rows: Iterable[Iterable[Scalar]]) -> Matrix:
    packed = tuple(tuple(as_fraction(value) for value in row) for row in rows)
    if not packed:
        return tuple()
    width = len(packed[0])
    if any(len(row) != width for row in packed):
        raise ValueError("matrix rows must have equal length")
    return packed


def as_vector(values: Iterable[Scalar]) -> Vector:
    return tuple(as_fraction(value) for value in values)


def shape(value: Matrix) -> tuple[int, int]:
    return len(value), 0 if not value else len(value[0])


def zero_matrix(rows: int, cols: int) -> Matrix:
    return tuple(tuple(Fraction(0, 1) for _ in range(cols)) for _ in range(rows))


def identity(size: int) -> Matrix:
    return tuple(
        tuple(Fraction(1 if row == col else 0, 1) for col in range(size))
        for row in range(size)
    )


def transpose(value: Matrix) -> Matrix:
    rows, cols = shape(value)
    if rows == 0:
        return tuple()
    return tuple(tuple(value[row][col] for row in range(rows)) for col in range(cols))


def add(left: Matrix, right: Matrix) -> Matrix:
    if shape(left) != shape(right):
        raise ValueError("matrix shapes must match")
    return tuple(
        tuple(left[row][col] + right[row][col] for col in range(len(left[row])))
        for row in range(len(left))
    )


def matmul(left: Matrix, right: Matrix) -> Matrix:
    left_rows, left_cols = shape(left)
    right_rows, right_cols = shape(right)
    if left_cols != right_rows:
        raise ValueError("incompatible matrix shapes")
    if left_rows == 0 or right_cols == 0:
        return zero_matrix(left_rows, right_cols)
    return tuple(
        tuple(
            sum((left[row][mid] * right[mid][col] for mid in range(left_cols)), Fraction(0, 1))
            for col in range(right_cols)
        )
        for row in range(left_rows)
    )


def matvec(value: Matrix, vector: Sequence[Scalar]) -> Vector:
    rows, cols = shape(value)
    packed = as_vector(vector)
    if cols != len(packed):
        raise ValueError("incompatible matrix and vector shapes")
    return tuple(
        sum((value[row][col] * packed[col] for col in range(cols)), Fraction(0, 1))
        for row in range(rows)
    )


def matrix_power(value: Matrix, count: int) -> Matrix:
    rows, cols = shape(value)
    if rows != cols:
        raise ValueError("matrix power requires a square matrix")
    if count < 0:
        return matrix_power(inverse(value), -count)
    result = identity(rows)
    factor = value
    remaining = int(count)
    while remaining:
        if remaining & 1:
            result = matmul(factor, result)
        factor = matmul(factor, factor)
        remaining >>= 1
    return result


def vstack(parts: Iterable[Matrix]) -> Matrix:
    rows: list[tuple[Fraction, ...]] = []
    width: int | None = None
    for part in parts:
        for row in part:
            if width is None:
                width = len(row)
            elif len(row) != width:
                raise ValueError("stacked matrices must share width")
            rows.append(tuple(row))
    return tuple(rows)


def rref(value: Matrix) -> tuple[Matrix, tuple[int, ...]]:
    rows, cols = shape(value)
    work = [list(row) for row in value]
    pivot_cols: list[int] = []
    pivot_row = 0
    for col in range(cols):
        selected = next((row for row in range(pivot_row, rows) if work[row][col] != 0), None)
        if selected is None:
            continue
        work[pivot_row], work[selected] = work[selected], work[pivot_row]
        scale = work[pivot_row][col]
        work[pivot_row] = [entry / scale for entry in work[pivot_row]]
        for row in range(rows):
            if row == pivot_row:
                continue
            multiplier = work[row][col]
            if multiplier == 0:
                continue
            work[row] = [
                work[row][index] - multiplier * work[pivot_row][index]
                for index in range(cols)
            ]
        pivot_cols.append(col)
        pivot_row += 1
        if pivot_row == rows:
            break
    return tuple(tuple(row) for row in work), tuple(pivot_cols)


def rank(value: Matrix) -> int:
    return len(rref(value)[1])


def determinant(value: Matrix) -> Fraction:
    rows, cols = shape(value)
    if rows != cols:
        raise ValueError("determinant requires a square matrix")
    if rows == 0:
        return Fraction(1, 1)
    work = [list(row) for row in value]
    sign = 1
    product = Fraction(1, 1)
    for col in range(cols):
        selected = next((row for row in range(col, rows) if work[row][col] != 0), None)
        if selected is None:
            return Fraction(0, 1)
        if selected != col:
            work[col], work[selected] = work[selected], work[col]
            sign *= -1
        pivot = work[col][col]
        product *= pivot
        for row in range(col + 1, rows):
            if work[row][col] == 0:
                continue
            multiplier = work[row][col] / pivot
            for index in range(col, cols):
                work[row][index] -= multiplier * work[col][index]
    return Fraction(sign, 1) * product


def inverse(value: Matrix) -> Matrix:
    rows, cols = shape(value)
    if rows != cols:
        raise ValueError("inverse requires a square matrix")
    augmented = tuple(value[row] + identity(rows)[row] for row in range(rows))
    reduced, pivots = rref(augmented)
    if tuple(pivots[:rows]) != tuple(range(rows)):
        raise ValueError("matrix is singular")
    left = tuple(tuple(reduced[row][col] for col in range(rows)) for row in range(rows))
    if left != identity(rows):
        raise ValueError("matrix is singular")
    return tuple(tuple(reduced[row][col] for col in range(rows, 2 * rows)) for row in range(rows))


def independent_rows(value: Matrix) -> Matrix:
    selected: list[tuple[Fraction, ...]] = []
    current_rank = 0
    for row in value:
        candidate = tuple(selected + [tuple(row)])
        candidate_rank = rank(candidate)
        if candidate_rank > current_rank:
            selected.append(tuple(row))
            current_rank = candidate_rank
    return tuple(selected)


def solve_linear(left: Matrix, right: Sequence[Scalar]) -> Vector:
    rows, cols = shape(left)
    packed = as_vector(right)
    if rows != len(packed):
        raise ValueError("linear system shape mismatch")
    augmented = tuple(left[row] + (packed[row],) for row in range(rows))
    reduced, pivots = rref(augmented)
    for row in range(rows):
        if all(reduced[row][col] == 0 for col in range(cols)) and reduced[row][cols] != 0:
            raise ValueError("linear system is inconsistent")
    solution = [Fraction(0, 1) for _ in range(cols)]
    for row, col in enumerate(pivots):
        if col >= cols:
            continue
        solution[col] = reduced[row][cols]
    return tuple(solution)


def factor_through_row_basis(value: Matrix) -> tuple[Matrix, Matrix]:
    """Return decoder and row basis such that value = decoder @ basis."""

    basis = independent_rows(value)
    basis_rank = len(basis)
    if basis_rank == 0:
        return zero_matrix(len(value), 0), tuple()
    basis_t = transpose(basis)
    decoder_rows: list[Vector] = []
    for row in value:
        coefficients = solve_linear(basis_t, row)
        decoder_rows.append(coefficients)
    decoder = tuple(decoder_rows)
    if matmul(decoder, basis) != value:
        raise AssertionError("exact row factorization failed")
    return decoder, basis


def is_integer_matrix(value: Matrix) -> bool:
    return all(entry.denominator == 1 for row in value for entry in row)


def to_int_rows(value: Matrix) -> list[list[int]]:
    if not is_integer_matrix(value):
        raise ValueError("matrix contains non-integer entries")
    return [[int(entry) for entry in row] for row in value]


def to_serializable(value: Matrix) -> list[list[int | str]]:
    rows: list[list[int | str]] = []
    for row in value:
        packed: list[int | str] = []
        for entry in row:
            packed.append(int(entry) if entry.denominator == 1 else f"{entry.numerator}/{entry.denominator}")
        rows.append(packed)
    return rows


def decoder_for_row_basis(value: Matrix, basis: Matrix) -> Matrix:
    """Return decoder with value = decoder @ basis, or raise when basis is insufficient."""

    if not basis:
        if rank(value) == 0:
            return zero_matrix(len(value), 0)
        raise ValueError("empty basis cannot represent a nonzero map")
    basis_t = transpose(basis)
    decoder_rows: list[Vector] = []
    for row in value:
        decoder_rows.append(solve_linear(basis_t, row))
    decoder = tuple(decoder_rows)
    if matmul(decoder, basis) != value:
        raise ValueError("basis does not span the requested row space")
    return decoder


def hstack(parts: Iterable[Matrix]) -> Matrix:
    packed = list(parts)
    if not packed:
        return tuple()
    row_counts = {shape(part)[0] for part in packed}
    if len(row_counts) != 1:
        raise ValueError("horizontally stacked matrices must share row count")
    rows = next(iter(row_counts))
    return tuple(
        tuple(entry for part in packed for entry in part[row])
        for row in range(rows)
    )


def nullspace(value: Matrix) -> Matrix:
    """Return a row basis of the exact right nullspace of ``value``."""

    rows, cols = shape(value)
    if cols == 0:
        return tuple()
    reduced, pivots = rref(value)
    pivot_set = set(pivots)
    free = [column for column in range(cols) if column not in pivot_set]
    basis: list[Vector] = []
    for free_column in free:
        vector = [Fraction(0, 1) for _ in range(cols)]
        vector[free_column] = Fraction(1, 1)
        for pivot_row, pivot_column in enumerate(pivots):
            vector[pivot_column] = -reduced[pivot_row][free_column]
        basis.append(tuple(vector))
    return tuple(basis)


def row_space_contains(container: Matrix, target: Matrix) -> bool:
    return rank(tuple(container) + tuple(target)) == rank(container)


def row_space_equal(left: Matrix, right: Matrix) -> bool:
    return rank(left) == rank(right) and row_space_contains(left, right)


def row_space_intersection(left: Matrix, right: Matrix) -> Matrix:
    """Return an exact row basis for ``row(left) ∩ row(right)``."""

    if rank(left) == 0 or rank(right) == 0:
        return tuple()
    left_basis = independent_rows(left)
    right_basis = independent_rows(right)
    left_t = transpose(left_basis)
    right_t = transpose(right_basis)
    constraint = hstack(
        (
            left_t,
            tuple(tuple(-entry for entry in row) for row in right_t),
        )
    )
    coefficients = nullspace(constraint)
    rows: list[Vector] = []
    left_count = len(left_basis)
    for vector in coefficients:
        left_coefficients = vector[:left_count]
        row = matmul((left_coefficients,), left_basis)[0]
        if any(entry != 0 for entry in row):
            rows.append(row)
    return independent_rows(tuple(rows))


def select_rows(value: Matrix, indices: Sequence[int]) -> Matrix:
    return tuple(value[int(index)] for index in indices)


def select_columns(value: Matrix, indices: Sequence[int]) -> Matrix:
    return tuple(tuple(row[int(index)] for index in indices) for row in value)


def block_diagonal(parts: Sequence[Matrix]) -> Matrix:
    if not parts:
        return tuple()
    row_sizes = [shape(part)[0] for part in parts]
    col_sizes = [shape(part)[1] for part in parts]
    total_rows = sum(row_sizes)
    total_cols = sum(col_sizes)
    result = [[Fraction(0, 1) for _ in range(total_cols)] for _ in range(total_rows)]
    row_offset = 0
    col_offset = 0
    for part, rows, cols in zip(parts, row_sizes, col_sizes):
        for row in range(rows):
            for col in range(cols):
                result[row_offset + row][col_offset + col] = part[row][col]
        row_offset += rows
        col_offset += cols
    return tuple(tuple(row) for row in result)
