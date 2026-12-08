"""Negative and invariance controls for the v0.9 gate."""
from __future__ import annotations

from dataclasses import replace

from relational_kernel.canonical import fingerprint
from relational_kernel.decision import Decision

from .actions import split_action_fibers
from .atlas import recover_partial_atlas
from .chart import learn_observer_chart
from .kinematics import segment_streams
from .model import ControlResult, LearnedModel, StateQuotient, TraceSample, TraceStream, TransitionRecord, WorldBundle
from .quotient import recover_state_quotient


def _translate_stream(stream: TraceStream, offset: tuple[int, int]) -> TraceStream:
    return TraceStream(
        source_id=stream.source_id,
        samples=tuple(
            replace(
                sample,
                motor=(sample.motor[0] + offset[0], sample.motor[1] + offset[1]),
            )
            for sample in stream.samples
        ),
    )


def run_controls(
    model: LearnedModel,
    training_records: tuple[TransitionRecord, ...],
    world: WorldBundle,
) -> tuple[ControlResult, ...]:
    controls: list[ControlResult] = []

    controls.append(
        ControlResult(
            control_id="NO_SHARED_MOTOR_REST_POINT",
            status=(
                Decision.PASS
                if not model.segmentation.common_rest_point_found
                and model.segmentation.unique_zero_positions == model.segmentation.zero_cell_count
                else Decision.BLOCK
            ),
            observed={
                "episode_count": model.segmentation.zero_cell_count,
                "unique_local_zero_positions": model.segmentation.unique_zero_positions,
                "common_rest_point_found": model.segmentation.common_rest_point_found,
            },
            reason="EACH_RELATION_IS_REFERENCED_TO_ITS_OWN_TRANSVERSE_ENERGY_CURRENT_REVERSAL",
        )
    )

    translated = segment_streams(tuple(_translate_stream(stream, (1234567, -7654321)) for stream in world.train_streams))
    original_signatures = tuple(sorted({episode.signature for episode in model.segmentation.episodes}))
    translated_signatures = tuple(sorted({episode.signature for episode in translated.episodes}))
    controls.append(
        ControlResult(
            control_id="GLOBAL_MOTOR_TRANSLATION_IS_GAUGE",
            status=(
                Decision.PASS
                if translated.status is Decision.PASS
                and translated_signatures == original_signatures
                and translated.unique_zero_positions == model.segmentation.unique_zero_positions
                else Decision.BLOCK
            ),
            observed={
                "original_signatures": original_signatures,
                "translated_signatures": translated_signatures,
                "local_zero_positions_changed": (
                    {item.zero_cell.anchor_position for item in translated.episodes}
                    != {item.zero_cell.anchor_position for item in model.segmentation.episodes}
                ),
            },
            reason="ABSOLUTE_MOTOR_POSITION_CHANGES_BUT_LOCAL_CURVATURE_AND_ENERGY_BALANCE_DO_NOT",
        )
    )

    no_repeat = recover_state_quotient(training_records, (), ())
    controls.append(
        ControlResult(
            control_id="REMOVE_LOOP_INTERIOR_SAME_STATE_WITNESS",
            status=Decision.ROUTE if no_repeat.status is Decision.ROUTE else Decision.BLOCK,
            observed={"quotient_status": no_repeat.status.value},
            reason="WITHOUT_A_RELATION_INTERNAL_RETURN_THE_NUISANCE_FIBER_CANNOT_BE_IDENTIFIED",
        )
    )

    additive = learn_observer_chart(model.quotient, model.atlas, max_order=1)
    controls.append(
        ControlResult(
            control_id="FORCE_ADDITIVE_OBSERVER",
            status=Decision.ROUTE if additive.status is Decision.ROUTE else Decision.BLOCK,
            observed={"chart_status": additive.status.value, "selected_order": additive.interaction_order},
            reason="PAIRWISE_CONTEXT_CURVATURE_IS_REQUIRED_TO_PREDICT_THE_MISSING_CELLS",
        )
    )

    view0 = tuple(center[0] for _, center in model.chart.predicted_centers)
    view1 = tuple(center[1] for _, center in model.chart.predicted_centers)
    controls.append(
        ControlResult(
            control_id="ONE_OBSERVER_VIEW",
            status=(
                Decision.ROUTE
                if len(set(view0)) < len(view0) and len(set(view1)) < len(view1)
                else Decision.BLOCK
            ),
            observed={
                "full_state_count": len(view0),
                "view0_distinct": len(set(view0)),
                "view1_distinct": len(set(view1)),
            },
            reason="ONE_PROJECTION_DOES_NOT_SEPARATE_THE_FULL_RELATIONAL_ATLAS",
        )
    )

    controls.append(
        ControlResult(
            control_id="FORCE_ONE_UNSPLIT_RELATION_FIBER",
            status=Decision.BLOCK if len(model.split.split_periods) > 1 else Decision.PASS,
            observed={
                "coarse_parent": model.split.split_parent_id,
                "predictive_returns": model.split.split_periods,
            },
            reason="ONE_GEOMETRIC_TRACE_CLASS_HAS_TWO_INCOMPATIBLE_PREDICTIVE_RETURNS",
        )
    )

    reversed_split = split_action_fibers(tuple(reversed(training_records)), model.quotient)
    reversed_atlas = recover_partial_atlas(reversed_split, model.quotient)
    controls.append(
        ControlResult(
            control_id="RECORD_ORDER_GAUGE",
            status=(
                Decision.PASS
                if fingerprint(reversed_split) == fingerprint(model.split)
                and fingerprint(reversed_atlas) == fingerprint(model.atlas)
                else Decision.BLOCK
            ),
            observed={
                "split_fingerprint": fingerprint(model.split),
                "reversed_split_fingerprint": fingerprint(reversed_split),
                "atlas_fingerprint": fingerprint(model.atlas),
                "reversed_atlas_fingerprint": fingerprint(reversed_atlas),
            },
            reason="INGEST_ORDER_DOES_NOT_CHANGE_THE_RELATIONAL_MODEL_BUT_REMAINS_IN_PROVENANCE",
        )
    )

    known_signatures = {item.signature for item in model.split.coarse_actions}
    reversed_signatures = {tuple(-value for value in reversed(signature)) for signature in known_signatures}
    controls.append(
        ControlResult(
            control_id="TIME_REVERSAL_PRESERVES_NEITHER_ORIENTATION_NOR_ACTION_TOKEN",
            status=Decision.PASS if known_signatures.isdisjoint(reversed_signatures) else Decision.BLOCK,
            observed={
                "known_signatures": tuple(sorted(known_signatures)),
                "reversed_signatures": tuple(sorted(reversed_signatures)),
            },
            reason="THE_SIGNED_CURVATURE_WORD_RETAINS_MOTOR_ORIENTATION",
        )
    )

    # Inject one exact third-order interaction into one observed center.  The
    # frozen chart hierarchy must refuse to absorb it after the fact.
    coordinate_by_cluster = dict(model.atlas.coordinates)
    selected_cluster = next(
        cluster_id
        for cluster_id, coordinate in model.atlas.coordinates
        if all(value != 0 for value in coordinate)
    )
    changed_clusters = tuple(
        replace(
            cluster,
            center_views=(
                tuple(
                    value + (1 if index == 0 else 0)
                    for index, value in enumerate(cluster.center_views[0])
                ),
                cluster.center_views[1],
            ),
        ) if cluster.cluster_id == selected_cluster else cluster
        for cluster in model.quotient.clusters
    )
    higher_order_quotient = replace(model.quotient, clusters=changed_clusters)
    higher_order = learn_observer_chart(higher_order_quotient, model.atlas, max_order=2)
    controls.append(
        ControlResult(
            control_id="UNLICENSED_HIGHER_ORDER_OBSERVER",
            status=Decision.ROUTE if higher_order.status is Decision.ROUTE else Decision.BLOCK,
            observed={
                "perturbed_cluster": selected_cluster,
                "perturbed_coordinate": coordinate_by_cluster[selected_cluster],
                "chart_status": higher_order.status.value,
            },
            reason="THE_MODEL_MUST_ROUTE_INSTEAD_OF_ADDING_A_NEW_INTERACTION_ORDER_AFTER_UNBLIND",
        )
    )

    controls.append(
        ControlResult(
            control_id="PARTIAL_MAP_REMAINS_PARTIAL_BEFORE_CHART_COMPLETION",
            status=(
                Decision.PASS
                if model.atlas.observed_state_count < model.atlas.full_state_count
                and len(model.atlas.missing_coordinates) > 0
                else Decision.BLOCK
            ),
            observed={
                "observed_states": model.atlas.observed_state_count,
                "full_states": model.atlas.full_state_count,
                "missing_states": len(model.atlas.missing_coordinates),
            },
            reason="THE_GATE_DOES_NOT_HIDE_FULL_MAP_COVERAGE_INSIDE_TRAINING",
        )
    )

    zero_fields = set(model.segmentation.episodes[0].zero_cell.__dataclass_fields__)
    controls.append(
        ControlResult(
            control_id="RH_TARGET_NOT_EMBEDDED_IN_LOCAL_ZERO_DEFINITION",
            status=(
                Decision.PASS
                if not {"P_lock", "zeta", "xi", "critical_line", "riemann_hypothesis"}.intersection(zero_fields)
                else Decision.BLOCK
            ),
            observed={"local_zero_fields": tuple(sorted(zero_fields))},
            reason="THE_ZERO_CELL_IS_DEFINED_ONLY_BY_VISIBLE_LOCAL_MOTOR_ENERGY_CURRENT_AND_FRAME_DATA",
        )
    )
    return tuple(controls)


__all__ = ["run_controls"]
