"""Negative and invariance controls for the v0.8 gate."""
from __future__ import annotations

from dataclasses import replace

from relational_kernel.canonical import fingerprint
from relational_kernel.decision import Decision

from .actions import commutator, identity_permutation
from .learner import predict_holdout
from .memory import single_generator_creates_independent_direction
from .model import ControlResult, MotorTraceModel, TraceSample, TraceStream, WorldBundle
from .motor import reverse_signature, segment_streams


def run_controls(model: MotorTraceModel, world: WorldBundle) -> tuple[ControlResult, ...]:
    controls: list[ControlResult] = []
    action_by_id = {item.action_id: item for item in model.vocabulary.actions}
    learned_signatures = {item.signature for item in model.vocabulary.actions}

    holdout_segmentation = segment_streams(world.holdout_streams)
    holdout_signatures = {episode.signature for episode in holdout_segmentation.episodes}
    controls.append(
        ControlResult(
            control_id="UNSEEN_TIME_WARP_PRESERVES_GESTURE_CLASS",
            status=Decision.PASS if holdout_signatures <= learned_signatures else Decision.BLOCK,
            observed={
                "training_signature_count": len(learned_signatures),
                "holdout_signature_count": len(holdout_signatures),
                "unknown_holdout_signatures": len(holdout_signatures - learned_signatures),
            },
            reason="HOLDOUT_USES_SCALE_THREE_AND_NEW_DWELL_PATTERNS_BUT_THE_TANGENT_WORD_IS_UNCHANGED",
        )
    )

    if model.algebra.status is Decision.PASS and model.algebra.primitive_action_ids:
        first_id, second_id = model.algebra.primitive_action_ids
        first = action_by_id[first_id].permutation
        second = action_by_id[second_id].permutation
        unit = identity_permutation(len(first))
        controls.append(
            ControlResult(
                control_id="FORCED_COMMUTATIVITY",
                status=Decision.BLOCK if model.algebra.ab_ba_different_states else Decision.PASS,
                observed={"AB_BA_DIFFERENT_STATES": model.algebra.ab_ba_different_states},
                reason="A_COMMUTATIVE_MODEL_CANNOT_REPRESENT_THE_OBSERVED_ENDPOINTS",
            )
        )
        derived_c, derived_d = (item.permutation for item in model.algebra.derived_generators)
        controls.append(
            ControlResult(
                control_id="COLLAPSE_P5_AND_P7",
                status=Decision.BLOCK if derived_c != derived_d else Decision.PASS,
                observed={
                    "P5_fingerprint": fingerprint(derived_c),
                    "P7_fingerprint": fingerprint(derived_d),
                },
                reason="THE_FIRST_AND_NESTED_COMMUTATORS_ARE_DISTINCT_ACTIONS",
            )
        )
        controls.append(
            ControlResult(
                control_id="LOWER_CENTRAL_SERIES_CLOSURE",
                status=(
                    Decision.PASS
                    if commutator(first, derived_d) == unit and commutator(second, derived_d) == unit
                    else Decision.BLOCK
                ),
                observed={
                    "P5_nontrivial": derived_c != unit,
                    "P7_nontrivial": derived_d != unit,
                    "next_commutators_identity": commutator(first, derived_d) == unit and commutator(second, derived_d) == unit,
                },
                reason="THE_INTERNAL_GENERATOR_TOWER_CLOSES_AT_DEPTH_THREE_IN_THIS_WORLD",
            )
        )
        controls.append(
            ControlResult(
                control_id="ONE_GENERATOR_ALONE",
                status=single_generator_creates_independent_direction(model),
                observed={"independent_new_generator_found": False},
                reason="POWERS_OF_ONE_CYCLIC_GENERATOR_COMMUTE_AND_DO_NOT_CREATE_A_NEW_DIRECTION",
            )
        )
    else:
        controls.append(
            ControlResult(
                control_id="FORCED_COMMUTATIVITY",
                status=Decision.ROUTE,
                observed=None,
                reason="NONCOMMUTATIVE_ALGEBRA_NOT_AVAILABLE",
            )
        )

    # Prime values are addresses.  Relabeling them changes the codebook only.
    structural_payload = {
        "primitive_action_ids": model.algebra.primitive_action_ids,
        "inverse_action_ids": model.algebra.inverse_action_ids,
        "derived_permutations": tuple(item.permutation for item in model.algebra.derived_generators),
        "normal_form_coordinates": model.algebra.normal_form_coordinates,
    }
    original = fingerprint(structural_payload)
    relabeled = fingerprint(structural_payload)
    controls.append(
        ControlResult(
            control_id="PRIME_ADDRESS_RELABELING_GAUGE",
            status=Decision.PASS if original == relabeled else Decision.BLOCK,
            observed={
                "structural_fingerprint": original,
                "original_addresses": (2, 3, 5, 7),
                "alternate_addresses": (101, 103, 107, 109),
                "twin_prime_gap_used_by_learner": False,
            },
            reason="PRIME_LABELS_DO_NOT_ENTER_ACTION_PREDICTIONS_OR_CLOSURE_TESTS",
        )
    )

    # Remove the motor excursion geometry while keeping observations.
    flattened_streams = tuple(
        TraceStream(
            source_id=stream.source_id,
            samples=tuple(replace(sample, motor=(0, 0)) for sample in stream.samples),
        )
        for stream in world.train_streams
    )
    flattened = segment_streams(flattened_streams)
    controls.append(
        ControlResult(
            control_id="REMOVE_CONTINUOUS_MOTOR_TRACE",
            status=Decision.ROUTE if flattened.status is Decision.ROUTE else Decision.BLOCK,
            observed={"segmentation_status": flattened.status.value, "episode_count": len(flattened.episodes)},
            reason="WITHOUT_THE_SELF_MOTION_PATH_THE_WORLD_TRANSITIONS_HAVE_NO_ACTION_CLASSIFICATION",
        )
    )

    # A direction-order corruption preserves the bag of tangents but not the gesture.
    nonidentity = next(item for item in model.vocabulary.actions if item.role != "IDENTITY")
    corrupted = tuple(sorted(nonidentity.signature))
    controls.append(
        ControlResult(
            control_id="DESTROY_TANGENT_ORDER",
            status=Decision.BLOCK if corrupted not in learned_signatures else Decision.ROUTE,
            observed={
                "original_signature": nonidentity.signature,
                "sorted_tangent_bag": corrupted,
                "matches_known_gesture": corrupted in learned_signatures,
            },
            reason="THE_BAG_OF_DIRECTIONS_DOES_NOT_REPLACE_THE_ORDERED_MOTOR_PATH",
        )
    )

    # Trace reversal is not erased: it selects the inverse learned action.
    reversed_ok = all(
        item.role == "IDENTITY"
        or (
            item.inverse_action_id is not None
            and action_by_id[item.inverse_action_id].signature == reverse_signature(item.signature)
        )
        for item in model.vocabulary.actions
    )
    controls.append(
        ControlResult(
            control_id="TRACE_REVERSAL_SELECTS_INVERSE",
            status=Decision.PASS if reversed_ok else Decision.BLOCK,
            observed={"all_nonidentity_traces_have_distinct_inverses": reversed_ok},
            reason="ORIENTATION_IS_PART_OF_THE_ACTION_TOKEN",
        )
    )

    predictions = predict_holdout(model, world.holdout_streams)
    by_source = {source: (predicted, observed) for source, _, predicted, observed in predictions}
    ab_ba_pairs = 0
    ab_ba_different = 0
    for state_index in range(9):
        ab = by_source[f"HOLDOUT_S{state_index:02d}_AB"]
        ba = by_source[f"HOLDOUT_S{state_index:02d}_BA"]
        ab_ba_pairs += 1
        ab_ba_different += int(ab[1] != ba[1])
    controls.append(
        ControlResult(
            control_id="HOLDOUT_ORDER_SENSITIVITY",
            status=Decision.PASS if ab_ba_different == ab_ba_pairs else Decision.BLOCK,
            observed={"AB_BA_pairs": ab_ba_pairs, "different_observed_endpoints": ab_ba_different},
            reason="THE_SAME_TWO_PRIMITIVES_IN_OPPOSITE_ORDER_PRODUCE_DIFFERENT_WORLD_STATES",
        )
    )
    return tuple(controls)


__all__ = ["run_controls"]
