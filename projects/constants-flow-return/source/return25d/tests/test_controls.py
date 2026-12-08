from __future__ import annotations


def _controls(protocol_result: dict[str, object]) -> dict[str, dict[str, object]]:
    return {row["name"]: row for row in protocol_result["diagnostic_controls"]}  # type: ignore[index]


def test_stable_scalar_without_orientation_is_refused(protocol_result: dict[str, object]) -> None:
    row = _controls(protocol_result)["uncoupled_pair_scalar_port"]
    assert row["selected_scalar_rank"] == 1
    assert row["scalar_certified"]
    assert not row["oriented_certified"]
    assert row["oriented_module_rank"] is None


def test_late_reveal_holdout_is_refused(protocol_result: dict[str, object]) -> None:
    row = _controls(protocol_result)["late_reveal_chain_four"]
    assert row["selected_scalar_rank"] == 5
    assert row["holdout_scalar_rank"] == 6
    assert not row["scalar_certified"]
    assert "new_future_direction_on_holdout" in str(row["refusal_reason"])
