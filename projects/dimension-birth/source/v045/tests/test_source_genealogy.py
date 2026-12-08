from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SourceGenealogyTests(unittest.TestCase):
    def test_parent_file_exists(self) -> None:
        self.assertTrue((ROOT / "parents" / "relational_stereo_cordon.py").is_file())

    def test_source_genealogy_hashes(self) -> None:
        genealogy_path = ROOT / "SOURCE_GENEALOGY.json"
        if not genealogy_path.exists():
            self.skipTest("genealogy is generated during release assembly")
        genealogy = json.loads(genealogy_path.read_text(encoding="utf-8"))
        for item in genealogy["sources"]:
            path = ROOT / item["path"]
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(digest, item["sha256"], item["path"])


if __name__ == "__main__":
    unittest.main()
