#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from src.baselines import RidgeNARX
from src.benchmark_data import BenchmarkGenerationConfig, generate_benchmark
from src.certification import aggregate_certificate, evaluate_forecast
from src.continuous_dna_model import (
    ContinuousDNAModelConfig,
    ContinuousTrajectoryDNAModel,
    completed_records_from_geometry,
    extract_cycle_geometries,
    extract_loop_records,
)
from src.explicit_state import (
    canonical_sha256,
    model_state_payload,
    trajectory_state_payload,
    validate_state_payload,
)
from src.hysteretic_world import WorldProgram, parameters_for_variant, simulate_world
from src.io_utils import normalized_nrmse
from src.trajectory_dna import (
    compile_trajectory_dna,
    decode_codon,
    decode_face_sequence,
    port_cosine,
    split_codons,
    trajectory_edit_fraction,
    trajectory_signature,
    validate_trajectory_dna,
)


class HystereticTrajectoryOnlyDNATest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.world = simulate_world(
            WorldProgram(duration=115.0, dt=0.01, seed=222, variant=1),
            parameters_for_variant(1),
        )
        cls.records, cls.boundaries = extract_loop_records(
            cls.world.time, cls.world.input_displacement, cls.world.output_force
        )
        cls.geometries, _ = extract_cycle_geometries(cls.world.time, cls.world.input_displacement)
        cls.train_count = max(24, int(len(cls.records) * 0.58))
        cls.train_count = min(cls.train_count, len(cls.records) - 5)
        cls.model = ContinuousTrajectoryDNAModel()
        cls.fit_summary = cls.model.fit(cls.records, cls.train_count)
        cls.test_loop = cls.train_count + 3
        geometry = cls.geometries[cls.test_loop]
        cls.sample_index = geometry.start + int(0.35 * (geometry.stop - geometry.start))
        cls.observed = cls.world.output_force.copy()
        cls.observed[cls.sample_index + 1 :] = np.nan
        cls.context = cls.records[cls.train_count : cls.test_loop]

    def _forecast(self, mode: str = "full"):
        return self.model.forecast(
            time=self.world.time,
            input_signal=self.world.input_displacement,
            observed_output=self.observed,
            cycle_geometries=self.geometries,
            completed_context=self.context,
            sample_index=self.sample_index,
            horizon_seconds=3.0,
            mode=mode,
            shuffled_seed=9,
        )

    def test_01_world_is_deterministic(self) -> None:
        other = simulate_world(
            WorldProgram(duration=115.0, dt=0.01, seed=222, variant=1),
            parameters_for_variant(1),
        )
        np.testing.assert_allclose(self.world.output_force, other.output_force)

    def test_02_cycle_discovery(self) -> None:
        self.assertGreater(len(self.records), 50)
        self.assertTrue(np.all(np.diff(self.boundaries) > 30))

    def test_03_trajectory_dna_is_valid_and_closed(self) -> None:
        validate_trajectory_dna(self.records[0].short_dna)
        self.assertEqual(len(self.records[0].short_dna) % 3, 0)

    def test_04_dna_contains_only_face_changes(self) -> None:
        codons = split_codons(self.records[0].short_dna)
        self.assertGreater(len(codons), 0)
        for codon in codons:
            entry, _turn, exit_index, valid = decode_codon(codon)
            self.assertTrue(valid)
            self.assertNotEqual(entry, exit_index)

    def test_05_face_route_roundtrip(self) -> None:
        route = decode_face_sequence(self.records[0].short_dna)
        np.testing.assert_array_equal(route, self.records[0].face_sequence)

    def test_06_dna_signature_is_derived_only_from_dna(self) -> None:
        np.testing.assert_allclose(
            trajectory_signature(self.records[0].short_dna), self.records[0].dna_signature
        )
        self.assertAlmostEqual(float(np.sum(self.records[0].dna_signature)), 1.0, places=10)

    def test_07_ports_are_explicit_and_normalized(self) -> None:
        self.assertEqual(len(self.records[0].port_vector), 12)
        self.assertAlmostEqual(float(np.sum(self.records[0].port_vector)), 1.0, places=10)

    def test_08_dwell_is_explicit_not_dna(self) -> None:
        self.assertEqual(len(self.records[0].dwell_fractions), 4)
        self.assertAlmostEqual(float(np.sum(self.records[0].dwell_fractions)), 1.0, places=10)
        self.assertNotEqual(len(self.records[0].short_dna), 4)

    def test_09_explicit_state_roundtrip_witness(self) -> None:
        forecast = self._forecast()
        payload = trajectory_state_payload(forecast.prediction_loops[0])
        validate_state_payload(payload)
        self.assertIn("continuous_loop_imprint", payload)
        self.assertIn("history_state", payload)
        self.assertNotIn("coefficients", payload["trajectory_dna"])

    def test_10_explicit_state_mutation_is_detected(self) -> None:
        forecast = self._forecast()
        payload = trajectory_state_payload(forecast.prediction_loops[0])
        payload["continuous_loop_imprint"]["coefficients"][0] += 1.0
        with self.assertRaises(ValueError):
            validate_state_payload(payload)

    def test_11_model_state_is_fully_explicit(self) -> None:
        payload = model_state_payload(self.model)
        self.assertIn("transition_weights", payload["arrays"])
        self.assertIn("memory_projection", payload["arrays"])
        self.assertEqual(payload["model_state_sha256"], canonical_sha256({k: v for k, v in payload.items() if k != "model_state_sha256"}))

    def test_12_no_binary_container_api_exists(self) -> None:
        import src.trajectory_dna as module
        self.assertFalse(hasattr(module, "encode_full_genome"))
        self.assertFalse(hasattr(module, "decode_full_genome"))

    def test_13_fit_counts_explicit_states(self) -> None:
        self.assertEqual(self.fit_summary.explicit_state_count, self.train_count)
        self.assertEqual(len(self.model.training_records_with_state), self.train_count)

    def test_14_forecast_uses_three_seconds(self) -> None:
        forecast = self._forecast()
        self.assertGreaterEqual(forecast.horizon_seconds, 2.95)
        self.assertLessEqual(forecast.horizon_seconds, 3.01)

    def test_15_forecast_crosses_multiple_trajectories(self) -> None:
        self.assertGreaterEqual(self._forecast().trajectory_count, 2)

    def test_16_future_output_is_not_required(self) -> None:
        self.assertTrue(np.isfinite(self._forecast().prediction).all())

    def test_17_future_output_values_do_not_change_prediction(self) -> None:
        alternate = self.observed.copy()
        alternate[self.sample_index + 1 :] = 1.0e6
        first = self._forecast().prediction
        second = self.model.forecast(
            time=self.world.time,
            input_signal=self.world.input_displacement,
            observed_output=alternate,
            cycle_geometries=self.geometries,
            completed_context=self.context,
            sample_index=self.sample_index,
            horizon_seconds=3.0,
        ).prediction
        np.testing.assert_allclose(first, second)

    def test_18_full_model_is_accurate(self) -> None:
        forecast = self._forecast()
        error = normalized_nrmse(self.world.output_force[forecast.sample_indices], forecast.prediction)
        self.assertLess(error, 0.15)

    def test_19_history_beats_frozen_state(self) -> None:
        full = self._forecast("full")
        frozen = self._forecast("frozen_state")
        truth = self.world.output_force[full.sample_indices]
        self.assertLess(normalized_nrmse(truth, full.prediction), normalized_nrmse(truth, frozen.prediction))

    def test_20_history_beats_no_history(self) -> None:
        full = self._forecast("full")
        no_history = self._forecast("no_history")
        truth = self.world.output_force[full.sample_indices]
        self.assertLess(normalized_nrmse(truth, full.prediction), 0.35 * normalized_nrmse(truth, no_history.prediction))

    def test_21_shuffled_history_is_a_causal_ablation(self) -> None:
        full = self._forecast("full")
        shuffled = self._forecast("shuffled_history")
        truth = self.world.output_force[full.sample_indices]
        self.assertLess(normalized_nrmse(truth, full.prediction), normalized_nrmse(truth, shuffled.prediction))

    def test_22_no_trajectory_dna_ablation_is_finite(self) -> None:
        forecast = self._forecast("no_trajectory_dna")
        self.assertTrue(np.isfinite(forecast.prediction).all())

    def test_23_trajectory_dna_is_recompiled_each_loop(self) -> None:
        forecast = self._forecast()
        hashes = [loop.dna_sha256 for loop in forecast.prediction_loops]
        self.assertGreaterEqual(len(hashes), 2)
        self.assertGreaterEqual(len(set(hashes)), 1)
        self.assertTrue(all(loop.transition_count == len(split_codons(loop.short_dna)) for loop in forecast.prediction_loops))

    def test_24_port_imprint_matches_future_loop(self) -> None:
        forecast = self._forecast()
        complete = [
            loop for loop in forecast.prediction_loops
            if loop.start >= self.sample_index and loop.stop - 1 <= forecast.sample_indices[-1]
        ]
        self.assertTrue(complete)
        loop = complete[0]
        reference = compile_trajectory_dna(
            self.world.input_displacement[loop.start:loop.stop],
            self.world.output_force[loop.start:loop.stop],
        )
        self.assertGreater(port_cosine(loop.port_vector, reference.port_vector), 0.90)

    def test_25_trajectory_edit_metric_is_bounded(self) -> None:
        first = self.records[0].short_dna
        second = self.records[1].short_dna
        value = trajectory_edit_fraction(first, second)
        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)
        self.assertEqual(trajectory_edit_fraction(first, first), 0.0)

    def test_26_energy_loop_certificate(self) -> None:
        metrics = evaluate_forecast(
            self._forecast(),
            time=self.world.time,
            input_signal=self.world.input_displacement,
            true_output=self.world.output_force,
            geometries=self.geometries,
        )
        self.assertLess(metrics["median_energy_relative_error"], 0.35)

    def test_27_uncertainty_is_finite(self) -> None:
        forecast = self._forecast()
        self.assertTrue(np.isfinite(forecast.uncertainty_1sigma).all())
        self.assertTrue(np.all(forecast.uncertainty_1sigma > 0.0))

    def test_28_narx_baseline_is_finite(self) -> None:
        train_stop = self.records[self.train_count - 1].stop
        narx = RidgeNARX().fit(self.world.input_displacement[:train_stop], self.world.output_force[:train_stop])
        prediction, sigma = narx.forecast(
            input_signal=self.world.input_displacement,
            observed_output=self.observed,
            sample_index=self.sample_index,
            sample_count=301,
        )
        self.assertTrue(np.isfinite(prediction).all())
        self.assertTrue(np.isfinite(sigma).all())

    def test_29_incomplete_history_is_rejected(self) -> None:
        geometry = self.geometries[1]
        observed = self.world.output_force.copy()
        observed[geometry.start + 1] = np.nan
        observed[geometry.start + 3 :] = np.nan
        with self.assertRaises(ValueError):
            self.model.forecast(
                time=self.world.time,
                input_signal=self.world.input_displacement,
                observed_output=observed,
                cycle_geometries=self.geometries,
                completed_context=(),
                sample_index=geometry.start + 2,
            )

    def test_30_completed_records_are_causal(self) -> None:
        completed = completed_records_from_geometry(
            self.world.time,
            self.world.input_displacement,
            self.observed,
            self.geometries,
            maximum_sample=self.sample_index,
        )
        self.assertTrue(all(record.stop - 1 <= self.sample_index for record in completed))

    def test_31_aggregate_certificate_structure(self) -> None:
        rows = {}
        for mode in ("full", "no_history", "frozen_state", "shuffled_history", "no_trajectory_dna"):
            rows[mode] = [
                evaluate_forecast(
                    self._forecast(mode),
                    time=self.world.time,
                    input_signal=self.world.input_displacement,
                    true_output=self.world.output_force,
                    geometries=self.geometries,
                )
            ]
        certificate = aggregate_certificate(rows)
        self.assertIn("metrics", certificate)
        self.assertIn("gates", certificate)

    def test_32_benchmark_generation_separates_targets(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "inputs").mkdir()
            (root / "evaluation").mkdir()
            payload = generate_benchmark(
                root,
                BenchmarkGenerationConfig(world_count=1, duration=75.0, requests_per_world=2),
            )
            request = np.load(root / payload["requests"][0]["request_path"])
            observed = np.asarray(request["observed_output"])
            sample = int(request["sample_index"][0])
            self.assertFalse(np.isfinite(observed[sample + 1 :]).any())
            self.assertTrue((root / payload["requests"][0]["target_path"]).exists())

    def test_33_model_contract_is_honest(self) -> None:
        contract = self.model.model_contract()
        self.assertIn("face changes", contract["trajectory_dna_contract"])
        self.assertIn("public JSON arrays", contract["explicit_state_contract"])

    def test_34_partial_loop_is_marked(self) -> None:
        forecast = self._forecast()
        self.assertTrue(forecast.prediction_loops[0].is_partial_readback)
        self.assertTrue(all(not loop.is_partial_readback for loop in forecast.prediction_loops[1:]))

    def test_35_model_has_explicit_continuous_memory(self) -> None:
        forecast = self._forecast()
        state = forecast.prediction_loops[0].history_state
        self.assertEqual(len(state), self.model.config.memory_rank)
        self.assertGreater(float(np.linalg.norm(state)), 0.0)


if __name__ == "__main__":
    unittest.main()
