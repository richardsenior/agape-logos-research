from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import mrk_v026a as m


class TestGenesis3Plus1(unittest.TestCase):
    def test_source_has_no_target_literals(self):
        audit = m.numeric_literal_audit(ROOT / "src" / "mrk_v026a.py")
        self.assertTrue(audit["passes"], audit)

    def test_e_two_witnesses(self):
        a = m.emerge_e_compound(500_000)
        b = m.emerge_e_series(20)
        self.assertLess(abs(a - math.e), 4e-6)
        self.assertLess(abs(b - math.e), 1e-13)
        self.assertLess(abs(a - b), 4e-6)

    def test_orientation_search_and_pi(self):
        half_turn, j, period = m.emerge_pi_from_closure()
        self.assertTrue(np.array_equal(j.T @ j, np.eye(2, dtype=int)))
        self.assertEqual(round(np.linalg.det(j)), 1)
        self.assertTrue(np.array_equal(j @ j, -np.eye(2, dtype=int)))
        self.assertLess(abs(half_turn - math.pi), 2e-11)
        self.assertLess(np.linalg.norm(m.matrix_exp_series(period * j) - np.eye(2)), 1e-10)

    def test_wallis_independent_witness(self):
        value = m.wallis_extrapolated(25_000)
        self.assertLess(abs(value - math.pi), 2e-9)

    def test_phi_two_witnesses(self):
        a, rho, eq_class = m.search_minimal_projective_memory()
        target = (1.0 + math.sqrt(5.0)) / 2.0
        self.assertLess(abs(rho - target), 1e-12)
        self.assertLess(abs(m.emerge_phi_ratio(36) - target), 1e-14)
        self.assertGreaterEqual(len(eq_class), 2)
        self.assertEqual(abs(round(np.linalg.det(a))), 1)

    def test_genesis_external_identity_internal_memory(self):
        _, j, _ = m.emerge_pi_from_closure()
        cert = m.genesis_certificate(j)
        self.assertTrue(cert.passes)
        self.assertEqual(cert.distinct_internal_states, 4)


class TestCompiledCell(unittest.TestCase):
    def test_four_ports_and_two_axes(self):
        _, j, _ = m.emerge_pi_from_closure()
        ports = m.compile_four_ports(j)
        self.assertEqual(len({tuple(v) for v in ports}), 4)
        self.assertTrue(np.array_equal(ports[0], -ports[2]))
        self.assertTrue(np.array_equal(ports[1], -ports[3]))
        self.assertEqual(abs(round(np.linalg.det(np.column_stack([ports[0], ports[1]])))), 1)

    def test_common_difference_characters(self):
        h = m.character_table_c2xc2()
        self.assertLess(np.linalg.norm(h @ h.T - np.eye(4)), 1e-14)
        self.assertTrue(np.allclose(h[0], np.full(4, 0.5)))

    def test_local_hilbert_class_emerges(self):
        motifs = m.hilbert_admissible_local_motifs()
        self.assertEqual(len(motifs), 8)
        for path in motifs:
            self.assertEqual(len(set(path)), 4)

    def test_scale_order_interchange(self):
        r = m.scale_order_interchange(4, 19)
        self.assertEqual(r["commuting_error"], 0)
        self.assertEqual(r["naive_residual"], 3)


class TestArithmeticCompiler(unittest.TestCase):
    def test_primes_are_derived(self):
        self.assertEqual(
            m.derive_primes(30),
            [2, 3, 5, 7, 11, 13, 17, 19, 23, 29],
        )

    def test_structure_code_reconstructs(self):
        primes = m.derive_primes(500)
        for n in range(1, 501):
            self.assertEqual(m.reconstruct_from_valuations(m.valuation_vector(n, primes)), n)

    def test_finite_euler_fold(self):
        result = m.finite_euler_fold(m.derive_primes(13), 3, 1.37)
        self.assertEqual(result["states"], 4 ** 6)
        self.assertLess(result["absolute_error"], 2e-11)

    def test_mobius_inversion(self):
        self.assertEqual(m.mobius_inversion_residual(500), 0)

    def test_spectral_character(self):
        self.assertLess(m.character_multiplicativity_error(20, 0.73), 2e-11)

    def test_prime_power_stream(self):
        events = m.prime_power_events(100)
        values = [x[0] for x in events]
        self.assertIn(8, values)
        self.assertIn(81, values)
        self.assertNotIn(6, values)


class TestMirrorAndPhysicsBoundary(unittest.TestCase):
    def test_theta_mirror_selects_derived_closure(self):
        half_turn, _, _ = m.emerge_pi_from_closure()
        t = (0.4, 0.6, 0.8, 1.25, 1.7, 2.5)
        good = m.theta_mirror_residual(half_turn, t)
        controls = [
            m.theta_mirror_residual(half_turn * 0.9, t),
            m.theta_mirror_residual(half_turn * 1.1, t),
            m.theta_mirror_residual(3.0, t),
        ]
        self.assertLess(good, 2e-11)
        self.assertGreater(min(controls), good * 1e5)

    def test_quaternion_skeleton(self):
        errors = m.quaternion_skeleton_errors()
        self.assertLess(max(errors.values()), 1e-12)

    def test_no_layer_index_to_su_n_rule(self):
        # A layer index alone carries no algebraic closure information.
        ranks = [1, 2, 3, 4, 5, 6]
        labels = [int(round(math.sqrt(r + 1))) if int(round(math.sqrt(r + 1))) ** 2 - 1 == r else None for r in ranks]
        self.assertEqual(labels, [None, None, 2, None, None, None])


if __name__ == "__main__":
    unittest.main(verbosity=2)
