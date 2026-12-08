from __future__ import annotations

import inspect
from fractions import Fraction
from pathlib import Path
from typing import Any

from mrk_core import decoder_experiment, decoder_negotiation
from mrk_core.decoder_experiment import inherited_v0_25I_config

from .p2p_protocol import audit_protocol as audit_p2p_protocol


def _map_nonzero_det(raw: dict[str, object]) -> bool:
    determinant = raw.get("determinant")
    return determinant is not None and Fraction(str(determinant)) != 0


def _schedule_signature(proposal: dict[str, object]) -> tuple[list[int], list[int]]:
    schedule = proposal["schedule"]
    return (
        [int(row["rank_after"]) for row in schedule],
        [int(row["degrees_of_freedom_after"]) for row in schedule],
    )


def audit_protocol(protocol: dict[str, object], config: dict[str, Any], root: Path | None = None) -> dict[str, object]:
    inherited = audit_p2p_protocol(protocol["v0_25I_anchor"], inherited_v0_25I_config(config), root)  # type: ignore[arg-type]
    main = protocol["main_decoder_campaign"]  # type: ignore[assignment]
    controls = protocol["decoder_controls"]  # type: ignore[assignment]
    negotiations = main["negotiations"]
    decoder_config = config["decoder_negotiation"]
    solver_source = inspect.getsource(decoder_negotiation.fit_directional_decoder)
    negotiation_source = inspect.getsource(decoder_negotiation.negotiate_reciprocal_link)
    main_source = inspect.getsource(decoder_experiment.run_main_decoder_campaign)
    anchor_present = True if root is None else (root / "provenance" / "FINAL_VERDICT_v0_25I.txt").exists()
    memory = protocol["memory_constitution"]  # type: ignore[assignment]

    all_proposals = [proposal for row in negotiations for proposal in (row["forward"], row["reverse"])]
    schedule_signatures = [_schedule_signature(proposal) for proposal in all_proposals]
    training_ids = []
    holdout_ids = []
    for bundle in main["event_bundles"].values():
        training_ids.extend(event["event_id"] for event in bundle["forward_training"])
        training_ids.extend(event["event_id"] for event in bundle["reverse_training"])
        holdout_ids.extend(event["event_id"] for event in bundle["forward_holdout"])
        holdout_ids.extend(event["event_id"] for event in bundle["reverse_holdout"])

    collinear = controls["collinear_reciprocity"]
    one_way = controls["one_way_imposition"]
    holdout = controls["holdout_failure"]
    nonreciprocal = controls["nonreciprocal_proposals"]
    gauge = controls["gauge_covariance"]
    holonomy = controls["holonomy"]
    singular = controls["singular_decoder"]
    duplicate = controls["duplicate_events"]
    version = controls["decoder_version_reopen"]

    checks = {
        "inherited_v0_25I_runtime_anchor_passes": bool(inherited["structural_pass"]),
        "v0_25I_anchor_artifact_is_present_in_provenance": anchor_present,
        "new_runtime_receives_zero_predeclared_decoders": int(main["runtime_predeclared_decoder_count"]) == 0,
        "new_runtime_has_no_global_latent_coordinate_object": not bool(main["global_latent_coordinate_object_present"]),
        "new_runtime_has_no_central_decoder_authority": not bool(main["central_decoder_authority_present"]),
        "audit_truth_is_not_passed_to_directional_solver": "audit_only_true_links" not in solver_source
        and "matrix_left_to_right" not in solver_source
        and "true_map" not in solver_source,
        "reciprocal_negotiator_uses_only_event_sets_and_holdouts": "audit_only_true_links" not in negotiation_source
        and "matrix_left_to_right" not in negotiation_source,
        "main_experiment_separates_audit_event_generation_from_solver": "fit_directional_decoder" not in main_source
        or "_truth_maps" not in solver_source,
        "all_three_pairwise_negotiations_certify": bool(main["all_pairwise_links_certified"])
        and len(negotiations) == 3
        and all(row["status"] == "CERTIFIED" for row in negotiations),
        "each_direction_reaches_affine_rank_three": all(int(proposal["affine_rank"]) == 3 for proposal in all_proposals),
        "each_direction_eliminates_decoder_degrees_of_freedom": all(
            int(proposal["degrees_of_freedom"]) == 0 for proposal in all_proposals
        ),
        "scheduler_exposes_rank_one_two_three_birth_sequence": all(
            ranks[:3] == [1, 2, 3] for ranks, _ in schedule_signatures
        ),
        "scheduler_exposes_four_two_zero_parameter_uncertainty": all(
            dof[:3] == [4, 2, 0] for _, dof in schedule_signatures
        ),
        "exactly_three_independent_anchors_are_selected_per_direction": all(
            len(proposal["selected_event_ids"]) == 3 for proposal in all_proposals
        ),
        "all_training_events_fit_the_learned_directional_maps": all(
            bool(proposal["training_fit_exact"]) for proposal in all_proposals
        ),
        "directional_proposals_use_disjoint_root_evidence": all(
            bool(row["independent_directional_roots"]) for row in negotiations
        ),
        "all_forward_reverse_roundtrips_are_exact": all(
            bool(row["reciprocal_roundtrip_exact"]) for row in negotiations
        ),
        "both_directional_holdouts_pass_for_every_link": all(
            bool(row["forward_holdout_exact"]) and bool(row["reverse_holdout_exact"])
            for row in negotiations
        ),
        "all_learned_decoders_are_invertible": all(_map_nonzero_det(proposal) for proposal in all_proposals),
        "orientation_parity_is_recorded_for_every_direction": all(
            proposal["orientation_parity"] in {-1, 1} for proposal in all_proposals
        ),
        "orientation_reversing_chart_link_is_accepted_not_forced_positive": any(
            proposal["orientation_parity"] == -1 for proposal in all_proposals
        ),
        "negotiated_atlas_contains_six_directional_edges": int(
            main["negotiated_atlas"]["certified_directional_edge_count"]
        ) == 6,
        "negotiated_cycle_has_zero_exact_affine_holonomy": bool(main["cycle_holonomy_exact_identity"]),
        "two_hop_and_direct_decoder_paths_compose_exactly": bool(main["path_composition_exact"]),
        "path_composition_survives_unseen_point_holdout": bool(main["path_holdout_exact"]),
        "post_birth_witness_transport_is_path_independent": bool(main["post_birth_witness_transport_exact"]),
        "relation_atlas_center_opens_only_after_pairwise_and_cycle_contracts": main["relation_atlas_center_state"] == "OPEN"
        and bool(main["all_pairwise_links_certified"])
        and bool(main["cycle_holonomy_exact_identity"]),
        "decoder_birth_occurs_after_three_independent_anchors": int(
            main["first_decoder_birth_after_independent_anchor_count"]
        ) == 3,
        "global_atlas_birth_adds_reciprocal_holdout_stage": int(main["global_atlas_birth_stage"]) == 4,
        "training_and_holdout_event_roots_are_disjoint": set(training_ids).isdisjoint(holdout_ids),
        "calibration_event_public_schema_has_no_private_posterior": "private_posterior" not in main["event_public_schema"]
        and "private_residual" not in main["event_public_schema"],
        "calibration_copies_no_private_posterior": int(main["private_posterior_copy_count"]) == 0,
        "collinear_forward_and_reverse_data_remain_rank_two": int(collinear["forward_affine_rank"]) == 2
        and int(collinear["reverse_affine_rank"]) == 2,
        "two_distinct_exact_reciprocal_decoder_pairs_fit_collinear_data": bool(collinear["true_pair_fits"])
        and bool(collinear["alternative_pair_fits"])
        and bool(collinear["candidate_maps_are_distinct"])
        and bool(collinear["both_candidate_pairs_are_exactly_reciprocal"]),
        "reciprocity_alone_does_not_invent_missing_transverse_information": bool(
            collinear["reciprocity_alone_does_not_resolve_shared_blind_axis"]
        ),
        "one_way_decoder_imposition_is_refused": bool(one_way["one_way_imposition_refused"])
        and one_way["refusal_reason"] == "REVERSE_UNDERDETERMINED",
        "training_interpolation_that_fails_holdout_is_refused": bool(
            holdout["forced_interpolation_is_refused_by_holdout"]
        ),
        "independently_good_but_nonreciprocal_proposals_are_refused": bool(
            nonreciprocal["both_directional_training_fits"]
        )
        and bool(nonreciprocal["both_directional_holdouts_fit_own_models"])
        and bool(nonreciprocal["nonreciprocal_maps_refused"]),
        "independent_recharts_change_coefficients_but_preserve_covariant_maps": bool(gauge["all_links_covariant"])
        and bool(gauge["all_coefficients_changed"]),
        "atlas_birth_decision_is_gauge_invariant": bool(gauge["atlas_birth_decision_invariant"])
        and bool(gauge["base_cycle_flat"])
        and bool(gauge["recharted_cycle_flat"]),
        "absolute_decoder_coefficients_are_not_treated_as_invariants": bool(
            gauge["absolute_decoder_coefficients_are_not_invariants"]
        ),
        "locally_reciprocal_links_can_still_have_global_holonomy": bool(
            holonomy["all_local_links_reciprocally_certified"]
        )
        and not bool(holonomy["cycle_holonomy_is_identity"]),
        "nonzero_negotiated_holonomy_refuses_global_atlas_birth": bool(holonomy["global_atlas_birth_refused"]),
        "singular_decoder_is_refused_even_after_rank_three_fit": bool(singular["singular_decoder_refused"]),
        "duplicate_events_do_not_inflate_affine_rank": bool(duplicate["duplicates_do_not_increase_affine_rank"]),
        "mutual_decoder_drift_reopens_version": version["decision"] == "REOPEN_DECODER_VERSION",
        "old_decoder_is_retained_in_relational_escrow": bool(version["old_decoder_moved_to_relational_escrow"]),
        "mutual_reciprocal_drift_preserves_source_trust": bool(
            version["source_trust_preserved_under_mutual_reciprocal_drift"]
        ),
        "one_sided_decoder_change_does_not_birth_new_version": bool(
            version["one_sided_change_does_not_birth_new_version"]
        ),
        "decoder_config_declares_truth_only_inside_audit_world": "audit_only_true_links" in decoder_config
        and "runtime_decoders" not in decoder_config
        and "predeclared_decoders" not in decoder_config,
        "three_plus_one_memory_constitution_is_preserved": {
            "perspective_plus_one", "own_memory", "relational_memory", "shared_memory"
        } <= set(memory),
        "relational_memory_contains_unresolved_decoder_family_escrow_and_reopen": all(
            token in str(memory["relational_memory"]).lower()
            for token in ("decoder", "escrow", "reopen")
        ),
        "shared_memory_is_negotiated_atlas_not_global_coordinate_copy": "negotiated atlas" in str(
            memory["shared_memory"]
        ).lower()
        and "no global coordinate" in str(memory["shared_memory"]).lower(),
        "claim_boundary_remains_structural": "brak twierdzenia" in config["claim_boundary"].lower()
        or "no physical" in config["claim_boundary"].lower(),
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": failed,
        "structural_pass": not failed,
        "v0_25I_anchor_audit": inherited,
    }
