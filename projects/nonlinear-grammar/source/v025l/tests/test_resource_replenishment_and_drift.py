from __future__ import annotations


def _campaigns(result: dict[str, object]) -> dict[str, dict[str, object]]:
    return {row["name"]: row for row in result["campaigns"]}  # type: ignore[index]


def test_resource_limited_question_is_marked_undecidable_now(adaptive_result: dict[str, object]) -> None:
    row = _campaigns(adaptive_result)["resource_replenishment_delay"]
    assert "UNDECIDABLE_NOW_WAIT_RESOURCE_REPLENISHMENT" in row["scheduler_statuses"]
    assert row["wait_count"] > 0


def test_energy_replenishment_eventually_buys_probe_and_memory_reserve(adaptive_result: dict[str, object]) -> None:
    row = _campaigns(adaptive_result)["resource_replenishment_delay"]
    assert set(row["unique_ports_used"]) == {"sum_q", "sum_p", "diff_q", "diff_p"}
    assert "DETECTED_WAIT_MEMORY_REPLENISHMENT" in row["allocation_events"]
    assert row["first_reopen_epoch"] is not None
    assert row["final_allocation_state"] == "OPEN"


def test_energy_ledgers_close_with_leak_and_replenishment(adaptive_result: dict[str, object]) -> None:
    for name, check in adaptive_result["energy_ledger_checks"].items():
        assert check["all_rows_close"], name
        assert check["maximum_closure_error"] < 1e-9


def test_relation_changes_inside_measured_return_campaign(adaptive_result: dict[str, object]) -> None:
    row = _campaigns(adaptive_result)["joint_drifting_scaffold"]
    assert any(item["true_state_start"] != item["true_state_end"] for item in row["rows"])


def test_fast_float_generator_matches_inherited_exact_static_return(adaptive_result: dict[str, object]) -> None:
    row = adaptive_result["static_monodromy_control"]
    assert row["difference_norm"] < 1e-12
    assert abs(row["fast_determinant"] - 1.0) < 1e-12


def test_invalid_noise_bound_is_refused(adaptive_result: dict[str, object]) -> None:
    row = _campaigns(adaptive_result)["invalid_measurement_bound_control"]
    assert row["refusal_reason"] == "MEASUREMENT_BOUND_VIOLATION"
    assert row["final_allocation_state"] == "SEALED"


def test_out_of_model_drift_is_refused_instead_of_forced_into_center(adaptive_result: dict[str, object]) -> None:
    row = _campaigns(adaptive_result)["out_of_model_drift_control"]
    assert row["refusal_reason"] == "EMPTY_SET_DRIFT_OR_MODEL_CONTRACT_VIOLATION"
    assert row["final_belief_size"] == 0
    assert row["first_reopen_epoch"] is None
