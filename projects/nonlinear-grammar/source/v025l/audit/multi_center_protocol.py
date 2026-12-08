from __future__ import annotations

import inspect
from typing import Any

from mrk_core import multi_center

from .adaptive_protocol import audit_protocol as audit_adaptive_protocol


def _energy_ledgers_close(campaign: dict[str, object]) -> bool:
    for row in campaign["rows"]:  # type: ignore[index]
        for energy in row["energy"].values():  # type: ignore[index]
            maintenance = float(energy["maintenance_required"]) if bool(energy["maintenance_paid"]) else 0.0
            expected = (
                float(energy["after_replenishment"])
                - maintenance
                - float(energy.get("shared_contract_storage_charge", 0.0))
                - float(energy.get("shared_probe_charge", 0.0))
                - float(energy.get("activation_energy", 0.0))
            )
            if abs(expected - float(energy["storage_end"])) > 1e-9:
                return False
            if float(energy["storage_end"]) < -1e-12:
                return False
    return True


def _birth_only_after_complete_scaffold(campaign: dict[str, object]) -> bool:
    for row in campaign["rows"]:  # type: ignore[index]
        if row["relation_center_state"] == "OPEN":
            if not bool(row["orientation_scaffold_complete"]):
                return False
            if not bool(row["mutual_acceptance_complete"]):
                return False
            if row["shared_allocation_classes"] != ["OPEN"]:
                return False
    return True


def _all_serial_ledgers_pass(campaign: dict[str, object]) -> bool:
    for row in campaign["rows"]:  # type: ignore[index]
        audit = row["serial_cost_audit"]
        if audit is None:
            continue
        if not bool(audit["budget_balanced"]):
            return False
        if not bool(audit["individual_rationality"]):
            return False
        if not bool(audit["shares_nonnegative"]):
            return False
    return True


def _all_public_witnesses_private_memory_free(campaign: dict[str, object]) -> bool:
    for row in campaign["rows"]:  # type: ignore[index]
        for witness_row in row["witnesses"]:
            if not bool(witness_row["public_schema_private_memory_free"]):
                return False
    return bool(campaign["public_contract_contains_no_private_memory_fields"])


def _unique_witness_and_probe_ids(campaign: dict[str, object]) -> bool:
    contract = campaign["public_shared_contract"]  # type: ignore[assignment]
    witness_ids = [str(row["witness_id"]) for row in contract["witnesses"]]
    probe_ids = [str(row["probe_id"]) for row in contract["probe_receipts"]]
    return len(witness_ids) == len(set(witness_ids)) and len(probe_ids) == len(set(probe_ids))


def _main_cross_gain_is_mutual(main: dict[str, object]) -> bool:
    matrix = main["cross_scaffold_gain_matrix"]  # type: ignore[assignment]
    required = list(main["required_center_ids"])
    if len(required) < 2:
        return False
    for receiver in required:
        peers = [source for source in required if source != receiver]
        if not peers or not any(int(matrix[receiver][source]) > 0 for source in peers):
            return False
    return True


def _selected_required_coalitions(campaign: dict[str, object]) -> list[set[str]]:
    result: list[set[str]] = []
    for row in campaign["rows"]:  # type: ignore[index]
        action = row["selected_action"]
        if action is not None:
            result.append(set(str(value) for value in action["participant_ids"]))
    return result


def audit_protocol(protocol: dict[str, object], config: dict[str, Any]) -> dict[str, object]:
    inherited = audit_adaptive_protocol(protocol["v0_25G_anchor"], config)  # type: ignore[arg-type]
    main = protocol["main_campaign"]  # type: ignore[assignment]
    resource = protocol["resource_campaign"]  # type: ignore[assignment]
    asymmetric = protocol["asymmetric_authorization_control"]  # type: ignore[assignment]
    redundant = protocol["redundant_center_control"]  # type: ignore[assignment]
    isolated = protocol["isolated_center_control"]  # type: ignore[assignment]
    controls = protocol["trust_and_integrity_controls"]  # type: ignore[assignment]
    required = set(str(value) for value in main["required_center_ids"])
    main_coalitions = _selected_required_coalitions(main)
    resource_statuses = [str(row["scheduler_status"]) for row in resource["rows"]]
    redundant_sources = set(str(value) for value in redundant["accepted_witness_sources"])
    redundant_id = str(config["multi_center"]["redundant_center"]["center_id"])
    scheduler_source = inspect.getsource(multi_center.choose_shared_probe_action)

    main_rows = main["rows"]
    checks = {
        "v0_25G_adaptive_anchor_remains_certified": bool(inherited["structural_pass"]),
        "several_autonomous_centers_have_separate_energy_and_private_future_sets": len(main["center_specs_public"]) >= 2
        and len(main["energy_ledgers"]) >= 2,
        "shared_scheduler_does_not_receive_true_state_or_expected_action": "true_state" not in scheduler_source
        and "expected_action" not in scheduler_source,
        "shared_scheduler_has_no_weighted_information_energy_score": "weighted_score" not in scheduler_source
        and "score_weights" not in config["multi_center"],
        "main_campaign_uses_required_multi_center_coalitions": bool(main_coalitions)
        and all(required.issubset(coalition) for coalition in main_coalitions),
        "main_campaign_emits_all_four_provenance_ports": set(main["accepted_witness_ports"])
        == {"left_q", "left_p", "diff_q", "diff_p"},
        "main_shared_future_intersection_is_unique": int(main["final_shared_future_set_size"]) == 1
        and float(main["final_shared_future_width"]) == 0.0,
        "true_world_remains_in_shared_and_each_private_set": bool(main["true_state_retained_in_shared_set"])
        and all(bool(value) for value in main["true_state_retained_by_center"].values()),
        "main_relation_center_is_born_after_orientation_and_mutual_acceptance": main["first_relation_center_birth_epoch"] is not None
        and main["final_relation_center_state"] == "OPEN"
        and _birth_only_after_complete_scaffold(main),
        "no_center_birth_occurs_after_first_q_only_scaffold": not bool(main_rows[0]["orientation_scaffold_complete"])
        and main_rows[0]["relation_center_state"] == "SEALED",
        "second_shared_probe_completes_conjugate_scaffold": bool(main_rows[1]["orientation_scaffold_complete"])
        and main_rows[1]["relation_center_state"] == "OPEN",
        "mutual_peer_witnesses_reduce_each_required_private_future_set": _main_cross_gain_is_mutual(main),
        "isolated_centers_cannot_certify_the_full_declared_relation": not bool(isolated["any_isolated_full_certificate"])
        and all(int(row["final_private_future_set_size"]) > 1 for row in isolated["centers"]),
        "shared_contract_uses_zero_private_state_copies": int(main["private_state_copy_count"]) == 0
        and int(main["centralized_raw_pool_counterfactual_copy_count"]) > 0,
        "all_public_witness_schemas_exclude_private_memory": _all_public_witnesses_private_memory_free(main),
        "shared_probe_cost_is_paid_once_per_physical_probe": int(main["shared_probe_economy"]["physical_actuation_events"])
        < int(main["shared_probe_economy"]["duplicated_physical_events"]),
        "shared_probe_economy_reduces_same_quality_total_energy": float(
            main["shared_probe_economy"]["savings_vs_duplicated_same_quality"]
        )
        > 0,
        "shared_probe_economy_also_beats_separate_requested_actions": float(
            main["shared_probe_economy"]["savings_vs_standalone_requested"]
        )
        > 0,
        "serial_cost_sharing_is_budget_balanced_and_individually_rational": _all_serial_ledgers_pass(main),
        "all_center_energy_ledgers_close_exactly": _energy_ledgers_close(main)
        and _energy_ledgers_close(resource)
        and _energy_ledgers_close(asymmetric)
        and _energy_ledgers_close(redundant),
        "resource_campaign_distinguishes_wait_from_channel_blindness": "WAIT_SHARED_RESOURCE_REPLENISHMENT"
        in resource_statuses,
        "resource_replenishment_eventually_supports_mutual_center_birth": resource["first_relation_center_birth_epoch"]
        is not None
        and resource["final_relation_center_state"] == "OPEN",
        "resource_campaign_preserves_truth_while_waiting": bool(resource["true_state_retained_in_shared_set"])
        and all(bool(value) for value in resource["true_state_retained_by_center"].values()),
        "asymmetric_authorization_prevents_mutual_seal_without_destroying_global_intersection": int(
            asymmetric["final_shared_future_set_size"]
        )
        == 1
        and not bool(asymmetric["mutual_acceptance_complete"])
        and asymmetric["final_relation_center_state"] == "SEALED",
        "redundant_nonrequired_center_is_not_charged_as_a_probe_source": redundant_id not in redundant_sources
        and all(redundant_id not in coalition for coalition in _selected_required_coalitions(redundant)),
        "redundant_request_is_explicitly_declined_after_scaffold_completion": any(
            str(row["scheduler_status"]) == "NO_MARGINAL_SHARED_GAIN_REDUNDANT_REQUEST_DECLINED"
            for row in redundant["rows"]
        ),
        "duplicate_witness_is_refused": controls["duplicate"]["status"] == "DUPLICATE_WITNESS_ID",
        "forged_digest_is_refused": controls["forged_digest"]["status"] == "WITNESS_DIGEST_MISMATCH",
        "unauthorized_source_port_is_refused": controls["unauthorized_port"]["status"]
        == "UNAUTHORIZED_PORT_PROVENANCE",
        "unpaid_participation_is_refused": controls["unpaid"]["status"] == "UNPAID_PARTICIPATION",
        "poisoned_empty_intersection_is_quarantined": controls["poison_empty_intersection"]["status"]
        == "QUARANTINED_EMPTY_INTERSECTION",
        "refused_controls_leave_original_public_catalog_size_unchanged": all(
            int(controls[name]["posterior_size"]) == 9
            for name in ["duplicate", "forged_digest", "unauthorized_port", "unpaid", "poison_empty_intersection"]
        ),
        "accepted_witness_and_probe_ids_are_unique": _unique_witness_and_probe_ids(main),
        "witness_contract_privacy_control_passes": bool(controls["private_memory_free_schema"]),
        "three_plus_one_memory_constitution_is_preserved": {
            "perspective_plus_one",
            "shared_memory",
            "own_memory",
            "relational_memory",
        }
        <= set(protocol["memory_constitution"]),
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": failed,
        "structural_pass": not failed,
        "v0_25G_anchor_audit": inherited,
    }
