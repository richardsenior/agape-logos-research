import unittest

from rnql_grounded_operator_induction.report import build_report


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_report()

    def test_report_decision(self):
        self.assertEqual(self.report["decision"], "PASS")

    def test_report_has_zero_promotions(self):
        self.assertEqual(self.report["candidate_summary"]["promoted_sense_rules"], 0)

    def test_book_bridge_passes(self):
        self.assertEqual(self.report["book_world_bridge"]["status"], "PASS")

    def test_semantic_fiber_routes(self):
        self.assertEqual(self.report["semantic_codec"]["difference_without_context"]["status"], "ROUTE")

    def test_kernel_compiles_evidence_order(self):
        self.assertEqual(self.report["kernel_bridge"]["token_count"], 1)
