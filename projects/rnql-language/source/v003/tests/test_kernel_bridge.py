import unittest

from rnql_grounded_operator_induction.kernel_bridge import compile_evidence_orders


class KernelBridgeTests(unittest.TestCase):
    def test_two_orders_one_token_two_imprints(self):
        result = compile_evidence_orders({"operator_id": "OBSERVE", "status": "ROUTE"})
        self.assertEqual(result["history_count"], 2)
        self.assertEqual(result["token_count"], 1)
        self.assertEqual(result["fiber_size"], 2)
        self.assertEqual(len(set(result["imprints"])), 2)
