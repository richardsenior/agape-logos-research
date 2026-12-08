import unittest

from rnql_grounded_operator_induction.dependency_lane import load_dependency_evidence, evaluate_dependency_lane
from rnql_grounded_operator_induction.registry import load_sense_rules
from rnql_grounded_operator_induction.model import Status


class DependencyLaneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = load_dependency_evidence()
        cls.rules = {item.sense_id: item for item in load_sense_rules()}

    def test_source_result_passed(self):
        self.assertEqual(self.evidence["source"]["result_status"], "PASS")

    def test_full_profiles_not_bundled(self):
        self.assertFalse(self.evidence["source"]["full_profile_dump_bundled"])

    def test_evidence_has_all_rules(self):
        self.assertEqual(len(self.evidence["decisions"]), len(self.rules))

    def test_inny_is_nonunique(self):
        lane = evaluate_dependency_lane(self.rules["PL_DIFFERENCE_INNY_PREDICATIVE"])
        self.assertEqual(lane.status, Status.ROUTE)
        self.assertFalse(lane.evidence["dominance"]["pud_holdout"]["structural"])

    def test_mierzyc_is_positive_but_nonunique(self):
        lane = evaluate_dependency_lane(self.rules["PL_OBSERVE_MIERZYC_INSTRUMENT"])
        self.assertEqual(lane.status, Status.ROUTE)
        self.assertTrue(lane.evidence["positive_overlap"])

    def test_absent_posredniczyc_has_no_overlap(self):
        lane = evaluate_dependency_lane(self.rules["PL_MEDIATION_POSREDNICZYC_ACTION"])
        self.assertEqual(lane.status, Status.BLOCK)
