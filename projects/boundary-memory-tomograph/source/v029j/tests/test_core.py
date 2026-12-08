#!/usr/bin/env python3
from __future__ import annotations

import unittest

import numpy as np

from tomograph_core import (
    Thresholds,
    block_hankel,
    canonical_matching,
    choose_entropy_port,
    derivative_pass,
    estimate_memory_order,
    fit_derivative_braid,
    macro_partitions,
    pair_basis,
    pair_role_matrix,
    perfect_matchings,
)


class CoreTests(unittest.TestCase):
    def test_perfect_matching_count_for_eight_ports(self) -> None:
        matchings = perfect_matchings(range(8))
        self.assertEqual(len(matchings), 105)
        self.assertEqual(len(set(matchings)), 105)

    def test_macro_partition_count(self) -> None:
        self.assertEqual(len(macro_partitions(4)), 3)

    def test_pair_role_basis_is_orthonormal(self) -> None:
        matching = ((0, 3), (1, 7), (2, 5), (4, 6))
        basis = pair_role_matrix(matching)
        self.assertTrue(np.allclose(basis.T @ basis, np.eye(8), atol=1e-12))

    def test_common_difference_snapshot_cancellation(self) -> None:
        common, difference = pair_basis(((1, 6),), port_count=8)
        c, d = common[0], difference[0]
        combined = np.outer(c, c) + np.outer(d, d)
        expected = np.zeros((8, 8))
        expected[1, 1] = expected[6, 6] = 1.0
        self.assertTrue(np.allclose(combined, expected, atol=1e-12))

    @staticmethod
    def derivative_tensor(transition: np.ndarray, horizon: int = 12) -> np.ndarray:
        out = np.zeros((horizon, 4, 4), dtype=float)
        kernel = np.array([[1.0, 0.25], [-0.18, 0.9]], dtype=float)
        for lag in range(1, horizon):
            out[lag][np.ix_([1, 3], [1, 3])] = np.linalg.matrix_power(transition, lag - 1) @ kernel
        return out

    def test_derivative_rotation_passes(self) -> None:
        radius, phase = 0.78, 0.41
        transition = radius * np.array(
            [[np.cos(phase), -np.sin(phase)], [np.sin(phase), np.cos(phase)]], dtype=float
        )
        fit = fit_derivative_braid(self.derivative_tensor(transition))
        self.assertTrue(derivative_pass(fit))
        self.assertLess(abs(fit["radius"] - radius), 1e-10)
        self.assertLess(abs(fit["phase_abs"] - phase), 1e-10)
        self.assertLess(fit["discriminant"], 0.0)

    def test_real_spectrum_correlation_is_not_derivative(self) -> None:
        transition = np.array([[0.70, 0.11], [0.11, 0.68]], dtype=float)
        fit = fit_derivative_braid(self.derivative_tensor(transition))
        self.assertFalse(derivative_pass(fit))
        self.assertGreater(fit["discriminant"], 0.0)

    def test_hankel_rank_one_memory(self) -> None:
        horizon = 12
        markov = np.zeros((horizon, 1, 1), dtype=float)
        markov[0, 0, 0] = -1.0
        for k in range(1, horizon):
            markov[k, 0, 0] = 0.83 ** (k - 1)
        h = block_hankel(markov, block_rows=5)
        self.assertEqual(np.linalg.matrix_rank(h, tol=1e-10), 1)
        est = estimate_memory_order(markov, Thresholds(hankel_relative=1e-8, hankel_absolute=1e-10))
        self.assertEqual(est["order"], 1)

    def test_entropy_probe_begins_with_lowest_port_under_symmetry(self) -> None:
        candidates = perfect_matchings(range(8))
        self.assertEqual(choose_entropy_port(candidates), 0)
        reduced = [m for m in candidates if (0, 1) in canonical_matching(m)]
        self.assertEqual(len(reduced), 15)
        self.assertEqual(choose_entropy_port(reduced, {0, 1}), 2)


if __name__ == "__main__":
    unittest.main()
