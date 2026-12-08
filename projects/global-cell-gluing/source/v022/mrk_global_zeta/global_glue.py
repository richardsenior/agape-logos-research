from __future__ import annotations

from dataclasses import asdict, dataclass
from functools import reduce
from itertools import combinations
from typing import Iterable, Sequence
import numpy as np
import sympy as sp
from scipy.linalg import block_diag

from .local_cell import LocalCellMemory, characteristic_polynomial_low


@dataclass(frozen=True)
class PrimitiveRelationCell:
    subset: tuple[str, ...]
    weight: int
    dimension: int
    traces: tuple[int, ...]
    matrix_shape: tuple[int, int]
    zeta_memory_low: tuple[int, ...]
    root_modulus_target: float
    root_modulus_max_relative_error: float
    polarization_min_eigenvalue: float
    polarization_invariance_error: float
    holdout_trace_max_relative_error: float

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class GlobalGlueResult:
    cell_ids: tuple[str, ...]
    learned_binary_rule: str
    learned_rule_coefficients: tuple[int, int, int, int]
    train_rule_error: float
    holdout_rule_error: float
    layer_dimensions: dict[int, int]
    expected_binomial_dimensions: tuple[int, ...]
    layer_trace_rows: tuple[dict, ...]
    local_only_nrmse: float
    pair_layer_nrmse: float
    full_layer_nrmse: float
    global_count_holdout_max_relative_error: float
    zeta_layer_factors_low: dict[int, tuple[int, ...]]
    global_polarization_min_eigenvalue: float
    global_polarization_max_invariance_error: float
    primitive_relation_cells: tuple[PrimitiveRelationCell, ...]
    relation_birth: bool

    def as_dict(self) -> dict:
        payload = asdict(self)
        payload["layer_dimensions"] = {str(k): v for k, v in self.layer_dimensions.items()}
        payload["zeta_layer_factors_low"] = {str(k): v for k, v in self.zeta_layer_factors_low.items()}
        return payload


def _kron_many(matrices: Sequence[np.ndarray]) -> np.ndarray:
    return reduce(np.kron, matrices)


def _trace_powers(matrix: np.ndarray, count: int) -> list[int]:
    M = np.asarray(matrix, dtype=object)
    power = np.eye(M.shape[0], dtype=object)
    traces = []
    for _ in range(count):
        power = power @ M
        traces.append(int(sum(power[i, i] for i in range(power.shape[0]))))
    return traces


def _nrmse(predicted: Sequence[float], truth: Sequence[float]) -> float:
    p = np.asarray(predicted, dtype=float)
    y = np.asarray(truth, dtype=float)
    scale = float(np.std(y))
    if scale < 1e-15:
        scale = max(float(np.max(np.abs(y))), 1.0)
    return float(np.sqrt(np.mean((p - y) ** 2)) / scale)


def learn_binary_count_rule(
    counts_a: Sequence[int], counts_b: Sequence[int], counts_ab: Sequence[int], train_n: int
) -> tuple[tuple[int, int, int, int], float, float]:
    """Find the exact sparse law in the natural basis 1,A,B,A*B.

    This assay is used only once on the first two cells. The selected composition
    law is then frozen and applied recursively to the third cell.
    """
    rows = [[1, int(a), int(b), int(a) * int(b)] for a, b in zip(counts_a[:train_n], counts_b[:train_n])]
    target = [int(v) for v in counts_ab[:train_n]]
    solution = list(sp.linsolve((sp.Matrix(rows), sp.Matrix(target))))
    if len(solution) != 1 or any(term.free_symbols for term in solution[0]):
        raise RuntimeError("Binary composition law was not identifiable")
    coeffs = tuple(int(term) for term in solution[0])
    prediction = [coeffs[0] + coeffs[1] * a + coeffs[2] * b + coeffs[3] * a * b for a, b in zip(counts_a, counts_b)]
    train_error = max(abs(prediction[i] - counts_ab[i]) for i in range(train_n))
    holdout_error = max(
        [abs(prediction[i] - counts_ab[i]) / max(abs(counts_ab[i]), 1) for i in range(train_n, len(counts_ab))]
        or [0.0]
    )
    return coeffs, float(train_error), float(holdout_error)


def compile_primitive_relation_cells(cells: Sequence[LocalCellMemory], trace_count: int, train_n: int) -> list[PrimitiveRelationCell]:
    results: list[PrimitiveRelationCell] = []
    by_id = {cell.anonymous_id: cell for cell in cells}
    for size in range(2, len(cells) + 1):
        for subset_cells in combinations(cells, size):
            matrices = [cell.matrix_array().astype(int) for cell in subset_cells]
            metrics = [cell.metric_array() for cell in subset_cells]
            matrix = _kron_many(matrices)
            metric = _kron_many(metrics)
            traces = _trace_powers(matrix, trace_count)
            predicted = np.prod(np.asarray([cell.traces for cell in subset_cells], dtype=object), axis=0)
            holdout_error = max(
                [
                    abs(float(predicted[i]) - traces[i]) / max(abs(float(traces[i])), 1.0)
                    for i in range(train_n, trace_count)
                ]
                or [0.0]
            )
            weight = size
            normalized = matrix.astype(float) / (cells[0].q ** (weight / 2.0))
            invariance = float(np.linalg.norm(normalized.T @ metric @ normalized - metric, ord=2))
            min_eig = float(np.min(np.linalg.eigvalsh(metric)))
            roots = np.linalg.eigvals(matrix.astype(float))
            target = cells[0].q ** (weight / 2.0)
            root_error = float(np.max(np.abs(np.abs(roots) - target) / target))
            results.append(
                PrimitiveRelationCell(
                    subset=tuple(cell.anonymous_id for cell in subset_cells),
                    weight=weight,
                    dimension=int(matrix.shape[0]),
                    traces=tuple(traces),
                    matrix_shape=tuple(matrix.shape),
                    zeta_memory_low=characteristic_polynomial_low(matrix),
                    root_modulus_target=float(target),
                    root_modulus_max_relative_error=root_error,
                    polarization_min_eigenvalue=min_eig,
                    polarization_invariance_error=invariance,
                    holdout_trace_max_relative_error=float(holdout_error),
                )
            )
    return results


def compile_global_layers(cells: Sequence[LocalCellMemory]) -> tuple[dict[int, np.ndarray], dict[int, np.ndarray]]:
    # Each local cell contributes H0=1, H1=F, H2=q. The same convolution is
    # recursively applied at every level; no product-specific special case.
    q = cells[0].q
    layers_F: dict[int, np.ndarray] = {0: np.asarray([[1]], dtype=int)}
    layers_G: dict[int, np.ndarray] = {0: np.asarray([[1.0]])}
    for cell in cells:
        local_F = {
            0: np.asarray([[1]], dtype=int),
            1: cell.matrix_array().astype(int),
            2: np.asarray([[q]], dtype=int),
        }
        local_G = {
            0: np.asarray([[1.0]]),
            1: cell.metric_array(),
            2: np.asarray([[1.0]]),
        }
        next_F: dict[int, list[np.ndarray]] = {}
        next_G: dict[int, list[np.ndarray]] = {}
        for i, Fi in layers_F.items():
            for j, Fj in local_F.items():
                next_F.setdefault(i + j, []).append(np.kron(Fi, Fj))
                next_G.setdefault(i + j, []).append(np.kron(layers_G[i], local_G[j]))
        layers_F = {k: block_diag(*blocks).astype(int) for k, blocks in next_F.items()}
        layers_G = {k: block_diag(*next_G[k]).astype(float) for k in next_G}
    return layers_F, layers_G


def predict_counts_from_layers(layers: dict[int, np.ndarray], count: int) -> list[int]:
    powers = {k: np.eye(M.shape[0], dtype=object) for k, M in layers.items()}
    out = []
    for _ in range(count):
        total = 0
        for k, M in layers.items():
            powers[k] = powers[k] @ np.asarray(M, dtype=object)
            total += ((-1) ** k) * int(sum(powers[k][i, i] for i in range(powers[k].shape[0])))
        out.append(int(total))
    return out


def compile_global_glue(
    cells: Sequence[LocalCellMemory],
    glued_counts: Sequence[int],
    pair_counts: Sequence[int],
    train_n: int,
) -> GlobalGlueResult:
    q = cells[0].q
    count = len(glued_counts)
    coeffs, train_rule_error, holdout_rule_error = learn_binary_count_rule(
        cells[0].counts, cells[1].counts, pair_counts, train_n
    )
    learned_rule = "CARTESIAN_RELATIONAL_PRODUCT" if coeffs == (0, 0, 0, 1) else "OTHER"

    # The rule learned on A,B is frozen and recursively applied to (A,B),C.
    predicted_recursive = [
        coeffs[0] + coeffs[1] * ab + coeffs[2] * c + coeffs[3] * ab * c
        for ab, c in zip(pair_counts, cells[2].counts)
    ]

    b = np.asarray([q**n + 1 for n in range(1, count + 1)], dtype=object)
    u = [np.asarray(cell.traces, dtype=object) for cell in cells]
    truth = np.asarray(glued_counts, dtype=object)
    local_only = b**3 - b**2 * (u[0] + u[1] + u[2])
    pair_layer = local_only + b * (u[0] * u[1] + u[0] * u[2] + u[1] * u[2])
    full_layer = pair_layer - u[0] * u[1] * u[2]

    holdout_truth = np.asarray(glued_counts[train_n:], dtype=float)
    local_nrmse = _nrmse(np.asarray(local_only[train_n:], dtype=float), holdout_truth)
    pair_nrmse = _nrmse(np.asarray(pair_layer[train_n:], dtype=float), holdout_truth)
    full_nrmse = _nrmse(np.asarray(full_layer[train_n:], dtype=float), holdout_truth)
    global_holdout = max(
        [abs(predicted_recursive[i] - glued_counts[i]) / max(abs(glued_counts[i]), 1) for i in range(train_n, count)]
        or [0.0]
    )

    layers_F, layers_G = compile_global_layers(cells)
    predicted_layers = predict_counts_from_layers(layers_F, count)
    if predicted_layers != [int(v) for v in glued_counts]:
        raise RuntimeError("Layered determinant compiler did not reconstruct global counts")

    layer_dimensions = {k: int(M.shape[0]) for k, M in layers_F.items()}
    expected = tuple(int(sp.binomial(2 * len(cells), k)) for k in range(2 * len(cells) + 1))
    factors = {k: characteristic_polynomial_low(M) for k, M in layers_F.items()}

    global_min = float("inf")
    global_inv = 0.0
    layer_trace_rows: list[dict] = []
    for k, F in sorted(layers_F.items()):
        G = layers_G[k]
        U = F.astype(float) / (q ** (k / 2.0))
        inv = float(np.linalg.norm(U.T @ G @ U - G, ord=2))
        mine = float(np.min(np.linalg.eigvalsh(G)))
        global_min = min(global_min, mine)
        global_inv = max(global_inv, inv)
        roots = np.linalg.eigvals(F.astype(float))
        target = q ** (k / 2.0)
        layer_trace_rows.append(
            {
                "degree": k,
                "dimension": int(F.shape[0]),
                "target_modulus": float(target),
                "max_modulus_relative_error": float(np.max(np.abs(np.abs(roots) - target) / max(target, 1e-15))),
                "polarization_min_eigenvalue": mine,
                "polarization_invariance_error": inv,
            }
        )

    relations = compile_primitive_relation_cells(cells, count, train_n)
    relation_birth = (
        learned_rule == "CARTESIAN_RELATIONAL_PRODUCT"
        and holdout_rule_error == 0.0
        and full_nrmse < 1e-12
        and pair_nrmse > full_nrmse + 1e-10
        and all(r.polarization_min_eigenvalue > 0 for r in relations)
    )
    return GlobalGlueResult(
        cell_ids=tuple(cell.anonymous_id for cell in cells),
        learned_binary_rule=learned_rule,
        learned_rule_coefficients=coeffs,
        train_rule_error=train_rule_error,
        holdout_rule_error=holdout_rule_error,
        layer_dimensions=layer_dimensions,
        expected_binomial_dimensions=expected,
        layer_trace_rows=tuple(layer_trace_rows),
        local_only_nrmse=local_nrmse,
        pair_layer_nrmse=pair_nrmse,
        full_layer_nrmse=full_nrmse,
        global_count_holdout_max_relative_error=float(global_holdout),
        zeta_layer_factors_low=factors,
        global_polarization_min_eigenvalue=global_min,
        global_polarization_max_invariance_error=global_inv,
        primitive_relation_cells=tuple(relations),
        relation_birth=relation_birth,
    )
