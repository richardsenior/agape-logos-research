#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from src.core import canonical_json, sha256_bytes

ROOT = Path(__file__).resolve().parent
checks: list[tuple[bool, str]] = []


def check(condition: bool, description: str) -> None:
    checks.append((bool(condition), description))


def load(rel: str) -> Any:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    required = [
        "REPORT_PL.md", "RESULTS_AT_A_GLANCE_PL.md", "README_PL.md", "FROZEN_EXTERNAL_BRANCHES.md",
        "evaluate_blind_challenge.py", "src/core.py", "public/CHALLENGE.json", "private/TRUTH.json",
        "results/PREDICTIONS.json", "results/UNBLIND_SCORE.json", "results/ROBUSTNESS_AUDIT.json",
        "results/RELATIONAL_BED_EMERGENCE.json", "results/SELF_DECOMPOSITION_CERTIFICATES.json",
        "results/MRK_RAW_STREAM_GENEALOGY.graphml", "protocol/EVALUATOR_FREEZE.json",
        "protocol/PREDICTIONS_RERUN.json", "parent/MRK_DUAL_HELIX_MULTIVIEW_CODE_GATE_v0_29D.zip",
    ]
    for rel in required:
        check((ROOT / rel).is_file(), f"required file exists: {rel}")

    freeze = load("protocol/EVALUATOR_FREEZE.json")
    aggregate = hashlib.sha256()
    for row in freeze["files"]:
        path = ROOT / row["file"]
        data = path.read_bytes()
        check(hashlib.sha256(data).hexdigest() == row["sha256"], f"frozen file hash: {row['file']}")
        check(len(data) == row["bytes"], f"frozen file size: {row['file']}")
        aggregate.update(row["file"].encode("utf-8") + b"\0" + data + b"\0")
    check(aggregate.hexdigest() == freeze["evaluator_sha256"], "aggregate evaluator freeze hash")

    challenge = load("public/CHALLENGE.json")
    check(challenge["evaluator_sha256"] == freeze["evaluator_sha256"], "challenge points to frozen evaluator")
    check(challenge["world_count"] == 24 == len(challenge["worlds"]), "challenge contains 24 worlds")
    for item in challenge["worlds"]:
        path = ROOT / "public" / item["file"]
        check(sha(path) == item["sha256"], f"public world hash: {item['world_id']}")
        world = load(f"public/{item['file']}")
        keys = set(world)
        forbidden = {"node_count", "edges", "relation", "d", "q", "candidates", "observed_loop", "cocycle_replicates", "session_type"}
        check(not (keys & forbidden), f"no top-level structural aid: {item['world_id']}")
        check(keys == {"schema", "world_id", "sessions"}, f"minimal public schema: {item['world_id']}")
        check(all(set(session) <= {"session_id", "states", "fiber"} for session in world["sessions"]), f"sessions contain only raw fields: {item['world_id']}")

    truth = load("private/TRUTH.json")
    commitment = load("public/TRUTH_COMMITMENT.json")
    truth_hash = sha256_bytes(canonical_json(truth).encode("utf-8"))
    check(truth_hash == commitment["truth_canonical_sha256"], "truth commitment verified")
    check(truth_hash == challenge["truth_commitment_sha256"], "challenge truth commitment verified")
    check(truth["evaluator_sha256"] == freeze["evaluator_sha256"], "truth references frozen evaluator")

    pred_commit = load("results/PREDICTIONS_COMMITMENT.json")
    check(sha(ROOT / "results/PREDICTIONS.json") == pred_commit["sha256"], "predictions commitment verified")
    check((ROOT / "results/PREDICTIONS.json").read_bytes() == (ROOT / "protocol/PREDICTIONS_RERUN.json").read_bytes(), "committed predictions reproduce byte-for-byte")
    predictions = load("results/PREDICTIONS.json")
    check(predictions["world_count"] == 24 == len(predictions["predictions"]), "prediction count 24")

    score = load("results/UNBLIND_SCORE.json")
    check(score["truth_commitment_verified"], "unblind truth commitment flag")
    check(score["exact_worlds"] == score["world_count"] == 24, "blind exact worlds 24/24")
    check(score["exact_world_accuracy"] == 1.0, "blind exact accuracy 1.0")
    check(score["false_axis_birth"] == 0, "zero false promoted axis births")
    for axis, row in score["axis_scores"].items():
        check(row["accuracy"] == 1.0, f"axis accuracy 1.0: {axis}")
    for row in score["rows"]:
        check(row["world_exact"], f"world exact after unblind: {row['world_id']}")

    evaluator_text = (ROOT / "evaluate_blind_challenge.py").read_text(encoding="utf-8")
    core_text = (ROOT / "src/core.py").read_text(encoding="utf-8")
    check("src.generation" not in evaluator_text and "generation" not in core_text, "evaluator has no generator import")
    check("private/TRUTH" not in evaluator_text and "private/TRUTH" not in core_text, "evaluator has no truth access")
    check("candidates" not in load("public/CHALLENGE.json"), "challenge has no transform candidates")

    certs = load("results/SELF_DECOMPOSITION_CERTIFICATES.json")["certificates"]
    check(len(certs) == 11, "eleven self-decomposition certificates")
    for cert in certs:
        check(cert["loop_order"] == 6, f"loop order six: {cert['world_id']}")
        check(cert["orbit_count"] == 12, f"twelve orbits: {cert['world_id']}")
        check(cert["K_equals_H3"] and cert["R_equals_H4"] and cert["H_equals_KR_equals_RK"], f"self-decomposition identities: {cert['world_id']}")

    bed = load("results/RELATIONAL_BED_EMERGENCE.json")
    check(bed["replicates"] == 24, "bed emergence has 24 replicates")
    check(bed["never_sealed"] == 0, "all bed replicates eventually seal")
    check(bed["minimum_first_seal"] == 1280, "minimum first seal 1280")
    check(bed["median_first_seal"] == 1792.0, "median first seal 1792")
    check(bed["maximum_first_seal"] == 3072, "maximum first seal 3072")
    rates = [row["seal_rate"] for row in bed["by_budget"]]
    check(all(a <= b for a, b in zip(rates, rates[1:])), "bed seal rate is nondecreasing")
    check(rates[-1] == 1.0, "bed final seal rate 100 percent")

    robustness = load("results/ROBUSTNESS_AUDIT.json")
    check(robustness["row_count"] == len(robustness["rows"]) == 26, "robustness row count")
    high_failure_outcomes = []
    for row in robustness["rows"]:
        if row["accuracy"] < 1.0:
            high_failure_outcomes.extend(row["outcomes"].keys())
    check("TRANSFORM_EXTEND_C4" not in high_failure_outcomes, "noise failures do not create C4 transform")

    tests_log = (ROOT / "protocol/09_TESTS.log").read_text(encoding="utf-8")
    check("8/8 tests passed" in tests_log, "8/8 frozen-core tests passed")

    provenance = load("protocol/PARENT_PROVENANCE.json")
    parent = ROOT / provenance["parent_file"]
    check(sha(parent) == provenance["sha256"], "parent v0.29D hash verified")
    check(parent.stat().st_size == provenance["bytes"], "parent v0.29D size verified")

    for path in sorted((ROOT / "figures").glob("*.svg")):
        try:
            root = ET.parse(path).getroot()
            check(root.tag.endswith("svg"), f"valid SVG: {path.name}")
        except Exception:
            check(False, f"valid SVG: {path.name}")
    check(len(list((ROOT / "figures").glob("*.svg"))) == 7, "seven SVG figures")

    try:
        nx_path = ROOT / "results/MRK_RAW_STREAM_GENEALOGY.graphml"
        ET.parse(nx_path)
        check(True, "GraphML is well-formed XML")
    except Exception:
        check(False, "GraphML is well-formed XML")

    manifest = load("MANIFEST_SHA256.json")
    for row in manifest["files"]:
        path = ROOT / row["path"]
        check(path.is_file(), f"manifest file exists: {row['path']}")
        if path.is_file():
            check(path.stat().st_size == row["bytes"], f"manifest size: {row['path']}")
            check(sha(path) == row["sha256"], f"manifest hash: {row['path']}")

    passed = sum(ok for ok, _ in checks)
    lines = [f"MRK RAW STREAM RELATIONAL BED GATE v0.29E", f"PASS {passed}/{len(checks)}" if passed == len(checks) else f"FAIL {passed}/{len(checks)}", ""]
    lines.extend(("PASS " if ok else "FAIL ") + description for ok, description in checks)
    (ROOT / "WERYFIKACJA_PAKIETU.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[1])
    if passed != len(checks):
        for ok, description in checks:
            if not ok:
                print("FAIL", description)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
