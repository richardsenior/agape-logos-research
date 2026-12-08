import unittest

from relational_kernel.decision import Decision

from rnql_developmental_motor_trace_learner.learner import predict_holdout
from tests._fixture import holdout, model, world


class HoldoutTests(unittest.TestCase):
    def test_holdout_passes(self):
        self.assertIs(holdout().status, Decision.PASS)

    def test_all_episodes_classified(self):
        self.assertEqual(holdout().episode_classification_correct, holdout().episode_classification_total)
        self.assertEqual(holdout().episode_classification_total, 432)

    def test_all_word_endpoints_predicted(self):
        self.assertEqual(holdout().endpoint_predictions_correct, 54)
        self.assertEqual(holdout().endpoint_predictions_total, 54)

    def test_every_word_result_passes(self):
        self.assertTrue(all(item.status is Decision.PASS for item in holdout().word_results))

    def test_commutator_words_are_in_holdout(self):
        ids = {item.probe_id for item in holdout().word_results}
        self.assertTrue(any("COMMUTATOR_C" in item for item in ids))
        self.assertTrue(any("NESTED_D" in item for item in ids))

    def test_closure_word_is_in_holdout(self):
        self.assertTrue(any("CLOSURE_E" in item.probe_id for item in holdout().word_results))

    def test_predictions_do_not_accept_hidden_truth(self):
        predictions = predict_holdout(model(), world().holdout_streams)
        self.assertEqual(len(predictions), 54)
        self.assertTrue(all(predicted == observed for _, _, predicted, observed in predictions))

    def test_ab_and_ba_have_different_endpoints(self):
        predictions = {source: observed for source, _, _, observed in predict_holdout(model(), world().holdout_streams)}
        for index in range(9):
            self.assertNotEqual(predictions[f"HOLDOUT_S{index:02d}_AB"], predictions[f"HOLDOUT_S{index:02d}_BA"])
