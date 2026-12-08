from __future__ import annotations

import inspect
from pathlib import Path
from typing import Any

from mrk_core import layered_sheaf, sheaf_experiment
from mrk_core.sheaf_experiment import inherited_v0_25J_config

from .decoder_protocol import audit_protocol as audit_decoder_protocol


def audit_protocol(protocol: dict[str, object], config: dict[str, Any], root: Path | None = None) -> dict[str, object]:
    inherited = audit_decoder_protocol(
        protocol["v0_25J_anchor"],  # type: ignore[arg-type]
        inherited_v0_25J_config(config),
        root,
    )
    main = protocol["main_sheaf_campaign"]  # type: ignore[assignment]
    controls = protocol["sheaf_controls"]  # type: ignore[assignment]
    section = config["shared_event_sheaf"]
    forward = main["forward_negotiation"]
    reverse = main["reverse_negotiation"]
    forward_sheaf = forward["sheaf"]
    reverse_sheaf = reverse["sheaf"]
    forward_sections = forward_sheaf["sections"]
    reverse_sections = reverse_sheaf["sections"]
    learner_source = inspect.getsource(layered_sheaf.learn_local_decoder_sheaf)
    correspondence_source = inspect.getsource(layered_sheaf.enumerate_structural_correspondences)
    negotiator_source = inspect.getsource(layered_sheaf.negotiate_correspondence_and_sheaf)
    experiment_source = inspect.getsource(sheaf_experiment.run_main_campaign)
    anchor_present = True if root is None else (root / "provenance" / "FINAL_VERDICT_v0_25J.txt").exists()
    memory = protocol["memory_constitution"]  # type: ignore[assignment]

    forward_layers = forward_sections[-1]["compiler"]["layers"]
    reverse_layers = reverse_sections[-1]["compiler"]["layers"]
    forward_overlap_sizes = [len(row["overlap_with_previous"]) for row in forward_sections[1:]]
    reverse_overlap_sizes = [len(row["overlap_with_previous"]) for row in reverse_sections[1:]]
    global_fit = main["global_polynomial_exists_by_degree"]

    ambiguous = controls["ambiguous_structural_correspondence"]
    missing = controls["missing_event_total_correspondence"]
    overlap = controls["overlap_incompatibility"]
    holdout = controls["holdout_failure"]
    uncovered = controls["uncovered_event"]
    one_way = controls["one_way_imposition"]
    version = controls["modifier_version_reopen"]
    gauge = controls["gauge_covariance"]
    order = controls["layer_order"]
    no_global = controls["no_global_compiler"]

    checks = {
        "inherited_v0_25J_runtime_anchor_passes": bool(inherited["structural_pass"]),
        "v0_25J_anchor_artifact_is_present_in_provenance": anchor_present,
        "runtime_receives_no_shared_event_identifiers": int(main["runtime_shared_event_id_count"]) == 0
        and not main["source_target_local_id_intersection"],
        "runtime_receives_no_predeclared_correspondence": int(main["runtime_predeclared_correspondence_count"]) == 0,
        "runtime_receives_no_patch_labels": int(main["runtime_predeclared_patch_label_count"]) == 0,
        "runtime_contains_no_global_decoder_object": not bool(main["runtime_global_decoder_object_present"]),
        "local_event_public_schema_has_only_local_identity": all(
            "physical_event_id" not in event and "shared_event_id" not in event
            for event in main["source_stream"]["events"] + main["target_stream"]["events"]
        ),
        "structural_correspondence_enumerator_does_not_read_coordinates": ".point" not in correspondence_source
        and "events[" not in correspondence_source,
        "correspondence_enumerator_does_not_read_audit_truth": "truth" not in correspondence_source.lower()
        and "audit_only" not in correspondence_source.lower(),
        "sheaf_learner_does_not_read_audit_truth": "audit_only_world" not in learner_source
        and "true_correspondence" not in learner_source,
        "negotiator_does_not_receive_truth_mapping": "true_correspondence" not in negotiator_source
        and "audit_only_world" not in negotiator_source,
        "experiment_separates_world_generation_from_runtime_solver": "build_streams" in experiment_source
        and "negotiate_correspondence_and_sheaf" in experiment_source,
        "graph_structure_generates_more_than_one_initial_correspondence": int(forward["structural_candidate_count"]) == 2,
        "layered_compiler_reduces_correspondence_family_to_one": int(forward["compiler_valid_candidate_count"]) == 1,
        "forward_correspondence_is_certified": forward["status"] == "CERTIFIED",
        "reverse_correspondence_is_independently_certified": reverse["status"] == "CERTIFIED",
        "reciprocal_correspondence_is_exact_inverse_bijection": bool(main["reciprocal_correspondence_exact"]),
        "external_audit_confirms_forward_correspondence": bool(main["audit_only_forward_truth_match"]),
        "external_audit_confirms_reverse_correspondence": bool(main["audit_only_reverse_truth_match"]),
        "forward_local_cover_has_three_sections": int(forward_sheaf["section_count"]) == 3,
        "reverse_local_cover_has_three_sections": int(reverse_sheaf["section_count"]) == 3,
        "forward_compiler_adds_two_modifier_layers": int(forward_sheaf["modifier_layer_count"]) == 2,
        "reverse_compiler_adds_two_modifier_layers": int(reverse_sheaf["modifier_layer_count"]) == 2,
        "forward_compiler_is_affine_then_two_post_shears": main["forward_deepest_operation_signature"]
        == ["AFFINE", "SHEAR_X", "SHEAR_Y"],
        "reverse_compiler_is_two_pre_shears_then_affine": main["reverse_deepest_operation_signature"]
        == ["SHEAR_Y", "SHEAR_X", "AFFINE"],
        "every_forward_section_fits_training_exactly": all(bool(row["training_exact"]) for row in forward_sections),
        "every_reverse_section_fits_training_exactly": all(bool(row["training_exact"]) for row in reverse_sections),
        "every_forward_section_passes_local_holdout": all(bool(row["holdout_exact"]) for row in forward_sections),
        "every_reverse_section_passes_local_holdout": all(bool(row["holdout_exact"]) for row in reverse_sections),
        "adjacent_forward_sections_glue_exactly": bool(forward_sheaf["overlap_compatible"])
        and all(bool(row["overlap_exact"]) for row in forward_sections),
        "adjacent_reverse_sections_glue_exactly": bool(reverse_sheaf["overlap_compatible"])
        and all(bool(row["overlap_exact"]) for row in reverse_sections),
        "both_forward_overlaps_are_nonempty": forward_overlap_sizes == [2, 2],
        "both_reverse_overlaps_are_nonempty": reverse_overlap_sizes == [2, 2],
        "compiler_prefix_is_preserved_when_layers_are_added": bool(forward_sheaf["prefix_preserved"])
        and bool(reverse_sheaf["prefix_preserved"])
        and all(row["prefix_digest_before"] for row in forward_layers + reverse_layers),
        "forward_layer_digest_chain_is_exact": all(
            forward_layers[index]["prefix_digest_before"]
            == forward_sections[index]["compiler"]["compiler_digest"]
            and forward_layers[index]["prefix_digest_after"]
            == forward_sections[index + 1]["compiler"]["compiler_digest"]
            for index in range(2)
        ),
        "reverse_layer_digest_chain_is_exact": all(
            reverse_layers[index]["prefix_digest_before"]
            == reverse_sections[index]["compiler"]["compiler_digest"]
            and reverse_layers[index]["prefix_digest_after"]
            == reverse_sections[index + 1]["compiler"]["compiler_digest"]
            for index in range(2)
        ),
        "all_events_are_covered_by_local_sections": len(forward_sheaf["covered_event_ids"]) == int(section["event_count"])
        and len(reverse_sheaf["covered_event_ids"]) == int(section["event_count"]),
        "eventwise_reciprocal_sheaf_roundtrip_is_exact": bool(main["eventwise_sheaf_roundtrip_exact"]),
        "relation_sheaf_center_opens_only_after_reciprocal_gluing": main["relation_sheaf_center_state"] == "OPEN"
        and bool(main["reciprocal_correspondence_exact"])
        and bool(main["eventwise_sheaf_roundtrip_exact"]),
        "no_single_polynomial_degree_one_to_four_fits_the_whole_relation": all(not bool(value) for value in global_fit.values()),
        "no_global_compiler_claim_is_bounded_to_frozen_grammar": set(global_fit) == {"1", "2", "3", "4"}
        and bool(main["no_single_global_polynomial_in_frozen_grammar"]),
        "local_sheaf_succeeds_where_single_bounded_global_section_fails": bool(no_global["local_sheaf_passes"])
        and bool(no_global["single_global_bounded_polynomial_refused"]),
        "ordered_modifier_layers_are_noncommutative": bool(main["ordered_layers_are_noncommutative"])
        and bool(order["reversal_is_not_a_valid_compiler_rewrite"]),
        "events_outside_the_cover_are_not_forced_through_a_global_fallback": main["out_of_cover_event_decision"]
        == "UNTRANSLATED_RELATIONAL_ESCROW",
        "structurally_symmetric_correspondence_remains_ambiguous": bool(ambiguous["ambiguity_refused"])
        and int(ambiguous["structural_candidate_count"]) == 2
        and int(ambiguous["compiler_valid_candidate_count"]) == 2,
        "frequency_or_graph_symmetry_does_not_invent_event_identity": ambiguous["refusal_reason"] == "AMBIGUOUS_CORRESPONDENCE",
        "missing_event_refuses_total_correspondence": bool(missing["total_correspondence_refused"])
        and int(missing["structural_candidate_count"]) == 0,
        "overlap_disagreement_refuses_sheaf_seal": bool(overlap["overlap_seal_refused"]),
        "training_fit_that_fails_local_holdout_is_refused": bool(holdout["training_interpolation_not_enough"]),
        "uncovered_event_is_not_silently_extrapolated": bool(uncovered["uncovered_event_not_extrapolated"]),
        "one_way_event_mapping_and_decoder_do_not_birth_relation": bool(one_way["relation_birth_refused"])
        and one_way["decision"] == "REFUSED_ONE_WAY_CORRESPONDENCE_AND_DECODER",
        "relation_drift_reopens_only_the_changed_modifier_layer": version["decision"] == "REOPEN_MODIFIER_LAYER_VERSION"
        and bool(version["lower_compiler_prefixes_preserved"]),
        "old_modifier_version_is_retained_in_relational_escrow": bool(
            version["old_last_layer_retained_in_relational_escrow"]
        ),
        "independent_diagonal_recharts_preserve_correspondence_decision": bool(gauge["correspondence_mapping_invariant"])
        and bool(gauge["decision_invariant"]),
        "recharts_change_local_compiler_coefficients": bool(gauge["compiler_coefficients_changed"]),
        "layered_compiler_config_declares_prefix_not_rewrite_semantics": "prefix" in str(
            section["layered_compiler_grammar"]["composition"]
        ).lower()
        and "never rewriting" in str(section["layered_compiler_grammar"]["composition"]).lower(),
        "runtime_forbidden_contract_excludes_shared_identity_and_global_compiler": {
            "shared_event_id", "true_correspondence", "global_compiler", "patch_id"
        } <= set(section["runtime_forbidden"]),
        "three_plus_one_memory_constitution_is_preserved": {
            "perspective_plus_one", "own_memory", "relational_memory", "shared_memory"
        } <= set(memory),
        "relational_memory_contains_correspondence_modifiers_overlap_and_escrow": all(
            token in str(memory["relational_memory"]).lower()
            for token in ("correspond", "modifier", "overlap", "escrow")
        ),
        "shared_memory_is_local_sheaf_not_global_compiler": "sheaf" in str(memory["shared_memory"]).lower()
        and "no single global compiler" in str(memory["shared_memory"]).lower(),
        "claim_boundary_remains_structural_and_finite": "skończony" in config["claim_boundary"].lower()
        and "brak twierdzenia" in config["claim_boundary"].lower(),
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": failed,
        "structural_pass": not failed,
        "v0_25J_anchor_audit": inherited,
    }
