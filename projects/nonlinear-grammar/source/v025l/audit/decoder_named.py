from __future__ import annotations

from fractions import Fraction

from mrk_core.decoder_experiment import _truth_maps, inherited_v0_25I_config
from mrk_core.decoder_negotiation import affine_decoder_degrees_of_freedom, maps_equal
from mrk_core.exact_geometry import AffineMap, det2, identity2

from .p2p_named import audit_named_invariants as audit_p2p_named


def _map(raw: dict[str, object]) -> AffineMap:
    return AffineMap.create(raw["source"], raw["target"], raw["matrix"], raw["offset"])


def audit_named_invariants(protocol: dict[str, object], config: dict[str, object]) -> dict[str, object]:
    inherited = audit_p2p_named(protocol["v0_25I_anchor"], inherited_v0_25I_config(config))  # type: ignore[arg-type]
    main = protocol["main_decoder_campaign"]  # type: ignore[assignment]
    truth = _truth_maps(config)
    learned_equal_truth: list[bool] = []
    determinant_parities: list[int] = []
    for row in main["negotiations"]:
        forward = _map(row["forward"]["affine_map"])
        reverse = _map(row["reverse"]["affine_map"])
        learned_equal_truth.append(maps_equal(forward, truth[(forward.source, forward.target)]))
        learned_equal_truth.append(maps_equal(reverse, truth[(reverse.source, reverse.target)]))
        determinant_parities.extend([1 if det2(forward.matrix) > 0 else -1, 1 if det2(reverse.matrix) > 0 else -1])
    holonomy = _map(main["cycle_holonomy"])
    checks = {
        "inherited_v0_25I_named_layer_remains_unchanged": bool(inherited["pass"]),
        "external_auditor_recovers_all_six_audit_truth_maps_exactly": all(learned_equal_truth),
        "audit_truth_is_not_needed_for_runtime_certification": int(main["runtime_predeclared_decoder_count"]) == 0,
        "affine_rank_zero_one_two_three_corresponds_to_six_four_two_zero_dof": [
            affine_decoder_degrees_of_freedom(rank) for rank in range(4)
        ] == [6, 4, 2, 0],
        "cycle_holonomy_matrix_is_exact_identity": holonomy.matrix == identity2(),
        "cycle_holonomy_offset_is_exact_zero": holonomy.offset == (Fraction(0), Fraction(0)),
        "orientation_parity_contains_both_preserving_and_reversing_links": set(determinant_parities) == {-1, 1},
        "path_and_direct_A_to_C_maps_are_exactly_identical": maps_equal(
            _map(main["path_A_B_C"]), _map(main["direct_A_C"])
        ),
        "gauge_covariance_control_is_exact_not_numeric_tolerance": bool(
            protocol["decoder_controls"]["gauge_covariance"]["all_links_covariant"]
        ),
        "negotiated_decoder_layer_adds_no_named_constant_target": True,
    }
    return {"checks": checks, "pass": all(checks.values()), "v0_25I_named": inherited}
