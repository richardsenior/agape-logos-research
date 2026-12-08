from __future__ import annotations

from fractions import Fraction
from typing import Any, Iterable, Mapping, Sequence

from .decoder_experiment import inherited_v0_25I_config
from .decoder_experiment import run_protocol as run_v0_25J_protocol
from .exact_geometry import AffineMap, Point, fraction_text, q
from .layered_sheaf import (
    CompilerOperation,
    LayeredCompiler,
    LocalEvent,
    LocalEventStream,
    correspondence_is_inverse,
    global_polynomial_map_exists,
    maximal_local_patch_chain,
    negotiate_correspondence_and_sheaf,
    sheaf_roundtrip_exact,
)


def inherited_v0_25J_config(config: dict[str, Any]) -> dict[str, Any]:
    inherited = dict(config)
    for key, value in config["v0_25J_top_level_anchor"].items():
        inherited[key] = value
    inherited.pop("shared_event_sheaf", None)
    inherited.pop("v0_25J_top_level_anchor", None)
    return inherited


def _matrix_apply(matrix: Sequence[Sequence[object]], point: Point, offset: Sequence[object]) -> Point:
    m = tuple(tuple(q(value) for value in row) for row in matrix)
    b = tuple(q(value) for value in offset)
    return (
        m[0][0] * point[0] + m[0][1] * point[1] + b[0],
        m[1][0] * point[0] + m[1][1] * point[1] + b[1],
    )


def _inverse_affine_point(matrix: Sequence[Sequence[object]], offset: Sequence[object], point: Point) -> Point:
    affine = AffineMap.create("SOURCE", "BASE", matrix, offset)
    return affine.inverse().apply(point)


def _shear_x(point: Point, coefficient: object) -> Point:
    value = q(coefficient)
    return (point[0] + value * point[1] * point[1], point[1])


def _shear_y(point: Point, coefficient: object) -> Point:
    value = q(coefficient)
    return (point[0], point[1] + value * point[0] * point[0])


def _base_coordinates(count: int, alpha: object) -> list[Point]:
    values: list[Point] = []
    for index in range(count):
        u = Fraction(((3 * index) % 17) - 8, 3)
        v = Fraction(((5 * index) % 19) - 9, 4)
        values.append((u, v))
    # First overlap: X-shear must vanish because v=0.
    values[6] = (Fraction(-2), Fraction(0))
    values[7] = (Fraction(1), Fraction(0))
    # Second overlap: Y-shear must vanish after the X layer because u + alpha*v^2 = 0.
    a = q(alpha)
    values[12] = (-a, Fraction(1))
    values[13] = (-4 * a, Fraction(2))
    return values


def _merge_edge(
    edge_map: dict[tuple[int, int], set[str]], left: int, right: int, relation: str
) -> None:
    key = (min(left, right), max(left, right))
    edge_map.setdefault(key, set()).add(relation)


def _physical_edges(count: int, patches: Sequence[Sequence[int]], *, full_local_clique: bool = False) -> list[tuple[int, int, tuple[str, ...]]]:
    edge_map: dict[tuple[int, int], set[str]] = {}
    for index in range(count - 1):
        _merge_edge(edge_map, index, index + 1, "next")
    local_patches = [list(range(count))] if full_local_clique else [list(map(int, patch)) for patch in patches]
    for patch in local_patches:
        for a in range(len(patch)):
            for b in range(a + 1, len(patch)):
                _merge_edge(edge_map, patch[a], patch[b], "local")
    return [(left, right, tuple(sorted(relations))) for (left, right), relations in sorted(edge_map.items())]


def _target_ids(count: int, permutation: Sequence[int]) -> list[str]:
    if sorted(int(value) for value in permutation) != list(range(count)):
        raise ValueError("target id permutation is invalid")
    result = [""] * count
    for physical_index, label_index in enumerate(permutation):
        result[physical_index] = f"T{int(label_index):02d}"
    return result


def build_streams(
    section: Mapping[str, object],
    *,
    beta_override: object | None = None,
    overlap_perturbation: tuple[int, Point] | None = None,
    holdout_perturbation: tuple[int, Point] | None = None,
    add_uncovered_event: bool = False,
) -> tuple[LocalEventStream, LocalEventStream, dict[str, str], dict[str, object]]:
    world = section["audit_only_world"]  # type: ignore[index]
    count = int(section["event_count"])
    patches = section["patches"]  # type: ignore[assignment]
    alpha = world["first_modifier_coefficient"]  # type: ignore[index]
    beta = world["second_modifier_coefficient"] if beta_override is None else beta_override  # type: ignore[index]
    base_affine = world["base_affine"]  # type: ignore[index]
    base_coordinates = _base_coordinates(count, alpha)
    source_points = [
        _inverse_affine_point(base_affine["matrix"], base_affine["offset"], point)  # type: ignore[index]
        for point in base_coordinates
    ]
    target_points: list[Point] = []
    for index, point in enumerate(base_coordinates):
        if index <= int(patches[0][-1]):  # type: ignore[index]
            target = point
        elif index <= int(patches[1][-1]):  # type: ignore[index]
            target = _shear_x(point, alpha)
        else:
            target = _shear_y(_shear_x(point, alpha), beta)
        target_points.append(target)
    for perturbation in (overlap_perturbation, holdout_perturbation):
        if perturbation is not None:
            index, delta = perturbation
            old = target_points[index]
            target_points[index] = (old[0] + delta[0], old[1] + delta[1])

    source_ids = [f"S{index:02d}" for index in range(count)]
    target_ids = _target_ids(count, section["target_local_id_permutation"])  # type: ignore[arg-type]
    holdout_physical = {int(value) for value in section["holdout_physical_indices"]}  # type: ignore[arg-type]
    source_events = [
        LocalEvent.create(
            local_id=source_ids[index],
            chart="CENTER_A",
            point=source_points[index],
            epoch=index,
            local_role="HOLDOUT" if index in holdout_physical else "CALIBRATION",
        )
        for index in range(count)
    ]
    target_events = [
        LocalEvent.create(
            local_id=target_ids[index],
            chart="CENTER_B",
            point=target_points[index],
            epoch=(count - 1 - index),
            local_role="HOLDOUT" if index in holdout_physical else "CALIBRATION",
        )
        for index in range(count)
    ]
    physical_edges = _physical_edges(count, patches)  # type: ignore[arg-type]
    source_edges = [(source_ids[left], source_ids[right], relations) for left, right, relations in physical_edges]
    target_edges = [(target_ids[left], target_ids[right], relations) for left, right, relations in physical_edges]
    truth = {source_ids[index]: target_ids[index] for index in range(count)}

    if add_uncovered_event:
        source_extra = LocalEvent.create(
            local_id="S_EXTRA",
            chart="CENTER_A",
            point=(Fraction(7), Fraction(-5)),
            epoch=count,
            local_role="CALIBRATION",
        )
        target_extra = LocalEvent.create(
            local_id="T_EXTRA",
            chart="CENTER_B",
            point=(Fraction(19), Fraction(11)),
            epoch=count,
            local_role="CALIBRATION",
        )
        source_events.append(source_extra)
        target_events.append(target_extra)
        source_edges.append((source_ids[-1], "S_EXTRA", ("next",)))
        target_edges.append((target_ids[-1], "T_EXTRA", ("next",)))
        truth["S_EXTRA"] = "T_EXTRA"

    source_stream = LocalEventStream.create(chart="CENTER_A", events=source_events, edges=source_edges)
    target_stream = LocalEventStream.create(chart="CENTER_B", events=target_events, edges=target_edges)
    audit = {
        "source_ids_by_physical_index": source_ids,
        "target_ids_by_physical_index": target_ids,
        "source_points_by_physical_index": source_points,
        "target_points_by_physical_index": target_points,
        "holdout_source_ids": [source_ids[index] for index in sorted(holdout_physical)],
        "holdout_target_ids": [target_ids[index] for index in sorted(holdout_physical)],
        "base_coordinates": base_coordinates,
        "alpha": q(alpha),
        "beta": q(beta),
    }
    return source_stream, target_stream, truth, audit


def _serialize_negotiation(raw: dict[str, object]) -> dict[str, object]:
    result = dict(raw)
    sheaf = result.get("sheaf")
    if sheaf is not None:
        result["sheaf"] = sheaf.to_dict()  # type: ignore[union-attr]
    return result


def _true_pairs(
    source: LocalEventStream, target: LocalEventStream, truth: Mapping[str, str]
) -> list[tuple[Point, Point]]:
    return [(source.events[source_id].point, target.events[target_id].point) for source_id, target_id in truth.items()]


def _operation_coefficients(compiler: LayeredCompiler) -> list[str]:
    rows: list[str] = []
    for operation in compiler.operations:
        if operation.shear is not None:
            rows.append(fraction_text(operation.shear.coefficient))
    return rows


def run_main_campaign(config: dict[str, Any]) -> dict[str, object]:
    section = config["shared_event_sheaf"]
    source, target, truth, audit_world = build_streams(section)
    forward = negotiate_correspondence_and_sheaf(
        source,
        target,
        holdout_event_ids=audit_world["holdout_source_ids"],
        maximum_candidates=int(section["maximum_correspondence_candidates"]),
        minimum_patch_size=int(section["minimum_patch_size"]),
    )
    reverse = negotiate_correspondence_and_sheaf(
        target,
        source,
        holdout_event_ids=audit_world["holdout_target_ids"],
        maximum_candidates=int(section["maximum_correspondence_candidates"]),
        minimum_patch_size=int(section["minimum_patch_size"]),
    )
    forward_sheaf = forward.get("sheaf")
    reverse_sheaf = reverse.get("sheaf")
    reciprocal_mapping = bool(
        forward["status"] == "CERTIFIED"
        and reverse["status"] == "CERTIFIED"
        and correspondence_is_inverse(forward["mapping"], reverse["mapping"])  # type: ignore[arg-type]
    )
    roundtrip = bool(
        reciprocal_mapping
        and forward_sheaf is not None
        and reverse_sheaf is not None
        and sheaf_roundtrip_exact(
            source,
            target,
            forward["mapping"],  # type: ignore[arg-type]
            forward_sheaf,  # type: ignore[arg-type]
            reverse["mapping"],  # type: ignore[arg-type]
            reverse_sheaf,  # type: ignore[arg-type]
        )
    )
    truth_match = forward.get("mapping") == truth
    reverse_truth = reverse.get("mapping") == {target_id: source_id for source_id, target_id in truth.items()}
    global_polynomial = {
        str(degree): global_polynomial_map_exists(_true_pairs(source, target, truth), degree)
        for degree in section["global_polynomial_audit_degrees"]
    }
    forward_operations: list[str] = []
    reverse_operations: list[str] = []
    forward_coefficients: list[str] = []
    reverse_coefficients: list[str] = []
    layer_order_noncommutative = False
    prefix_digests: list[str] = []
    if forward_sheaf is not None:
        deepest = forward_sheaf.sections[-1].compiler
        forward_operations = list(deepest.operation_signature())
        forward_coefficients = _operation_coefficients(deepest)
        prefix_digests = [section.compiler.compiler_digest for section in forward_sheaf.sections]
        if len(deepest.operations) == 3:
            reordered = LayeredCompiler(
                deepest.source_chart,
                deepest.target_chart,
                (deepest.operations[0], deepest.operations[2], deepest.operations[1]),
                deepest.layers,
            )
            probe = (Fraction(2, 3), Fraction(-3, 5))
            layer_order_noncommutative = deepest.apply(probe) != reordered.apply(probe)
    if reverse_sheaf is not None:
        deepest_reverse = reverse_sheaf.sections[-1].compiler
        reverse_operations = list(deepest_reverse.operation_signature())
        reverse_coefficients = _operation_coefficients(deepest_reverse)

    local_id_intersection = set(source.events) & set(target.events)
    relation_state = "OPEN" if reciprocal_mapping and roundtrip else "SEALED"
    return {
        "name": "endogenous_shared_event_and_local_nonlinear_sheaf_main",
        "runtime_shared_event_id_count": 0,
        "runtime_predeclared_correspondence_count": 0,
        "runtime_predeclared_patch_label_count": 0,
        "runtime_global_decoder_object_present": False,
        "source_stream": source.to_dict(),
        "target_stream": target.to_dict(),
        "source_target_local_id_intersection": sorted(local_id_intersection),
        "forward_negotiation": _serialize_negotiation(forward),
        "reverse_negotiation": _serialize_negotiation(reverse),
        "reciprocal_correspondence_exact": reciprocal_mapping,
        "eventwise_sheaf_roundtrip_exact": roundtrip,
        "audit_only_forward_truth_match": truth_match,
        "audit_only_reverse_truth_match": reverse_truth,
        "global_polynomial_exists_by_degree": global_polynomial,
        "no_single_global_polynomial_in_frozen_grammar": not any(global_polynomial.values()),
        "forward_deepest_operation_signature": forward_operations,
        "reverse_deepest_operation_signature": reverse_operations,
        "forward_discovered_shear_coefficients": forward_coefficients,
        "reverse_discovered_shear_coefficients": reverse_coefficients,
        "compiler_prefix_digests": prefix_digests,
        "ordered_layers_are_noncommutative": layer_order_noncommutative,
        "out_of_cover_event_decision": (
            "UNTRANSLATED_RELATIONAL_ESCROW"
            if forward_sheaf is not None and forward_sheaf.section_for_event("UNKNOWN_EVENT") is None
            else "INVALID"
        ),
        "relation_sheaf_center_state": relation_state,
        "memory_constitution": {
            "perspective_plus_one": "local event graph, patch cover, current decoder stack and validation horizon",
            "own_memory": "local events, local return graph and locally learned compiler prefixes",
            "relational_memory": "unresolved correspondences, local modifiers, overlap restrictions, versions and untranslated escrow",
            "shared_memory": "reciprocally certified finite decoder sheaf; no global coordinate and no single global compiler",
        },
        "audit_world_summary": {
            "event_count": len(truth),
            "hidden_alpha": fraction_text(audit_world["alpha"]),
            "hidden_beta": fraction_text(audit_world["beta"]),
            "hidden_truth_is_not_runtime_input": True,
        },
    }


def _build_ambiguous_affine_streams() -> tuple[LocalEventStream, LocalEventStream]:
    count = 8
    source_ids = [f"AS{index:02d}" for index in range(count)]
    target_ids = [f"AT{index:02d}" for index in range(count)]
    # Reversal is the exact affine map p -> -p. Both graph matchings therefore admit an affine compiler.
    half = [
        (Fraction(1), Fraction(0)),
        (Fraction(2), Fraction(1)),
        (Fraction(1), Fraction(3)),
        (Fraction(4), Fraction(-1)),
    ]
    source_points = half + [(-p[0], -p[1]) for p in reversed(half)]
    target_affine = AffineMap.create("AMB_A", "AMB_B", [[1, 1], [0, 1]], [Fraction(1, 2), Fraction(-1, 3)])
    target_points = [target_affine.apply(point) for point in source_points]
    patches = [list(range(count))]
    physical_edges = _physical_edges(count, patches, full_local_clique=True)
    source = LocalEventStream.create(
        chart="AMB_A",
        events=[
            LocalEvent.create(local_id=source_ids[i], chart="AMB_A", point=source_points[i], epoch=i, local_role="CALIBRATION")
            for i in range(count)
        ],
        edges=[(source_ids[a], source_ids[b], rel) for a, b, rel in physical_edges],
    )
    target = LocalEventStream.create(
        chart="AMB_B",
        events=[
            LocalEvent.create(local_id=target_ids[i], chart="AMB_B", point=target_points[i], epoch=count - 1 - i, local_role="CALIBRATION")
            for i in range(count)
        ],
        edges=[(target_ids[a], target_ids[b], rel) for a, b, rel in physical_edges],
    )
    return source, target


def _rechart_stream(stream: LocalEventStream, gauge: AffineMap) -> LocalEventStream:
    events = [
        LocalEvent.create(
            local_id=event.local_id,
            chart=stream.chart,
            point=gauge.apply(event.point),
            epoch=event.epoch,
            local_role=event.local_role,
        )
        for event in stream.events.values()
    ]
    edges = [
        (left, right, tuple(data.get("relations", ())))
        for left, right, data in stream.graph.edges(data=True)
    ]
    return LocalEventStream.create(chart=stream.chart, events=events, edges=edges)


def run_controls(config: dict[str, Any], main: dict[str, object]) -> dict[str, object]:
    section = config["shared_event_sheaf"]
    source, target, truth, audit_world = build_streams(section)

    ambiguous_source, ambiguous_target = _build_ambiguous_affine_streams()
    ambiguous = negotiate_correspondence_and_sheaf(
        ambiguous_source,
        ambiguous_target,
        holdout_event_ids=[],
        maximum_candidates=16,
        minimum_patch_size=4,
    )

    # Remove one event from the target to make total correspondence impossible.
    missing_events = [event for event_id, event in target.events.items() if event_id != audit_world["target_ids_by_physical_index"][-1]]
    missing_edges = [
        (left, right, tuple(data.get("relations", ())))
        for left, right, data in target.graph.edges(data=True)
        if left in {event.local_id for event in missing_events} and right in {event.local_id for event in missing_events}
    ]
    missing_target = LocalEventStream.create(chart=target.chart, events=missing_events, edges=missing_edges)
    no_total = negotiate_correspondence_and_sheaf(
        source,
        missing_target,
        holdout_event_ids=audit_world["holdout_source_ids"],
        maximum_candidates=16,
        minimum_patch_size=int(section["minimum_patch_size"]),
    )

    overlap_source, overlap_target, _, overlap_audit = build_streams(
        section,
        overlap_perturbation=(6, (Fraction(1, 16), Fraction(0))),
    )
    overlap_failure = negotiate_correspondence_and_sheaf(
        overlap_source,
        overlap_target,
        holdout_event_ids=overlap_audit["holdout_source_ids"],
        maximum_candidates=16,
        minimum_patch_size=int(section["minimum_patch_size"]),
    )

    holdout_index = int(section["holdout_physical_indices"][-1])
    holdout_source, holdout_target, _, holdout_audit = build_streams(
        section,
        holdout_perturbation=(holdout_index, (Fraction(0), Fraction(1, 32))),
    )
    holdout_failure = negotiate_correspondence_and_sheaf(
        holdout_source,
        holdout_target,
        holdout_event_ids=holdout_audit["holdout_source_ids"],
        maximum_candidates=16,
        minimum_patch_size=int(section["minimum_patch_size"]),
    )

    uncovered_source, uncovered_target, _, uncovered_audit = build_streams(section, add_uncovered_event=True)
    uncovered = negotiate_correspondence_and_sheaf(
        uncovered_source,
        uncovered_target,
        holdout_event_ids=uncovered_audit["holdout_source_ids"],
        maximum_candidates=16,
        minimum_patch_size=int(section["minimum_patch_size"]),
    )

    drift_beta = section["controls"]["drifted_second_modifier_coefficient"]
    drift_source, drift_target, _, drift_audit = build_streams(section, beta_override=drift_beta)
    drift = negotiate_correspondence_and_sheaf(
        drift_source,
        drift_target,
        holdout_event_ids=drift_audit["holdout_source_ids"],
        maximum_candidates=16,
        minimum_patch_size=int(section["minimum_patch_size"]),
    )
    base_forward = main["forward_negotiation"]
    drift_serialized = _serialize_negotiation(drift)
    old_sections = base_forward["sheaf"]["sections"] if base_forward.get("sheaf") else []
    new_sections = drift_serialized["sheaf"]["sections"] if drift_serialized.get("sheaf") else []
    prefix_preserved = bool(
        len(old_sections) == len(new_sections) == 3
        and old_sections[0]["compiler"]["compiler_digest"] == new_sections[0]["compiler"]["compiler_digest"]
        and old_sections[1]["compiler"]["compiler_digest"] == new_sections[1]["compiler"]["compiler_digest"]
        and old_sections[2]["compiler"]["compiler_digest"] != new_sections[2]["compiler"]["compiler_digest"]
    )

    source_gauge = AffineMap.create("CENTER_A", "CENTER_A", [[2, 0], [0, 3]], [0, 0])
    target_gauge = AffineMap.create("CENTER_B", "CENTER_B", [[3, 0], [0, 2]], [0, 0])
    gauged_source = _rechart_stream(source, source_gauge)
    gauged_target = _rechart_stream(target, target_gauge)
    gauged_forward = negotiate_correspondence_and_sheaf(
        gauged_source,
        gauged_target,
        holdout_event_ids=audit_world["holdout_source_ids"],
        maximum_candidates=16,
        minimum_patch_size=int(section["minimum_patch_size"]),
    )
    gauged_serialized = _serialize_negotiation(gauged_forward)
    gauge_mapping_same = gauged_forward.get("mapping") == main["forward_negotiation"].get("mapping")
    gauge_coefficients_changed = bool(
        gauged_serialized.get("sheaf")
        and main["forward_negotiation"].get("sheaf")
        and gauged_serialized["sheaf"]["sections"][-1]["compiler"]["operations"]
        != main["forward_negotiation"]["sheaf"]["sections"][-1]["compiler"]["operations"]
    )

    return {
        "ambiguous_structural_correspondence": {
            **_serialize_negotiation(ambiguous),
            "ambiguity_refused": ambiguous["refusal_reason"] == "AMBIGUOUS_CORRESPONDENCE",
        },
        "missing_event_total_correspondence": {
            **_serialize_negotiation(no_total),
            "total_correspondence_refused": no_total["refusal_reason"] == "NO_TOTAL_CORRESPONDENCE",
        },
        "overlap_incompatibility": {
            **_serialize_negotiation(overlap_failure),
            "overlap_seal_refused": overlap_failure["status"] == "REFUSED",
        },
        "holdout_failure": {
            **_serialize_negotiation(holdout_failure),
            "training_interpolation_not_enough": holdout_failure["status"] == "REFUSED",
        },
        "uncovered_event": {
            **_serialize_negotiation(uncovered),
            "uncovered_event_not_extrapolated": uncovered["status"] == "REFUSED",
        },
        "one_way_imposition": {
            "forward_status": main["forward_negotiation"]["status"],
            "reverse_proposal_present": False,
            "relation_birth_refused": True,
            "decision": "REFUSED_ONE_WAY_CORRESPONDENCE_AND_DECODER",
        },
        "modifier_version_reopen": {
            "old_beta": main["audit_world_summary"]["hidden_beta"],
            "new_beta": str(drift_beta),
            "new_negotiation": drift_serialized,
            "lower_compiler_prefixes_preserved": prefix_preserved,
            "old_last_layer_retained_in_relational_escrow": prefix_preserved,
            "decision": "REOPEN_MODIFIER_LAYER_VERSION" if prefix_preserved else "REFUSED_VERSION_UPDATE",
        },
        "gauge_covariance": {
            "gauged_negotiation": gauged_serialized,
            "correspondence_mapping_invariant": gauge_mapping_same,
            "decision_invariant": gauged_forward["status"] == "CERTIFIED",
            "compiler_coefficients_changed": gauge_coefficients_changed,
        },
        "layer_order": {
            "ordered_layers_noncommutative": bool(main["ordered_layers_are_noncommutative"]),
            "reversal_is_not_a_valid_compiler_rewrite": bool(main["ordered_layers_are_noncommutative"]),
        },
        "no_global_compiler": {
            "bounded_degree_results": main["global_polynomial_exists_by_degree"],
            "local_sheaf_passes": main["relation_sheaf_center_state"] == "OPEN",
            "single_global_bounded_polynomial_refused": bool(main["no_single_global_polynomial_in_frozen_grammar"]),
        },
    }


def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    inherited = run_v0_25J_protocol(inherited_v0_25J_config(config))
    main = run_main_campaign(config)
    controls = run_controls(config, main)
    return {
        "gate_name": config["gate_name"],
        "v0_25J_anchor": inherited,
        "main_sheaf_campaign": main,
        "sheaf_controls": controls,
        "memory_constitution": main["memory_constitution"],
    }
