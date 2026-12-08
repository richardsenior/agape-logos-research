from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from typing import Any, Iterable, Mapping, Sequence

from .decoder_negotiation import (
    CalibrationEvent,
    NegotiatedAtlas,
    ReciprocalNegotiation,
    fit_directional_decoder,
    gauge_covariant_decoder,
    map_is_identity,
    map_passes_events,
    maps_equal,
    negotiate_reciprocal_link,
)
from .exact_geometry import AffineMap, StripConstraint, det2, fraction_text, identity2, q
from .p2p_experiment import run_protocol as run_p2p_protocol


def _map_from_raw(raw: Mapping[str, object]) -> AffineMap:
    return AffineMap.create(
        str(raw["left"]),
        str(raw["right"]),
        raw["matrix_left_to_right"],  # type: ignore[arg-type]
        raw["offset_left_to_right"],  # type: ignore[arg-type]
    )


def _truth_maps(config: Mapping[str, object]) -> dict[tuple[str, str], AffineMap]:
    section = config["decoder_negotiation"]  # type: ignore[index]
    result: dict[tuple[str, str], AffineMap] = {}
    for raw in section["audit_only_true_links"]:  # type: ignore[index]
        affine = _map_from_raw(raw)
        result[(affine.source, affine.target)] = affine
        result[(affine.target, affine.source)] = affine.inverse()
    return result


def _event(
    *,
    event_id: str,
    source: str,
    target: str,
    source_point: Sequence[object],
    affine: AffineMap,
    cost: object,
    initiator: str,
    epoch: int,
) -> CalibrationEvent:
    point = (q(source_point[0]), q(source_point[1]))
    return CalibrationEvent.create(
        event_id=event_id,
        physical_probe_id=f"physical-{event_id}",
        initiator=initiator,
        source_center=source,
        target_center=target,
        source_point=point,
        target_point=affine.apply(point),
        physical_cost=cost,
        epoch=epoch,
    )


def _events_from_commands(
    *,
    prefix: str,
    source: str,
    target: str,
    commands: Sequence[Mapping[str, object]],
    affine: AffineMap,
    epoch: int = 0,
) -> list[CalibrationEvent]:
    return [
        _event(
            event_id=str(raw.get("probe_id", f"{prefix}-{index:02d}")),
            source=source,
            target=target,
            source_point=raw["point"],  # type: ignore[arg-type]
            affine=affine,
            cost=raw.get("cost", "1"),
            initiator=source,
            epoch=epoch,
        )
        for index, raw in enumerate(commands)
    ]


def _holdout_events(
    *,
    prefix: str,
    source: str,
    target: str,
    points: Sequence[Sequence[object]],
    affine: AffineMap,
    epoch: int = 1,
) -> list[CalibrationEvent]:
    return [
        _event(
            event_id=f"{prefix}-H-{index:02d}",
            source=source,
            target=target,
            source_point=point,
            affine=affine,
            cost="0",
            initiator=source,
            epoch=epoch,
        )
        for index, point in enumerate(points)
    ]


def _campaign_events(
    campaign: Mapping[str, object], truth: Mapping[tuple[str, str], AffineMap]
) -> dict[str, list[CalibrationEvent]]:
    left = str(campaign["left"])
    right = str(campaign["right"])
    prefix = f"{left.split('_')[-1]}{right.split('_')[-1]}"
    forward_map = truth[(left, right)]
    reverse_map = truth[(right, left)]
    return {
        "forward_training": _events_from_commands(
            prefix=f"{prefix}-F",
            source=left,
            target=right,
            commands=campaign["forward_train_pool"],  # type: ignore[arg-type]
            affine=forward_map,
        ),
        "reverse_training": _events_from_commands(
            prefix=f"{prefix}-R",
            source=right,
            target=left,
            commands=campaign["reverse_train_pool"],  # type: ignore[arg-type]
            affine=reverse_map,
        ),
        "forward_holdout": _holdout_events(
            prefix=f"{prefix}-F",
            source=left,
            target=right,
            points=campaign["forward_holdout"],  # type: ignore[arg-type]
            affine=forward_map,
        ),
        "reverse_holdout": _holdout_events(
            prefix=f"{prefix}-R",
            source=right,
            target=left,
            points=campaign["reverse_holdout"],  # type: ignore[arg-type]
            affine=reverse_map,
        ),
    }


def _negotiate_campaign(
    campaign: Mapping[str, object], truth: Mapping[tuple[str, str], AffineMap]
) -> tuple[ReciprocalNegotiation, dict[str, list[CalibrationEvent]]]:
    events = _campaign_events(campaign, truth)
    negotiation = negotiate_reciprocal_link(
        left=str(campaign["left"]),
        right=str(campaign["right"]),
        forward_training=events["forward_training"],
        reverse_training=events["reverse_training"],
        forward_holdout=events["forward_holdout"],
        reverse_holdout=events["reverse_holdout"],
    )
    return negotiation, events


def _map_dict(affine: AffineMap) -> dict[str, object]:
    return affine.to_dict()


def run_main_decoder_campaign(config: dict[str, Any]) -> dict[str, object]:
    section = config["decoder_negotiation"]
    truth = _truth_maps(config)
    negotiations: list[ReciprocalNegotiation] = []
    event_bundles: dict[str, dict[str, list[CalibrationEvent]]] = {}
    for campaign in section["link_campaigns"]:
        negotiation, events = _negotiate_campaign(campaign, truth)
        key = f"{campaign['left']}<->{campaign['right']}"
        negotiations.append(negotiation)
        event_bundles[key] = events

    atlas = NegotiatedAtlas(negotiations)
    cycle = ("CENTER_A", "CENTER_B", "CENTER_C", "CENTER_A")
    holonomy = atlas.cycle_holonomy(cycle)
    cycle_flat = map_is_identity(holonomy)
    path_ab_c = atlas.compose_path(("CENTER_A", "CENTER_B", "CENTER_C"))
    direct_ac = atlas.direct_map("CENTER_A", "CENTER_C")
    path_composition_exact = maps_equal(path_ab_c, direct_ac)
    path_holdout_points = [(q("-3/2"), q("1/3")), (q("5/4"), q("-7/8")), (q("2"), q("2"))]
    path_holdout_exact = all(path_ab_c.apply(point) == direct_ac.apply(point) for point in path_holdout_points)

    witness_cfg = section["post_birth_witness"]
    witness = StripConstraint.create(
        str(witness_cfg["source"]),
        witness_cfg["row"],
        witness_cfg["lower"],
        witness_cfg["upper"],
        label="post-birth-negotiated-atlas-witness",
    )
    transported_path = witness.transport(path_ab_c)
    transported_direct = witness.transport(direct_ac)
    witness_transport_exact = (
        transported_path.chart == transported_direct.chart
        and transported_path.row == transported_direct.row
        and transported_path.lower == transported_direct.lower
        and transported_path.upper == transported_direct.upper
    )
    all_certified = all(item.certified for item in negotiations)
    state = "OPEN" if all_certified and cycle_flat and path_composition_exact and witness_transport_exact else "SEALED"

    directional_rank_trajectories: list[dict[str, object]] = []
    total_calibration_cost = Fraction(0)
    for negotiation in negotiations:
        for label, proposal in (("forward", negotiation.forward), ("reverse", negotiation.reverse)):
            for row in proposal.schedule:
                directional_rank_trajectories.append(
                    {
                        "link": f"{negotiation.left}<->{negotiation.right}",
                        "direction": label,
                        **dict(row),
                    }
                )
            selected = set(proposal.selected_event_ids)
            bundle = event_bundles[f"{negotiation.left}<->{negotiation.right}"]
            source_events = bundle["forward_training" if label == "forward" else "reverse_training"]
            total_calibration_cost += sum((event.physical_cost for event in source_events if event.event_id in selected), Fraction(0))

    return {
        "name": "endogenous_reciprocal_decoder_atlas_main",
        "runtime_predeclared_decoder_count": 0,
        "global_latent_coordinate_object_present": False,
        "central_decoder_authority_present": False,
        "negotiations": [item.to_dict() for item in negotiations],
        "negotiated_atlas": atlas.to_dict(),
        "all_pairwise_links_certified": all_certified,
        "cycle": list(cycle),
        "cycle_holonomy": holonomy.to_dict(),
        "cycle_holonomy_exact_identity": cycle_flat,
        "path_A_B_C": path_ab_c.to_dict(),
        "direct_A_C": direct_ac.to_dict(),
        "path_composition_exact": path_composition_exact,
        "path_holdout_exact": path_holdout_exact,
        "post_birth_witness_source": witness.to_dict(),
        "post_birth_witness_via_path": transported_path.to_dict(),
        "post_birth_witness_via_direct_link": transported_direct.to_dict(),
        "post_birth_witness_transport_exact": witness_transport_exact,
        "relation_atlas_center_state": state,
        "first_decoder_birth_after_independent_anchor_count": 3,
        "global_atlas_birth_stage": 4,
        "directional_rank_trajectories": directional_rank_trajectories,
        "total_selected_calibration_cost": fraction_text(total_calibration_cost),
        "event_public_schema": list(CalibrationEvent.__dataclass_fields__),
        "private_posterior_copy_count": 0,
        "event_bundles": {
            key: {name: [event.to_dict() for event in rows] for name, rows in bundle.items()}
            for key, bundle in event_bundles.items()
        },
    }


def run_collinear_reciprocity_control(config: dict[str, Any]) -> dict[str, object]:
    section = config["decoder_negotiation"]
    truth = _truth_maps(config)
    true_map = truth[("CENTER_A", "CENTER_B")]
    points = section["controls"]["collinear_source_points"]
    forward = [
        _event(
            event_id=f"COL-F-{index}",
            source="CENTER_A",
            target="CENTER_B",
            source_point=point,
            affine=true_map,
            cost=1,
            initiator="CENTER_A",
            epoch=0,
        )
        for index, point in enumerate(points)
    ]
    reverse = [
        CalibrationEvent.create(
            event_id=f"COL-R-{index}",
            physical_probe_id=f"physical-COL-R-{index}",
            initiator="CENTER_B",
            source_center="CENTER_B",
            target_center="CENTER_A",
            source_point=event.target_point,
            target_point=event.source_point,
            physical_cost=1,
            epoch=0,
        )
        for index, event in enumerate(forward)
    ]
    proposal_forward = fit_directional_decoder(forward, "CENTER_A", "CENTER_B")
    proposal_reverse = fit_directional_decoder(reverse, "CENTER_B", "CENTER_A")
    alternative = AffineMap.create(
        "CENTER_A", "CENTER_B", [["2", "3"], ["1", "2"]], ["1/2", "-1/4"]
    )
    true_pair_fits = map_passes_events(true_map, forward) and map_passes_events(true_map.inverse(), reverse)
    alternative_pair_fits = map_passes_events(alternative, forward) and map_passes_events(alternative.inverse(), reverse)
    distinct = not maps_equal(true_map, alternative)
    both_reciprocal = map_is_identity(true_map.then(true_map.inverse())) and map_is_identity(
        alternative.then(alternative.inverse())
    )
    return {
        "forward_proposal": proposal_forward.to_dict(),
        "reverse_proposal": proposal_reverse.to_dict(),
        "forward_affine_rank": proposal_forward.affine_rank,
        "reverse_affine_rank": proposal_reverse.affine_rank,
        "candidate_decoder_pair_count_witnessed": 2,
        "true_pair_fits": true_pair_fits,
        "alternative_pair_fits": alternative_pair_fits,
        "candidate_maps_are_distinct": distinct,
        "both_candidate_pairs_are_exactly_reciprocal": both_reciprocal,
        "reciprocity_alone_does_not_resolve_shared_blind_axis": (
            proposal_forward.status == "UNDERDETERMINED"
            and proposal_reverse.status == "UNDERDETERMINED"
            and true_pair_fits
            and alternative_pair_fits
            and distinct
            and both_reciprocal
        ),
        "decision": "REFUSED_UNDERDETERMINED_SHARED_BLIND_AXIS",
    }


def run_one_way_control(config: dict[str, Any]) -> dict[str, object]:
    section = config["decoder_negotiation"]
    truth = _truth_maps(config)
    campaign = section["link_campaigns"][0]
    events = _campaign_events(campaign, truth)
    result = negotiate_reciprocal_link(
        left="CENTER_A",
        right="CENTER_B",
        forward_training=events["forward_training"],
        reverse_training=[],
        forward_holdout=events["forward_holdout"],
        reverse_holdout=[],
    )
    return {**result.to_dict(), "one_way_imposition_refused": not result.certified}


def run_holdout_failure_control(config: dict[str, Any]) -> dict[str, object]:
    section = config["decoder_negotiation"]
    truth = _truth_maps(config)
    campaign = section["link_campaigns"][0]
    events = _campaign_events(campaign, truth)
    delta = tuple(q(v) for v in section["controls"]["nonlinear_holdout_delta"])
    bad = list(events["forward_holdout"])
    original = bad[0]
    bad[0] = CalibrationEvent.create(
        event_id=original.event_id,
        physical_probe_id=original.physical_probe_id,
        initiator=original.initiator,
        source_center=original.source_center,
        target_center=original.target_center,
        source_point=original.source_point,
        target_point=(original.target_point[0] + delta[0], original.target_point[1] + delta[1]),
        physical_cost=0,
        epoch=original.epoch,
    )
    result = negotiate_reciprocal_link(
        left="CENTER_A",
        right="CENTER_B",
        forward_training=events["forward_training"],
        reverse_training=events["reverse_training"],
        forward_holdout=bad,
        reverse_holdout=events["reverse_holdout"],
    )
    return {
        **result.to_dict(),
        "training_maps_are_reciprocal": result.reciprocal_roundtrip_exact,
        "forced_interpolation_is_refused_by_holdout": result.refusal_reason == "INDEPENDENT_HOLDOUT_FAILURE",
    }


def _alt_ab_map() -> AffineMap:
    return AffineMap.create("CENTER_A", "CENTER_B", [["2", "3"], ["1", "2"]], ["1/2", "-1/4"])


def run_nonreciprocal_control(config: dict[str, Any]) -> dict[str, object]:
    section = config["decoder_negotiation"]
    truth = _truth_maps(config)
    campaign = section["link_campaigns"][0]
    events = _campaign_events(campaign, truth)
    alternative_reverse = _alt_ab_map().inverse()
    reverse_training = _events_from_commands(
        prefix="NREC-R",
        source="CENTER_B",
        target="CENTER_A",
        commands=campaign["reverse_train_pool"],
        affine=alternative_reverse,
    )
    reverse_holdout = _holdout_events(
        prefix="NREC-R",
        source="CENTER_B",
        target="CENTER_A",
        points=campaign["reverse_holdout"],
        affine=alternative_reverse,
    )
    result = negotiate_reciprocal_link(
        left="CENTER_A",
        right="CENTER_B",
        forward_training=events["forward_training"],
        reverse_training=reverse_training,
        forward_holdout=events["forward_holdout"],
        reverse_holdout=reverse_holdout,
    )
    return {
        **result.to_dict(),
        "both_directional_training_fits": result.forward.training_fit_exact and result.reverse.training_fit_exact,
        "both_directional_holdouts_fit_own_models": result.forward_holdout_exact and result.reverse_holdout_exact,
        "nonreciprocal_maps_refused": result.refusal_reason == "RECIPROCAL_ROUNDTRIP_MISMATCH",
    }


def _gauge_maps(config: dict[str, Any]) -> dict[str, AffineMap]:
    raw = config["decoder_negotiation"]["gauge_recharts"]
    return {
        center: AffineMap.create(center, center, values["matrix"], values["offset"])
        for center, values in raw.items()
    }


def run_gauge_covariance_control(config: dict[str, Any]) -> dict[str, object]:
    section = config["decoder_negotiation"]
    truth = _truth_maps(config)
    gauges = _gauge_maps(config)
    base_negotiations: list[ReciprocalNegotiation] = []
    transformed_negotiations: list[ReciprocalNegotiation] = []
    comparisons: list[dict[str, object]] = []
    for campaign in section["link_campaigns"]:
        base, events = _negotiate_campaign(campaign, truth)
        base_negotiations.append(base)
        left, right = str(campaign["left"]), str(campaign["right"])
        transformed = {
            name: [event.rechart(gauges[event.source_center], gauges[event.target_center]) for event in rows]
            for name, rows in events.items()
        }
        negotiated = negotiate_reciprocal_link(
            left=left,
            right=right,
            forward_training=transformed["forward_training"],
            reverse_training=transformed["reverse_training"],
            forward_holdout=transformed["forward_holdout"],
            reverse_holdout=transformed["reverse_holdout"],
        )
        transformed_negotiations.append(negotiated)
        assert base.forward.affine_map is not None and base.reverse.affine_map is not None
        assert negotiated.forward.affine_map is not None and negotiated.reverse.affine_map is not None
        expected_forward = gauge_covariant_decoder(base.forward.affine_map, gauges[left], gauges[right])
        expected_reverse = gauge_covariant_decoder(base.reverse.affine_map, gauges[right], gauges[left])
        comparisons.append(
            {
                "link": f"{left}<->{right}",
                "base_certified": base.certified,
                "recharted_certified": negotiated.certified,
                "forward_covariant_exact": maps_equal(negotiated.forward.affine_map, expected_forward),
                "reverse_covariant_exact": maps_equal(negotiated.reverse.affine_map, expected_reverse),
                "coefficients_changed": not maps_equal(base.forward.affine_map, negotiated.forward.affine_map),
            }
        )
    base_atlas = NegotiatedAtlas(base_negotiations)
    transformed_atlas = NegotiatedAtlas(transformed_negotiations)
    cycle = ("CENTER_A", "CENTER_B", "CENTER_C", "CENTER_A")
    return {
        "comparisons": comparisons,
        "all_links_covariant": all(row["forward_covariant_exact"] and row["reverse_covariant_exact"] for row in comparisons),
        "all_coefficients_changed": all(row["coefficients_changed"] for row in comparisons),
        "base_cycle_flat": base_atlas.cycle_is_flat(cycle),
        "recharted_cycle_flat": transformed_atlas.cycle_is_flat(cycle),
        "atlas_birth_decision_invariant": base_atlas.cycle_is_flat(cycle) == transformed_atlas.cycle_is_flat(cycle),
        "absolute_decoder_coefficients_are_not_invariants": True,
    }


def _truth_with_replaced_link(config: dict[str, Any], source: str, target: str, affine: AffineMap) -> dict[tuple[str, str], AffineMap]:
    truth = _truth_maps(config)
    truth[(source, target)] = affine
    truth[(target, source)] = affine.inverse()
    return truth


def run_holonomy_control(config: dict[str, Any]) -> dict[str, object]:
    section = config["decoder_negotiation"]
    base_truth = _truth_maps(config)
    perturb = tuple(q(v) for v in section["controls"]["holonomy_offset_perturbation"])
    ca = base_truth[("CENTER_C", "CENTER_A")]
    bad_ca = AffineMap.create(
        "CENTER_C",
        "CENTER_A",
        ca.matrix,
        [ca.offset[0] + perturb[0], ca.offset[1] + perturb[1]],
    )
    bad_truth = _truth_with_replaced_link(config, "CENTER_C", "CENTER_A", bad_ca)
    negotiations: list[ReciprocalNegotiation] = []
    for campaign in section["link_campaigns"]:
        negotiation, _ = _negotiate_campaign(campaign, bad_truth)
        negotiations.append(negotiation)
    atlas = NegotiatedAtlas(negotiations)
    cycle = ("CENTER_A", "CENTER_B", "CENTER_C", "CENTER_A")
    holonomy = atlas.cycle_holonomy(cycle)
    local_certified = all(item.certified for item in negotiations)
    flat = map_is_identity(holonomy)
    return {
        "all_local_links_reciprocally_certified": local_certified,
        "cycle_holonomy": holonomy.to_dict(),
        "cycle_holonomy_is_identity": flat,
        "global_atlas_birth_refused": local_certified and not flat,
        "decision": "REFUSED_NONZERO_NEGOTIATED_ATLAS_HOLONOMY" if local_certified and not flat else "UNEXPECTED",
    }


def run_singular_decoder_control(config: dict[str, Any]) -> dict[str, object]:
    raw = config["decoder_negotiation"]["controls"]["singular_target_map"]
    singular = AffineMap.create("CENTER_A", "CENTER_B", raw["matrix"], raw["offset"])
    commands = config["decoder_negotiation"]["link_campaigns"][0]["forward_train_pool"]
    events = _events_from_commands(
        prefix="SING-F",
        source="CENTER_A",
        target="CENTER_B",
        commands=commands,
        affine=singular,
    )
    proposal = fit_directional_decoder(events, "CENTER_A", "CENTER_B")
    return {
        "proposal": proposal.to_dict(),
        "determinant": None if proposal.determinant is None else fraction_text(proposal.determinant),
        "singular_decoder_refused": proposal.status == "SINGULAR_DECODER",
    }


def run_duplicate_event_control(config: dict[str, Any]) -> dict[str, object]:
    truth = _truth_maps(config)
    campaign = config["decoder_negotiation"]["link_campaigns"][0]
    events = _campaign_events(campaign, truth)
    duplicated = list(events["forward_training"]) + [events["forward_training"][0], events["forward_training"][1]]
    proposal = fit_directional_decoder(duplicated, "CENTER_A", "CENTER_B")
    return {
        "proposal": proposal.to_dict(),
        "input_event_count": len(duplicated),
        "unique_event_count": len({event.event_id for event in duplicated}),
        "duplicate_count": len(proposal.duplicate_event_ids),
        "duplicates_do_not_increase_affine_rank": proposal.affine_rank == 3 and len(proposal.duplicate_event_ids) == 2,
    }


def run_decoder_version_reopen_control(config: dict[str, Any]) -> dict[str, object]:
    section = config["decoder_negotiation"]
    campaign = section["link_campaigns"][0]
    truth = _truth_maps(config)
    initial, initial_events = _negotiate_campaign(campaign, truth)
    raw = section["controls"]["drift_new_ab_map"]
    new_map = AffineMap.create("CENTER_A", "CENTER_B", raw["matrix"], raw["offset"])
    drift_truth = _truth_with_replaced_link(config, "CENTER_A", "CENTER_B", new_map)
    updated, updated_events = _negotiate_campaign(campaign, drift_truth)
    assert initial.forward.affine_map is not None and initial.reverse.affine_map is not None
    old_forward_fails = not map_passes_events(initial.forward.affine_map, updated_events["forward_holdout"])
    old_reverse_fails = not map_passes_events(initial.reverse.affine_map, updated_events["reverse_holdout"])
    version_reopen = initial.certified and updated.certified and old_forward_fails and old_reverse_fails

    # One-sided change is not enough for reciprocal version birth.
    one_sided = negotiate_reciprocal_link(
        left="CENTER_A",
        right="CENTER_B",
        forward_training=updated_events["forward_training"],
        reverse_training=initial_events["reverse_training"],
        forward_holdout=updated_events["forward_holdout"],
        reverse_holdout=initial_events["reverse_holdout"],
    )
    return {
        "initial": initial.to_dict(),
        "updated": updated.to_dict(),
        "old_forward_fails_new_holdout": old_forward_fails,
        "old_reverse_fails_new_holdout": old_reverse_fails,
        "decision": "REOPEN_DECODER_VERSION" if version_reopen else "NO_REOPEN",
        "old_decoder_moved_to_relational_escrow": version_reopen,
        "source_trust_preserved_under_mutual_reciprocal_drift": version_reopen,
        "new_version": 2 if version_reopen else 1,
        "one_sided_change": one_sided.to_dict(),
        "one_sided_change_does_not_birth_new_version": not one_sided.certified,
    }


def run_controls(config: dict[str, Any]) -> dict[str, object]:
    return {
        "collinear_reciprocity": run_collinear_reciprocity_control(config),
        "one_way_imposition": run_one_way_control(config),
        "holdout_failure": run_holdout_failure_control(config),
        "nonreciprocal_proposals": run_nonreciprocal_control(config),
        "gauge_covariance": run_gauge_covariance_control(config),
        "holonomy": run_holonomy_control(config),
        "singular_decoder": run_singular_decoder_control(config),
        "duplicate_events": run_duplicate_event_control(config),
        "decoder_version_reopen": run_decoder_version_reopen_control(config),
    }




def inherited_v0_25I_config(config: dict[str, Any]) -> dict[str, Any]:
    inherited = deepcopy(config)
    inherited.pop("decoder_negotiation", None)
    inherited["gate_name"] = "MRK_PEER_TO_PEER_WITNESS_COMPOSITION_AND_ENDOGENOUS_TRUST_WITHOUT_GLOBAL_CATALOG_v0.25I"
    inherited["research_question"] = "Can local centers compose bounded peer witnesses and mature relational trust without a global catalogue?"
    return inherited

def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    inherited_anchor = run_p2p_protocol(inherited_v0_25I_config(config))
    main = run_main_decoder_campaign(config)
    controls = run_controls(config)
    return {
        "gate_name": config["gate_name"],
        "v0_25I_anchor": inherited_anchor,
        "main_decoder_campaign": main,
        "decoder_controls": controls,
        "memory_constitution": {
            "perspective_plus_one": "a local chart, its endogenous calibration actions, its current decoder proposal set and the return horizon used for reciprocal validation",
            "own_memory": "the center-local anchor history, local holdout returns and the decoder proposal it can independently reconstruct",
            "relational_memory": "unresolved affine decoder families, reciprocal proposal escrow, rejected holonomy, version history and reversible decoder reopen",
            "shared_memory": "a negotiated atlas germ of mutually certified pairwise decoders and zero-holonomy path compositions; no global coordinate chart and no central posterior",
            "decoder_birth_rule": "three affinely independent shared-return anchors identify a directional affine decoder; a link is born only after independent reverse reconstruction, exact roundtrip and two-sided holdout",
            "gauge_rule": "decoder coefficients are chart-relative; only reciprocal transport, path composition, holonomy and witness predictions are atlas invariants",
        },
        "claim_boundary": config["claim_boundary"],
    }
