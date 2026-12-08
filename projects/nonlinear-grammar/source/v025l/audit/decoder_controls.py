from __future__ import annotations

from .p2p_controls import run_controls as run_p2p_controls


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    inherited = run_p2p_controls(protocol["v0_25I_anchor"])  # type: ignore[arg-type]
    controls = protocol["decoder_controls"]  # type: ignore[assignment]
    main = protocol["main_decoder_campaign"]  # type: ignore[assignment]
    checks = {
        "inherited_v0_25I_controls_pass": bool(inherited["pass"]),
        "main_atlas_birth_uses_only_negotiated_links": int(main["runtime_predeclared_decoder_count"]) == 0
        and bool(main["all_pairwise_links_certified"]),
        "collinear_shared_blind_axis_is_refused": bool(
            controls["collinear_reciprocity"]["reciprocity_alone_does_not_resolve_shared_blind_axis"]
        ),
        "one_way_imposition_is_refused": bool(controls["one_way_imposition"]["one_way_imposition_refused"]),
        "holdout_failure_is_refused": bool(
            controls["holdout_failure"]["forced_interpolation_is_refused_by_holdout"]
        ),
        "nonreciprocal_proposals_are_refused": bool(
            controls["nonreciprocal_proposals"]["nonreciprocal_maps_refused"]
        ),
        "gauge_rechart_preserves_decision": bool(controls["gauge_covariance"]["atlas_birth_decision_invariant"]),
        "nonzero_cycle_holonomy_refuses_global_birth": bool(controls["holonomy"]["global_atlas_birth_refused"]),
        "singular_decoder_is_refused": bool(controls["singular_decoder"]["singular_decoder_refused"]),
        "duplicate_roots_do_not_buy_rank": bool(controls["duplicate_events"]["duplicates_do_not_increase_affine_rank"]),
        "mutual_drift_reopens_decoder_version": controls["decoder_version_reopen"]["decision"]
        == "REOPEN_DECODER_VERSION",
        "one_sided_drift_does_not_rewrite_atlas": bool(
            controls["decoder_version_reopen"]["one_sided_change_does_not_birth_new_version"]
        ),
    }
    return {"checks": checks, "pass": all(checks.values()), "v0_25I_controls": inherited}
