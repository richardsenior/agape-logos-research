import unittest

from rnql_grounded_operator_induction.book_bridge import (
    bridge_witness,
    build_frame_atlas,
    load_micro_books,
    parse_controlled_english,
    round_trip,
)
from rnql_grounded_operator_induction.model import Status


class BookBridgeTests(unittest.TestCase):
    def test_six_grounded_round_trips(self):
        report = bridge_witness()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(len(report["round_trips"]), 6)
        self.assertTrue(all(item["status"] == "PASS" for item in report["round_trips"]))

    def test_unknown_sentence_returns_route(self):
        parsed = parse_controlled_english("The model develops a theory.")
        self.assertEqual(parsed.status, Status.ROUTE)
        self.assertEqual(len(parsed.frames), 0)

    def test_difference_parse(self):
        parsed = parse_controlled_english("What is the difference between A and B?")
        self.assertEqual(parsed.status, Status.PASS)
        self.assertEqual(parsed.frames[0].operator_id, "DIFFERENCE")

    def test_round_trip_token_identity(self):
        result = round_trip("Observe hydrogen through spectrometer O.")
        self.assertEqual(result["status"], "PASS")

    def test_micro_book_atlas_counts(self):
        atlas = build_frame_atlas(load_micro_books())
        self.assertEqual(atlas["sentences"], 18)
        self.assertEqual(atlas["books"], 4)
        self.assertEqual(atlas["frame_counts"]["OBSERVE"], 2)

    def test_micro_book_claim_boundary(self):
        atlas = build_frame_atlas(load_micro_books())
        self.assertIn("NOT_A_MODEL_TRAINED_ON_5000_BOOKS", atlas["claim_boundary"])
