import unittest

from rnql_developmental_motor_trace_learner.group import HIDDEN_A, commutator, identity, power
from tests._fixture import report


class ScientificBoundaryTests(unittest.TestCase):
    def test_single_cyclic_family_is_abelian(self):
        for left in range(5):
            for right in range(5):
                self.assertEqual(commutator(power(HIDDEN_A, left), power(HIDDEN_A, right)), identity())

    def test_twin_prime_adjacency_is_not_an_input(self):
        self.assertFalse(report()["prime_address_boundary"]["twin_prime_gap_used"])

    def test_limitations_include_rest_point(self):
        self.assertTrue(any("rest point" in item for item in report()["limitations"]))

    def test_limitations_include_full_edge_coverage(self):
        self.assertTrue(any("covers every state edge" in item for item in report()["limitations"]))

    def test_no_neuron_claim(self):
        self.assertTrue(any("neuron" in item for item in report()["limitations"]))
