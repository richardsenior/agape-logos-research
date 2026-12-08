"""Build the canonical v0.9 synthetic witness and boundary reports."""
from __future__ import annotations

from pathlib import Path

from relational_kernel.canonical import fingerprint
from relational_kernel.decision import Decision

from .controls import run_controls
from .decode import evaluate_holdout
from .kernel_bridge import build_kernel_witness
from .learner import learn
from .memory import build_relation_memory
from .serialization import plain, write_json
from .signal_probe import diagnose_wav, missing_measured_signal_diagnostic
from .world import build_world, public_contract

PROJECT = "RNQL_DEVELOPMENTAL_LOCAL_ZERO_FIBER_LEARNER_v0_9"


def _expected_controls() -> dict[str, Decision]:
    return {
        "NO_SHARED_MOTOR_REST_POINT": Decision.PASS,
        "GLOBAL_MOTOR_TRANSLATION_IS_GAUGE": Decision.PASS,
        "REMOVE_LOOP_INTERIOR_SAME_STATE_WITNESS": Decision.ROUTE,
        "FORCE_ADDITIVE_OBSERVER": Decision.ROUTE,
        "ONE_OBSERVER_VIEW": Decision.ROUTE,
        "FORCE_ONE_UNSPLIT_RELATION_FIBER": Decision.BLOCK,
        "RECORD_ORDER_GAUGE": Decision.PASS,
        "TIME_REVERSAL_PRESERVES_NEITHER_ORIENTATION_NOR_ACTION_TOKEN": Decision.PASS,
        "UNLICENSED_HIGHER_ORDER_OBSERVER": Decision.ROUTE,
        "PARTIAL_MAP_REMAINS_PARTIAL_BEFORE_CHART_COMPLETION": Decision.PASS,
        "RH_TARGET_NOT_EMBEDDED_IN_LOCAL_ZERO_DEFINITION": Decision.PASS,
    }


def build_report(root: Path | None = None) -> dict[str, object]:
    if root is None:
        root = Path(__file__).resolve().parents[2]
    world = build_world()
    model, training_records = learn(world.train_streams)
    pre_unblind = model.pre_unblind_fingerprint
    holdout, holdout_details = evaluate_holdout(model, training_records, world.holdout_streams, world.truth)
    controls = run_controls(model, training_records, world)
    relation_memory = build_relation_memory(model, training_records)
    kernel = build_kernel_witness(model)

    generated_audio = diagnose_wav(
        root / "sources" / "signal_probe" / "project_growth_proto_zeta_relax.wav",
        source_id="PROJECT_RH_GROWTH_PROTO_ZETA_RELAX",
        source_kind="PROJECT_GENERATED_AUDIO",
    )
    measured_signal = missing_measured_signal_diagnostic()

    expected = _expected_controls()
    controls_ok = all(item.status is expected[item.control_id] for item in controls)
    training_statuses = (
        model.segmentation.status,
        model.quotient.status,
        model.split.status,
        model.atlas.status,
        model.contextual_action.status,
        model.chart.status,
    )
    synthetic_pass = (
        all(status is Decision.PASS for status in training_statuses)
        and holdout.status is Decision.PASS
        and controls_ok
        and kernel["runtime_verified"]
        and kernel["runtime_ledger_closed"]
    )

    hidden_names = dict(world.truth.signature_to_hidden_name)
    action_rows = tuple(
        {
            "action_id": item.action_id,
            "signature": item.signature,
            "return_periods": item.return_periods,
            "hidden_name_post_unblind": hidden_names[item.signature],
        }
        for item in model.split.coarse_actions
    )
    margins = tuple(item.zero_cell.energy_margin for item in model.segmentation.episodes)
    report: dict[str, object] = {
        "schema": "rnql-developmental-local-zero-fiber-report/v0.9",
        "project": PROJECT,
        "status": Decision.PASS if synthetic_pass else Decision.BLOCK,
        "scientific_status": "SYNTHETIC_LOCAL_ZERO_PARTIAL_ATLAS_AND_AUTONOMOUS_FIBER_SPLIT_WITNESS",
        "real_signal_status": measured_signal.status,
        "claim": (
            "A learner can segment uninterrupted noisy self-motion without a shared rest point, "
            "assign each relation its own locally certified zero cell, split one coarse relation "
            "autonomously by incompatible predictive returns, complete a partially observed atlas, "
            "and transfer the frozen model to held-out traces in the declared synthetic world."
        ),
        "input_contract": public_contract(),
        "data": {
            "training_stream_count": len(world.train_streams),
            "training_sample_count": sum(len(stream.samples) for stream in world.train_streams),
            "training_episode_count": len(model.segmentation.episodes),
            "holdout_stream_count": len(world.holdout_streams),
            "holdout_sample_count": sum(len(stream.samples) for stream in world.holdout_streams),
            "exact_training_state_coverage": {
                "observed": model.atlas.observed_state_count,
                "full": model.atlas.full_state_count,
                "missing": len(model.atlas.missing_coordinates),
            },
        },
        "local_zero_discovery": {
            "status": model.segmentation.status,
            "direction_atlas": model.segmentation.direction_atlas,
            "episode_count": model.segmentation.zero_cell_count,
            "unique_local_zero_positions": model.segmentation.unique_zero_positions,
            "common_spatial_rest_point_found": model.segmentation.common_rest_point_found,
            "minimum_motor_step_linf": model.segmentation.min_motor_step_linf,
            "energy_margin_min": min(margins),
            "energy_margin_max": max(margins),
            "definition": (
                "the unique interior sample where discrete motor-energy current changes sign "
                "from positive to negative with positive margin"
            ),
            "interpretation": (
                "LOCAL_REFERENCE_SECTION_OF_ONE_RELATION;_NOT_A_ZERO_OF_XI_AND_NOT_AN_RH_TERMINAL_AXIS"
            ),
        },
        "state_quotient": {
            "status": model.quotient.status,
            "within_radius": model.quotient.within_radius,
            "center_radius": model.quotient.center_radius,
            "state_change_floor": model.quotient.state_change_floor,
            "cluster_count": len(model.quotient.clusters),
            "same_state_source": "readbacks repeated inside one curvature-closed motor relation",
        },
        "autonomous_fiber_split": {
            "status": model.split.status,
            "coarse_actions": action_rows,
            "split_parent_id": model.split.split_parent_id,
            "split_periods": model.split.split_periods,
            "initial_fiber_size": model.split.initial_fiber_size,
            "partition_rounds": model.split.partition_rounds,
            "variants": model.split.variants,
            "claim_boundary": (
                "the split is discovered from predictive return periods; hidden context labels are read only after fingerprinting",
                "the gate does not prove that every physical minimal relation naturally self-splits",
            ),
        },
        "partial_atlas": {
            "status": model.atlas.status,
            "orders": model.atlas.action_orders,
            "observed_states": model.atlas.observed_state_count,
            "full_states": model.atlas.full_state_count,
            "missing_coordinates": model.atlas.missing_coordinates,
            "observed_primitive_edges": model.atlas.observed_primitive_edges,
            "full_primitive_edges": model.atlas.full_primitive_edges,
        },
        "contextual_action_semantics": {
            "status": model.contextual_action.status,
            "parent_action_id": model.contextual_action.parent_action_id,
            "rules": model.contextual_action.rules,
            "interpretation": (
                "one local motor relation has one visible curvature word but two state-dependent world effects"
            ),
        },
        "observer_chart": {
            "status": model.chart.status,
            "minimal_interaction_order": model.chart.interaction_order,
            "views": model.chart.views,
            "predicted_center_count": len(model.chart.predicted_centers),
            "claim_boundary": (
                "the chart class constant/additive/pairwise is frozen before holdout",
                "an unlicensed third-order interaction routes instead of being fitted post hoc",
            ),
        },
        "holdout": holdout,
        "holdout_details": holdout_details,
        "relation_memory": relation_memory,
        "rh_genealogy": {
            "early_12x12": (
                "static Hilbert-Polya-style helical readout grid; generators and observer geometry were supplied rather than learned"
            ),
            "K12": "zero-cell descriptor is richer than value-zero and must preserve memory, offsets, readback and witness status",
            "K19": "persistence or derivative residence cannot be relabeled as a terminal axis; rebuild and retest",
            "K43_K44": "terminality requires a zero-debt fiber and path-independent confluent closure with no hidden debt",
            "K50": "the terminal descriptor may not contain P_lock as a defining term; the bridge must be independent",
            "local_geometry": "simple Morse wells and exact wall margins motivate a local reference section with transversality",
            "K160": "surface return can be a composite complement-return rather than one primitive operation",
            "v0_9_translation": (
                "each learned relation gets a local zero cell and margin; predictive return and debt remain separate tests"
            ),
            "rh_claim": "NO_RH_PROOF_OR_NEW_RH_IMPLICATION_IS_CLAIMED",
        },
        "real_signal_assessment": {
            "project_generated_audio": generated_audio,
            "measured_signal_preflight": measured_signal,
            "decision": Decision.BLOCK,
            "reason": (
                "THE_SYNTHETIC_GATE_PASSES_AND_A_CONTINUOUS_PROJECT_WAV_CAN_BE_PARSED, "
                "BUT_NO_SOURCE_LOCKED_MEASURED_SIGNAL_BYTES_WITH_ACTIONS_OR_GROUND_TRUTH "
                "WERE_EXECUTED; REAL_SIGNAL_CAPABILITY_IS_NOT_ESTABLISHED"
            ),
            "next_required_protocol": (
                "source-locked measured two-channel signal",
                "train/holdout split by subject or recording",
                "observer-specific nuisance model learned only on train",
                "external event annotations used only after pre-unblind fingerprint",
                "baselines and time-shuffle/phase-randomized controls",
            ),
        },
        "controls": controls,
        "kernel_witness": kernel,
        "pre_unblind_fingerprint": pre_unblind,
        "post_unblind_truth": {
            "hidden_phase_counts": world.truth.phase_counts,
            "hidden_missing_coordinates": world.truth.missing_coordinates,
            "contextual_variant_rule": "c<2 gives return 3; c>=2 gives return 12",
        },
        "limits": (
            "synthetic deterministic finite world",
            "motor trace directions form three designed curvature motifs",
            "one unique energy-current reversal per episode is designed into the witness",
            "nuisance and state change remain separated by a strict gap",
            "latent primitive atlas is a commuting finite product",
            "observer is guaranteed to lie inside the frozen pairwise chart class",
            "no measured real-world signal has passed the scientific holdout gate",
            "no natural prime semantics or RH theorem follows",
        ),
    }
    report["report_body_fingerprint"] = fingerprint(report)
    return report


def write_reports(root: Path) -> dict[str, object]:
    report = build_report(root)
    reports = root / "reports"
    write_json(reports / "results.json", report)
    write_json(reports / "local_zero_cells.json", report["local_zero_discovery"])
    write_json(reports / "autonomous_fiber_split.json", report["autonomous_fiber_split"])
    write_json(reports / "partial_atlas.json", report["partial_atlas"])
    write_json(reports / "contextual_action.json", report["contextual_action_semantics"])
    write_json(reports / "holdout.json", report["holdout"])
    write_json(reports / "relation_memory.json", report["relation_memory"])
    write_json(reports / "controls.json", report["controls"])
    write_json(reports / "real_signal_assessment.json", report["real_signal_assessment"])
    write_json(reports / "kernel_witness.json", report["kernel_witness"])
    write_json(reports / "verification_summary.json", {
        "status": report["status"],
        "scientific_status": report["scientific_status"],
        "real_signal_status": report["real_signal_status"],
        "pre_unblind_fingerprint": report["pre_unblind_fingerprint"],
        "report_body_fingerprint": report["report_body_fingerprint"],
    })
    return report


__all__ = ["PROJECT", "build_report", "write_reports"]
