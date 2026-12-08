from __future__ import annotations

import dataclasses
import math
import unittest

import relational_dimension_birth_atlas as model


class DimensionBirthMathTests(unittest.TestCase):
    def test_config_is_frozen_and_valid(self) -> None:
        cfg = model.frozen_config()
        self.assertEqual(cfg.profile_bins, 32)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            cfg.profile_bins = 16  # type: ignore[misc]

    def test_invalid_frequency_range_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            model.DimensionBirthConfig(frequency_min=0.3, frequency_max=0.2)

    def test_canonical_json_is_order_independent(self) -> None:
        left = model.canonical_json_bytes({"b": 2, "a": 1})
        right = model.canonical_json_bytes({"a": 1, "b": 2})
        self.assertEqual(left, right)

    def test_lattice_recognizes_second_harmonic(self) -> None:
        f = math.sqrt(2.0) - 1.0
        target = abs((2.0 * f + 0.5) % 1.0 - 0.5)
        generated, coefficients, distance = model.lattice_relation(target, [f])
        self.assertTrue(generated)
        self.assertIn(coefficients, {(-2,), (2,)})
        self.assertLess(distance, 1e-12)

    def test_lattice_recognizes_mixed_child(self) -> None:
        f1 = math.sqrt(2.0) - 1.0
        f2 = 2.0 - math.sqrt(3.0)
        target = abs(((f1 - f2) + 0.5) % 1.0 - 0.5)
        generated, coefficients, distance = model.lattice_relation(target, [f1, f2])
        self.assertTrue(generated)
        self.assertEqual(sum(abs(value) for value in coefficients), 2)
        self.assertLess(distance, 1e-12)

    def test_lattice_preserves_independent_module(self) -> None:
        f1 = math.sqrt(2.0) - 1.0
        f2 = 2.0 - math.sqrt(3.0)
        generated, _, distance = model.lattice_relation(f2, [f1])
        self.assertFalse(generated)
        self.assertGreater(distance, 0.01)

    def test_direct_frequency_fit_recovers_known_rotation(self) -> None:
        frequency = 0.271828
        rows = []
        for index in range(60):
            c = math.cos(2.0 * math.pi * frequency * index)
            s = math.sin(2.0 * math.pi * frequency * index)
            rows.append([2.0 * c + 0.2 * s, -0.3 * c + 1.5 * s, 0.8 * c - 0.4 * s])
        cfg = dataclasses.replace(
            model.frozen_config(),
            frequency_grid_points=121,
            frequency_refinement_rounds=1,
            null_permutations=0,
        )
        fit = model._fit_vertical_component(rows, 39, model._matrix_energy(rows), cfg, 0)
        self.assertAlmostEqual(fit.frequency, frequency, delta=0.002)
        self.assertGreater(fit.train_explained, 0.999)
        self.assertGreater(fit.test_explained, 0.999)
        self.assertGreater(fit.direct_balance, 0.5)

    def test_orderless_rows_do_not_have_automatic_holdout_pass(self) -> None:
        rng = __import__("random").Random(99)
        rows = [[rng.uniform(-1.0, 1.0) for _ in range(5)] for _ in range(60)]
        cfg = dataclasses.replace(
            model.frozen_config(),
            frequency_grid_points=81,
            frequency_refinement_rounds=0,
            null_permutations=2,
        )
        fit = model._fit_vertical_component(rows, 39, model._matrix_energy(rows), cfg, 0)
        passed, reasons = model._fit_passes(fit, cfg)
        self.assertFalse(passed)
        self.assertTrue(
            "HOLDOUT_HARMONIC_TRANSFER_TOO_LOW" in reasons
            or "ORDER_EXCESS_OVER_PERMUTATION_NULL_TOO_LOW" in reasons
        )

    def test_rotation_transport_exact_for_clean_circle(self) -> None:
        frequency = 0.173
        points = [
            (math.cos(2.0 * math.pi * frequency * index), math.sin(2.0 * math.pi * frequency * index))
            for index in range(50)
        ]
        transition, cocycle = model._rotation_transport_metrics(points, frequency)
        self.assertLess(transition, 1e-13)
        self.assertLess(cocycle, 1e-13)

    def test_delay_completion_creates_two_faces_from_scalar_rotation(self) -> None:
        frequency = 0.19
        rows = [[math.cos(2.0 * math.pi * frequency * index)] for index in range(80)]
        mode_a = [1.0]
        mode_b = [0.0]
        points = model._delay_completed_coordinates(rows, mode_a, mode_b, frequency)
        self.assertGreater(model._covariance_balance(points), 0.75)


class DimensionBirthIntegrationTests(unittest.TestCase):
    def test_short_sine_requires_no_birth(self) -> None:
        cfg = dataclasses.replace(model.frozen_config(), minimum_cells=18, null_permutations=1)
        analysis = model.analyze_dimension_birth_atlas(
            "SHORT_SINE",
            (lambda t: math.sin(t),),
            0.0,
            60.0 * math.pi,
            cfg,
        )
        self.assertEqual(
            analysis.report.status,
            "PASS_ONE_CORDON_ATLAS_NO_DIMENSION_BIRTH_REQUIRED",
        )
        self.assertEqual(analysis.report.intrinsic_atlas_dimension, 1)
        self.assertTrue(model.verify_report_integrity(analysis.report))

    def test_short_quasiperiodic_signal_births_one_dimension(self) -> None:
        cfg = dataclasses.replace(
            model.frozen_config(),
            minimum_cells=18,
            null_permutations=1,
            frequency_grid_points=121,
        )
        ratio = math.sqrt(2.0)
        analysis = model.analyze_dimension_birth_atlas(
            "SHORT_QUASI",
            (lambda t: math.sin(t) + 0.10 * math.sin(ratio * t + 0.3),),
            0.0,
            80.0 * math.pi,
            cfg,
        )
        self.assertEqual(
            analysis.report.status,
            "PASS_MULTI_CORDON_ATLAS_WITH_CANONICAL_DIMENSION_BIRTH",
        )
        self.assertEqual(analysis.report.independent_birth_count, 1)
        self.assertEqual(analysis.report.intrinsic_atlas_dimension, 2)
        frequency = next(
            item.frequency_cycles_per_cell
            for item in analysis.report.vertical_cordons
            if item.relation_rank_increment == 1
        )
        self.assertAlmostEqual(frequency, math.sqrt(2.0) - 1.0, delta=0.005)

    def test_report_mutation_breaks_integrity(self) -> None:
        cfg = dataclasses.replace(model.frozen_config(), minimum_cells=18, null_permutations=1)
        analysis = model.analyze_dimension_birth_atlas(
            "INTEGRITY_SINE",
            (lambda t: math.sin(t),),
            0.0,
            60.0 * math.pi,
            cfg,
        )
        mutated = dataclasses.replace(analysis.report, source_alias="MUTATED")
        self.assertFalse(model.verify_report_integrity(mutated))


if __name__ == "__main__":
    unittest.main()
