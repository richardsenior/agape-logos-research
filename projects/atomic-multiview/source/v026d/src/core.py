from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.kernel_ridge import KernelRidge
from sklearn.metrics import pairwise_distances
from sklearn.preprocessing import StandardScaler

VIEW_NAMES = (
    "configuration_boundary",
    "energetic_response",
    "geometric_phase",
    "thermal_oxidation",
)
PAIR_INDICES = tuple(combinations(range(4), 2))
SHELL_CLOSURES = np.array([2, 10, 18, 36, 54, 86], dtype=int)


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_protocol(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_source(csv_path: str | Path, protocol: Mapping[str, object]) -> pd.DataFrame:
    expected = str(protocol["source"]["sha256"])
    actual = sha256_file(csv_path)
    if actual != expected:
        raise RuntimeError(f"source SHA mismatch: {actual} != {expected}")
    df = pd.read_csv(csv_path)
    required = list(protocol["row_contract"]["required_nonmissing"])
    out = df[df[required].notna().all(axis=1)].copy().reset_index(drop=True)
    expected_n = int(protocol["row_contract"]["expected_row_count"])
    if len(out) != expected_n:
        raise RuntimeError(f"unexpected selected row count {len(out)} != {expected_n}")
    return out


def make_anonymous_split(n: int, protocol: Mapping[str, object]) -> dict:
    cfg = protocol["anonymous_split"]
    rng = np.random.default_rng(int(cfg["seed"]))
    order = rng.permutation(n)
    nd = int(cfg["development_count"])
    nv = int(cfg["validation_count"])
    nh = int(cfg["final_holdout_count"])
    if nd + nv + nh != n:
        raise RuntimeError("split sizes do not sum to row count")
    anonymous_ids = np.array([f"anon_{k:03d}" for k in rng.permutation(n)], dtype=object)
    return {
        "development": order[:nd],
        "validation": order[nd : nd + nv],
        "holdout": order[nd + nv :],
        "anonymous_ids": anonymous_ids,
    }


_CAPACITY = {"s": 2, "p": 6, "d": 10, "f": 14}


def configuration_features(text: object) -> np.ndarray:
    s = str(text).replace("(predicted)", "").strip()
    tokens = [(int(n), orb, int(occ)) for n, orb, occ in re.findall(r"(\d+)([spdf])(\d+)", s)]
    if not tokens:
        return np.zeros(14, dtype=float)
    nmax = max(n for n, _, _ in tokens)
    occ = {(n, orb): value for n, orb, value in tokens}
    boundary = [
        occ.get((nmax, "s"), 0) / 2.0,
        occ.get((nmax, "p"), 0) / 6.0,
        occ.get((nmax - 1, "d"), 0) / 10.0,
        occ.get((nmax - 2, "f"), 0) / 14.0,
    ]
    explicit = sum(v for _, _, v in tokens)
    subshell_count = len(tokens)
    open_count = sum(1 for _, orb, v in tokens if 0 < v < _CAPACITY[orb])
    unpaired_proxy = sum(min(v, _CAPACITY[orb] - v) for _, orb, v in tokens)
    fullness = float(np.mean([v / _CAPACITY[orb] for _, orb, v in tokens]))
    last = tokens[-1][1]
    last_one_hot = [1.0 if last == orb else 0.0 for orb in "spdf"]
    # Deliberately no noble-gas-core expansion and no total electron count.
    return np.array(
        [
            nmax / 7.0,
            *boundary,
            explicit / 32.0,
            subshell_count / 5.0,
            open_count / 4.0,
            unpaired_proxy / 14.0,
            fullness,
            *last_one_hot,
        ],
        dtype=float,
    )


def oxidation_features(text: object) -> np.ndarray:
    if pd.isna(text):
        return np.zeros(10, dtype=float)
    values: List[int] = []
    for part in str(text).split(","):
        match = re.search(r"([+-]?\d+)", part.strip())
        if match:
            values.append(int(match.group(1)))
    if not values:
        return np.zeros(10, dtype=float)
    a = np.asarray(values, dtype=float)
    return np.array(
        [
            np.min(a) / 8.0,
            np.max(a) / 8.0,
            np.mean(a) / 8.0,
            np.std(a) / 8.0,
            len(a) / 8.0,
            np.mean(a < 0),
            np.mean(a > 0),
            float(np.any(a == 0)),
            (np.max(a) - np.min(a)) / 16.0,
            np.mean(np.abs(a)) / 8.0,
        ],
        dtype=float,
    )


@dataclass
class FeatureBundle:
    views: List[np.ndarray]
    raw_views: List[np.ndarray]
    scalers: List[StandardScaler]
    runtime_registry: pd.DataFrame


def build_physical_views(df: pd.DataFrame, fit_indices: Sequence[int]) -> FeatureBundle:
    fit_indices = np.asarray(fit_indices, dtype=int)
    config = np.vstack([configuration_features(v) for v in df["ElectronConfiguration"]])

    en = df["Electronegativity"].to_numpy(dtype=float)
    ie = df["IonizationEnergy"].to_numpy(dtype=float)
    ea = df["ElectronAffinity"].to_numpy(dtype=float)
    en_missing = np.isnan(en).astype(float)
    ea_missing = np.isnan(ea).astype(float)
    en_median = float(np.nanmedian(en[fit_indices]))
    ea_median = float(np.nanmedian(ea[fit_indices]))
    en = np.where(np.isnan(en), en_median, en)
    ea = np.where(np.isnan(ea), ea_median, ea)
    energy = np.column_stack(
        [
            en,
            ie,
            ea,
            en_missing,
            ea_missing,
            ie / (en + 1e-6),
            ea / (ie + 1e-6),
            (ie - ea) / (ie + 1e-6),
        ]
    )

    standard_states = ("Gas", "Liquid", "Solid")
    state = np.column_stack([(df["StandardState"] == name).astype(float) for name in standard_states])
    radius = df["AtomicRadius"].to_numpy(dtype=float)
    density = df["Density"].to_numpy(dtype=float)
    geometry = np.column_stack(
        [
            np.log(radius),
            np.log(density),
            np.log(density * radius**3 + 1e-12),
            3.0 * np.log(radius),
            np.log(density / (radius + 1e-12)),
            state,
        ]
    )

    melting = df["MeltingPoint"].to_numpy(dtype=float)
    boiling = df["BoilingPoint"].to_numpy(dtype=float)
    oxidation = np.vstack([oxidation_features(v) for v in df["OxidationStates"]])
    thermal = np.column_stack(
        [
            np.log(melting),
            np.log(boiling),
            np.log(np.abs(boiling - melting) + 1.0),
            state,
            oxidation,
        ]
    )

    raw = [config, energy, geometry, thermal]
    views: List[np.ndarray] = []
    scalers: List[StandardScaler] = []
    registry_rows: List[dict] = []
    for name, matrix in zip(VIEW_NAMES, raw):
        scaler = StandardScaler().fit(matrix[fit_indices])
        scaled = scaler.transform(matrix)
        views.append(scaled)
        scalers.append(scaler)
        for col in range(matrix.shape[1]):
            registry_rows.append({"view": name, "feature_index": col})
    return FeatureBundle(
        views=views,
        raw_views=raw,
        scalers=scalers,
        runtime_registry=pd.DataFrame(registry_rows),
    )


def robust_normalize_cost(cost: np.ndarray) -> np.ndarray:
    cost = np.asarray(cost, dtype=float)
    med = float(np.median(cost))
    q25, q75 = np.quantile(cost, [0.25, 0.75])
    scale = float(q75 - q25)
    if scale < 1e-12:
        scale = float(np.std(cost) + 1e-12)
    return (cost - med) / scale


def fit_directional_decoder(
    views: Sequence[np.ndarray],
    fit_indices: Sequence[int],
    source: int,
    target: int,
    alpha: float,
    gamma: float,
    target_permutation: np.ndarray | None = None,
) -> KernelRidge:
    fit_indices = np.asarray(fit_indices, dtype=int)
    target_indices = fit_indices if target_permutation is None else fit_indices[np.asarray(target_permutation, dtype=int)]
    return KernelRidge(alpha=alpha, kernel="rbf", gamma=gamma).fit(
        views[source][fit_indices], views[target][target_indices]
    )


def fit_all_decoders(
    views: Sequence[np.ndarray], fit_indices: Sequence[int], alpha: float, gamma: float
) -> Dict[Tuple[int, int], KernelRidge]:
    return {
        (a, b): fit_directional_decoder(views, fit_indices, a, b, alpha, gamma)
        for a in range(4)
        for b in range(4)
        if a != b
    }


def forward_cost(
    views: Sequence[np.ndarray],
    fit_indices: Sequence[int],
    source_indices: Sequence[int],
    target_indices: Sequence[int],
    source: int,
    target: int,
    alpha: float,
    gamma: float,
    target_permutation: np.ndarray | None = None,
) -> np.ndarray:
    model = fit_directional_decoder(
        views, fit_indices, source, target, alpha, gamma, target_permutation=target_permutation
    )
    prediction = model.predict(views[source][np.asarray(source_indices, dtype=int)])
    return pairwise_distances(prediction, views[target][np.asarray(target_indices, dtype=int)])


def reciprocal_cost(
    views: Sequence[np.ndarray],
    fit_indices: Sequence[int],
    source_indices: Sequence[int],
    target_indices: Sequence[int],
    source: int,
    target: int,
    alpha: float,
    gamma: float,
    target_permutation: np.ndarray | None = None,
) -> np.ndarray:
    source_indices = np.asarray(source_indices, dtype=int)
    target_indices = np.asarray(target_indices, dtype=int)
    fit_indices = np.asarray(fit_indices, dtype=int)
    if target_permutation is None:
        forward_model = fit_directional_decoder(views, fit_indices, source, target, alpha, gamma)
        reverse_model = fit_directional_decoder(views, fit_indices, target, source, alpha, gamma)
    else:
        permutation = np.asarray(target_permutation, dtype=int)
        target_fit = fit_indices[permutation]
        forward_model = KernelRidge(alpha=alpha, kernel="rbf", gamma=gamma).fit(
            views[source][fit_indices], views[target][target_fit]
        )
        reverse_model = KernelRidge(alpha=alpha, kernel="rbf", gamma=gamma).fit(
            views[target][target_fit], views[source][fit_indices]
        )
    forward_prediction = forward_model.predict(views[source][source_indices])
    reverse_prediction = reverse_model.predict(views[target][target_indices])
    forward = pairwise_distances(forward_prediction, views[target][target_indices])
    reverse = pairwise_distances(reverse_prediction, views[source][source_indices]).T
    return robust_normalize_cost(forward) + robust_normalize_cost(reverse)


def hungarian_identity(
    cost: np.ndarray,
    source_ids: Sequence[str],
    target_ids: Sequence[str],
) -> dict:
    source_ids = np.asarray(source_ids, dtype=object)
    target_ids = np.asarray(target_ids, dtype=object)
    rows, cols = linear_sum_assignment(cost)
    prediction = {str(source_ids[r]): str(target_ids[c]) for r, c in zip(rows, cols)}
    correct = np.array([prediction[str(source_ids[i])] == str(source_ids[i]) for i in range(len(source_ids))])
    return {
        "accuracy": float(np.mean(correct)),
        "correct_count": int(np.sum(correct)),
        "prediction": prediction,
        "rows": rows,
        "cols": cols,
        "correct_mask": correct,
    }


def select_hyperparameters(
    views: Sequence[np.ndarray],
    development: Sequence[int],
    validation: Sequence[int],
    anonymous_ids: Sequence[str],
    alpha_grid: Sequence[float],
    gamma_grid: Sequence[float],
) -> Tuple[dict, pd.DataFrame]:
    validation = np.asarray(validation, dtype=int)
    ids = np.asarray(anonymous_ids, dtype=object)[validation]
    rows: List[dict] = []
    for alpha in alpha_grid:
        for gamma in gamma_grid:
            accuracies: List[float] = []
            for target in (1, 2, 3):
                cost = reciprocal_cost(
                    views, development, validation, validation, 0, target, float(alpha), float(gamma)
                )
                result = hungarian_identity(cost, ids, ids)
                accuracies.append(float(result["accuracy"]))
            rows.append(
                {
                    "alpha": float(alpha),
                    "gamma": float(gamma),
                    "mean_accuracy": float(np.mean(accuracies)),
                    "min_pair_accuracy": float(np.min(accuracies)),
                    "acc_01": accuracies[0],
                    "acc_02": accuracies[1],
                    "acc_03": accuracies[2],
                }
            )
    table = pd.DataFrame(rows)
    table = table.sort_values(
        ["mean_accuracy", "min_pair_accuracy", "gamma", "alpha"],
        ascending=[False, False, True, True],
    ).reset_index(drop=True)
    best = table.iloc[0].to_dict()
    return best, table


def independently_permuted_view_indices(
    holdout: Sequence[int], seeds: Sequence[int]
) -> List[np.ndarray]:
    holdout = np.asarray(holdout, dtype=int)
    if len(seeds) != 4:
        raise ValueError("exactly four view permutation seeds required")
    out: List[np.ndarray] = []
    for seed in seeds:
        rng = np.random.default_rng(int(seed))
        out.append(holdout[rng.permutation(len(holdout))])
    return out


def pairwise_identity_evaluation(
    views: Sequence[np.ndarray],
    fit_indices: Sequence[int],
    permuted_holdout: Sequence[np.ndarray],
    anonymous_ids: Sequence[str],
    alpha: float,
    gamma: float,
) -> Tuple[pd.DataFrame, Dict[int, dict], Dict[int, np.ndarray], Dict[int, np.ndarray]]:
    anon = np.asarray(anonymous_ids, dtype=object)
    source_indices = np.asarray(permuted_holdout[0], dtype=int)
    source_ids = anon[source_indices]
    rows: List[dict] = []
    predictions: Dict[int, dict] = {}
    reciprocal_costs: Dict[int, np.ndarray] = {}
    forward_costs: Dict[int, np.ndarray] = {}
    for target in (1, 2, 3):
        target_indices = np.asarray(permuted_holdout[target], dtype=int)
        target_ids = anon[target_indices]
        cf = forward_cost(
            views, fit_indices, source_indices, target_indices, 0, target, alpha, gamma
        )
        cr = reciprocal_cost(
            views, fit_indices, source_indices, target_indices, 0, target, alpha, gamma
        )
        rf = hungarian_identity(cf, source_ids, target_ids)
        rr = hungarian_identity(cr, source_ids, target_ids)
        predictions[target] = rr["prediction"]
        reciprocal_costs[target] = cr
        forward_costs[target] = cf
        rows.append(
            {
                "source_view": VIEW_NAMES[0],
                "target_view": VIEW_NAMES[target],
                "forward_accuracy": rf["accuracy"],
                "reciprocal_accuracy": rr["accuracy"],
                "forward_correct": rf["correct_count"],
                "reciprocal_correct": rr["correct_count"],
                "holdout_size": len(source_indices),
            }
        )
    return pd.DataFrame(rows), predictions, reciprocal_costs, forward_costs


def exact_multiview_fraction(
    source_indices: Sequence[int], anonymous_ids: Sequence[str], predictions: Mapping[int, Mapping[str, str]]
) -> Tuple[float, pd.DataFrame]:
    anon = np.asarray(anonymous_ids, dtype=object)
    records: List[dict] = []
    for index in np.asarray(source_indices, dtype=int):
        identity = str(anon[index])
        flags = {target: predictions[target][identity] == identity for target in (1, 2, 3)}
        records.append(
            {
                "anonymous_id": identity,
                "match_energy": flags[1],
                "match_geometry": flags[2],
                "match_thermal": flags[3],
                "all_three": all(flags.values()),
            }
        )
    table = pd.DataFrame(records)
    return float(table["all_three"].mean()), table


def true_cost_positions(
    source_indices: Sequence[int], target_indices: Sequence[int], anonymous_ids: Sequence[str]
) -> np.ndarray:
    anon = np.asarray(anonymous_ids, dtype=object)
    target_pos = {str(anon[index]): j for j, index in enumerate(np.asarray(target_indices, dtype=int))}
    return np.array([target_pos[str(anon[index])] for index in np.asarray(source_indices, dtype=int)], dtype=int)


def correct_vs_wrong_cost_test(
    cost_matrices: Mapping[int, np.ndarray],
    permuted_holdout: Sequence[np.ndarray],
    anonymous_ids: Sequence[str],
    draws: int,
    seed: int,
) -> dict:
    source = np.asarray(permuted_holdout[0], dtype=int)
    correct: List[float] = []
    wrong: List[float] = []
    per_source_margin: List[float] = []
    for target, cost in cost_matrices.items():
        truth = true_cost_positions(source, permuted_holdout[target], anonymous_ids)
        for row, col in enumerate(truth):
            correct.append(float(cost[row, col]))
            mask = np.ones(cost.shape[1], dtype=bool)
            mask[col] = False
            wrong.extend(map(float, cost[row, mask]))
            per_source_margin.append(float(np.median(cost[row, mask]) - cost[row, col]))
    observed = float(np.mean(per_source_margin))
    rng = np.random.default_rng(seed)
    null: List[float] = []
    n = len(source)
    for _ in range(draws):
        margins: List[float] = []
        for target, cost in cost_matrices.items():
            truth = true_cost_positions(source, permuted_holdout[target], anonymous_ids)
            shuffled = truth[rng.permutation(n)]
            for row, col in enumerate(shuffled):
                mask = np.ones(cost.shape[1], dtype=bool)
                mask[col] = False
                margins.append(float(np.median(cost[row, mask]) - cost[row, col]))
        null.append(float(np.mean(margins)))
    p = (1 + sum(value >= observed for value in null)) / (1 + len(null))
    return {
        "correct_cost_median": float(np.median(correct)),
        "wrong_cost_median": float(np.median(wrong)),
        "mean_correct_margin": observed,
        "permutation_p": float(p),
        "null_mean": float(np.mean(null)),
    }


def anchor_shuffle_null(
    views: Sequence[np.ndarray],
    fit_indices: Sequence[int],
    permuted_holdout: Sequence[np.ndarray],
    anonymous_ids: Sequence[str],
    alpha: float,
    gamma: float,
    observed_mean_accuracy: float,
    draws: int,
    seed: int,
) -> Tuple[dict, pd.DataFrame]:
    fit_indices = np.asarray(fit_indices, dtype=int)
    source = np.asarray(permuted_holdout[0], dtype=int)
    anon = np.asarray(anonymous_ids, dtype=object)
    source_ids = anon[source]
    rng = np.random.default_rng(seed)
    records: List[dict] = []
    for draw in range(draws):
        permutation = rng.permutation(len(fit_indices))
        accs: List[float] = []
        for target in (1, 2, 3):
            target_indices = np.asarray(permuted_holdout[target], dtype=int)
            target_ids = anon[target_indices]
            cost = reciprocal_cost(
                views,
                fit_indices,
                source,
                target_indices,
                0,
                target,
                alpha,
                gamma,
                target_permutation=permutation,
            )
            accs.append(float(hungarian_identity(cost, source_ids, target_ids)["accuracy"]))
        records.append({"draw": draw, "mean_accuracy": float(np.mean(accs))})
    table = pd.DataFrame(records)
    p = (1 + int(np.sum(table["mean_accuracy"].to_numpy() >= observed_mean_accuracy))) / (1 + len(table))
    return {
        "observed_mean_accuracy": float(observed_mean_accuracy),
        "null_mean_accuracy": float(table["mean_accuracy"].mean()),
        "null_max_accuracy": float(table["mean_accuracy"].max()),
        "permutation_p": float(p),
    }, table


def closed_path_signature(
    views: Sequence[np.ndarray],
    decoders: Mapping[Tuple[int, int], KernelRidge],
    view_subset: Sequence[int] = (0, 1, 2, 3),
) -> Tuple[np.ndarray, List[str]]:
    subset = tuple(int(v) for v in view_subset)
    values: List[np.ndarray] = []
    names: List[str] = []
    for a, b in combinations(subset, 2):
        xa, xb = views[a], views[b]
        xaba = decoders[(b, a)].predict(decoders[(a, b)].predict(xa))
        xbab = decoders[(a, b)].predict(decoders[(b, a)].predict(xb))
        ra = np.linalg.norm(xaba - xa, axis=1) / math.sqrt(xa.shape[1])
        rb = np.linalg.norm(xbab - xb, axis=1) / math.sqrt(xb.shape[1])
        values.append(0.5 * (ra + rb))
        names.append(f"pair_{a}{b}")
    if len(subset) == 4:
        cycles = ((0, 1, 2, 3, 0), (0, 2, 1, 3, 0), (0, 3, 2, 1, 0))
    elif len(subset) == 3:
        a, b, c = subset
        cycles = ((a, b, c, a),)
    else:
        cycles = ()
    for cycle in cycles:
        x = views[cycle[0]]
        for a, b in zip(cycle[:-1], cycle[1:]):
            x = decoders[(a, b)].predict(x)
        residual = np.linalg.norm(x - views[cycle[0]], axis=1) / math.sqrt(views[cycle[0]].shape[1])
        values.append(residual)
        names.append("cycle_" + "".join(map(str, cycle)))
    return np.column_stack(values), names


def shell_boundary_audit(
    signature: np.ndarray,
    atomic_numbers: Sequence[int],
    fit_indices: Sequence[int],
    closures: Sequence[int],
    draws: int,
    seed: int,
) -> Tuple[dict, pd.DataFrame, pd.DataFrame]:
    fit_indices = np.asarray(fit_indices, dtype=int)
    scaler = StandardScaler().fit(signature[fit_indices])
    standardized = scaler.transform(signature)
    z = np.asarray(atomic_numbers, dtype=int)
    order = np.argsort(z)
    z_sorted = z[order]
    s_sorted = standardized[order]
    jumps = np.linalg.norm(np.diff(s_sorted, axis=0), axis=1)
    boundary_z = z_sorted[:-1]
    rows = pd.DataFrame({"boundary_Z": boundary_z, "jump": jumps})
    eligible = [int(value) for value in closures if int(value) in set(map(int, boundary_z))]
    observed_values = [float(jumps[np.where(boundary_z == value)[0][0]]) for value in eligible]
    observed = float(np.mean(observed_values))
    rng = np.random.default_rng(seed)
    null = np.array(
        [float(np.mean(rng.choice(jumps, size=len(eligible), replace=False))) for _ in range(draws)],
        dtype=float,
    )
    p = (1 + int(np.sum(null >= observed))) / (1 + len(null))
    closure_table = pd.DataFrame(
        {"closure_Z": eligible, "jump": observed_values, "percentile": [float(np.mean(jumps <= v)) for v in observed_values]}
    )
    return {
        "eligible_closure_count": len(eligible),
        "mean_closure_jump": observed,
        "mean_null_jump": float(np.mean(null)),
        "permutation_p": float(p),
        "median_all_jump": float(np.median(jumps)),
        "q90_all_jump": float(np.quantile(jumps, 0.90)),
    }, rows, closure_table


def random_orthogonal(dimension: int, rng: np.random.Generator) -> np.ndarray:
    q, r = np.linalg.qr(rng.normal(size=(dimension, dimension)))
    signs = np.sign(np.diag(r))
    signs[signs == 0] = 1.0
    return q @ np.diag(signs)


class _GaugeTransformedDecoder:
    def __init__(self, base, source_q: np.ndarray, target_q: np.ndarray):
        self.base = base
        self.source_q = np.asarray(source_q, dtype=float)
        self.target_q = np.asarray(target_q, dtype=float)

    def predict(self, x: np.ndarray) -> np.ndarray:
        # x' = x Q_source, hence x = x' Q_source^T.
        original = np.asarray(x, dtype=float) @ self.source_q.T
        return self.base.predict(original) @ self.target_q


def orthogonal_gauge_audit(
    views: Sequence[np.ndarray],
    fit_indices: Sequence[int],
    alpha: float,
    gamma: float,
    reference_signature: np.ndarray,
    seed: int,
) -> dict:
    """Audit covariance of the *same learned relation* under chart rotations.

    The primary result transports each frozen decoder analytically.  A secondary
    retraining diagnostic is retained because finite linear solves may amplify
    roundoff even though the RBF Gram matrix is mathematically invariant.
    """
    rng = np.random.default_rng(seed)
    gauges = [random_orthogonal(view.shape[1], rng) for view in views]
    transformed = [view @ q for view, q in zip(views, gauges)]

    base_decoders = fit_all_decoders(views, fit_indices, alpha, gamma)
    transported = {
        (a, b): _GaugeTransformedDecoder(base_decoders[(a, b)], gauges[a], gauges[b])
        for a in range(4)
        for b in range(4)
        if a != b
    }
    transported_signature, _ = closed_path_signature(transformed, transported)

    retrained_decoders = fit_all_decoders(transformed, fit_indices, alpha, gamma)
    retrained_signature, _ = closed_path_signature(transformed, retrained_decoders)
    return {
        "max_signature_abs_error": float(np.max(np.abs(transported_signature - reference_signature))),
        "mean_signature_abs_error": float(np.mean(np.abs(transported_signature - reference_signature))),
        "retrained_max_signature_abs_error": float(np.max(np.abs(retrained_signature - reference_signature))),
        "retrained_mean_signature_abs_error": float(np.mean(np.abs(retrained_signature - reference_signature))),
    }

def relabel_invariance_audit(
    views: Sequence[np.ndarray],
    fit_indices: Sequence[int],
    alpha: float,
    gamma: float,
    reference_signature: np.ndarray,
    seed: int,
) -> dict:
    n = len(views[0])
    rng = np.random.default_rng(seed)
    permutation = rng.permutation(n)
    inverse = np.empty_like(permutation)
    inverse[permutation] = np.arange(n)
    transformed_views = [view[permutation] for view in views]
    position = {int(old): int(new) for new, old in enumerate(permutation)}
    transformed_fit = np.array([position[int(index)] for index in fit_indices], dtype=int)
    decoders = fit_all_decoders(transformed_views, transformed_fit, alpha, gamma)
    signature, _ = closed_path_signature(transformed_views, decoders)
    restored = signature[inverse]
    return {
        "max_signature_abs_error": float(np.max(np.abs(restored - reference_signature))),
        "exact_within_1e_10": bool(np.max(np.abs(restored - reference_signature)) < 1e-10),
    }


def raw_feature_shell_baseline(
    views: Sequence[np.ndarray],
    atomic_numbers: Sequence[int],
    fit_indices: Sequence[int],
    closures: Sequence[int],
    draws: int,
    seed: int,
) -> dict:
    matrix = np.concatenate(list(views), axis=1)
    metrics, _, _ = shell_boundary_audit(matrix, atomic_numbers, fit_indices, closures, draws, seed)
    return metrics


def compile_criteria(metrics: Mapping[str, object], protocol: Mapping[str, object]) -> Dict[str, bool]:
    c = protocol["criteria"]
    return {
        "PASS_SOURCE_AND_LABEL_FIREWALL": bool(metrics["label_firewall"]),
        "PASS_PROTOCOL_AND_SOURCE_INTEGRITY": bool(metrics["integrity"]),
        "PASS_BLIND_RECIPROCAL_CROSS_VIEW_IDENTITY": float(metrics["mean_reciprocal_accuracy"]) >= float(c["mean_reference_holdout_identity_accuracy_min"]),
        "PASS_EXACT_THREE_VIEW_IDENTITY": float(metrics["exact_three_view_fraction"]) >= float(c["exact_three_view_identity_fraction_min"]),
        "PASS_RECIPROCAL_OVER_ONE_WAY_DECODER": float(metrics["reciprocal_minus_forward"]) >= float(c["reciprocal_minus_forward_accuracy_min"]),
        "PASS_CORRECT_MATCH_CLOSED_PATH_SEPARATION": float(metrics["cost_separation_p"]) <= float(c["correct_vs_wrong_reciprocal_cost_permutation_p_max"]),
        "PASS_ANCHOR_CORRESPONDENCE_SHUFFLE_CONTROL": float(metrics["anchor_shuffle_p"]) <= float(c["anchor_shuffle_identity_p_max"]),
        "PASS_PHYSICAL_CLOSED_PATH_SHELL_BOUNDARY_SIGNAL": float(metrics["shell_boundary_p"]) <= float(c["closed_path_shell_boundary_p_max"]),
        "PASS_SHELL_SIGNAL_WITHOUT_CONFIGURATION_VIEW": float(metrics["shell_boundary_no_config_p"]) <= float(c["no_configuration_shell_boundary_p_max"]),
        "PASS_ORTHOGONAL_GAUGE_COVARIANCE": float(metrics["gauge_max_error"]) <= float(c["orthogonal_gauge_signature_error_max"]),
        "PASS_RELABEL_INVARIANCE": bool(metrics["relabel_invariance"]),
    }
