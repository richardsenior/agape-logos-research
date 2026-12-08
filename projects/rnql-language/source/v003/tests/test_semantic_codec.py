import unittest

from rnql_grounded_operator_induction.book_bridge import parse_controlled_english
from rnql_grounded_operator_induction.semantic_codec import communicate, compress_surface, unfold_frame


class SemanticCodecTests(unittest.TestCase):
    def test_surface_compresses_to_frame(self):
        result = compress_surface("What is the difference between A and B?")
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["frame"]["operator_id"], "DIFFERENCE")

    def test_difference_without_context_is_fiber(self):
        result = communicate("What is the difference between A and B?")
        self.assertEqual(result["status"], "ROUTE")
        self.assertEqual(len(result["world"]["realization_fiber"]), 2)

    def test_hydrogen_context_selects_one_realization(self):
        result = communicate(
            "What is the difference between J32 and J12?",
            {"environment": "VACUUM", "observer": "COMMON_F1_REGISTER"},
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(
            result["world"]["realization_fiber"][0]["realization_id"],
            "HYDROGEN_FREQUENCY_DIFFERENCE",
        )

    def test_bad_context_blocks(self):
        result = communicate(
            "What is the difference between A and B?",
            {"environment": "LIQUID_WATER", "observer": "EDGE_READBACK"},
        )
        self.assertEqual(result["status"], "BLOCK")

    def test_frame_unfold_is_not_sentence_reconstruction(self):
        parsed = parse_controlled_english("What is the difference between A and B?")
        result = unfold_frame(parsed.frames[0])
        self.assertEqual(result["status"], "ROUTE")
        self.assertTrue(all("ports" in item for item in result["realization_fiber"]))

    def test_cycle_identity(self):
        result = communicate("Record event E in memory.")
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["cycle_identity"])
