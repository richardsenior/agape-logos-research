from __future__ import annotations


def test_required_centers_form_one_shared_relation_center(multi_result: dict[str, object]) -> None:
    main = multi_result["main_campaign"]
    assert main["first_relation_center_birth_epoch"] == 1
    assert main["final_relation_center_state"] == "OPEN"
    assert main["final_shared_future_set_size"] == 1


def test_first_probe_is_joint_but_not_yet_orientation_complete(multi_result: dict[str, object]) -> None:
    first = multi_result["main_campaign"]["rows"][0]
    assert set(first["selected_action"]["participant_ids"]) == {"CENTER_LEFT", "CENTER_DIFF"}
    assert set(first["selected_action"]["port_names"]) == {"left_q", "diff_q"}
    assert not first["orientation_scaffold_complete"]
    assert first["relation_center_state"] == "SEALED"


def test_second_probe_completes_conjugate_scaffold(multi_result: dict[str, object]) -> None:
    second = multi_result["main_campaign"]["rows"][1]
    assert set(second["selected_action"]["port_names"]) == {"left_p", "diff_p"}
    assert second["orientation_scaffold_complete"]
    assert second["mutual_acceptance_complete"]
    assert second["relation_center_state"] == "OPEN"


def test_each_center_receives_nonzero_peer_scaffold_gain(multi_result: dict[str, object]) -> None:
    matrix = multi_result["main_campaign"]["cross_scaffold_gain_matrix"]
    assert matrix["CENTER_LEFT"]["CENTER_DIFF"] > 0
    assert matrix["CENTER_DIFF"]["CENTER_LEFT"] > 0


def test_isolated_centers_keep_unresolved_private_future(multi_result: dict[str, object]) -> None:
    isolated = multi_result["isolated_center_control"]
    assert not isolated["any_isolated_full_certificate"]
    assert all(row["final_private_future_set_size"] > 1 for row in isolated["centers"])


def test_truth_is_retained_in_shared_and_private_sets(multi_result: dict[str, object]) -> None:
    main = multi_result["main_campaign"]
    assert main["true_state_retained_in_shared_set"]
    assert all(main["true_state_retained_by_center"].values())


def test_asymmetric_authorization_prevents_mutual_birth(multi_result: dict[str, object]) -> None:
    control = multi_result["asymmetric_authorization_control"]
    assert control["final_shared_future_set_size"] == 1
    assert not control["mutual_acceptance_complete"]
    assert control["final_relation_center_state"] == "SEALED"


def test_resource_replenishment_eventually_supports_birth(multi_result: dict[str, object]) -> None:
    resource = multi_result["resource_campaign"]
    statuses = [row["scheduler_status"] for row in resource["rows"]]
    assert "WAIT_SHARED_RESOURCE_REPLENISHMENT" in statuses
    assert resource["first_relation_center_birth_epoch"] is not None
    assert resource["final_relation_center_state"] == "OPEN"
