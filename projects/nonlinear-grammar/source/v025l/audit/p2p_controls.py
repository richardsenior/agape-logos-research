from __future__ import annotations

from .multi_center_controls import run_controls as run_multi_center_controls


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    inherited = run_multi_center_controls(protocol["v0_25H_anchor"])  # type: ignore[arg-type]
    blind = protocol["common_blindness_control"]  # type: ignore[assignment]
    reopen = protocol["reversible_soft_seal_control"]  # type: ignore[assignment]
    drift = protocol["drift_vs_source_error_control"]  # type: ignore[assignment]
    integrity = protocol["integrity_and_path_controls"]  # type: ignore[assignment]
    holonomy = protocol["path_holonomy_control"]  # type: ignore[assignment]
    main = protocol["main_campaign"]  # type: ignore[assignment]
    checks = {
        "inherited_v0_25H_controls_pass": bool(inherited["pass"]),
        "frequency_control_refuses_false_consensus": bool(blind["frequency_is_not_truth"]),
        "soft_seal_control_reopens_exactly": bool(reopen["exact_area_restoration"]),
        "source_error_and_relation_drift_are_not_conflated": bool(drift["same_mismatch_different_classification"]),
        "integrity_mutation_controls_all_refuse": all(
            not bool(integrity[name]["accepted"])
            for name in ("duplicate", "forged_digest", "tampered_interval", "unknown_link_id", "target_epoch_replay")
        ),
        "relay_and_decoder_path_controls_refuse": integrity["relay_loop"] == "RELAY_LOOP_REFUSED"
        and integrity["unknown_decoder"] == "UNKNOWN_DECODER_EDGE_REFUSED",
        "chart_holonomy_control_refuses_false_gluing": bool(holonomy["center_birth_refused_on_nonzero_chart_holonomy"]),
        "no_global_or_central_catalog_control": not bool(main["global_catalog_object_present"])
        and not bool(main["central_posterior_object_present"]),
        "no_private_posterior_copy_control": int(main["private_posterior_copy_count"]) == 0,
        "relay_transport_does_not_create_prediction_trust": bool(integrity["relay_does_not_inherit_origin_trust"]),
    }
    return {"checks": checks, "pass": all(checks.values()), "v0_25H_controls": inherited}
