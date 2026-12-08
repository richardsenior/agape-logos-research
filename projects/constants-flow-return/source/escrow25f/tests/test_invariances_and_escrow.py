from __future__ import annotations


def test_nonorthogonal_rechart_with_physical_metric_preserves_response(protocol_result: dict[str, object]) -> None:
    row = protocol_result["invariance"]["proper_state_rechart"]
    assert row["response_difference"] < 1e-12
    assert row["physical_metric_preserved"] < 1e-12


def test_output_unit_rescaling_preserves_dimensionless_decision(protocol_result: dict[str, object]) -> None:
    rows = protocol_result["invariance"]["output_unit_scale_rows"]
    assert len({row["event"] for row in rows}) == 1
    assert max(row["normalized_s_min"] for row in rows) - min(row["normalized_s_min"] for row in rows) < 1e-12


def test_escrow_orientation_rotation_preserves_spectrum(protocol_result: dict[str, object]) -> None:
    assert protocol_result["invariance"]["escrow_orientation_rotation"]["difference"] < 1e-12


def test_refinement_preserves_robust_reopen_classification(protocol_result: dict[str, object]) -> None:
    rows = protocol_result["invariance"]["refinement_rows"]
    assert {row["event"] for row in rows} == {"REOPEN"}


def test_live_escrow_update_preserves_contract(protocol_result: dict[str, object]) -> None:
    live = protocol_result["live_escrow"]
    assert live["exact_transition_available"]
    assert live["live_escrow_rank_preserved"]


def test_freezing_escrow_breaks_future_readback(protocol_result: dict[str, object]) -> None:
    live = protocol_result["live_escrow"]
    assert live["frozen_escrow_eventually_fails"]
    assert max(live["frozen_escrow_future_errors"]) > 1e-3


def test_three_plus_one_memory_constitution_is_preserved(protocol_result: dict[str, object]) -> None:
    keys = set(protocol_result["memory_constitution"])
    assert {"perspective_plus_one", "shared_memory", "own_memory", "relational_memory"} <= keys
