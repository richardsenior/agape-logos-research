import ast
import hashlib
import json
from pathlib import Path
import unittest
import zipfile

from rnql_developmental_motor_trace_learner.report import build_report
from rnql_developmental_motor_trace_learner.serialization import plain

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class LockAndReleaseTests(unittest.TestCase):
    def test_parent_artifact_lock(self):
        lock = json.loads((ROOT / "PARENT_KERNEL_LOCK.json").read_text())
        parent = ROOT / lock["parent_artifact"]["path"]
        self.assertEqual(sha(parent), lock["parent_artifact"]["sha256"])

    def test_kernel_files_match_lock(self):
        lock = json.loads((ROOT / "PARENT_KERNEL_LOCK.json").read_text())
        for entry in lock["kernel_files"]:
            self.assertEqual(sha(ROOT / entry["path"]), entry["sha256"])

    def test_kernel_files_match_parent_zip_bytes(self):
        parent = ROOT / "sources" / "parent" / "RNQL_DEVELOPMENTAL_ACTION_ALGEBRA_LEARNER_v0_7.zip"
        with zipfile.ZipFile(parent) as archive:
            prefix = "RNQL_DEVELOPMENTAL_ACTION_ALGEBRA_LEARNER_v0_7/src/relational_kernel/"
            for path in sorted((ROOT / "src" / "relational_kernel").glob("*.py")):
                self.assertEqual(path.read_bytes(), archive.read(prefix + path.name))

    def test_source_lock(self):
        lock = json.loads((ROOT / "SOURCE_LOCK.json").read_text())
        for entry in lock["files"]:
            self.assertEqual(sha(ROOT / entry["path"]), entry["sha256"])

    def test_protocol_integrity_seal(self):
        seal = json.loads((ROOT / "PROTOCOL_SEAL.json").read_text())
        self.assertEqual(seal["temporal_status"], "POST_IMPLEMENTATION_INTEGRITY_SEAL_NOT_A_PREREGISTRATION")
        for entry in seal["files"]:
            self.assertEqual(sha(ROOT / entry["path"]), entry["sha256"])

    def test_no_float_literals_in_normative_engine(self):
        for path in (ROOT / "src" / "rnql_developmental_motor_trace_learner").glob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            floats = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, float)]
            self.assertEqual(floats, [], path.name)

    def test_repository_report_matches_live_report(self):
        saved = json.loads((ROOT / "reports" / "results.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, plain(build_report()))

    def test_release_manifest(self):
        manifest = json.loads((ROOT / "RELEASE_MANIFEST.json").read_text(encoding="utf-8"))
        for entry in manifest["files"]:
            path = ROOT / entry["path"]
            self.assertTrue(path.is_file(), entry["path"])
            self.assertEqual(path.stat().st_size, entry["bytes"])
            self.assertEqual(sha(path), entry["sha256"])
