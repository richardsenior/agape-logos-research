from __future__ import annotations

from math import sqrt

import numpy as np


def _spectral_radius(matrix: list[list[int | str]]) -> float:
    packed = np.asarray([[float(value) for value in row] for row in matrix], dtype=float)
    return float(max(abs(value) for value in np.linalg.eigvals(packed)))


def audit_named_invariants(protocol: dict[str, object]) -> dict[str, object]:
    lifts = protocol["center_lifts"]  # type: ignore[index]
    named_rank_one = (1.0 + sqrt(5.0)) / 2.0
    rows: list[dict[str, object]] = []
    for lift in lifts:
        module_rank = int(lift["module_rank"])
        measured = float(lift["final_ratio"])
        spectral = _spectral_radius(lift["matrix"])
        row = {
            "network": lift["network"],
            "center_id": lift["center_id"],
            "decision": lift["decision"],
            "module_rank": module_rank,
            "measured_ratio": measured,
            "spectral_radius": spectral,
            "iteration_spectral_error": abs(measured - spectral),
            "auditor_name": "golden_ratio" if module_rank == 1 else None,
            "named_value": named_rank_one if module_rank == 1 else None,
            "named_error": abs(measured - named_rank_one) if module_rank == 1 else None,
        }
        rows.append(row)

    by_network: dict[str, list[dict[str, object]]] = {}
    for row in rows:
        by_network.setdefault(str(row["network"]), []).append(row)
    checks = {
        "rank_one_center_lift_matches_named_value": all(
            float(row["named_error"]) < 1e-12 for row in rows if int(row["module_rank"]) == 1
        ),
        "all_iterations_match_their_eigenspectra": all(float(row["iteration_spectral_error"]) < 1e-12 for row in rows),
        "parallel_relations_keep_two_rank_one_lifts": len(by_network["parallel_disjoint_relations"]) == 2
        and all(int(row["module_rank"]) == 1 for row in by_network["parallel_disjoint_relations"]),
        "fused_chain_uses_one_rank_two_lift": len(by_network["connected_chain_resolved"]) == 1
        and int(by_network["connected_chain_resolved"][0]["module_rank"]) == 2,
        "quotient_center_keeps_rank_one_lift_before_reopen": len(by_network["symmetric_star_aggregate"]) == 1
        and int(by_network["symmetric_star_aggregate"][0]["module_rank"]) == 1,
        "mixed_architecture_keeps_two_local_rank_one_lifts": len(by_network["mixed_parallel_resolved_and_quotient"]) == 2
        and all(int(row["module_rank"]) == 1 for row in by_network["mixed_parallel_resolved_and_quotient"]),
    }
    return {
        "pass": all(bool(value) for value in checks.values()),
        "checks": checks,
        "rows": rows,
    }
