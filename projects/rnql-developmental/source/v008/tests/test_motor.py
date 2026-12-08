import unittest
from dataclasses import fields

from relational_kernel.decision import Decision

from rnql_developmental_motor_trace_learner.model import TraceSample
from rnql_developmental_motor_trace_learner.motor import (
    canonical_signature,
    discover_identity,
    discover_rest_point,
    reverse_signature,
    segment_streams,
)
from rnql_developmental_motor_trace_learner.world import hidden_signature_map, rendered_gesture
from tests._fixture import model, world


class MotorTraceTests(unittest.TestCase):
    def test_input_schema_has_no_action_id(self):
        self.assertNotIn("action_id", {field.name for field in fields(TraceSample)})

    def test_rest_point_is_discovered(self):
        self.assertEqual(discover_rest_point(world().train_streams), (0, 0))

    def test_segmentation_passes(self):
        self.assertIs(model().segmentation.status, Decision.PASS)

    def test_episode_count(self):
        self.assertEqual(len(model().segmentation.episodes), 3125)

    def test_five_gesture_classes(self):
        self.assertEqual(model().segmentation.signature_count, 5)

    def test_identity_is_inferred_from_effect(self):
        self.assertIs(model().identity.status, Decision.PASS)
        self.assertEqual(model().identity.within_radius, 4)
        self.assertGreater(model().identity.world_change_floor, 900)

    def test_scale_and_dwell_invariance_for_all_hidden_gestures(self):
        for _, name in hidden_signature_map():
            training = canonical_signature(rendered_gesture(name, 17, holdout=False))
            holdout = canonical_signature(rendered_gesture(name, 999, holdout=True))
            self.assertEqual(training, holdout, name)

    def test_reverse_square_is_distinct(self):
        forward = canonical_signature(rendered_gesture("A", 0))
        backward = canonical_signature(rendered_gesture("A_INV", 0))
        self.assertEqual(reverse_signature(forward), backward)
        self.assertNotEqual(forward, backward)

    def test_motor_episodes_are_closed(self):
        self.assertTrue(all(episode.sample_count >= 3 for episode in model().segmentation.episodes))

    def test_identity_band_is_unique(self):
        identity = discover_identity(segment_streams(world().train_streams))
        low = [band for band in identity.bands if band.max_distance <= identity.within_radius]
        self.assertEqual(len(low), 1)
