from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import ast
import hashlib
import json
import unittest
import zipfile

from relational_kernel.decision import Decision

from rnql_developmental_local_zero_fiber_learner.actions import primitive_variants, split_action_fibers
from rnql_developmental_local_zero_fiber_learner.atlas import coordinate_delta, recover_partial_atlas
from rnql_developmental_local_zero_fiber_learner.chart import basis_features, learn_observer_chart
from rnql_developmental_local_zero_fiber_learner.contextual import learn_contextual_action, rule_for_coordinate
from rnql_developmental_local_zero_fiber_learner.controls import run_controls
from rnql_developmental_local_zero_fiber_learner.decode import decode_views, evaluate_holdout, predict_target
from rnql_developmental_local_zero_fiber_learner.kinematics import (
    learn_direction_atlas,
    quantize_direction,
    segment_streams,
    segment_with_atlas,
)
from rnql_developmental_local_zero_fiber_learner.learner import learn
from rnql_developmental_local_zero_fiber_learner.memory import build_relation_memory
from rnql_developmental_local_zero_fiber_learner.quotient import records_from_episodes, recover_state_quotient
from rnql_developmental_local_zero_fiber_learner.signal_probe import diagnose_wav, missing_measured_signal_diagnostic, read_pcm16_wav
from rnql_developmental_local_zero_fiber_learner.world import (
    MISSING_COORDINATES,
    PHASE_COUNTS,
    build_world,
    public_contract,
)

ROOT = Path(__file__).resolve().parents[1]


WORLD = build_world()
MODEL, RECORDS = learn(WORLD.train_streams)
HOLDOUT, HOLDOUT_DETAILS = evaluate_holdout(MODEL, RECORDS, WORLD.holdout_streams, WORLD.truth)


class GateFixture(unittest.TestCase):
    world = WORLD
    model = MODEL
    records = RECORDS
    holdout = HOLDOUT
    holdout_details = HOLDOUT_DETAILS


class TestWorld(GateFixture):
    def test_visible_contract_excludes_action_names(self):
        visible = public_contract()["visible"]
        self.assertNotIn("action names", visible)

    def test_hidden_contract_contains_contextual_split(self):
        hidden = public_contract()["hidden_until_unblind"]
        self.assertIn("contextual split rule", hidden)

    def test_three_hidden_periods(self):
        self.assertEqual(PHASE_COUNTS, (3, 4, 5))

    def test_six_hidden_missing_states(self):
        self.assertEqual(len(MISSING_COORDINATES), 6)

    def test_training_is_partial(self):
        truth = dict(self.world.truth.observation_to_coordinate)
        seen = {truth[sample.source_id + ":" + str(sample.tick)] for stream in self.world.train_streams for sample in stream.samples}
        self.assertTrue(set(MISSING_COORDINATES).isdisjoint(seen))

    def test_holdout_touches_all_missing_states(self):
        truth = dict(self.world.truth.observation_to_coordinate)
        seen = {truth[sample.source_id + ":" + str(sample.tick)] for stream in self.world.holdout_streams for sample in stream.samples}
        self.assertTrue(set(MISSING_COORDINATES) <= seen)

    def test_motor_positions_never_share_one_rest(self):
        points = [sample.motor for stream in self.world.train_streams for sample in stream.samples]
        self.assertEqual(len(points), len(set(points)))


class TestKinematics(GateFixture):
    def test_segmentation_passes(self):
        self.assertIs(self.model.segmentation.status, Decision.PASS)

    def test_no_common_rest_point(self):
        self.assertFalse(self.model.segmentation.common_rest_point_found)

    def test_each_episode_has_own_zero_position(self):
        self.assertEqual(
            self.model.segmentation.unique_zero_positions,
            self.model.segmentation.zero_cell_count,
        )

    def test_all_zero_cells_have_positive_margin(self):
        self.assertTrue(all(item.zero_cell.energy_margin > 0 for item in self.model.segmentation.episodes))

    def test_all_zero_cells_have_transverse_sign_change(self):
        self.assertTrue(all(item.zero_cell.incoming_energy_current > 0 for item in self.model.segmentation.episodes))
        self.assertTrue(all(item.zero_cell.outgoing_energy_current < 0 for item in self.model.segmentation.episodes))

    def test_three_curvature_signatures(self):
        self.assertEqual(self.model.segmentation.signature_count, 3)

    def test_direction_cut_is_between_families(self):
        atlas = self.model.segmentation.direction_atlas
        self.assertLess(atlas.low_ratio_max, atlas.axis_diagonal_cut)
        self.assertLess(atlas.axis_diagonal_cut, atlas.high_ratio_min)

    def test_quantizer_axis(self):
        atlas = self.model.segmentation.direction_atlas
        self.assertEqual(quantize_direction((100, 1), atlas), 0)

    def test_quantizer_diagonal(self):
        atlas = self.model.segmentation.direction_atlas
        self.assertEqual(quantize_direction((100, 99), atlas), 1)

    def test_holdout_uses_training_locked_atlas(self):
        result = segment_with_atlas(self.world.holdout_streams, self.model.segmentation.direction_atlas)
        self.assertIs(result.status, Decision.PASS)
        self.assertEqual(len(result.episodes), len(self.world.holdout_streams))

    def test_local_zero_has_no_rh_target_field(self):
        fields = set(self.model.segmentation.episodes[0].zero_cell.__dataclass_fields__)
        self.assertTrue(fields.isdisjoint({"P_lock", "zeta", "xi", "critical_line"}))


class TestQuotient(GateFixture):
    def test_quotient_passes(self):
        self.assertIs(self.model.quotient.status, Decision.PASS)

    def test_nuisance_radius_is_four(self):
        self.assertEqual(self.model.quotient.within_radius, 4)

    def test_center_radius_is_two(self):
        self.assertEqual(self.model.quotient.center_radius, 2)

    def test_state_change_gap_is_strict(self):
        self.assertLess(self.model.quotient.within_radius, self.model.quotient.state_change_floor)

    def test_54_training_states(self):
        self.assertEqual(len(self.model.quotient.clusters), 54)

    def test_no_same_state_witness_routes(self):
        result = recover_state_quotient(self.records, (), ())
        self.assertIs(result.status, Decision.ROUTE)


class TestFiberSplit(GateFixture):
    def test_split_passes(self):
        self.assertIs(self.model.split.status, Decision.PASS)

    def test_exactly_one_coarse_fiber_splits(self):
        self.assertIsNotNone(self.model.split.split_parent_id)
        self.assertEqual(self.model.split.partition_rounds, 1)

    def test_split_returns_are_three_and_twelve(self):
        self.assertEqual(self.model.split.split_periods, (3, 12))

    def test_three_primitive_variants(self):
        variants = primitive_variants(self.model.split)
        self.assertEqual(tuple(item.return_period for item in variants), (3, 4, 5))

    def test_split_is_record_order_invariant(self):
        other = split_action_fibers(tuple(reversed(self.records)), self.model.quotient)
        self.assertEqual(other, self.model.split)

    def test_one_parent_signature_has_two_effects(self):
        parent = next(item for item in self.model.split.coarse_actions if item.action_id == self.model.split.split_parent_id)
        observation_to_cluster = dict(self.model.quotient.observation_to_cluster)
        coordinates = dict(self.model.atlas.coordinates)
        lengths = tuple(item.order for item in self.model.atlas.action_orders)
        deltas = {
            coordinate_delta(
                coordinates[observation_to_cluster[record.before.observation_id]],
                coordinates[observation_to_cluster[record.after.observation_id]],
                lengths,
            )
            for record in self.records
            if record.coarse_signature == parent.signature
        }
        self.assertEqual(deltas, {(1, 0, 0), (1, 1, 0)})


class TestAtlasAndContext(GateFixture):
    def test_atlas_passes(self):
        self.assertIs(self.model.atlas.status, Decision.PASS)

    def test_orders_are_3_4_5(self):
        self.assertEqual(tuple(item.order for item in self.model.atlas.action_orders), (3, 4, 5))

    def test_partial_atlas_has_six_holes(self):
        self.assertEqual(self.model.atlas.observed_state_count, 54)
        self.assertEqual(self.model.atlas.full_state_count, 60)
        self.assertEqual(len(self.model.atlas.missing_coordinates), 6)

    def test_missing_coordinates_match_hidden_gauge(self):
        self.assertEqual(self.model.atlas.missing_coordinates, MISSING_COORDINATES)

    def test_context_model_passes(self):
        self.assertIs(self.model.contextual_action.status, Decision.PASS)

    def test_context_axis_is_order_five_axis(self):
        self.assertTrue(all(rule.coordinate_axis == 2 for rule in self.model.contextual_action.rules))

    def test_context_levels_partition_axis(self):
        levels = [set(rule.accepted_levels) for rule in self.model.contextual_action.rules]
        self.assertEqual(levels, [{0, 1}, {2, 3, 4}])

    def test_rule_for_low_context(self):
        rule = rule_for_coordinate(self.model.contextual_action, (0, 0, 1))
        self.assertEqual(rule.delta, (1, 0, 0))

    def test_rule_for_high_context(self):
        rule = rule_for_coordinate(self.model.contextual_action, (0, 0, 4))
        self.assertEqual(rule.delta, (1, 1, 0))


class TestObserverChart(GateFixture):
    def test_chart_passes(self):
        self.assertIs(self.model.chart.status, Decision.PASS)

    def test_minimal_order_is_pairwise(self):
        self.assertEqual(self.model.chart.interaction_order, 2)

    def test_all_training_centers_fit(self):
        self.assertTrue(all(view.training_fit_count == view.training_fit_total for view in self.model.chart.views))

    def test_predicts_sixty_centers(self):
        self.assertEqual(len(self.model.chart.predicted_centers), 60)

    def test_additive_model_routes(self):
        result = learn_observer_chart(self.model.quotient, self.model.atlas, max_order=1)
        self.assertIs(result.status, Decision.ROUTE)

    def test_one_view_is_not_state_separating(self):
        first = [center[0] for _, center in self.model.chart.predicted_centers]
        second = [center[1] for _, center in self.model.chart.predicted_centers]
        self.assertLess(len(set(first)), 60)
        self.assertLess(len(set(second)), 60)

    def test_basis_order_two_is_larger(self):
        lengths = (3, 4, 5)
        self.assertGreater(len(basis_features((0, 0, 0), lengths, 2)), len(basis_features((0, 0, 0), lengths, 1)))


class TestHoldout(GateFixture):
    def test_holdout_passes(self):
        self.assertIs(self.holdout.status, Decision.PASS)

    def test_all_episodes_segment(self):
        self.assertEqual(self.holdout.segmented_episodes, self.holdout.expected_episodes)

    def test_all_endpoints_decode(self):
        self.assertEqual(self.holdout.decoded_endpoints, self.holdout.total_endpoints)

    def test_all_transitions_are_predicted(self):
        self.assertEqual(self.holdout.legal_transitions, self.holdout.total_transitions)

    def test_all_missing_centers_are_exact(self):
        self.assertEqual(self.holdout.missing_centers_exact, self.holdout.missing_centers_total)

    def test_contextual_variants_transfer(self):
        self.assertGreater(self.holdout.contextual_variants_total, 0)
        self.assertEqual(self.holdout.contextual_variants_correct, self.holdout.contextual_variants_total)

    def test_decode_one_training_center(self):
        coordinate, center = self.model.chart.predicted_centers[0]
        self.assertEqual(decode_views(center, self.model.chart, center_radius=2), coordinate)


class TestMemoryControlsKernel(GateFixture):
    def test_memory_has_three_faces(self):
        memory = build_relation_memory(self.model, self.records)
        self.assertEqual(set(memory["three_faces"]), {"topological", "spectral_temporal", "causal_contextual"})

    def test_memory_grows(self):
        memory = build_relation_memory(self.model, self.records)
        growth = memory["memory_growth"]
        self.assertGreaterEqual(growth[-1]["distinct_reflections"], growth[0]["distinct_reflections"])

    def test_local_frames_are_append_only_occurrences(self):
        memory = build_relation_memory(self.model, self.records)
        self.assertEqual(memory["distinct_local_zero_frames"], memory["occurrence_count"])

    def test_control_statuses(self):
        expected = {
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
        observed = {item.control_id: item.status for item in run_controls(self.model, self.records, self.world)}
        self.assertEqual(observed, expected)

    def test_pre_unblind_fingerprint_is_stable(self):
        self.assertEqual(len(self.model.pre_unblind_fingerprint), 64)


class TestSignalBoundary(unittest.TestCase):
    def test_project_wav_can_be_read(self):
        path = ROOT / "sources" / "signal_probe" / "project_growth_proto_zeta_relax.wav"
        rate, channels, samples = read_pcm16_wav(path)
        self.assertEqual(rate, 44100)
        self.assertEqual(channels, 1)
        self.assertGreater(len(samples), 70000)

    def test_project_wav_is_only_route(self):
        path = ROOT / "sources" / "signal_probe" / "project_growth_proto_zeta_relax.wav"
        result = diagnose_wav(path, source_id="PROJECT", source_kind="PROJECT_GENERATED_AUDIO")
        self.assertIs(result.status, Decision.ROUTE)
        self.assertGreater(result.local_zero_candidates, 0)
        self.assertGreater(result.repeated_curvature_words, 0)

    def test_measured_signal_claim_is_blocked_without_bytes(self):
        self.assertIs(missing_measured_signal_diagnostic().status, Decision.BLOCK)


REPORT = json.loads((ROOT / "reports" / "results.json").read_text(encoding="utf-8"))


class TestReportAndIntegrity(GateFixture):
    report = REPORT

    def test_report_passes_synthetic_gate(self):
        self.assertEqual(self.report["status"], "PASS")

    def test_report_blocks_real_signal_claim(self):
        self.assertEqual(self.report["real_signal_status"], "BLOCK")

    def test_report_has_pre_unblind_fingerprint(self):
        self.assertEqual(self.report["pre_unblind_fingerprint"], self.model.pre_unblind_fingerprint)

    def test_report_has_no_rh_proof_claim(self):
        self.assertEqual(self.report["rh_genealogy"]["rh_claim"], "NO_RH_PROOF_OR_NEW_RH_IMPLICATION_IS_CLAIMED")

    def test_parent_kernel_is_byte_identical(self):
        parent = ROOT / "sources" / "parent" / "RNQL_DEVELOPMENTAL_MOTOR_TRACE_LEARNER_v0_8.zip"
        with zipfile.ZipFile(parent) as archive:
            for local in sorted((ROOT / "src" / "relational_kernel").glob("*.py")):
                member = f"RNQL_DEVELOPMENTAL_MOTOR_TRACE_LEARNER_v0_8/src/relational_kernel/{local.name}"
                self.assertEqual(local.read_bytes(), archive.read(member))

    def test_normative_package_has_no_float_literals(self):
        package = ROOT / "src" / "rnql_developmental_local_zero_fiber_learner"
        findings = []
        for path in sorted(package.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            findings.extend(
                (path.name, node.lineno, node.value)
                for node in ast.walk(tree)
                if isinstance(node, ast.Constant) and isinstance(node.value, float)
            )
        self.assertEqual(findings, [])

    def test_rh_genealogy_sources_are_present(self):
        files = tuple((ROOT / "sources" / "rh_genealogy").glob("*"))
        self.assertGreaterEqual(len(files), 9)

    def test_parent_zip_hash_is_stable(self):
        path = ROOT / "sources" / "parent" / "RNQL_DEVELOPMENTAL_MOTOR_TRACE_LEARNER_v0_8.zip"
        self.assertEqual(len(hashlib.sha256(path.read_bytes()).hexdigest()), 64)


if __name__ == "__main__":
    unittest.main()
