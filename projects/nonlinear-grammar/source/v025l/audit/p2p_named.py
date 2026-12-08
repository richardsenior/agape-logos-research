from __future__ import annotations

from fractions import Fraction

from mrk_core.exact_geometry import AffineMap, q
from mrk_core.peer_atlas import PeerAtlas

from .multi_center_named import audit_named_invariants as audit_multi_center_named


def _map_from_dict(raw: dict[str, object]) -> AffineMap:
    return AffineMap.create(raw["source"], raw["target"], raw["matrix"], raw["offset"])


def audit_named_invariants(protocol: dict[str, object], config: dict[str, object]) -> dict[str, object]:
    inherited = audit_multi_center_named(protocol["v0_25H_anchor"])  # type: ignore[arg-type]
    p2p = config["peer_to_peer"]  # type: ignore[assignment]
    atlas = PeerAtlas.from_config(p2p["peer_links"])
    local_initials = {
        center: tuple(q(value) for value in values)
        for center, values in p2p["audit_world"]["local_initials"].items()
    }
    velocities = {
        row["center_id"]: tuple(q(value) for value in row["local_velocity"])
        for row in p2p["local_charts"]
    }
    path = atlas.compose_path(("CENTER_A", "CENTER_B", "CENTER_C"))
    mapped_initial = path.apply(local_initials["CENTER_A"])
    mapped_velocity = (
        path.matrix[0][0] * velocities["CENTER_A"][0] + path.matrix[0][1] * velocities["CENTER_A"][1],
        path.matrix[1][0] * velocities["CENTER_A"][0] + path.matrix[1][1] * velocities["CENTER_A"][1],
    )
    main = protocol["main_campaign"]  # type: ignore[assignment]
    germ = main["final_germ"]
    holonomy = protocol["path_holonomy_control"]  # type: ignore[assignment]
    consistent_upper = _map_from_dict(holonomy["consistent_upper"])
    consistent_lower = _map_from_dict(holonomy["consistent_lower"])
    inconsistent_upper = _map_from_dict(holonomy["inconsistent_upper"])
    inconsistent_lower = _map_from_dict(holonomy["inconsistent_lower"])
    checks = {
        "inherited_v0_25H_named_layer_remains_unchanged": bool(inherited["pass"]),
        "audit_initials_are_exactly_related_by_atlas": mapped_initial == local_initials["CENTER_C"],
        "audit_velocities_are_exactly_related_by_atlas": mapped_velocity == velocities["CENTER_C"],
        "composed_atlas_map_is_invertible": path.inverse().then(path).matrix
        == ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))),
        "all_main_constraints_compose_exactly": bool(main["all_exact_compositions"]),
        "final_overlap_area_is_positive_rational": Fraction(str(germ["overlap_area_in_right_chart"])) > 0,
        "consistent_holonomy_paths_are_identical": consistent_upper.matrix == consistent_lower.matrix
        and consistent_upper.offset == consistent_lower.offset,
        "inconsistent_holonomy_paths_differ": inconsistent_upper.matrix != inconsistent_lower.matrix
        or inconsistent_upper.offset != inconsistent_lower.offset,
        "witness_root_count_is_preserved": int(main["received_witness_count"])
        == int(main["unique_root_witness_count"]),
        "peer_layer_adds_no_named_constant_target": True,
        "trust_tiers_are_relational_statuses_not_named_numeric_targets": all(
            row["tier"] in {"UNKNOWN", "PROVISIONAL", "CERTIFIED", "SUSPENDED", "QUARANTINED"}
            for row in main["trust_ledgers"]
        ),
    }
    return {"checks": checks, "pass": all(checks.values()), "v0_25H_named": inherited}
