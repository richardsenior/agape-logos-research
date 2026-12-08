from __future__ import annotations


def _scenarios(protocol: dict[str, object]) -> dict[str, dict[str, object]]:
    return {row["name"]: row for row in protocol["static_scenarios"]}  # type: ignore[index]


def test_probe_bank_is_orthonormal_and_annihilates_active_memory(protocol_result: dict[str, object]) -> None:
    context = protocol_result["escrow_probe_context"]
    assert context["own_annihilation_error"] < 1e-12
    assert context["probe_orthonormality_error"] < 1e-12
    assert context["escrow_module_rank"] == 1


def test_all_valid_singular_intervals_contain_truth(protocol_result: dict[str, object]) -> None:
    for row in protocol_result["static_scenarios"]:
        truth_min = row["hidden_response"]["s_min"]
        truth_max = row["hidden_response"]["s_max"]
        for step in row["decision"]["steps"]:
            if step["measurement_valid"]:
                assert step["s_min_lower"] - 1e-12 <= truth_min <= step["s_min_upper"] + 1e-12
                assert step["s_max_lower"] - 1e-12 <= truth_max <= step["s_max_upper"] + 1e-12


def test_exact_symmetry_and_subresolution_break_remain_sealed(protocol_result: dict[str, object]) -> None:
    rows = _scenarios(protocol_result)
    assert rows["exact_symmetry_robust_seal"]["decision"]["event"] == "KEEP_SEALED_CERTIFIED"
    assert rows["subresolution_break_robust_seal"]["decision"]["event"] == "KEEP_SEALED_CERTIFIED"


def test_strong_break_reopens_complete_oriented_module(protocol_result: dict[str, object]) -> None:
    row = _scenarios(protocol_result)["strong_break_robust_reopen"]
    assert row["hidden_response"]["orientation_complete"]
    assert row["decision"]["event"] == "REOPEN"
    assert row["decision"]["state_after"] == "OPEN"


def test_same_medium_break_depends_on_available_probe_energy(protocol_result: dict[str, object]) -> None:
    rows = _scenarios(protocol_result)
    assert rows["medium_break_high_energy_reopen"]["decision"]["event"] == "REOPEN"
    assert "AMBIGUOUS_ENERGY_LIMITED" in rows["medium_break_low_energy_hold"]["decision"]["event"]


def test_near_boundary_can_remain_undecidable_under_large_finite_budget(protocol_result: dict[str, object]) -> None:
    event = _scenarios(protocol_result)["near_boundary_energy_limited"]["decision"]["event"]
    assert "AMBIGUOUS_ENERGY_LIMITED" in event


def test_memory_budget_is_a_hard_constraint_not_a_score(protocol_result: dict[str, object]) -> None:
    decision = _scenarios(protocol_result)["detected_memory_limited"]["decision"]
    assert decision["terminal_evidence"] == "FULL_MODULE_RESOLVABLE"
    assert decision["event"] == "DETECTED_MEMORY_LIMITED"
    assert not decision["memory_feasible"]


def test_short_horizon_cannot_reopen_half_an_oriented_module(protocol_result: dict[str, object]) -> None:
    row = _scenarios(protocol_result)["short_horizon_orientation_refusal"]
    assert not row["hidden_response"]["orientation_complete"]
    assert row["decision"]["state_after"] == "SEALED"


def test_out_of_contract_noise_is_refused(protocol_result: dict[str, object]) -> None:
    decision = _scenarios(protocol_result)["invalid_noise_bound_control"]["decision"]
    assert decision["event"] == "REFUSED_NOISE_BOUND_VIOLATION"
    assert not decision["measurement_bound_valid"]
