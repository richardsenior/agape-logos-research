from __future__ import annotations

from .exact_birth_named import audit_named_invariants as audit_exact_named


def audit_named_invariants(protocol: dict[str, object]) -> dict[str, object]:
    exact = audit_exact_named(protocol["exact_birth_layer"])  # type: ignore[arg-type]
    energy_rows = protocol["energy_law_rows"]  # type: ignore[assignment]
    by_epsilon = {str(row["epsilon"]): row for row in energy_rows}
    checks = {
        "all_v0_25E_local_lift_spectra_remain_unchanged": bool(exact["pass"]),
        "rank_one_quotient_center_remains_the_same_local_lift_branch": any(
            row["network"] == "symmetric_star_aggregate"
            and int(row["module_rank"]) == 1
            and row["auditor_name"] == "golden_ratio"
            for row in exact["rows"]
        ),
        "finite_resolution_changes_activation_not_the_local_lift_operator": protocol["escrow_probe_context"]["escrow_module_rank"]
        == 1,
        "probe_energy_rises_when_the_break_approaches_the_resolution_boundary": float(
            by_epsilon["1/1024"]["operational_minimum_probe_energy_strict"]
        )
        > float(by_epsilon["1/768"]["operational_minimum_probe_energy_strict"]),
    }
    return {
        "pass": all(bool(value) for value in checks.values()),
        "checks": checks,
        "exact_named_audit": exact,
    }
