from __future__ import annotations


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    main = {row["name"]: row for row in protocol["main_networks"]}  # type: ignore[index]
    controls = {row["name"]: row for row in protocol["diagnostic_controls"]}  # type: ignore[index]
    quotient = main["symmetric_star_aggregate"]["seal"]
    chain = main["connected_chain_resolved"]["seal"]
    parallel = main["parallel_disjoint_relations"]["seal"]
    checks = {
        "duplicate_port_control": main["single_relation_duplicated_port"]["seal"]["total_own_module_rank"]
        == main["single_coupled_relation_q_port"]["seal"]["total_own_module_rank"],
        "no_relational_source_control": controls["uncoupled_pair_scalar_port"]["seal"]["status"] == "REFUSED",
        "holdout_refusal_control": controls["late_reveal_chain_four"]["seal"]["status"] == "REFUSED",
        "edge_parallel_chain_control": not bool(
            next(row for row in chain["candidate_architectures"] if row["candidate"] == "edge_parallel_full")["hard_admissible"]
        ),
        "global_fuse_parallel_control": not bool(
            next(row for row in parallel["candidate_architectures"] if row["candidate"] == "global_fused_full")["preserves_finest_autonomous_provenance_split"]
        ),
        "drop_escrow_control": not bool(
            next(row for row in quotient["candidate_architectures"] if row["candidate"] == "quotient_without_escrow")["hard_admissible"]
        ),
        "canonical_reopen_control": main["symmetric_star_aggregate"]["canonical_reopen"]["event"] == "REOPEN",
        "resolved_center_needs_no_reopen_control": main["symmetric_star_resolved"]["canonical_reopen"]["event"] == "NO_REOPEN_NEEDED",
    }
    return {"pass": all(bool(value) for value in checks.values()), "checks": checks}
