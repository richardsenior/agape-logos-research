import unittest

from relational_kernel.decision import Decision

from rnql_developmental_motor_trace_learner.kernel_bridge import build_kernel_witness
from tests._fixture import model, report


class KernelAndReportTests(unittest.TestCase):
    def test_kernel_compiles_two_histories_to_one_token(self):
        witness = build_kernel_witness(model())
        self.assertEqual(witness["history_count"], 2)
        self.assertEqual(witness["token_count"], 1)

    def test_kernel_preserves_two_imprints(self):
        witness = build_kernel_witness(model())
        self.assertEqual(witness["imprint_count"], 2)
        self.assertEqual(witness["fiber_size"], 2)

    def test_runtime_verifies(self):
        witness = build_kernel_witness(model())
        self.assertTrue(witness["runtime_verified"])
        self.assertTrue(witness["runtime_ledger_closed"])

    def test_report_passes(self):
        self.assertIs(report()["status"], Decision.PASS)

    def test_report_declares_synthetic_status(self):
        self.assertEqual(report()["scientific_status"], "SYNTHETIC_NONCOMMUTATIVE_CONTINUOUS_MOTOR_TRACE_WITNESS")

    def test_prime_gap_not_used(self):
        self.assertFalse(report()["prime_address_boundary"]["twin_prime_gap_used"])

    def test_pre_unblind_fingerprint_present(self):
        self.assertEqual(len(report()["pre_unblind_fingerprint"]), 64)

    def test_two_motor_generators_give_four_coordinate_normal_form(self):
        normal = report()["noncommutative_algebra"]["normal_form"]
        self.assertEqual(normal["unique_state_count"], 625)
        self.assertEqual(normal["formula"], "P2^a P3^b P5^c P7^d")
