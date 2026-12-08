import unittest

from relational_kernel.decision import Decision

from tests._fixture import controls


class ControlTests(unittest.TestCase):
    def test_time_warp_control(self):
        self.assertIs(controls()["UNSEEN_TIME_WARP_PRESERVES_GESTURE_CLASS"].status, Decision.PASS)

    def test_commutative_control_blocks(self):
        self.assertIs(controls()["FORCED_COMMUTATIVITY"].status, Decision.BLOCK)

    def test_p5_p7_collapse_blocks(self):
        self.assertIs(controls()["COLLAPSE_P5_AND_P7"].status, Decision.BLOCK)

    def test_internal_tower_closes(self):
        self.assertIs(controls()["LOWER_CENTRAL_SERIES_CLOSURE"].status, Decision.PASS)

    def test_one_generator_control(self):
        self.assertIs(controls()["ONE_GENERATOR_ALONE"].status, Decision.PASS)

    def test_prime_labels_are_gauge(self):
        self.assertIs(controls()["PRIME_ADDRESS_RELABELING_GAUGE"].status, Decision.PASS)
        self.assertFalse(controls()["PRIME_ADDRESS_RELABELING_GAUGE"].observed["twin_prime_gap_used_by_learner"])

    def test_removing_motor_trace_routes(self):
        self.assertIs(controls()["REMOVE_CONTINUOUS_MOTOR_TRACE"].status, Decision.ROUTE)

    def test_destroying_tangent_order_blocks(self):
        self.assertIs(controls()["DESTROY_TANGENT_ORDER"].status, Decision.BLOCK)

    def test_trace_reversal_is_inverse(self):
        self.assertIs(controls()["TRACE_REVERSAL_SELECTS_INVERSE"].status, Decision.PASS)

    def test_holdout_is_order_sensitive(self):
        self.assertIs(controls()["HOLDOUT_ORDER_SENSITIVITY"].status, Decision.PASS)
