"""Exact graph-calculus witness for P2, P3 and the number 6."""
from __future__ import annotations

from typing import Iterable

Matrix = tuple[tuple[int, ...], ...]
Vector = tuple[int, ...]


def transpose(matrix: Matrix) -> Matrix:
    return tuple(tuple(matrix[row][col] for row in range(len(matrix))) for col in range(len(matrix[0])))


def matmul(left: Matrix, right: Matrix) -> Matrix:
    if not left or not right or len(left[0]) != len(right):
        raise ValueError("matrix shape mismatch")
    return tuple(
        tuple(sum(left[i][k] * right[k][j] for k in range(len(right))) for j in range(len(right[0])))
        for i in range(len(left))
    )


def matvec(matrix: Matrix, vector: Vector) -> Vector:
    if matrix and len(matrix[0]) != len(vector):
        raise ValueError("matrix/vector shape mismatch")
    return tuple(sum(coefficient * value for coefficient, value in zip(row, vector, strict=True)) for row in matrix)


def dot(left: Iterable[int], right: Iterable[int]) -> int:
    return sum(a * b for a, b in zip(left, right, strict=True))


def path3_incidence() -> Matrix:
    # Columns are oriented edges 0→1 and 1→2.
    return ((-1, 0), (1, -1), (0, 1))


def p2_difference() -> Matrix:
    return transpose(path3_incidence())


def p3_mediation() -> Matrix:
    return path3_incidence()


def node_laplacian() -> Matrix:
    return matmul(p3_mediation(), p2_difference())


def edge_laplacian() -> Matrix:
    return matmul(p2_difference(), p3_mediation())


def stabilization_certificate(state: Vector = (1, 0, -1)) -> dict[str, object]:
    d = p2_difference()
    d_star = p3_mediation()
    laplacian = node_laplacian()
    gradient = matvec(d, state)
    lhs = dot(state, matvec(laplacian, state))
    rhs = dot(gradient, gradient)
    if lhs != rhs or rhs < 0:
        raise AssertionError("Dirichlet identity failed")
    return {
        "carrier": "C0_NODE_STATE",
        "p2_matrix": d,
        "p3_matrix": d_star,
        "composition": "P3 ∘ P2",
        "operator": "L0 = d* d",
        "laplacian": laplacian,
        "state_witness": state,
        "dirichlet_energy_twice": rhs,
        "lyapunov_derivative_twice": -2 * rhs,
        "identity": "x^T L0 x = ||d x||^2 >= 0",
        "runtime": "x_dot = -L0 x",
        "semantic_readback_pl": "gradient poddany zwrotowi przez relację wygasza niezgodność; stabilizacja",
    }
