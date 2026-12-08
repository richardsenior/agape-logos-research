#!/usr/bin/env python3
"""Reproduce v0.22 and isolate a genuinely training-only forecast.

Original scientific modules are imported unchanged. Added 2026-11-16.
The original benchmark contains both conditional reconstructions and predictions;
this wrapper records them separately instead of silently changing the benchmark.
"""
from __future__ import annotations

import argparse
import json
import platform
from pathlib import Path
import sys
import time


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).parent / "source/v022")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args()
    sys.path.insert(0, str(args.source.resolve()))
    import numpy as np
    from mrk_global_zeta.experiment import run_gate
    from mrk_global_zeta.global_glue import compile_global_layers, predict_counts_from_layers
    from mrk_global_zeta.local_cell import compile_local_cell
    from mrk_global_zeta.recurrence import infer_field_size

    started = time.perf_counter()
    original = run_gate(args.source / "configs/default.json")
    config = original["config"]
    n_train = int(config["training_degree"])
    n_all = int(config["maximum_extension_degree"])
    streams = original["generator_audit"]["streams"]
    cell_ids = [curve["anonymous_id"] for curve in config["curves"]]
    # The training constructor receives only the first four counts. Its arrays,
    # recurrence coefficients and q selection have no access to counts five-seven.
    training_q = {key: infer_field_size(streams[key][:n_train])["q"] for key in cell_ids}
    same_q = len(set(training_q.values())) == 1
    training_cells = [
        compile_local_cell(key, streams[key][:n_train], training_q[key], n_train)
        for key in cell_ids
    ]
    layers, _ = compile_global_layers(training_cells)
    predicted = predict_counts_from_layers(layers, n_all)
    truth = original["generator_audit"]["triple_stream"]
    forecast_errors = [int(predicted[i]) - int(truth[i]) for i in range(n_train, n_all)]

    # Exact integer matrix powers provide a second route which bypasses the
    # alternating global-layer formula. Python integers avoid floating overflow.
    local_predictions = {}
    for cell in training_cells:
        matrix = np.asarray(cell.frobenius_matrix, dtype=object)
        local_predictions[cell.anonymous_id] = [
            cell.q**n + 1 - int(np.trace(np.linalg.matrix_power(matrix, n)))
            for n in range(1, n_all + 1)
        ]
    independent_product = [
        int(np.prod([local_predictions[key][i] for key in cell_ids], dtype=object))
        for i in range(n_all)
    ]
    matrix_prediction_exact = independent_product == truth
    original_passed = original["criteria_passed"] == original["criteria_total"]
    checks = {
        "original_criteria_pass": original_passed,
        "training_only_q_is_common": same_q,
        "training_only_q_equals_generator_q": all(q == config["field_prime"] for q in training_q.values()),
        "training_only_forecast_has_zero_holdout_errors": all(error == 0 for error in forecast_errors),
        "independent_integer_matrix_product_matches_all_counts": matrix_prediction_exact,
    }
    report = {
        "date": "2026-11-16",
        "python": platform.python_version(),
        "numpy": np.__version__,
        "status": "passed" if all(checks.values()) else "partial",
        "checks": checks,
        "original_gate": {"passed": original["criteria_passed"], "total": original["criteria_total"], "verdict": original["verdict"]},
        "training_only_forecast": {
            "training_degrees": list(range(1, n_train + 1)),
            "holdout_degrees": list(range(n_train + 1, n_all + 1)),
            "training_field_size_inference": training_q,
            "training_cells_receive_holdout_counts": False,
            "predicted_global_counts": predicted,
            "enumerated_cartesian_counts": truth,
            "holdout_integer_errors": forecast_errors,
            "local_integer_matrix_predictions": local_predictions,
            "independent_product": independent_product,
        },
        "interpretation": {
            "original_q_inference": "Uses all seven observations; not an untouched holdout for this preprocessing step.",
            "added_forecast": "Infers q and recurrence from degrees 1-4 only; forecasts degrees 5-7 without their local counts.",
            "conditional_reconstruction": "Original local/pair/full-layer ablations use observed local counts at each degree, including the holdout; their zero final error is an algebraic reconstruction identity.",
            "global_generator": "Cartesian product cardinality is imposed by multiplying directly enumerated local cardinalities.",
            "scope": "Three elliptic curves over extensions of F_5; finite synthetic benchmark, not evidence for a general Riemann-hypothesis proof or universal emergence of a product rule.",
        },
        "runtime_seconds": time.perf_counter() - started,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "original_gate.json").write_text(json.dumps(original, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.output / "verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "original_criteria": f"{original['criteria_passed']}/{original['criteria_total']}", "training_q": training_q, "holdout_integer_errors": forecast_errors, "runtime_seconds": report["runtime_seconds"]}, ensure_ascii=False))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
