import unittest
from collections import Counter

from rnql_grounded_operator_induction.gate import all_decisions
from rnql_grounded_operator_induction.model import Status


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.decisions = all_decisions()
        cls.by_id = {item.sense_id: item for item in cls.decisions}

    def test_no_corpus_alias_is_promoted(self):
        self.assertEqual(sum(item.promoted for item in self.decisions), 0)

    def test_summary(self):
        counts = Counter(item.status for item in self.decisions)
        self.assertEqual(counts[Status.ROUTE], 7)
        self.assertEqual(counts[Status.BLOCK], 5)
        self.assertEqual(counts[Status.PASS], 0)

    def test_mierzyc_routes_not_promotes(self):
        item = self.by_id["PL_OBSERVE_MIERZYC_INSTRUMENT"]
        self.assertEqual(item.status, Status.ROUTE)
        self.assertFalse(item.promoted)

    def test_rozwijac_routes(self):
        self.assertEqual(self.by_id["PL_REFINE_ROZWIJAC_TOKEN"].status, Status.ROUTE)

    def test_wspomnienie_blocks_as_operation(self):
        self.assertEqual(self.by_id["PL_MEMORY_WSPOMNIENIE_STATE"].status, Status.BLOCK)

    def test_each_token_id_unique(self):
        ids = [item.token_id for item in self.decisions]
        self.assertEqual(len(ids), len(set(ids)))
