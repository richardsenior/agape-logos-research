import unittest

from rnql_developmental_motor_trace_learner.group import (
    HIDDEN_A,
    HIDDEN_B,
    HIDDEN_C,
    HIDDEN_D,
    commutator,
    enumerate_hidden_group,
    identity,
    inverse,
    multiply,
    normal_form_states,
    order,
    verify_hidden_witness,
)


class GroupTests(unittest.TestCase):
    def test_group_has_625_states(self):
        self.assertEqual(len(enumerate_hidden_group()), 625)

    def test_hidden_generators_have_order_five(self):
        self.assertEqual(tuple(order(item) for item in (HIDDEN_A, HIDDEN_B, HIDDEN_C, HIDDEN_D)), (5, 5, 5, 5))

    def test_first_commutator_is_nontrivial(self):
        self.assertNotEqual(HIDDEN_C, identity())

    def test_nested_commutator_is_nontrivial(self):
        self.assertNotEqual(HIDDEN_D, identity())

    def test_second_generator_commutes_with_first_commutator(self):
        self.assertEqual(commutator(HIDDEN_B, HIDDEN_C), identity())

    def test_nested_commutator_is_central_with_a(self):
        self.assertEqual(commutator(HIDDEN_A, HIDDEN_D), identity())

    def test_nested_commutator_is_central_with_b(self):
        self.assertEqual(commutator(HIDDEN_B, HIDDEN_D), identity())

    def test_inverse_is_exact(self):
        self.assertEqual(multiply(HIDDEN_A, inverse(HIDDEN_A)), identity())

    def test_normal_form_is_unique(self):
        normal = normal_form_states(HIDDEN_A, HIDDEN_B, HIDDEN_C, HIDDEN_D)
        self.assertEqual(len({value for _, value in normal}), 625)

    def test_hidden_witness_is_closed(self):
        witness = verify_hidden_witness()
        self.assertTrue(witness["comm_A_D_identity"])
        self.assertEqual(witness["normal_form_count"], 625)
