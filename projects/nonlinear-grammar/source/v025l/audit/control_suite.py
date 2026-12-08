from __future__ import annotations

from .exact_birth_controls import run_controls as run_exact_birth_controls


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    exact = run_exact_birth_controls(protocol["exact_birth_layer"])  # type: ignore[arg-type]
    scenarios = {str(row["name"]): row for row in protocol["static_scenarios"]}  # type: ignore[index]
    flicker = protocol["flicker_control"]  # type: ignore[assignment]
    live = protocol["live_escrow"]  # type: ignore[assignment]
    checks = {
        "v0_25E_negative_controls_remain_passed": bool(exact["pass"]),
        "exact_symmetry_false_reopen_control": scenarios["exact_symmetry_robust_seal"]["decision"]["event"]
        == "KEEP_SEALED_CERTIFIED",
        "short_horizon_orientation_control": scenarios["short_horizon_orientation_refusal"]["decision"]["state_after"]
        == "SEALED",
        "finite_probe_budget_control": "ENERGY_LIMITED"
        in str(scenarios["medium_break_low_energy_hold"]["decision"]["event"]),
        "finite_memory_budget_control": scenarios["detected_memory_limited"]["decision"]["event"]
        == "DETECTED_MEMORY_LIMITED",
        "declared_noise_envelope_control": scenarios["invalid_noise_bound_control"]["decision"]["event"]
        == "REFUSED_NOISE_BOUND_VIOLATION",
        "point_estimate_flicker_control": int(flicker["naive_point_estimate_switches"])
        > int(flicker["hysteresis_switches"]),
        "frozen_escrow_control": bool(live["frozen_escrow_eventually_fails"]),
    }
    return {
        "pass": all(bool(value) for value in checks.values()),
        "checks": checks,
        "exact_birth_controls": exact,
    }
