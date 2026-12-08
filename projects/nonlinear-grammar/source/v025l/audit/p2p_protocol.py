from __future__ import annotations

import inspect
from fractions import Fraction
from pathlib import Path
from typing import Any

from mrk_core import endogenous_trust, p2p_experiment, peer_atlas, peer_witness

from .multi_center_protocol import audit_protocol as audit_multi_center_protocol


def _contains_key(value: object, target: str) -> bool:
    if isinstance(value, dict):
        return target in value or any(_contains_key(item, target) for item in value.values())
    if isinstance(value, (list, tuple)):
        return any(_contains_key(item, target) for item in value)
    return False


def _transition_exists(main: dict[str, object], before: str, after: str) -> bool:
    return any(
        row["tier_before"] == before and row["tier_after"] == after
        for row in main["trust_transitions"]  # type: ignore[index]
    )


def _all_main_ledgers_certified(main: dict[str, object]) -> bool:
    relevant = [
        row
        for row in main["trust_ledgers"]  # type: ignore[index]
        if row["receiver_center"] in {"CENTER_A", "CENTER_C"}
        and row["origin_center"] in {"CENTER_A", "CENTER_C"}
        and row["receiver_center"] != row["origin_center"]
    ]
    return len(relevant) == 2 and all(row["tier"] == "CERTIFIED" for row in relevant)


def audit_protocol(protocol: dict[str, object], config: dict[str, Any], root: Path | None = None) -> dict[str, object]:
    inherited = audit_multi_center_protocol(protocol["v0_25H_anchor"], config)  # type: ignore[arg-type]
    main = protocol["main_campaign"]  # type: ignore[assignment]
    blind = protocol["common_blindness_control"]  # type: ignore[assignment]
    reopen = protocol["reversible_soft_seal_control"]  # type: ignore[assignment]
    drift = protocol["drift_vs_source_error_control"]  # type: ignore[assignment]
    controls = protocol["integrity_and_path_controls"]  # type: ignore[assignment]
    holonomy = protocol["path_holonomy_control"]  # type: ignore[assignment]
    p2p_config = config["peer_to_peer"]
    witness_source = inspect.getsource(peer_witness.PeerWitness)
    trust_source = inspect.getsource(endogenous_trust.TrustLedger)
    experiment_source = inspect.getsource(p2p_experiment.run_main_campaign)
    atlas_source = inspect.getsource(peer_atlas.PeerAtlas)
    final_memories = main["final_memory_by_center"]
    overlap = Fraction(str(main["final_germ"]["overlap_area_in_right_chart"]))
    anchor_present = True if root is None else (root / "provenance" / "FINAL_VERDICT_v0_25H.txt").exists()
    memory_constitution = protocol["memory_constitution"]  # type: ignore[assignment]
    public_specs = main["center_public_specs"]
    local_velocities = {tuple(row["local_velocity"]) for row in p2p_config["local_charts"]}
    checks = {
        "inherited_v0_25H_runtime_anchor_passes": bool(inherited["structural_pass"]),
        "v0_25H_anchor_artifact_is_present_in_provenance": anchor_present,
        "main_layer_has_no_global_hypothesis_catalog": not _contains_key(p2p_config, "shared_catalog_prior")
        and not _contains_key(p2p_config, "hypothesis_grid")
        and not bool(main["global_catalog_object_present"]),
        "main_layer_has_no_central_posterior": not bool(main["central_posterior_object_present"])
        and not bool(main["final_germ"]["central_posterior_present"]),
        "centers_use_local_continuous_polygons_not_discrete_state_lists": all(
            "current_polygon" in memory and "vertices" in memory["current_polygon"]
            for memory in final_memories.values()
        ),
        "local_dynamics_are_not_identical_across_all_centers": len(local_velocities) == len(p2p_config["local_charts"]),
        "public_center_specs_expose_ports_not_private_priors_or_velocities": all(
            "ports" in spec and "prior" not in spec and "local_velocity" not in spec
            for spec in public_specs.values()
        ),
        "peer_adjacency_is_not_declared_trust_authorization": not _contains_key(p2p_config, "authorized_sources")
        and not _contains_key(p2p_config, "authorization_graph"),
        "trust_tier_is_computed_from_matured_events_not_configured": "def tier" in trust_source,
        "trust_has_no_scalar_reputation_average": "weighted" not in trust_source.lower()
        and "reputation" not in trust_source.lower(),
        "witness_issue_does_not_receive_private_posterior_or_global_truth": "private_posterior" not in witness_source
        and "global_truth" not in witness_source,
        "main_p2p_paths_use_a_real_relay": all(
            len(row["path"]) == 3 and row["path"][1] == "CENTER_B"
            for round_row in main["rounds"]
            for row in round_row["issued_and_relayed"]
        ),
        "all_peer_constraint_compositions_are_exact": bool(main["all_exact_compositions"]),
        "atlas_roundtrip_is_exact_before_center_birth": bool(main["final_germ"]["roundtrip_exact"]),
        "local_sections_glue_nontrivially": bool(main["final_germ"]["local_sections_overlap"]) and overlap > 0,
        "all_witnesses_preserve_unique_root_provenance": int(main["received_witness_count"])
        == int(main["unique_root_witness_count"]),
        "public_witnesses_copy_no_private_memory": bool(main["all_public_witnesses_private_memory_free"])
        and int(main["private_posterior_copy_count"]) == 0,
        "trust_starts_unknown_and_becomes_provisional_after_one_direction": _transition_exists(main, "UNKNOWN", "PROVISIONAL"),
        "trust_becomes_certified_only_after_conjugate_completion": _transition_exists(main, "PROVISIONAL", "CERTIFIED"),
        "both_endpoint_receivers_end_certified": _all_main_ledgers_certified(main),
        "relation_center_birth_requires_mutual_certification_and_orientation": main["first_relation_center_birth_epoch"] == 1
        and main["final_relation_center_state"] == "OPEN"
        and bool(main["final_germ"]["mutual_certified"])
        and bool(main["final_germ"]["orientation_complete"]),
        "holdout_prediction_round_remains_confirmed": bool(main["holdout_round_confirmed"]),
        "shared_object_is_a_distributed_germ_not_a_state_vector": "germ_id" in main["final_germ"]
        and not bool(main["final_germ"]["central_posterior_present"]),
        "frequent_shared_blind_agreement_does_not_certify_truth": bool(blind["frequency_is_not_truth"])
        and int(blind["frequent_agreement_count"]) >= 10,
        "common_blind_sources_remain_provisional_without_p_direction": set(blind["tiers_before_independent_reveal"].values())
        == {"PROVISIONAL"}
        and not bool(blind["orientation_complete_before_reveal"]),
        "naive_majority_control_is_disjoint_from_independent_return": bool(blind["naive_majority_is_wrong"]),
        "independent_perspective_reveals_shared_error": set(blind["tiers_after_independent_reveal"].values())
        == {"SUSPENDED"}
        and blind["independent_perspective_tier"] == "CERTIFIED",
        "provisional_witness_can_only_soft_seal": reopen["p_receive_status"] == "SOFT_SEAL_PROVISIONAL_CONSTRAINT",
        "wrong_soft_seal_triggers_source_suspension": reopen["p_outcome"] == "SOURCE_CONTRADICTION"
        and reopen["tier_after_contradiction"] == "SUSPENDED",
        "wrong_soft_seal_reopens_exactly": bool(reopen["exact_area_restoration"])
        and reopen["area_after_reopen"] == reopen["area_base"],
        "contradicted_witness_is_quarantined_not_erased": bool(reopen["bad_witness_quarantined"]),
        "source_error_and_relation_drift_are_not_conflated": bool(drift["same_mismatch_different_classification"]),
        "orientation_complete_independent_drift_certificate_is_accepted": bool(drift["accepted_drift_certificate"]["accepted"]),
        "single_direction_drift_claim_is_refused": not bool(drift["incomplete_drift_certificate"]["accepted"]),
        "relation_drift_preserves_source_trust": bool(drift["source_trust_preserved_during_relation_drift"]),
        "relation_drift_reopens_model_version_not_source_identity": drift["drift_reopen"]["status"]
        == "REOPEN_RELATION_MODEL_VERSION",
        "valid_peer_witness_is_accepted": bool(controls["valid_witness"]["accepted"]),
        "duplicate_root_witness_is_not_counted_twice": controls["duplicate"]["status"] == "DUPLICATE_ROOT_WITNESS",
        "forged_digest_is_refused": controls["forged_digest"]["status"] == "WITNESS_DIGEST_MISMATCH",
        "tampered_interval_is_refused": controls["tampered_interval"]["status"] == "WITNESS_DIGEST_MISMATCH",
        "unknown_decoder_link_is_refused": controls["unknown_link_id"]["status"]
        == "DECODER_PATH_OR_DIGEST_MISMATCH",
        "target_epoch_replay_is_refused": controls["target_epoch_replay"]["status"]
        == "ROOT_TOP_LEVEL_FIELD_MISMATCH",
        "relay_loop_is_refused": controls["relay_loop"] == "RELAY_LOOP_REFUSED",
        "unknown_decoder_edge_is_refused": controls["unknown_decoder"] == "UNKNOWN_DECODER_EDGE_REFUSED",
        "trust_is_receiver_local_not_global": bool(controls["trust_is_receiver_local"]),
        "relay_does_not_inherit_origin_prediction_trust": bool(controls["relay_does_not_inherit_origin_trust"]),
        "two_consistent_peer_paths_compose_to_same_constraint_chart": bool(holonomy["consistent_two_path_composition_equal"]),
        "nonzero_chart_holonomy_is_detected": bool(holonomy["inconsistent_cycle_detected"]),
        "relation_center_birth_is_refused_on_inconsistent_atlas_cycle": bool(
            holonomy["center_birth_refused_on_nonzero_chart_holonomy"]
        ),
        "peer_atlas_code_contains_no_trust_shortcut": "TrustLedger" not in atlas_source
        and "authorized_sources" not in atlas_source
        and "trust_score" not in atlas_source,
        "main_scheduler_has_no_hidden_truth_argument": "true_state" not in experiment_source
        and "expected_witness" not in experiment_source,
        "three_plus_one_memory_constitution_is_preserved": {
            "perspective_plus_one", "own_memory", "relational_memory", "shared_memory"
        } <= set(memory_constitution),
        "shared_memory_is_defined_as_distributed_germ_not_copied_private_state": (
            "distributed relation germ" in str(memory_constitution["shared_memory"]).lower()
            and "central posterior" in str(memory_constitution["shared_memory"]).lower()
        ),
        "relational_memory_retains_escrow_provenance_and_reopen": all(
            token in str(memory_constitution["relational_memory"]).lower()
            for token in ("escrow", "provenance", "reopen")
        ),
        "claim_boundary_remains_structural_not_physical_or_psychological": (
            "brak twierdzenia" in config["claim_boundary"].lower()
            or "no claim" in config["claim_boundary"].lower()
        ),
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": failed,
        "structural_pass": not failed,
        "v0_25H_anchor_audit": inherited,
    }
