import unittest

from relational_kernel.decision import Decision

from rnql_developmental_motor_trace_learner.actions import (
    commutator,
    compose,
    identity_permutation,
    inverse_permutation,
    permutation_order,
)
from tests._fixture import model


class ActionAlgebraTests(unittest.TestCase):
    def test_vocabulary_passes(self):
        self.assertIs(model().vocabulary.status, Decision.PASS)

    def test_vocabulary_has_five_actions(self):
        self.assertEqual(len(model().vocabulary.actions), 5)

    def test_one_identity_action(self):
        self.assertEqual(sum(action.role == "IDENTITY" for action in model().vocabulary.actions), 1)

    def test_every_nonidentity_has_inverse(self):
        self.assertTrue(all(action.role == "IDENTITY" or action.inverse_action_id for action in model().vocabulary.actions))

    def test_action_maps_are_complete_permutations(self):
        for action in model().vocabulary.actions:
            self.assertEqual(len(action.permutation), 625)
            self.assertEqual(len(set(action.permutation)), 625)

    def test_algebra_passes(self):
        self.assertIs(model().algebra.status, Decision.PASS)

    def test_two_primitive_generators(self):
        self.assertEqual(len(model().algebra.primitive_action_ids), 2)

    def test_ab_and_ba_differ_everywhere(self):
        self.assertEqual(model().algebra.ab_ba_different_states, 625)

    def test_p5_and_p7_are_nontrivial(self):
        self.assertTrue(all(item.nontrivial for item in model().algebra.derived_generators))

    def test_p5_and_p7_have_order_five(self):
        self.assertEqual(tuple(item.order for item in model().algebra.derived_generators), (5, 5))

    def test_p5_and_p7_are_distinct(self):
        p5, p7 = (item.permutation for item in model().algebra.derived_generators)
        self.assertNotEqual(p5, p7)

    def test_lower_central_series_closes(self):
        by_id = {action.action_id: action for action in model().vocabulary.actions}
        first, second = (by_id[action_id].permutation for action_id in model().algebra.primitive_action_ids)
        p7 = model().algebra.derived_generators[1].permutation
        unit = identity_permutation(625)
        self.assertEqual(commutator(first, p7), unit)
        self.assertEqual(commutator(second, p7), unit)

    def test_normal_form_covers_carrier(self):
        self.assertEqual(model().algebra.normal_form_count, model().algebra.state_count)
        self.assertEqual(len(model().algebra.normal_form_coordinates), 625)

    def test_inverse_maps_cancel(self):
        by_id = {action.action_id: action for action in model().vocabulary.actions}
        for action in model().vocabulary.actions:
            if action.role == "IDENTITY":
                continue
            inverse = by_id[action.inverse_action_id].permutation
            self.assertEqual(compose(action.permutation, inverse), identity_permutation(625))
