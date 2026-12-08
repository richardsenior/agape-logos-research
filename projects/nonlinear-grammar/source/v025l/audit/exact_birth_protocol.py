from __future__ import annotations

from typing import Any


def _find_forbidden_config_keys(value: object, path: str = "") -> list[str]:
    forbidden = {
        "transition",
        "readout",
        "matrix",
        "expected_rank",
        "target_rank",
        "expected_decision",
        "architecture_label",
        "score_weights",
    }
    found: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            # Historical v0.25E regression audits inspect only the constitution
            # that existed at that gate. Later gate sections are audited by their
            # own frozen contracts and must not retroactively invalidate the anchor.
            if path == "" and str(key) == "decoder_negotiation":
                continue
            current = f"{path}/{key}"
            if str(key).lower() in forbidden:
                found.append(current)
            found.extend(_find_forbidden_config_keys(child, current))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(_find_forbidden_config_keys(child, f"{path}/{index}"))
    return found


def _by_name(rows: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    return {str(row["name"]): row for row in rows}


def _all_center_conservation(rows: list[dict[str, object]]) -> bool:
    for row in rows:
        seal = row["seal"]  # type: ignore[assignment]
        if seal["status"] != "SEALED":  # type: ignore[index]
            continue
        for center in seal["centers"]:  # type: ignore[index]
            transition = center["memory_transition"]
            if not bool(transition["exact_rank_conservation"]):
                return False
            if not bool(transition["relation_to_own_birth_executed"]):
                return False
    return True


def audit_protocol(protocol: dict[str, object], config: dict[str, Any]) -> dict[str, object]:
    main = protocol["main_networks"]  # type: ignore[index]
    controls = protocol["diagnostic_controls"]  # type: ignore[index]
    named = _by_name(main)
    control_named = _by_name(controls)

    single = named["single_coupled_relation_q_port"]
    duplicate = named["single_relation_duplicated_port"]
    parallel = named["parallel_disjoint_relations"]
    chain = named["connected_chain_resolved"]
    chain_port = named["connected_chain_single_port"]
    triangle = named["triangle_cycle_resolved"]
    star_resolved = named["symmetric_star_resolved"]
    star_quotient = named["symmetric_star_aggregate"]
    star_perturbed = named["perturbed_star_aggregate"]
    mixed = named["mixed_parallel_resolved_and_quotient"]
    uncoupled = control_named["uncoupled_pair_scalar_port"]
    late = control_named["late_reveal_chain_four"]

    reopen = {(str(row["base_network"]), str(row["kind"])): row for row in protocol["reopen_rows"]}  # type: ignore[index]
    sweep = protocol["state_dependent_rows"]  # type: ignore[index]
    zero_rows = [row for row in sweep if row["epsilon"] == "0"]
    nonzero_rows = [row for row in sweep if row["epsilon"] != "0"]

    refinement_by_network: dict[str, list[dict[str, object]]] = {}
    for row in protocol["refinement_rows"]:  # type: ignore[index]
        refinement_by_network.setdefault(str(row["network"]), []).append(row)

    all_main_seals = [row["seal"] for row in main]
    checks = {
        "no_prebuilt_matrices_targets_or_score_weights": not _find_forbidden_config_keys(config),
        "all_main_relations_sealed": all(seal["status"] == "SEALED" for seal in all_main_seals),
        "all_main_hard_constraints_pass": all(all(bool(value) for value in seal["hard_checks"].values()) for seal in all_main_seals),
        "all_generated_monodromies_unimodular_and_symplectic": all(
            bool(row["monodromy"]["unimodular"]) and bool(row["monodromy"]["symplectic"])
            for row in main + controls
        ),
        "single_relation_births_one_center": single["seal"]["decision"] == "SINGLE_RELATION_CENTER_SEAL"
        and int(single["seal"]["center_count"]) == 1
        and int(single["seal"]["total_own_module_rank"]) == 1,
        "duplicated_port_does_not_duplicate_center": duplicate["seal"]["decision"] == single["seal"]["decision"]
        and int(duplicate["seal"]["center_count"]) == 1
        and int(duplicate["seal"]["total_own_module_rank"]) == 1,
        "parallel_relations_choose_two_autonomous_centers": parallel["seal"]["decision"] == "PARALLEL_SEAL"
        and parallel["seal"]["partition_certificate"]["selected_partition"] == [[0], [1]]
        and int(parallel["seal"]["center_count"]) == 2,
        "connected_chain_rejects_edge_parallelism_and_births_one_fused_center": chain["seal"]["decision"] == "FUSED_RELATION_CENTER_SEAL"
        and chain["seal"]["partition_certificate"]["selected_partition"] == [[0, 1]]
        and not bool(next(value for value in chain["seal"]["candidate_architectures"] if value["candidate"] == "edge_parallel_full")["hard_admissible"]),
        "cycle_redundancy_is_not_stored_as_third_carry": triangle["edge_count"] == 3
        and int(triangle["seal"]["full_relational_module_rank"]) == 2
        and int(triangle["seal"]["center_count"]) == 1,
        "symmetric_aggregate_seals_minimum_quotient_and_one_escrow_pair": star_quotient["seal"]["decision"] == "QUOTIENT_SEAL_ESCROW"
        and int(star_quotient["seal"]["total_own_module_rank"]) == 1
        and int(star_quotient["seal"]["total_escrow_module_rank"]) == 1,
        "resolved_and_perturbed_star_birth_full_fused_center": all(
            row["seal"]["decision"] == "FUSED_RELATION_CENTER_SEAL"
            and int(row["seal"]["total_own_module_rank"]) == 2
            and int(row["seal"]["total_escrow_module_rank"]) == 0
            for row in (star_resolved, star_perturbed)
        ),
        "mixed_network_keeps_parallel_boundary_and_local_quotient": mixed["seal"]["decision"] == "PARALLEL_SEAL_WITH_QUOTIENT"
        and mixed["seal"]["partition_certificate"]["selected_partition"] == [[0], [1, 2]]
        and int(mixed["seal"]["center_count"]) == 2
        and int(mixed["seal"]["total_escrow_module_rank"]) == 1,
        "every_birth_exactly_conserves_relational_rank": _all_center_conservation(main),
        "minimum_active_memory_hits_future_rank_lower_bound": all(
            int(seal["minimality"]["actual_own_scalar_rank"]) == int(seal["minimality"]["active_scalar_lower_bound"])
            for seal in all_main_seals
        ),
        "minimum_escrow_hits_exact_readback_lower_bound": all(
            int(seal["minimality"]["actual_escrow_scalar_rank"]) == int(seal["minimality"]["escrow_scalar_lower_bound"])
            for seal in all_main_seals
        ),
        "selection_uses_no_weighted_cost": all(bool(seal["minimality"]["no_weighted_cost_function_used"]) for seal in all_main_seals),
        "dropping_nonempty_escrow_is_rejected": not bool(
            next(value for value in star_quotient["seal"]["candidate_architectures"] if value["candidate"] == "quotient_without_escrow")["hard_admissible"]
        ),
        "perspective_change_reopens_exactly_one_oriented_pair": reopen[("symmetric_star_aggregate", "perspective_reveal")]["event"] == "REOPEN"
        and int(reopen[("symmetric_star_aggregate", "perspective_reveal")]["promoted_module_count"]) == 1
        and bool(reopen[("symmetric_star_aggregate", "perspective_reveal")]["exact_reveal_future_from_reopened_own"]),
        "symmetry_break_reopens_exactly_one_oriented_pair": reopen[("symmetric_star_aggregate", "symmetry_break")]["event"] == "REOPEN"
        and int(reopen[("symmetric_star_aggregate", "symmetry_break")]["promoted_module_count"]) == 1,
        "mixed_parallel_reopen_promotes_only_hidden_component": reopen[("mixed_parallel_resolved_and_quotient", "mixed_component_reveal")]["event"] == "REOPEN"
        and int(reopen[("mixed_parallel_resolved_and_quotient", "mixed_component_reveal")]["promoted_module_count"]) == 1,
        "reopen_is_reversibly_resealable": all(bool(row["reversible_reseal"]) for row in protocol["reopen_rows"]),  # type: ignore[index]
        "exact_symmetry_stays_quotient_after_orientation_closure": all(
            row["state"] == "QUOTIENT_SEAL_ESCROW" for row in zero_rows if int(row["horizon"]) >= 2
        ),
        "any_nonzero_exact_symmetry_break_reveals_full_center_by_horizon_four": all(
            row["state"] == "REOPEN_TO_FUSED_CENTER" for row in nonzero_rows if int(row["horizon"]) >= 4
        ),
        "short_horizon_refuses_premature_seal_for_broken_symmetry": all(
            row["state"] == "UNSEALED_ORIENTATION_INCOMPLETE" for row in nonzero_rows if int(row["horizon"]) <= 3
        ),
        "proper_state_rechart_preserves_partition_and_memory_ranks": all(
            all(
                bool(chart["same_partition"])
                and bool(chart["same_center_count"])
                and bool(chart["same_own_rank"])
                and bool(chart["same_escrow_rank"])
                and all(bool(center["own_invariant"]) and bool(center["own_orientation_closed"]) for center in chart["center_signatures"])
                for chart in row["rechart_rows"]
            )
            for row in main
        ),
        "invertible_port_basis_change_preserves_decision": all(bool(row["port_basis_change"]["same_decision"]) for row in main),
        "return_stride_preserves_seal_signature": all(
            len({(entry["decision"], entry["center_count"], entry["own_scalar_rank"], entry["escrow_scalar_rank"]) for entry in row["return_stride_rows"]}) == 1
            for row in main
        ),
        "refinement_preserves_decision_and_memory_ranks": all(
            len({(entry["decision"], entry["center_count"], entry["own_scalar_rank"], entry["escrow_scalar_rank"]) for entry in values}) == 1
            for values in refinement_by_network.values()
        ),
        "one_local_port_reveals_chain_before_birth": [int(value["rank"]) for value in chain_port["scalar_rank_curve"][:5]] == [1, 2, 3, 4, 4],
        "orientation_incomplete_control_refuses_birth": uncoupled["seal"]["status"] == "REFUSED",
        "holdout_late_reveal_control_refuses_birth": late["seal"]["status"] == "REFUSED"
        and int(late["holdout_scalar_rank"]) > int(late["selected_scalar_rank"]),
    }
    return {
        "structural_pass": all(bool(value) for value in checks.values()),
        "checks": checks,
        "failed_checks": [key for key, value in checks.items() if not value],
        "forbidden_config_paths": _find_forbidden_config_keys(config),
    }
