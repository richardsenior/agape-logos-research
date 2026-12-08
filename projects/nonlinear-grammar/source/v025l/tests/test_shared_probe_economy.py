from __future__ import annotations

from mrk_core.multi_center import serial_max_amplitude_cost_shares


def test_serial_cost_shares_close_quadratic_max_cost() -> None:
    shares = serial_max_amplitude_cost_shares({"low": 1.0, "high": 2.0}, probe_dimension=2)
    assert abs(sum(shares.values()) - 8.0) < 1e-12
    assert shares["low"] <= 2.0
    assert shares["high"] <= 8.0


def test_every_selected_action_is_budget_balanced(multi_result: dict[str, object]) -> None:
    for row in multi_result["main_campaign"]["rows"]:
        audit = row["serial_cost_audit"]
        if audit is None:
            continue
        assert audit["budget_balanced"]
        assert audit["individual_rationality"]
        assert audit["shares_nonnegative"]


def test_physical_probe_is_paid_once_for_multiple_observers(multi_result: dict[str, object]) -> None:
    economy = multi_result["main_campaign"]["shared_probe_economy"]
    assert economy["physical_actuation_events"] == 2
    assert economy["duplicated_physical_events"] == 4
    assert economy["physical_actuation_shared"] < economy["physical_actuation_if_duplicated"]


def test_shared_probe_saves_energy_against_same_quality_duplication(multi_result: dict[str, object]) -> None:
    economy = multi_result["main_campaign"]["shared_probe_economy"]
    assert economy["savings_vs_duplicated_same_quality"] > 0
    assert economy["savings_fraction_vs_duplicated_same_quality"] > 0.4


def test_shared_probe_beats_separate_requested_actions(multi_result: dict[str, object]) -> None:
    economy = multi_result["main_campaign"]["shared_probe_economy"]
    assert economy["savings_vs_standalone_requested"] > 0


def test_center_energy_ledgers_never_go_negative(multi_result: dict[str, object]) -> None:
    for campaign_name in [
        "main_campaign",
        "resource_campaign",
        "asymmetric_authorization_control",
        "redundant_center_control",
    ]:
        campaign = multi_result[campaign_name]
        for row in campaign["rows"]:
            for energy in row["energy"].values():
                assert energy["storage_end"] >= -1e-12


def test_redundant_center_is_not_added_to_paid_coalition(multi_result: dict[str, object]) -> None:
    redundant = multi_result["redundant_center_control"]
    assert "CENTER_LEFT_MIRROR" not in redundant["accepted_witness_sources"]
    assert any(
        row["scheduler_status"] == "NO_MARGINAL_SHARED_GAIN_REDUNDANT_REQUEST_DECLINED"
        for row in redundant["rows"]
    )
