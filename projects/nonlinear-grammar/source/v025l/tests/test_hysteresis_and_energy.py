from __future__ import annotations

import numpy as np


def _scenarios(protocol: dict[str, object]) -> dict[str, dict[str, object]]:
    return {row["name"]: row for row in protocol["static_scenarios"]}  # type: ignore[index]


def test_reopen_uses_lower_bound_and_reseal_uses_upper_bound(protocol_result: dict[str, object]) -> None:
    rows = _scenarios(protocol_result)
    reopened = rows["strong_break_robust_reopen"]["decision"]
    resealed = rows["open_subresolution_reseal"]["decision"]
    assert reopened["last_interval"]["future_loss_lower"] > reopened["last_interval"]["resolution_radius"]
    assert resealed["last_interval"]["future_loss_upper"] <= resealed["last_interval"]["resolution_radius"]


def test_ambiguous_zone_retains_previous_state_on_both_sides(protocol_result: dict[str, object]) -> None:
    rows = _scenarios(protocol_result)
    sealed = rows["medium_break_low_energy_hold"]["decision"]
    opened = rows["open_ambiguous_holds"]["decision"]
    assert sealed["state_after"] == "SEALED"
    assert opened["state_after"] == "OPEN"
    assert "AMBIGUOUS" in sealed["event"] and "HYSTERESIS" in opened["event"]


def test_probe_energy_ledgers_close(protocol_result: dict[str, object]) -> None:
    for row in protocol_result["static_scenarios"]:
        decision = row["decision"]
        used = sum(step["incremental_energy"] for step in decision["steps"])
        assert abs(used - decision["probe_energy_used"]) < 1e-9
        assert decision["probe_energy_used"] <= decision["probe_budget"] + 1e-9
        assert abs(decision["probe_energy_used"] + decision["probe_energy_remaining"] - decision["probe_budget"]) < 1e-9


def test_dynamic_trajectory_has_one_reopen_and_one_reseal(protocol_result: dict[str, object]) -> None:
    events = [row["event"] for row in protocol_result["hysteresis_trajectory_rows"]]
    assert events.count("REOPEN") == 1
    assert events.count("RESEAL") == 1
    assert events.index("REOPEN") < events.index("RESEAL")


def test_interval_hysteresis_suppresses_point_estimate_flicker(protocol_result: dict[str, object]) -> None:
    row = protocol_result["flicker_control"]
    assert row["hysteresis_switches"] < row["naive_point_estimate_switches"]


def test_far_from_boundary_decisions_are_noise_direction_robust(protocol_result: dict[str, object]) -> None:
    rows = protocol_result["noise_robustness_rows"]
    by_eps: dict[str, set[str]] = {}
    for row in rows:
        by_eps.setdefault(row["epsilon"], set()).add(row["event"])
    assert by_eps["0"] == {"KEEP_SEALED_CERTIFIED"}
    assert by_eps["1/8192"] == {"KEEP_SEALED_CERTIFIED"}
    assert by_eps["1/512"] == {"REOPEN"}


def test_small_break_detection_action_scales_as_inverse_square(protocol_result: dict[str, object]) -> None:
    rows = [
        row for row in protocol_result["energy_law_rows"]
        if row["raw_nonzero_detection_energy"] is not None and 0 < row["epsilon_float"] <= 1/4096
    ]
    slope = np.polyfit(
        np.log([row["epsilon_float"] for row in rows]),
        np.log([row["raw_nonzero_detection_energy"] for row in rows]),
        1,
    )[0]
    assert -2.05 < slope < -1.95


def test_operational_probe_cost_grows_near_resolution_boundary(protocol_result: dict[str, object]) -> None:
    rows = {row["epsilon"]: row for row in protocol_result["energy_law_rows"]}
    assert rows["1/1024"]["operational_minimum_probe_energy_strict"] > rows["1/768"]["operational_minimum_probe_energy_strict"]
    assert rows["1/768"]["operational_minimum_probe_energy_strict"] > rows["1/512"]["operational_minimum_probe_energy_strict"]
