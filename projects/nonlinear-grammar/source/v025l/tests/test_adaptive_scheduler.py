from __future__ import annotations


def _campaigns(result: dict[str, object]) -> dict[str, dict[str, object]]:
    return {row["name"]: row for row in result["campaigns"]}  # type: ignore[index]


def test_main_schedule_is_endogenous_and_non_geometric(adaptive_result: dict[str, object]) -> None:
    row = _campaigns(adaptive_result)["joint_drifting_scaffold"]
    assert row["non_geometric_schedule"]
    assert len(row["amplitudes"]) == 4
    assert len(set(round(value, 9) for value in row["amplitudes"])) > 2
    assert all(action["source"] != "frozen_schedule_control" for action in row["actions"])


def test_main_scheduler_chooses_complete_perspective_scaffold(adaptive_result: dict[str, object]) -> None:
    row = _campaigns(adaptive_result)["joint_drifting_scaffold"]
    assert set(row["unique_ports_used"]) == {"sum_q", "sum_p", "diff_q", "diff_p"}
    assert row["final_belief_size"] == 1
    assert row["final_future_width"] == 0.0


def test_main_drifting_campaign_reopens_only_after_scaffold(adaptive_result: dict[str, object]) -> None:
    row = _campaigns(adaptive_result)["joint_drifting_scaffold"]
    assert row["first_reopen_epoch"] is not None
    reopen = next(item for item in row["rows"] if item["allocation_event"] == "REOPEN_AFTER_ENDOGENOUS_SCAFFOLD_CERTIFICATE")
    assert reopen["scaffold_complete"]
    assert reopen["allocation_classes_end"] == ["OPEN"]


def test_every_adaptive_action_has_guaranteed_contraction_or_scaffold_role(adaptive_result: dict[str, object]) -> None:
    for campaign in adaptive_result["campaigns"]:
        for action in campaign["actions"]:
            assert (
                action["guaranteed_width_drop"] > 1e-12
                or action["guaranteed_class_drop"] > 0
                or action["scaffold_gain"] > 0
            )


def test_fixed_schedule_fails_under_same_horizon_where_adaptive_succeeds(adaptive_result: dict[str, object]) -> None:
    row = adaptive_result["fixed_schedule_comparison"]
    assert row["adaptive_first_reopen_epoch"] is not None
    assert row["fixed_first_reopen_epoch"] is None
    assert row["adaptive_final_future_width"] < row["fixed_final_future_width"]


def test_true_drifting_hypothesis_is_retained_under_valid_bounded_noise(adaptive_result: dict[str, object]) -> None:
    for name, campaign in _campaigns(adaptive_result).items():
        if name in {"invalid_measurement_bound_control", "out_of_model_drift_control"}:
            continue
        assert campaign["true_retained_all_valid_epochs"]
