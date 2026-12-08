from __future__ import annotations


def _campaigns(result: dict[str, object]) -> dict[str, dict[str, object]]:
    return {row["name"]: row for row in result["campaigns"]}  # type: ignore[index]


def test_sum_family_is_blind_to_common_deformation(adaptive_result: dict[str, object]) -> None:
    rows = {row["name"]: row for row in adaptive_result["channel_decidability"]["rows"]}
    row = rows["sum_family_cannot_see_common_deformation"]
    assert not row["identifiable"]
    assert row["equivalence_class_count"] == 1
    assert row["worst_hidden_target_width"] > 1.0


def test_difference_family_cannot_assign_differential_sign(adaptive_result: dict[str, object]) -> None:
    rows = {row["name"]: row for row in adaptive_result["channel_decidability"]["rows"]}
    row = rows["difference_family_cannot_assign_differential_sign"]
    assert not row["identifiable"]
    assert row["worst_hidden_target_width"] > 1.0


def test_joint_families_identify_full_declared_relation(adaptive_result: dict[str, object]) -> None:
    rows = {row["name"]: row for row in adaptive_result["channel_decidability"]["rows"]}
    row = rows["joint_families_identify_full_declared_relation"]
    assert row["identifiable"]
    assert row["worst_hidden_target_width"] == 0.0


def test_single_perspective_campaigns_explicitly_request_scaffold(adaptive_result: dict[str, object]) -> None:
    campaigns = _campaigns(adaptive_result)
    for name in ("sum_only_structural_blindness", "difference_only_provenance_blindness"):
        assert "UNDECIDABLE_IN_CURRENT_CHANNEL_NEEDS_PERSPECTIVE_SCAFFOLD" in campaigns[name]["scheduler_statuses"]
        assert campaigns[name]["final_belief_size"] > 1


def test_conjugate_perspectives_close_oriented_modules(adaptive_result: dict[str, object]) -> None:
    scaffold = adaptive_result["perspective_scaffold"]
    differential = scaffold["differential_module"]
    common = scaffold["common_module"]
    assert differential["individual_scalar_ranks"]["sum_q"] == 1
    assert differential["individual_scalar_ranks"]["sum_p"] == 1
    assert differential["sum_pair_rank"] == 2
    assert common["individual_scalar_ranks"]["sum_q"] == 0
    assert common["individual_scalar_ranks"]["sum_p"] == 0
    assert common["difference_pair_rank"] == 2


def test_joint_perspective_jacobian_spans_common_and_differential_deformations(adaptive_result: dict[str, object]) -> None:
    scaffold = adaptive_result["perspective_scaffold"]
    assert scaffold["joint_deformation_jacobian_rank"] == 2
    assert len(scaffold["joint_deformation_jacobian_singular_values"]) == 2


def test_perspectives_contribute_constraints_not_extra_memory_types(adaptive_result: dict[str, object]) -> None:
    constitution = adaptive_result["memory_constitution"]
    assert {"perspective_plus_one", "shared_memory", "own_memory", "relational_memory"} <= set(constitution)
    assert "scaffold_rule" in constitution
