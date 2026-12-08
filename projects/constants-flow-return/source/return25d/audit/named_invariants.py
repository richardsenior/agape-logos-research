from __future__ import annotations

from math import sqrt

import numpy as np


def _spectral_radius(matrix: list[list[int | str]]) -> float:
    packed = np.asarray([[float(value) for value in row] for row in matrix], dtype=float)
    return float(max(abs(value) for value in np.linalg.eigvals(packed)))


def audit_named_invariants(protocol: dict[str, object]) -> dict[str, object]:
    lifts = protocol["module_lifts"]  # type: ignore[index]
    rows: list[dict[str, object]] = []
    named_rank_one = (1.0 + sqrt(5.0)) / 2.0
    for lift in lifts:
        module_rank = int(lift["module_rank"])
        measured = float(lift["final_ratio"])
        spectral = _spectral_radius(lift["matrix"])
        row = {
            "module_rank": module_rank,
            "measured_ratio": measured,
            "spectral_radius": spectral,
            "iteration_spectral_error": abs(measured - spectral),
        }
        if module_rank == 1:
            row.update(
                {
                    "auditor_name": "golden_ratio",
                    "named_value": named_rank_one,
                    "named_error": abs(measured - named_rank_one),
                }
            )
        else:
            row.update({"auditor_name": None, "named_value": None, "named_error": None})
        rows.append(row)

    by_network = {row["network"]: row for row in protocol["architecture_lifts"]}  # type: ignore[index]
    parallel = by_network.get("parallel_disjoint_relations", {})
    fused = by_network.get("connected_chain_resolved", {})
    parallel_components = parallel.get("component_lifts", []) if parallel else []
    fused_components = fused.get("component_lifts", []) if fused else []
    checks = {
        "rank_one_named_match": any(
            row["module_rank"] == 1 and float(row["named_error"]) < 1e-12
            for row in rows
        ),
        "iteration_matches_eigenspectrum": all(float(row["iteration_spectral_error"]) < 1e-12 for row in rows),
        "parallel_network_keeps_two_rank_one_lifts": len(parallel_components) == 2
        and all(int(value["module_rank"]) == 1 for value in parallel_components),
        "fused_chain_uses_one_rank_two_lift": len(fused_components) == 1
        and int(fused_components[0]["module_rank"]) == 2,
    }
    return {
        "pass": all(checks.values()),
        "checks": checks,
        "rows": rows,
        "architecture_comparison": {
            "parallel": parallel,
            "fused": fused,
        },
    }
