import unittest

from rnql_grounded_operator_induction.contrast_lane import evaluate_contrast_lane
from rnql_grounded_operator_induction.registry import load_sense_rules, operator_map
from rnql_grounded_operator_induction.type_lane import evaluate_type_lane
from rnql_grounded_operator_induction.model import Status


class TypeContrastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = {item.sense_id: item for item in load_sense_rules()}
        cls.operators = operator_map()

    def test_mierzyc_exact_type(self):
        rule = self.rules["PL_OBSERVE_MIERZYC_INSTRUMENT"]
        self.assertEqual(evaluate_type_lane(rule, self.operators["OBSERVE"]).status, Status.PASS)

    def test_wspomnienie_is_state_not_append(self):
        rule = self.rules["PL_MEMORY_WSPOMNIENIE_STATE"]
        self.assertEqual(evaluate_type_lane(rule, self.operators["MEMORY_APPEND"]).status, Status.BLOCK)

    def test_inny_is_predicate_not_difference_operator(self):
        rule = self.rules["PL_DIFFERENCE_INNY_PREDICATIVE"]
        self.assertEqual(evaluate_type_lane(rule, self.operators["DIFFERENCE"]).status, Status.BLOCK)

    def test_refine_contextual_frame_is_licensed(self):
        rule = self.rules["PL_REFINE_ROZWIJAC_TOKEN"]
        self.assertEqual(evaluate_contrast_lane(rule).status, Status.PASS)

    def test_result_noun_frame_is_rejected(self):
        rule = self.rules["PL_ORDER_NASTEPSTWO_STATE"]
        self.assertEqual(evaluate_contrast_lane(rule).status, Status.BLOCK)

    def test_measurement_polysemy_is_scoped(self):
        rule = self.rules["PL_OBSERVE_MIERZYC_INSTRUMENT"]
        lane = evaluate_contrast_lane(rule)
        self.assertEqual(lane.status, Status.PASS)
        self.assertIn("rod measures two metres", lane.evidence["negative"])
