import unittest

from rnql_grounded_operator_induction.model import Status
from rnql_grounded_operator_induction.registry import load_formal_operators
from rnql_grounded_operator_induction.witnesses import evaluate_witness_lane


class WitnessTests(unittest.TestCase):
    def test_all_six_witnesses_pass(self):
        for operator in load_formal_operators():
            with self.subTest(operator=operator.operator_id):
                self.assertEqual(evaluate_witness_lane(operator.operator_id).status, Status.PASS)

    def test_difference_is_antisymmetric(self):
        evidence = evaluate_witness_lane("DIFFERENCE").evidence["evidence"]
        self.assertTrue(evidence["antisymmetric"])

    def test_mediation_ledger_closes(self):
        evidence = evaluate_witness_lane("MEDIATION").evidence["evidence"]
        self.assertEqual(evidence["ledger_total"], 0)

    def test_refine_does_not_invent_missing_detail(self):
        evidence = evaluate_witness_lane("REFINE").evidence["evidence"]
        self.assertTrue(evidence["missing_context_blocked"])

    def test_order_is_noncommutative(self):
        evidence = evaluate_witness_lane("ORDER").evidence["evidence"]
        self.assertTrue(evidence["same_inventory"])
        self.assertTrue(evidence["distinct_history"])

    def test_observer_firewall_blocks_mismatch(self):
        evidence = evaluate_witness_lane("OBSERVE").evidence["evidence"]
        self.assertTrue(evidence["mismatch_blocked"])

    def test_memory_replay_is_deterministic(self):
        evidence = evaluate_witness_lane("MEMORY_APPEND").evidence["evidence"]
        self.assertTrue(evidence["deterministic_replay"])
