import json
from pathlib import Path
import tempfile
import unittest

from rnql_grounded_operator_induction.cli import main


class CliTests(unittest.TestCase):
    def test_report_command(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "report.json"
            self.assertEqual(main(["report", "--output", str(target)]), 0)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["version"], "0.3.0")

    def test_gate_command(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "gate.json"
            self.assertEqual(
                main(["gate", "PL_OBSERVE_MIERZYC_INSTRUMENT", "--output", str(target)]),
                0,
            )
            self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["status"], "ROUTE")

    def test_ask_en_command(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "answer.json"
            self.assertEqual(
                main(["ask-en", "Observe hydrogen through spectrometer O.", "--output", str(target)]),
                0,
            )
            self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["status"], "PASS")

    def test_books_atlas_command(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "frames.jsonl"
            source.write_text(
                '{"book_id":"b","sentence_id":"s","text":"x","frame":"OBSERVE","roles":{"input":"x"}}\n',
                encoding="utf-8",
            )
            target = Path(directory) / "atlas.json"
            self.assertEqual(main(["books-atlas", "--input", str(source), "--output", str(target)]), 0)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["sentences"], 1)
