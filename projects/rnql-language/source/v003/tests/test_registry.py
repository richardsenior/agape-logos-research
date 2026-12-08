import unittest

from rnql_grounded_operator_induction.registry import load_formal_operators, load_sense_rules


class RegistryTests(unittest.TestCase):
    def test_formal_primes_unchanged(self):
        operators = load_formal_operators()
        self.assertEqual([item.prime for item in operators], [2, 3, 5, 7, 11, 13])

    def test_operator_ids_unchanged(self):
        self.assertEqual(
            [item.operator_id for item in load_formal_operators()],
            ["DIFFERENCE", "MEDIATION", "REFINE", "ORDER", "OBSERVE", "MEMORY_APPEND"],
        )

    def test_sense_rule_count(self):
        self.assertEqual(len(load_sense_rules()), 12)

    def test_sense_ids_unique(self):
        ids = [item.sense_id for item in load_sense_rules()]
        self.assertEqual(len(ids), len(set(ids)))

    def test_lemma_is_not_promotion_unit(self):
        rules = load_sense_rules()
        self.assertTrue(all(item.frame_id for item in rules))
        self.assertTrue(any(item.lemma == "widzieć" for item in rules))
