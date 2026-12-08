from __future__ import annotations

from typing import Any


def _find_forbidden_config_keys(value: object, path: str = "") -> list[str]:
    forbidden = {"transition", "readout", "matrix", "expected_rank", "target_rank"}
    found: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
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
    uncoupled = control_named["uncoupled_pair_scalar_port"]
    late = control_named["late_reveal_chain_four"]

    refinement_by_network: dict[str, list[dict[str, object]]] = {}
    for row in protocol["refinement_rows"]:  # type: ignore[index]
        refinement_by_network.setdefault(str(row["network"]), []).append(row)

    nonlinear = protocol["nonlinear_local_rows"]  # type: ignore[index]
    nonlinear_map = {(str(row["anchor"]), int(row["horizon"])): row for row in nonlinear}

    checks = {
        "no_prebuilt_domain_matrices": not _find_forbidden_config_keys(config),
        "all_main_oriented_certified": all(bool(row["oriented_certified"]) for row in main),
        "all_generated_monodromies_unimodular": all(bool(row["monodromy"]["unimodular"]) for row in main + controls),
        "all_generated_monodromies_symplectic": all(bool(row["monodromy"]["symplectic"]) for row in main + controls),
        "one_active_relation_is_one_oriented_carry": int(single["selected_scalar_rank"]) == 2
        and int(single["oriented_module_rank"]) == 1,
        "single_scalar_port_needs_two_returns_for_orientation_closure": not bool(single["orientation_closure_curve"][0]["closed"])
        and bool(single["orientation_closure_curve"][1]["closed"]),
        "duplicate_port_adds_no_carry": int(duplicate["oriented_module_rank"]) == int(single["oriented_module_rank"]),
        "parallel_and_fused_have_same_total_rank_but_different_architecture": int(parallel["oriented_module_rank"]) == int(chain["oriented_module_rank"])
        and parallel["architecture_certificate"]["architecture"] == "parallel_resolved"
        and chain["architecture_certificate"]["architecture"] == "fused_resolved",
        "single_port_reveals_chain_over_horizon": [
            int(value["rank"]) for value in chain_port["scalar_rank_curve"][:5]
        ] == [1, 2, 3, 4, 4],
        "cycle_edges_compress_to_topological_capacity": int(triangle["edge_count"]) > int(triangle["topological_module_capacity"])
        and int(triangle["oriented_module_rank"]) == int(triangle["topological_module_capacity"]),
        "resolved_symmetric_star_keeps_full_capacity": int(star_resolved["oriented_module_rank"]) == int(star_resolved["topological_module_capacity"]),
        "aggregate_symmetric_port_forms_quotient": star_quotient["architecture_certificate"]["architecture"] == "fused_quotient"
        and int(star_quotient["oriented_module_rank"]) < int(star_quotient["topological_module_capacity"]),
        "symmetry_break_reveals_hidden_module": int(star_perturbed["oriented_module_rank"]) > int(star_quotient["oriented_module_rank"])
        and star_perturbed["architecture_certificate"]["architecture"] == "fused_resolved",
        "stable_scalar_trace_without_orientation_is_refused": bool(uncoupled["scalar_certified"])
        and not bool(uncoupled["oriented_certified"]),
        "late_reveal_control_is_refused": not bool(late["scalar_certified"])
        and int(late["holdout_scalar_rank"]) > int(late["selected_scalar_rank"]),
        "nonlinear_symmetric_point_is_orientation_incomplete": int(nonlinear_map[("symmetric_zero", 2)]["scalar_rank"]) == 1
        and not bool(nonlinear_map[("symmetric_zero", 2)]["orientation_closed"]),
        "nonlinear_off_center_points_recover_one_oriented_carry": all(
            bool(nonlinear_map[(anchor, 2)]["orientation_closed"])
            and int(nonlinear_map[(anchor, 2)]["oriented_module_rank"]) == 1
            for anchor in ("off_center_q", "off_center_p")
        ),
        "numeric_local_probe_is_tolerance_stable": all(
            len(set(row["rank_across_tolerances"])) == 1
            and len(set(row["orientation_augmented_rank_across_tolerances"])) == 1
            for row in nonlinear
        ),
        "refinement_preserves_module_rank": all(
            len({row["oriented_module_rank"] for row in values}) == 1
            and all(bool(row["oriented_certified"]) for row in values)
            for values in refinement_by_network.values()
        ),
        "refinement_differences_decrease": all(
            all(later < earlier for earlier, later in zip(
                [float(row["distance_from_previous"]) for row in values[1:-1]],
                [float(row["distance_from_previous"]) for row in values[2:]],
            ))
            for values in refinement_by_network.values()
        ),
        "return_stride_preserves_module_rank": all(
            len({row["oriented_module_rank"] for row in network["return_stride_rows"]}) == 1
            and all(bool(row["oriented_certified"]) for row in network["return_stride_rows"])
            for network in main
        ),
        "proper_rechart_preserves_rank_and_orientation_closure": all(
            all(
                int(row["base_rank"]) == int(row["chart_rank"])
                and bool(row["base_orientation_closed"]) == bool(row["chart_orientation_closed"])
                for row in network["rechart_rows"]
            )
            for network in main
        ),
        "invertible_port_mix_preserves_rank": all(
            int(network["invertible_port_mix"]["base_rank"]) == int(network["invertible_port_mix"]["mixed_rank"])
            and bool(network["invertible_port_mix"]["base_orientation_closed"])
            == bool(network["invertible_port_mix"]["mixed_orientation_closed"])
            for network in main
        ),
        "edge_source_modes_span_observed_relational_future": all(
            bool(network["architecture_certificate"]["source_span_is_sufficient"])
            for network in main
        ),
    }
    return {
        "structural_pass": all(checks.values()),
        "checks": checks,
        "failed_checks": [key for key, value in checks.items() if not value],
        "forbidden_config_paths": _find_forbidden_config_keys(config),
    }
