from __future__ import annotations


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    main = {row["name"]: row for row in protocol["main_networks"]}  # type: ignore[index]
    controls = {row["name"]: row for row in protocol["diagnostic_controls"]}  # type: ignore[index]
    checks = {
        "duplicate_port_control": main["single_relation_duplicated_port"]["oriented_module_rank"]
        == main["single_coupled_relation_q_port"]["oriented_module_rank"],
        "orientation_incomplete_control": controls["uncoupled_pair_scalar_port"]["scalar_certified"]
        and not controls["uncoupled_pair_scalar_port"]["oriented_certified"],
        "holdout_refusal_control": not controls["late_reveal_chain_four"]["scalar_certified"],
        "symmetry_quotient_control": main["symmetric_star_aggregate"]["oriented_module_rank"]
        < main["symmetric_star_resolved"]["oriented_module_rank"],
        "symmetry_break_control": main["perturbed_star_aggregate"]["oriented_module_rank"]
        == main["symmetric_star_resolved"]["oriented_module_rank"],
        "parallel_fused_control": main["parallel_disjoint_relations"]["architecture_certificate"]["dependency_component_count"]
        > main["connected_chain_resolved"]["architecture_certificate"]["dependency_component_count"],
    }
    return {"pass": all(bool(value) for value in checks.values()), "checks": checks}
