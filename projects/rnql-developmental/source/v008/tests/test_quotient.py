import unittest

from relational_kernel.decision import Decision

from rnql_developmental_motor_trace_learner.group import enumerate_hidden_group
from rnql_developmental_motor_trace_learner.world import center_views
from tests._fixture import model


class QuotientTests(unittest.TestCase):
    def test_quotient_passes(self):
        self.assertIs(model().quotient.status, Decision.PASS)

    def test_quotient_has_625_states(self):
        self.assertEqual(model().quotient.cluster_count, 625)

    def test_every_cluster_has_members(self):
        self.assertTrue(all(cluster.member_count > 0 for cluster in model().quotient.clusters))

    def test_view_zero_is_not_injective(self):
        states = enumerate_hidden_group()
        self.assertLess(len({center_views(state)[0] for state in states}), len(states))

    def test_view_one_is_not_injective(self):
        states = enumerate_hidden_group()
        self.assertLess(len({center_views(state)[1] for state in states}), len(states))

    def test_joint_views_are_injective(self):
        states = enumerate_hidden_group()
        self.assertEqual(len({center_views(state) for state in states}), len(states))

    def test_nuisance_gap_is_strict(self):
        self.assertLess(model().identity.within_radius, model().identity.world_change_floor)
