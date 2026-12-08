from __future__ import annotations

import math
from typing import Any


def reference_values() -> dict[str, float]:
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    return {
        "e": math.e,
        "pi": math.pi,
        "tau": 2.0 * math.pi,
        "phi": phi,
        "phi_inverse": 1.0 / phi,
        "phi_inverse_square": 1.0 / (phi * phi),
    }


def _error(value: float, target: float) -> dict[str, float]:
    absolute = abs(float(value) - float(target))
    relative = absolute / abs(float(target)) if target != 0.0 else absolute
    return {"absolute": float(absolute), "relative": float(relative)}


def audit_protocol(result: dict[str, Any]) -> dict[str, Any]:
    refs = reference_values()
    selected = result["selected_law"]
    rows = result["resolution_rows"]
    scale_rows = result["scale_rows"]

    audited_rows: list[dict[str, Any]] = []
    for row in rows:
        flow = float(row["flow_value"])
        full_return = float(row["closure_position"])
        half_return = 0.5 * full_return
        ratio = float(row["scale_ratio"])
        audited = dict(row)
        audited.update(
            {
                "flow_named_error": _error(flow, refs["e"])["absolute"],
                "return_named_error": _error(half_return, refs["pi"])["absolute"],
                "scale_named_error": _error(ratio, refs["phi"])["absolute"],
                "joint_named_error": max(
                    _error(flow, refs["e"])["relative"],
                    _error(half_return, refs["pi"])["relative"],
                    _error(ratio, refs["phi"])["relative"],
                ),
            }
        )
        audited_rows.append(audited)

    final_scale = scale_rows[-1]
    final_ratio = float(final_scale["ratio"])
    final_preserved = float(final_scale["preserved_fraction"])
    final_residual = float(final_scale["residual_fraction"])

    candidate_is_unit_pair = int(selected["a"]) == 1 and int(selected["b"]) == 1
    training_unique = int(result["training_uniqueness"]["tie_count"]) == 1
    holdout_unique = int(result["holdout_uniqueness"]["tie_count"]) == 1
    exact_bridges = all(int(row["residual"]) == 0 for row in result["exact_refinement_bridges"])
    return_gate = bool(result["return_gate"]["one_carry_per_return"]) and bool(
        result["return_gate"]["word_consistent"]
    )
    memory_migration = bool(result["memory_route"]["role_migration"])

    flow_errors = [float(row["flow_named_error"]) for row in audited_rows]
    return_errors = [float(row["return_named_error"]) for row in audited_rows]
    scale_errors = [float(row["scale_named_error"]) for row in audited_rows]

    flow_improves = flow_errors[-1] < flow_errors[0]
    return_improves = return_errors[-1] < return_errors[0]
    scale_improves = scale_errors[-1] < scale_errors[0]

    structural_pass = all(
        [
            candidate_is_unit_pair,
            training_unique,
            holdout_unique,
            exact_bridges,
            return_gate,
            memory_migration,
            bool(result["ablations"]["previous_slot_is_predictively_necessary"]),
        ]
    )
    coupling_pass = flow_improves and return_improves and scale_improves
    ratio_pass = _error(final_ratio, refs["phi"])["absolute"] < 1e-8
    split_pass = (
        _error(final_preserved, refs["phi_inverse"])["absolute"] < 1e-8
        and _error(final_residual, refs["phi_inverse_square"])["absolute"] < 1e-8
        and abs(final_preserved + final_residual - 1.0) < 1e-14
    )

    statuses = []
    if structural_pass:
        statuses.append("PASS_COMMON_3PLUS1_KERNEL")
    if coupling_pass:
        statuses.append("PASS_FLOW_RETURN_COUPLING")
    if structural_pass and ratio_pass and split_pass:
        statuses.append("PASS_ENDOGENOUS_GOLDEN_LIFT")
    else:
        statuses.append("PARTIAL_GOLDEN_AS_STRUCTURAL_PRIOR_ONLY")
    statuses.extend(["CONDITIONAL_ON_FROZEN_MINIMALITY_AXIOMS", "NO_PHYSICAL_CLAIM"])

    return {
        "references": refs,
        "selected_matrix": selected["matrix"],
        "characteristic_polynomial": "lambda^2 - lambda - 1",
        "dominant_ratio": final_ratio,
        "dominant_ratio_error": _error(final_ratio, refs["phi"]),
        "preserved_fraction": final_preserved,
        "preserved_fraction_error": _error(final_preserved, refs["phi_inverse"]),
        "residual_fraction": final_residual,
        "residual_fraction_error": _error(final_residual, refs["phi_inverse_square"]),
        "fraction_sum": final_preserved + final_residual,
        "resolution_rows": audited_rows,
        "checks": {
            "candidate_is_unit_pair": candidate_is_unit_pair,
            "training_unique": training_unique,
            "holdout_unique": holdout_unique,
            "exact_refinement_bridges": exact_bridges,
            "one_carry_per_return": return_gate,
            "relational_to_own_role_migration": memory_migration,
            "previous_slot_predictively_necessary": bool(
                result["ablations"]["previous_slot_is_predictively_necessary"]
            ),
            "flow_error_improves": flow_improves,
            "return_error_improves": return_improves,
            "scale_error_improves": scale_improves,
            "ratio_matches_named_reference": ratio_pass,
            "split_matches_named_reference": split_pass,
        },
        "statuses": statuses,
    }
