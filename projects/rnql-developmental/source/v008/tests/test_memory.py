import unittest

from relational_kernel.decision import Decision

from rnql_developmental_motor_trace_learner.memory import single_generator_creates_independent_direction
from tests._fixture import memory, model


class RelationMemoryTests(unittest.TestCase):
    def test_relation_occurs_in_every_state(self):
        self.assertEqual(memory().occurrence_count, 625)

    def test_external_context_fiber_has_125_states(self):
        self.assertEqual(memory().direct_context_count, 125)

    def test_memory_growth_is_monotone(self):
        counts = [count for _, count in memory().context_counts]
        self.assertEqual(counts, sorted(counts))

    def test_internal_generator_ids_are_p5_and_p7(self):
        self.assertEqual(memory().internal_generator_ids, ("P5_COMMUTATOR", "P7_NESTED_COMMUTATOR"))

    def test_conjugation_exposes_p5(self):
        self.assertIn("P3^-1 P2 P3", memory().conjugation_formula)
        self.assertIn("P5", memory().conjugation_formula)

    def test_one_generator_alone_creates_no_independent_direction(self):
        self.assertIs(single_generator_creates_independent_direction(model()), Decision.PASS)
