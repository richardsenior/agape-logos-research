import ast
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class IntegrityTests(unittest.TestCase):
    def test_parent_sources_are_byte_identical(self):
        lock = json.loads((ROOT / "PARENT_SOURCE_LOCK.json").read_text(encoding="utf-8"))
        self.assertTrue(lock["all_byte_match"])
        self.assertEqual(len(lock["files"]), 60)
        for rel, row in lock["files"].items():
            with self.subTest(path=rel):
                self.assertTrue(row["byte_match"])
                self.assertEqual(digest(ROOT / rel), row["child_sha256"])

    def test_source_lock(self):
        lock = json.loads((ROOT / "SOURCE_LOCK.json").read_text(encoding="utf-8"))
        for rel, expected in lock["files"].items():
            with self.subTest(path=rel):
                self.assertEqual(digest(ROOT / rel), expected)

    def test_protocol_seal(self):
        seal = json.loads((ROOT / "PROTOCOL_SEAL.json").read_text(encoding="utf-8"))
        self.assertIn("RETROSPECTIVE", seal["status"])
        for rel, expected in seal["files"].items():
            with self.subTest(path=rel):
                self.assertEqual(digest(ROOT / rel), expected)

    def test_packaged_data_mirrors_top_level(self):
        pairs = (
            ("data/GROUNDING_PROTOCOL.json", "src/rnql_grounded_operator_induction/data/grounding_protocol.json"),
            ("data/DEPENDENCY_EVIDENCE.json", "src/rnql_grounded_operator_induction/data/dependency_evidence.json"),
            ("data/ENGLISH_MICRO_BOOKS.jsonl", "src/rnql_grounded_operator_induction/data/english_micro_books.jsonl"),
        )
        for left, right in pairs:
            with self.subTest(left=left):
                self.assertEqual((ROOT / left).read_bytes(), (ROOT / right).read_bytes())

    def test_external_profile_artifact_not_bundled(self):
        self.assertFalse((ROOT / "sources" / "user_run" / "full_ud_2_18_results_v0_2_1_artifacts.zip").exists())
        registry = json.loads((ROOT / "SOURCE_REGISTRY.json").read_text(encoding="utf-8"))
        external = next(item for item in registry["sources"] if item["source_id"] == "FULL_UD_V0_2_1_ARTIFACTS")
        self.assertFalse(external["bundled"])

    def test_formal_registry_primes_are_unchanged(self):
        raw = json.loads((ROOT / "src/relational_native_query_language/data/formal_operator_registry.json").read_text(encoding="utf-8"))
        self.assertEqual([row["prime"] for row in raw["operators"]], [2, 3, 5, 7, 11, 13])
        self.assertFalse(raw["unit"]["prime"])
        self.assertEqual(raw["unit"]["number"], 1)

    def test_no_float_literals_in_new_normative_code(self):
        findings = []
        for path in (ROOT / "src/rnql_grounded_operator_induction").rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, float):
                    findings.append((str(path.relative_to(ROOT)), node.lineno, node.value))
        self.assertEqual(findings, [])

    def test_runtime_dependencies_empty(self):
        text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn("dependencies = []", text)

    def test_parent_result_is_pass(self):
        result = json.loads((ROOT / "sources/user_run/full_ud_2_18_results_v0_2_1.json").read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["dependency_feature_factorization"]["training_feature_count"], 8978)
