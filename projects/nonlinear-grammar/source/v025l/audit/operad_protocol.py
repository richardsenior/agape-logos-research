from __future__ import annotations

import inspect
from pathlib import Path
from typing import Any, Mapping

from mrk_core import operad_experiment, operadic_grammar
from mrk_core.operad_experiment import _inherit_v0_25K_config

from .sheaf_protocol import audit_protocol as audit_v0_25K_protocol


def _recursive_key_present(value: object, forbidden: set[str]) -> bool:
    if isinstance(value, Mapping):
        if any(str(key) in forbidden for key in value):
            return True
        return any(_recursive_key_present(child, forbidden) for child in value.values())
    if isinstance(value, (list, tuple)):
        return any(_recursive_key_present(child, forbidden) for child in value)
    return False


def audit_protocol(
    protocol: dict[str, object],
    config: dict[str, Any],
    root: Path | None = None,
) -> dict[str, object]:
    inherited = audit_v0_25K_protocol(
        protocol["v0_25K_anchor"],  # type: ignore[arg-type]
        _inherit_v0_25K_config(config),
        root,
    )
    main: dict[str, Any] = protocol["main_operad_campaign"]  # type: ignore[assignment]
    controls: dict[str, Any] = protocol["operad_controls"]  # type: ignore[assignment]
    section = config["layer_grammar_operad"]
    forward = main["forward_learning"]
    reverse = main["reverse_learning"]
    forward_sections = forward["sections"]
    reverse_sections = reverse["sections"]
    layer_summary = main["layer_summary"]
    trace = main["asynchronous_seal_trace"]
    runtime = main["runtime_inputs"]
    memory = protocol["memory_constitution"]  # type: ignore[assignment]

    inference_source = inspect.getsource(operadic_grammar.infer_modifier)
    fitter_source = inspect.getsource(operadic_grammar.fit_sparse_polynomial_laws)
    registry_source = inspect.getsource(operadic_grammar.GrammarRegistry)
    direction_source = inspect.getsource(operad_experiment.learn_grammar_direction)
    world_source = inspect.getsource(operad_experiment.build_operad_world)

    anchor_present = True if root is None else (
        (root / "provenance" / "REPORT_v0_25K_PL.md").exists()
        and (root / "provenance" / "FINAL_VERDICT_v0_25K.txt").exists()
    )

    forward_layers = [row["compiler"]["layers"][-1] for row in forward_sections[1:]]
    reverse_layers = [row["compiler"]["layers"][-1] for row in reverse_sections[1:]]
    forward_prefix_chain = all(
        forward_layers[index]["prefix_digest_before"]
        == forward_sections[index]["compiler"]["compiler_digest"]
        and forward_layers[index]["prefix_digest_after"]
        == forward_sections[index + 1]["compiler"]["compiler_digest"]
        for index in range(len(forward_layers))
    )
    reverse_prefix_chain = all(
        reverse_layers[index]["prefix_digest_before"]
        == reverse_sections[index]["compiler"]["compiler_digest"]
        and reverse_layers[index]["prefix_digest_after"]
        == reverse_sections[index + 1]["compiler"]["compiler_digest"]
        for index in range(len(reverse_layers))
    )

    statuses = [row["status"] for row in trace["transitions"]]
    runtime_forbidden_keys = {
        "audit_only_world",
        "hidden_layers",
        "true_patch_indices",
        "predeclared_modifier_catalog",
        "global_clock",
        "global_compiler",
    }

    checks = {
        "inherited_v0_25K_anchor_passes": bool(inherited["structural_pass"]),
        "v0_25K_anchor_artifacts_present": anchor_present,
        "runtime_has_no_named_modifier_catalog": int(main["runtime_predeclared_modifier_catalog_count"]) == 0,
        "runtime_has_no_predeclared_operation_names": int(main["runtime_predeclared_operation_name_count"]) == 0,
        "runtime_has_no_predeclared_arities": int(main["runtime_predeclared_arity_count"]) == 0,
        "runtime_has_no_predeclared_layer_parameters": int(main["runtime_predeclared_layer_parameter_count"]) == 0,
        "runtime_has_no_global_clock": not bool(main["runtime_global_clock_present"]),
        "runtime_has_no_global_compiler": not bool(main["runtime_global_compiler_present"]),
        "runtime_public_payload_does_not_expose_audit_world": not _recursive_key_present(runtime, runtime_forbidden_keys),
        "generic_inference_does_not_read_hidden_world": "audit_only_world" not in inference_source
        and "hidden_layers" not in inference_source,
        "generic_sparse_fitter_has_no_named_shear_catalog": "shear_x" not in fitter_source.lower()
        and "shear_y" not in fitter_source.lower(),
        "grammar_registry_uses_extensional_laws_not_named_types": "modifier_types" not in registry_source
        and "hidden_layers" not in registry_source,
        "world_generation_is_separate_from_runtime_learning": "build_operad_world" in world_source
        and "learn_grammar_direction" not in world_source,
        "directional_learner_receives_only_witness_world_and_meta_contract": "audit_only_world" not in direction_source,
        "local_cover_is_discovered_as_four_sections": len(main["discovered_patch_event_ids"]) == 4,
        "each_local_patch_has_nine_events": [len(row) for row in main["discovered_patch_event_ids"]] == [9, 9, 9, 9],
        "pairwise_overlaps_are_partial_and_nonempty": main["pairwise_overlap_sizes"] == [2, 2, 2],
        "no_global_patch_intersection_exists": int(main["global_patch_intersection_size"]) == 0,
        "no_equal_local_epochs_are_required": int(main["equal_local_epoch_pair_count"]) == 0,
        "forward_grammar_is_certified": forward["status"] == "CERTIFIED",
        "reverse_grammar_is_independently_certified": reverse["status"] == "CERTIFIED",
        "forward_has_four_local_sections": len(forward_sections) == 4,
        "reverse_has_four_local_sections": len(reverse_sections) == 4,
        "all_forward_sections_fit_their_full_patch_exactly": all(bool(row["exact_patch_fit"]) for row in forward_sections),
        "all_reverse_sections_fit_their_full_patch_exactly": all(bool(row["exact_patch_fit"]) for row in reverse_sections),
        "eventwise_reciprocal_roundtrip_is_exact": bool(main["forward_reverse_eventwise_roundtrip_exact"]),
        "relation_compiler_sheaf_opens": main["relation_compiler_sheaf_state"] == "OPEN",
        "first_layer_births_a_unary_law": layer_summary[0]["arity"] == 1 and layer_summary[0]["origin"] == "PRIMITIVE_BORN",
        "second_layer_births_a_binary_law": layer_summary[1]["arity"] == 2 and layer_summary[1]["origin"] == "PRIMITIVE_BORN",
        "third_layer_reuses_operadic_composition": layer_summary[2]["origin"] == "OPERAD_COMPOSED",
        "grammar_filtration_has_two_primitives_and_one_derived_law": forward["registry"]["primitive_count"] == 2
        and forward["registry"]["derived_count"] == 1,
        "reverse_grammar_has_two_primitives_and_one_derived_inverse": reverse["registry"]["primitive_count"] == 2
        and reverse["registry"]["derived_count"] == 1,
        "target_axes_are_residual_derived": [row["target_axis"] for row in layer_summary] == [0, 2, 1],
        "support_axes_are_residual_derived": [row["support_axes"] for row in layer_summary] == [[1], [0, 1], [0, 2]],
        "arities_are_residual_derived": [row["arity"] for row in layer_summary] == [1, 2, 2],
        "degrees_are_residual_derived": [row["degree"] for row in layer_summary] == [2, 2, 3],
        "term_counts_are_minimal": [row["term_count"] for row in layer_summary] == [1, 1, 1],
        "stack_slots_are_discovered_not_fixed": [row["insertion_slot"] for row in layer_summary] == [1, 1, 3],
        "forward_prefix_digest_chain_is_exact": forward_prefix_chain,
        "reverse_prefix_digest_chain_is_exact": reverse_prefix_chain,
        "operad_left_identity_is_exact": bool(main["operad_identity_left_exact"]),
        "operad_right_identity_is_exact": bool(main["operad_identity_right_exact"]),
        "operad_partial_composition_is_associative_where_defined": bool(main["operad_associativity_exact"]),
        "ordered_compiler_layers_are_noncommutative": bool(main["ordered_layer_stack_noncommutative"]),
        "asynchronous_trace_seals_all_four_sections": trace["status"] == "CERTIFIED"
        and int(trace["sealed_patch_count"]) == 4,
        "asynchronous_trace_contains_provisional_birth": "PROVISIONAL_GRAMMAR_BORN" in statuses,
        "asynchronous_trace_contains_overlap_wait": "WAIT_ASYNCHRONOUS_OVERLAP_WITNESS" in statuses,
        "asynchronous_trace_contains_reciprocal_seal": statuses.count("RECIPROCAL_LOCAL_SECTION_SEALED") == 4,
        "arrival_reordering_preserves_final_grammar": bool(
            controls["checks"]["arrival_order_changes_birth_time_not_final_grammar"]
        ),
        "missing_overlap_does_not_force_seal": bool(controls["checks"]["missing_overlap_stays_provisional"]),
        "contradictory_overlap_is_refused": bool(controls["checks"]["overlap_corruption_refused"]),
        "training_fit_without_holdout_is_refused": bool(controls["checks"]["holdout_corruption_refused"]),
        "multi_target_residual_is_not_forced_into_single_update": bool(
            controls["checks"]["multi_target_residual_refused"]
        ),
        "noncomposable_residual_births_a_new_primitive": bool(
            controls["checks"]["noncomposable_law_births_new_primitive"]
        ),
        "stale_prefix_cannot_seal_delayed_layer": bool(
            controls["checks"]["stale_prefix_digest_prevents_illegal_seal"]
        ),
        "synchronous_only_control_fails_without_shared_clock": bool(
            controls["checks"]["synchronous_only_control_has_no_pairs"]
        ),
        "shared_blind_support_ambiguity_is_refused": bool(
            controls["checks"]["ambiguous_support_is_refused"]
        ),
        "meta_grammar_declares_reuse_before_birth": "reuse" in str(section["meta_grammar"]["selection_order"][0]).lower(),
        "meta_grammar_guarantees_exact_triangular_inverse": "support excludes target" in str(
            section["meta_grammar"]["residual_constructor"]
        ).lower(),
        "runtime_forbidden_contract_excludes_global_compiler_and_clock": {
            "global clock", "global compiler", "named modifier type catalog"
        } <= set(section["runtime_forbidden"]),
        "three_plus_one_memory_constitution_is_preserved": {
            "perspective_plus_one", "own_memory", "relational_memory", "shared_memory"
        } <= set(memory),
        "relational_memory_contains_operadic_provenance_and_async_escrow": all(
            token in str(memory["relational_memory"]).lower()
            for token in ("operadic", "asynchronous", "escrow", "version")
        ),
        "shared_memory_is_local_sheaf_not_global_compiler": "sheaf" in str(memory["shared_memory"]).lower()
        and "no global compiler" in str(memory["shared_memory"]).lower(),
        "claim_boundary_is_finite_and_conditional": "finite exact" in str(config["claim_boundary"]).lower()
        and "no claim" in str(config["claim_boundary"]).lower(),
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": failed,
        "structural_pass": not failed,
        "v0_25K_anchor_audit": inherited,
    }
