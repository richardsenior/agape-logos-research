"""Build the canonical v0.8 witness and write its reports."""
from __future__ import annotations

from pathlib import Path

from relational_kernel.canonical import fingerprint
from relational_kernel.decision import Decision

from .controls import run_controls
from .group import verify_hidden_witness
from .kernel_bridge import build_kernel_witness
from .learner import learn, score_holdout
from .memory import build_relation_memory
from .serialization import plain, write_json
from .world import build_world


def build_report() -> dict[str, object]:
    world = build_world()
    model = learn(world.train_streams)
    pre_unblind = model.pre_unblind_fingerprint
    holdout = score_holdout(model, world.holdout_streams, world.truth)
    relation_memory = build_relation_memory(model)
    controls = run_controls(model, world)
    kernel = build_kernel_witness(model)

    hidden_name_by_signature = dict(world.truth.gesture_name_by_signature)
    learned_name_by_id = {
        action.action_id: hidden_name_by_signature[action.signature]
        for action in model.vocabulary.actions
    }
    primitive_names = tuple(learned_name_by_id[action_id] for action_id in model.algebra.primitive_action_ids)
    inverse_names = tuple(learned_name_by_id[action_id] for action_id in model.algebra.inverse_action_ids)

    expected_control_status = {
        "UNSEEN_TIME_WARP_PRESERVES_GESTURE_CLASS": Decision.PASS,
        "FORCED_COMMUTATIVITY": Decision.BLOCK,
        "COLLAPSE_P5_AND_P7": Decision.BLOCK,
        "LOWER_CENTRAL_SERIES_CLOSURE": Decision.PASS,
        "ONE_GENERATOR_ALONE": Decision.PASS,
        "PRIME_ADDRESS_RELABELING_GAUGE": Decision.PASS,
        "REMOVE_CONTINUOUS_MOTOR_TRACE": Decision.ROUTE,
        "DESTROY_TANGENT_ORDER": Decision.BLOCK,
        "TRACE_REVERSAL_SELECTS_INVERSE": Decision.PASS,
        "HOLDOUT_ORDER_SENSITIVITY": Decision.PASS,
    }
    controls_ok = all(item.status is expected_control_status[item.control_id] for item in controls)
    key_statuses = (
        model.segmentation.status,
        model.identity.status,
        model.quotient.status,
        model.vocabulary.status,
        model.algebra.status,
        holdout.status,
    )
    overall = Decision.PASS if all(status is Decision.PASS for status in key_statuses) and controls_ok and kernel["runtime_verified"] else Decision.BLOCK

    derived = tuple(model.algebra.derived_generators)
    report: dict[str, object] = {
        "schema": "rnql-developmental-motor-trace-report/v0.8",
        "project": "RNQL_DEVELOPMENTAL_MOTOR_TRACE_LEARNER_v0_8",
        "status": overall,
        "scientific_status": "SYNTHETIC_NONCOMMUTATIVE_CONTINUOUS_MOTOR_TRACE_WITNESS",
        "claim": (
            "A finite non-commutative action algebra, including two derived internal generators, "
            "can be recovered from an unlabeled sampled motor path plus opaque world readbacks "
            "under the frozen witness assumptions."
        ),
        "input_contract": {
            "visible_fields": ("tick", "motor_position_2d", "two_opaque_observer_views", "source_id"),
            "forbidden_inputs": (
                "action_id",
                "gesture_name",
                "world_state_id",
                "generator_count",
                "commutativity_flag",
                "prime_semantics",
            ),
            "continuous_interpretation": "piecewise-linear motor path sampled at integer ticks",
        },
        "data": {
            "training_stream_count": len(world.train_streams),
            "training_sample_count": sum(len(stream.samples) for stream in world.train_streams),
            "training_episode_count": len(model.segmentation.episodes),
            "holdout_stream_count": len(world.holdout_streams),
            "holdout_sample_count": sum(len(stream.samples) for stream in world.holdout_streams),
            "hidden_group_size_post_unblind": world.truth.hidden_group_size,
        },
        "motor_trace_discovery": {
            "segmentation": model.segmentation,
            "identity": model.identity,
            "learned_action_count": len(model.vocabulary.actions),
            "learned_actions": model.vocabulary.actions,
        },
        "state_quotient": {
            "status": model.quotient.status,
            "cluster_count": model.quotient.cluster_count,
            "within_radius": model.identity.within_radius,
            "world_change_floor": model.identity.world_change_floor,
            "observer_view_count": len(model.quotient.clusters[0].representative_views) if model.quotient.clusters else 0,
        },
        "noncommutative_algebra": {
            "status": model.algebra.status,
            "primitive_action_ids": model.algebra.primitive_action_ids,
            "inverse_action_ids": model.algebra.inverse_action_ids,
            "derived_generators": derived,
            "candidate_basis_count": model.algebra.candidate_basis_count,
            "AB_BA_different_state_count": model.algebra.ab_ba_different_states,
            "normal_form": {
                "formula": "P2^a P3^b P5^c P7^d",
                "exponent_domain": "a,b,c,d in Z/5Z",
                "unique_state_count": model.algebra.normal_form_count,
                "carrier_state_count": model.algebra.state_count,
            },
            "lower_central_series": (
                {"depth": 1, "generators": ("P2", "P3"), "source": "motor primitives"},
                {"depth": 2, "generators": ("P5",), "source": "[P2,P3]"},
                {"depth": 3, "generators": ("P7",), "source": "[P2,P5]"},
                {"depth": 4, "generators": ("UNIT",), "source": "all next commutators close"},
            ),
            "dimension_statement": "two first-order motor generators span a four-coordinate relational normal form",
        },
        "holdout": holdout,
        "relation_memory": relation_memory,
        "controls": controls,
        "kernel_witness": kernel,
        "pre_unblind_fingerprint": pre_unblind,
        "post_unblind_evaluation": {
            "learned_action_to_hidden_name": tuple(sorted(learned_name_by_id.items())),
            "selected_primitive_hidden_names": primitive_names,
            "selected_inverse_hidden_names": inverse_names,
            "hidden_group_witness": verify_hidden_witness(),
        },
        "prime_address_boundary": {
            "unit": 1,
            "addresses": {"P2": 2, "P3": 3, "P5": 5, "P7": 7},
            "P5_to_P7_relation": "P7 is generated as the nested commutator [P2,P5]",
            "twin_prime_gap_used": False,
            "interpretation": "prime numbers are canonical addresses in v0.8, not discovered physical causes",
        },
        "limitations": (
            "synthetic deterministic finite world",
            "one uniquely recurrent motor rest point is still assumed to exist",
            "motor paths are noiseless up to time reparameterization and integer scale",
            "the training stream covers every state edge of the two primitive inverse families",
            "world readback clusters are separated by a strict nuisance gap",
            "the hidden action algebra belongs to one class-3 nilpotent family",
            "no biological-neuron or consciousness claim is implied",
        ),
    }
    report["report_body_fingerprint"] = fingerprint(report)
    return report


def write_reports(root: Path) -> dict[str, object]:
    report = build_report()
    reports = root / "reports"
    write_json(reports / "results.json", report)
    write_json(reports / "motor_trace_discovery.json", report["motor_trace_discovery"])
    write_json(reports / "action_algebra.json", report["noncommutative_algebra"])
    write_json(reports / "internal_generators.json", {
        "lower_central_series": report["noncommutative_algebra"]["lower_central_series"],
        "derived_generators": report["noncommutative_algebra"]["derived_generators"],
        "prime_address_boundary": report["prime_address_boundary"],
    })
    write_json(reports / "relation_memory.json", report["relation_memory"])
    write_json(reports / "controls.json", report["controls"])
    write_json(reports / "kernel_witness.json", report["kernel_witness"])
    write_json(reports / "verification_summary.json", {
        "status": report["status"],
        "scientific_status": report["scientific_status"],
        "pre_unblind_fingerprint": report["pre_unblind_fingerprint"],
        "report_body_fingerprint": report["report_body_fingerprint"],
    })
    return report


__all__ = ["build_report", "write_reports"]
