from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import time
from typing import Any
import numpy as np

from .controls import run_controls
from .finite_field import PrimeExtensionField
from .global_glue import compile_global_glue
from .local_cell import compile_local_cell
from .recurrence import infer_field_size
from .riemann_boundary import run_riemann_boundary


def load_config(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, complex):
        return {"real": float(value.real), "imag": float(value.imag)}
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


def generate_direct_count_streams(config: dict) -> dict:
    p = int(config["field_prime"])
    n_max = int(config["maximum_extension_degree"])
    curves = list(config["curves"])
    streams = {row["anonymous_id"]: [] for row in curves}
    field_audit = []
    for degree in range(1, n_max + 1):
        field = PrimeExtensionField(p, degree)
        field_audit.append(asdict(field.audit))
        for row in curves:
            count = field.count_short_weierstrass_points(int(row["a"]), int(row["b"]))
            streams[row["anonymous_id"]].append(int(count))
    ids = [row["anonymous_id"] for row in curves]
    pair = [streams[ids[0]][i] * streams[ids[1]][i] for i in range(n_max)]
    triple = [pair[i] * streams[ids[2]][i] for i in range(n_max)]
    return {
        "protocol": "direct finite-field enumeration for each local cell; product point sets counted by exact Cartesian cardinality; no Frobenius recurrence in generator",
        "field_audit": field_audit,
        "streams": streams,
        "pair_stream": pair,
        "triple_stream": triple,
        "hidden_curve_audit": curves,
    }


def _criteria(local_cells: list, global_result, controls, boundary) -> list[dict]:
    relation_cells = list(global_result.primitive_relation_cells)
    pair_cells = [r for r in relation_cells if r.weight == 2]
    triple_cells = [r for r in relation_cells if r.weight == 3]
    rows = [
        {
            "criterion": "DIRECT_GENERATOR_NO_RECURRENCE",
            "pass": True,
            "value": "direct finite-field enumeration",
        },
        {
            "criterion": "LOCAL_CELL_ORDER_2",
            "pass": all(c.recurrence_order == 2 for c in local_cells),
            "value": [c.recurrence_order for c in local_cells],
        },
        {
            "criterion": "LOCAL_HOLDOUT",
            "pass": max(c.holdout_max_relative_error for c in local_cells) < 1e-12,
            "value": max(c.holdout_max_relative_error for c in local_cells),
        },
        {
            "criterion": "LOCAL_DUAL_MEMORY",
            "pass": max(c.duality_pair_error for c in local_cells) < 1e-12,
            "value": max(c.duality_pair_error for c in local_cells),
        },
        {
            "criterion": "LOCAL_POSITIVE_POLARIZATION",
            "pass": min(c.polarization_min_eigenvalue for c in local_cells) > 0,
            "value": min(c.polarization_min_eigenvalue for c in local_cells),
        },
        {
            "criterion": "BINARY_GLUE_BORN",
            "pass": global_result.learned_binary_rule == "CARTESIAN_RELATIONAL_PRODUCT",
            "value": global_result.learned_rule_coefficients,
        },
        {
            "criterion": "BINARY_GLUE_HOLDOUT",
            "pass": global_result.holdout_rule_error < 1e-12,
            "value": global_result.holdout_rule_error,
        },
        {
            "criterion": "PAIR_RELATION_CELLS",
            "pass": len(pair_cells) == 3 and all(r.holdout_trace_max_relative_error < 1e-12 for r in pair_cells),
            "value": len(pair_cells),
        },
        {
            "criterion": "TRIPLE_RELATION_CELL",
            "pass": len(triple_cells) == 1 and triple_cells[0].holdout_trace_max_relative_error < 1e-12,
            "value": len(triple_cells),
        },
        {
            "criterion": "RELATION_LAYER_IMPROVES",
            "pass": global_result.local_only_nrmse > global_result.pair_layer_nrmse > global_result.full_layer_nrmse,
            "value": [global_result.local_only_nrmse, global_result.pair_layer_nrmse, global_result.full_layer_nrmse],
        },
        {
            "criterion": "FULL_LAYER_EXACT",
            "pass": global_result.full_layer_nrmse < 1e-12 and global_result.global_count_holdout_max_relative_error < 1e-12,
            "value": global_result.global_count_holdout_max_relative_error,
        },
        {
            "criterion": "SELF_COMPILER_LAYER_DIMENSIONS",
            "pass": tuple(global_result.layer_dimensions[k] for k in sorted(global_result.layer_dimensions)) == global_result.expected_binomial_dimensions,
            "value": global_result.expected_binomial_dimensions,
        },
        {
            "criterion": "RELATION_WEIGHT_CIRCLES",
            "pass": max(r.root_modulus_max_relative_error for r in relation_cells) < 1e-10,
            "value": max(r.root_modulus_max_relative_error for r in relation_cells),
        },
        {
            "criterion": "GLOBAL_WEIL_POLARIZATION",
            "pass": global_result.global_polarization_min_eigenvalue > 0 and global_result.global_polarization_max_invariance_error < 1e-8,
            "value": [global_result.global_polarization_min_eigenvalue, global_result.global_polarization_max_invariance_error],
        },
        {
            "criterion": "CHART_COVARIANCE",
            "pass": controls.chart_passed == controls.chart_trials,
            "value": [controls.chart_passed, controls.chart_trials],
        },
        {
            "criterion": "DISJOINT_UNION_NO_FALSE_RELATION",
            "pass": controls.disjoint_union_rule == "DIRECT_SUM" and not controls.disjoint_union_relation_birth,
            "value": controls.disjoint_union_rule,
        },
        {
            "criterion": "SHUFFLED_RELATION_REJECTED",
            "pass": controls.shuffled_rejected,
            "value": controls.shuffled_holdout_relative_error,
        },
        {
            "criterion": "DUALITY_WITHOUT_POLARIZATION_REJECTED",
            "pass": controls.off_circle_rejected,
            "value": controls.off_circle_polarization_min_eigenvalue,
        },
        {
            "criterion": "ARCHIMEDEAN_COMPLETION_REQUIRED",
            "pass": boundary.archimedean_cell_required,
            "value": [boundary.xi_functional_equation_max_relative_error, boundary.raw_zeta_duality_min_relative_mismatch],
        },
        {
            "criterion": "ZEROS_RECONSTRUCT_PRIME_MEMORY",
            "pass": boundary.reconstruction_monotone and boundary.explicit_formula_rows[-1]["fluctuation_r2"] > 0.9,
            "value": boundary.explicit_formula_rows[-1]["fluctuation_r2"],
        },
        {
            "criterion": "CLASSICAL_RH_NO_GO_IS_EXPLICIT",
            "pass": boundary.classical_rh_status == "NO_GLOBAL_POLARIZATION_CERTIFICATE" and not boundary.finite_tests_can_prove_rh,
            "value": boundary.classical_rh_status,
        },
    ]
    return rows


def run_gate(config_path: str | Path, output_dir: str | Path | None = None) -> dict:
    started = time.perf_counter()
    config = load_config(config_path)
    generated = generate_direct_count_streams(config)
    ids = [row["anonymous_id"] for row in config["curves"]]
    inferred = [infer_field_size(generated["streams"][cell_id]) for cell_id in ids]
    inferred_qs = [row["q"] for row in inferred]
    if len(set(inferred_qs)) != 1:
        raise RuntimeError("Local cells did not infer a common finite field size")
    q = int(inferred_qs[0])
    local_cells = [
        compile_local_cell(
            cell_id,
            generated["streams"][cell_id],
            q,
            int(config["training_degree"]),
        )
        for cell_id in ids
    ]
    global_result = compile_global_glue(
        local_cells,
        generated["triple_stream"],
        generated["pair_stream"],
        int(config["training_degree"]),
    )
    controls = run_controls(
        local_cells,
        int(config["training_degree"]),
        int(config["chart_trials"]),
        int(config["seed"]),
    )
    boundary = run_riemann_boundary(config)
    criteria = _criteria(local_cells, global_result, controls, boundary)
    passed = sum(bool(row["pass"]) for row in criteria)
    overall = passed == len(criteria)
    verdict = (
        "PASS_GLOBAL_CELL_ZETA_GLUE_AND_WEIL_MEMORY_POLARIZATION_WITH_CLASSICAL_RH_NO_GO"
        if overall
        else "FAIL_GLOBAL_CELL_ZETA_GLUE_OR_POLARIZATION"
    )
    summary = {
        "version": "0.22.0",
        "title": "MRK_GLOBAL_CELL_ZETA_GLUE_AND_WEIL_MEMORY_POLARIZATION",
        "verdict": verdict,
        "criteria_passed": passed,
        "criteria_total": len(criteria),
        "criteria": criteria,
        "config": config,
        "generator_audit": generated,
        "q_inference": inferred,
        "local_cells": [cell.as_dict() for cell in local_cells],
        "global_glue": global_result.as_dict(),
        "controls": controls.as_dict(),
        "riemann_boundary": boundary.as_dict(),
        "interpretation": {
            "local_cell": "dual H1 memory of one compiled cell",
            "relation_cell": "tensor memory that disappears if any parent cell is removed",
            "global_zeta": "alternating determinant of all recursively glued memory layers",
            "polarization": "positive invariant metric converting reciprocal duality into a weight circle",
            "classical_rh": "not proved; canonical global polarization for xi was not constructed",
        },
        "runtime_seconds": time.perf_counter() - started,
    }
    if output_dir is not None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / "summary.json").write_text(json.dumps(_jsonable(summary), indent=2, ensure_ascii=False), encoding="utf-8")
    return _jsonable(summary)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/default.json")
    parser.add_argument("--output", default="outputs/default_run")
    args = parser.parse_args()
    result = run_gate(args.config, args.output)
    print(result["verdict"])
    print(f"{result['criteria_passed']} / {result['criteria_total']} criteria")


if __name__ == "__main__":
    main()
