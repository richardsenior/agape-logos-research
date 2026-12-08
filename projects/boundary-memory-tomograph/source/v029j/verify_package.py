#!/usr/bin/env python3
"""Independent consistency verification for MRK v0.29J."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import py_compile
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Callable

import numpy as np

ROOT = Path(__file__).resolve().parent


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


class Checks:
    def __init__(self) -> None:
        self.rows: list[tuple[str, bool, str]] = []

    def add(self, name: str, condition: bool, detail: str = "") -> None:
        self.rows.append((name, bool(condition), detail))
        if not condition:
            raise AssertionError(f"{name}: {detail}")

    @property
    def passed(self) -> int:
        return sum(x[1] for x in self.rows)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-write", action="store_true")
    args = parser.parse_args()
    c = Checks()

    required = [
        "README_PL.md", "REPORT_PL.md", "RESULTS_AT_A_GLANCE_PL.md", "PARENT_LINEAGE.json",
        "tomograph_core.py", "boundary_oracle.py", "generate_blind_challenge.py",
        "evaluate_blind_challenge.py", "unblind_score.py", "run_additional_audits.py",
        "build_reports.py", "make_conceptual_figures.py", "run_gate.py", "verify_package.py",
        "data/EVALUATOR_BUNDLE.sha256", "data/PUBLIC_METADATA.json", "data/BLIND_PROTOCOL.json",
        "private/HIDDEN_BOUNDARY_RESPONSES.npz", "private/TRUTH.json",
        "results/PREDICTIONS.json", "results/PREDICTIONS.sha256", "results/UNBLIND_SCORE.json",
        "results/UNBLIND_WORLD_SCORE.csv", "results/UNBLIND_GROUP_SCORE.csv",
        "results/WORLD_PREDICTIONS.csv", "results/QUERY_LOG.csv", "results/ROBUSTNESS_AUDIT.csv",
        "results/DOMAIN_CASCADE.csv", "results/DOMAIN_CASCADE_SUMMARY.csv",
        "results/DERIVATIVE_MECHANISM_AUDIT.csv", "results/DERIVATIVE_FITS.csv",
        "results/QUERY_BUDGET_AUDIT.json", "results/HIERARCHY_INTERVENTION_TRACE.csv",
        "results/IDENTITY_CONTINUITY_CERTIFICATES.csv", "results/METHOD_SCHEMA.json",
        "results/PROOF_LEDGER.csv", "results/KEY_EQUATIONS.md",
        "figures/01_DOMAIN_CASCADE.svg", "figures/02_NOISE_ROBUSTNESS.svg",
        "figures/03_DERIVATIVE_CONTROLS.svg", "figures/04_QUERY_BUDGET.svg",
        "figures/05_GATE_SCHEMA.svg", "figures/06_ACTIVE_HIERARCHY_SEARCH.svg",
        "figures/07_COMMON_DIFFERENCE_DERIVATIVE_BRAID.svg", "tests/test_core.py",
    ]
    for rel in required:
        path = ROOT / rel
        c.add(f"file:{rel}", path.is_file() and path.stat().st_size > 0, f"size={path.stat().st_size if path.exists() else 0}")

    # Parse all structured outputs.
    json_files = sorted(list((ROOT / "data").glob("*.json")) + list((ROOT / "private").glob("*.json")) + list((ROOT / "results").glob("*.json")) + [ROOT / "PARENT_LINEAGE.json"])
    for path in json_files:
        load_json(path)
        c.add(f"json:{path.relative_to(ROOT)}", True)
    for path in sorted((ROOT / "results").glob("*.csv")):
        rows = csv_rows(path)
        c.add(f"csv:{path.name}", len(rows) > 0, f"rows={len(rows)}")
    for path in sorted((ROOT / "figures").glob("*.svg")):
        ET.parse(path)
        c.add(f"svg:{path.name}", True)

    # Python syntax and unit tests.
    py_files = [p for p in ROOT.glob("*.py")] + [ROOT / "tests" / "test_core.py"]
    for path in py_files:
        py_compile.compile(str(path), doraise=True)
        c.add(f"py_compile:{path.name}", True)
    test_run = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT, text=True, capture_output=True,
    )
    c.add("unit_tests_8_of_8", test_run.returncode == 0 and "Ran 8 tests" in test_run.stderr, test_run.stderr[-500:])

    metadata = load_json(ROOT / "data" / "PUBLIC_METADATA.json")
    protocol = load_json(ROOT / "data" / "BLIND_PROTOCOL.json")
    truth = load_json(ROOT / "private" / "TRUTH.json")
    predictions = load_json(ROOT / "results" / "PREDICTIONS.json")
    score = load_json(ROOT / "results" / "UNBLIND_SCORE.json")
    budget = load_json(ROOT / "results" / "QUERY_BUDGET_AUDIT.json")
    robust = csv_rows(ROOT / "results" / "ROBUSTNESS_AUDIT.csv")
    cascade = csv_rows(ROOT / "results" / "DOMAIN_CASCADE_SUMMARY.csv")
    mechanisms = csv_rows(ROOT / "results" / "DERIVATIVE_MECHANISM_AUDIT.csv")

    # Commitments.
    bundle = b"".join((ROOT / x).read_bytes() for x in ("tomograph_core.py", "evaluate_blind_challenge.py", "boundary_oracle.py"))
    bundle_hash = hashlib.sha256(bundle).hexdigest()
    c.add("evaluator_bundle_hash_file", bundle_hash == (ROOT / "data" / "EVALUATOR_BUNDLE.sha256").read_text().strip(), bundle_hash)
    c.add("evaluator_bundle_hash_protocol", bundle_hash == protocol["evaluator_bundle_sha256"], bundle_hash)
    truth_hash = hashlib.sha256(canonical_json(truth)).hexdigest()
    c.add("truth_commitment", truth_hash == protocol["truth_commitment_sha256"], truth_hash)
    prediction_hash = hashlib.sha256((ROOT / "results" / "PREDICTIONS.json").read_bytes()).hexdigest()
    listed_prediction_hash = (ROOT / "results" / "PREDICTIONS.sha256").read_text().split()[0]
    c.add("prediction_commitment", prediction_hash == listed_prediction_hash, prediction_hash)

    # Public/private boundary.
    evaluator_text = (ROOT / "evaluate_blind_challenge.py").read_text(encoding="utf-8")
    c.add("evaluator_does_not_read_truth", "TRUTH.json" not in evaluator_text)
    c.add("evaluator_does_not_import_generator", "generate_blind_challenge" not in evaluator_text)
    c.add("public_contract_hides_pairing", "port pairings" in metadata["not_provided"])
    c.add("public_contract_hides_macro_families", "macro-family assignments" in metadata["not_provided"])
    c.add("public_contract_hides_common_difference", "common/difference basis" in metadata["not_provided"])
    c.add("public_contract_dimensions", metadata["port_count"] == 8 and metadata["scale_count"] == 6 and metadata["impulse_horizon"] == 18)
    c.add("query_budget_32", metadata["query_budget_per_world"] == 32)
    c.add("main_noise_0_0025", abs(metadata["main_relative_noise"] - 0.0025) < 1e-15)

    payload = np.load(ROOT / "private" / "HIDDEN_BOUNDARY_RESPONSES.npz", allow_pickle=False)
    c.add("baseline_shape", payload["baseline"].shape == (31, 6, 18, 8, 8), str(payload["baseline"].shape))
    c.add("clamp_shape", payload["clamps"].shape == (31, 8, 6, 18, 8, 8), str(payload["clamps"].shape))

    # Deterministic evaluator replay.
    sys.path.insert(0, str(ROOT))
    from evaluate_blind_challenge import canonical_json as evaluator_json, evaluate  # type: ignore
    replay = evaluate(ROOT, write_outputs=False)
    c.add("deterministic_prediction_replay", evaluator_json(replay) == (ROOT / "results" / "PREDICTIONS.json").read_bytes())

    # Main score.
    expected_score = {
        "world_count": 31, "class_exact": 31, "class_total": 31,
        "matching_exact": 27, "matching_total": 27, "macro_exact": 27, "macro_total": 27,
        "endpoint_genealogy_groups_exact": 8, "endpoint_genealogy_group_total": 8,
        "intervention_selected_hierarchy_exact": 4, "intervention_selected_hierarchy_total": 4,
        "operational_memory_point_world_exact": 26,
        "operational_memory_interval_world_covered": 31,
        "operational_memory_point_elements_exact": 88,
        "operational_memory_interval_elements_covered": 93,
        "operational_memory_element_total": 93,
        "max_queries_per_world": 28,
    }
    for key, value in expected_score.items():
        c.add(f"score:{key}", score[key] == value, f"got={score[key]} expected={value}")
    c.add("all_queries_within_budget", score["all_within_budget"] is True)
    c.add("phase_error_bound", score["max_derivative_phase_abs_error"] < 6e-4, str(score["max_derivative_phase_abs_error"]))
    c.add("radius_error_bound", score["max_derivative_radius_abs_error"] < 5e-4, str(score["max_derivative_radius_abs_error"]))
    c.add("rh_not_claimed", score["rh_proved"] is False)

    # Query strategy.
    c.add("budget_mean", abs(budget["mean_queries"] - 24.516129032258064) < 1e-12)
    c.add("passive_queries_24", budget["passive_world_queries"] == [24])
    c.add("active_queries_28", budget["intervention_world_queries"] == [28])
    c.add("candidate_chains_4", budget["matching_candidate_reduction_chains"] == [[105, 15, 3, 1]] * 4)
    c.add("four_generic_hierarchy_clamps", budget["total_generic_hierarchy_clamps_required"] == 4)
    c.add("query_reduction_3scale", budget["reduction_vs_three_scale_exhaustive"] > 0.886)
    c.add("query_reduction_6scale", budget["reduction_vs_six_scale_exhaustive"] > 0.943)

    # Robustness and temporal-memory counterexample.
    rb = {float(x["relative_noise"]): x for x in robust}
    for level in (0.0, 0.001, 0.0025):
        c.add(f"class_accuracy_{level}", float(rb[level]["class_accuracy_mean"]) == 1.0)
        c.add(f"pair_accuracy_{level}", float(rb[level]["pair_accuracy_mean"]) == 1.0)
    c.add("single_snapshot_near_chance", float(rb[0.0025]["single_lag_pair_accuracy_mean"]) < 0.17)
    c.add("multilag_main_100pct", float(rb[0.0025]["multi_lag_pair_accuracy_mean"]) == 1.0)
    c.add("multilag_8pct_100pct", float(rb[0.08]["multi_lag_pair_accuracy_mean"]) == 1.0)
    c.add("class_1pct_above_94pct", float(rb[0.01]["class_accuracy_mean"]) > 0.94)
    c.add("pair_12pct_nontrivial", float(rb[0.12]["pair_accuracy_mean"]) > 0.62)
    c.add("no_false_coherent_all_noise", all(float(x["false_coherent_rate_mean"]) == 0.0 for x in robust))

    # Domain cascade.
    cs = {int(x["scale"]): x for x in cascade}
    c.add("raw_micro_scales_1_to_3", all(float(cs[s]["raw_microdomain_accuracy"]) == 1.0 for s in (1, 2, 3)))
    c.add("raw_micro_obscured_scales_4_to_6", all(float(cs[s]["raw_microdomain_accuracy"]) == 0.0 for s in (4, 5, 6)))
    c.add("micro_identity_retained_all_scales", all(float(cs[s]["microdomain_identity_retained"]) == 1.0 for s in range(1, 7)))
    c.add("macro_identity_born_by_scale3", all(float(cs[s]["macrofamily_identity_retained"]) == 1.0 for s in (3, 4, 5, 6)))
    c.add("derivative_mode_born_scale5", float(cs[4]["global_derivative_confidence"]) == 0.0 and float(cs[5]["global_derivative_confidence"]) > 0.99)

    # Mechanism controls.
    mech = {x["truth_class"]: x for x in mechanisms}
    for name in ("COHERENT_DERIVATIVE_BRAID", "CORRELATED_NOT_DERIVATIVE", "SINGLE_FAMILY_COLLAPSE", "IDENTITY_EXCHANGE"):
        c.add(f"mechanism_class:{name}", mech[name]["predicted_class"] == name)
    c.add("valid_derivative_negative_discriminant", float(mech["COHERENT_DERIVATIVE_BRAID"]["discriminant"]) < 0)
    c.add("correlated_control_positive_discriminant", float(mech["CORRELATED_NOT_DERIVATIVE"]["discriminant"]) > 0)
    c.add("single_family_balance_small", float(mech["SINGLE_FAMILY_COLLAPSE"]["family_balance"]) < 0.01)
    c.add("identity_exchange_macro_unstable", float(mech["IDENTITY_EXCHANGE"]["macro_stability"]) == 0.0)

    # Group and class structure.
    group_rows = csv_rows(ROOT / "results" / "UNBLIND_GROUP_SCORE.csv")
    c.add("all_8_groups_correct", len(group_rows) == 8 and all(x["group_ok"] == "True" for x in group_rows))
    group5 = next(x for x in group_rows if x["group_index"] == "5")
    c.add("private_gauges_one_public_class", group5["predicted_public_class_count"] == "1" and group5["expected_public_class_count"] == "1")
    class_counts = {}
    for world in truth["worlds"]:
        class_counts[world["truth_class"]] = class_counts.get(world["truth_class"], 0) + 1
    c.add("truth_class_counts", class_counts == {"COHERENT_DERIVATIVE_BRAID": 20, "INTERVENTION_SELECTED_DOMAIN_TREE": 4, "CORRELATED_NOT_DERIVATIVE": 1, "SINGLE_FAMILY_COLLAPSE": 1, "IDENTITY_EXCHANGE": 1, "NO_STABLE_DOMAIN_TREE": 4}, str(class_counts))

    # Manifest, if sealed.
    manifest_path = ROOT / "MANIFEST_SHA256.json"
    if manifest_path.exists():
        manifest = load_json(manifest_path)
        for entry in manifest["files"]:
            path = ROOT / entry["path"]
            digest = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""
            c.add(f"manifest:{entry['path']}", digest == entry["sha256"] and path.stat().st_size == entry["size"], digest)

    report_lines = [
        f"MRK v0.29J PACKAGE VERIFICATION",
        f"PASS: {c.passed}/{len(c.rows)}",
        "",
    ]
    report_lines += [f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else "") for name, ok, detail in c.rows]
    report_lines += ["", "All checks passed."]
    text = "\n".join(report_lines) + "\n"
    if not args.no_write:
        (ROOT / "WERYFIKACJA_PAKIETU.txt").write_text(text, encoding="utf-8")
    print(f"PASS {c.passed}/{len(c.rows)}")


if __name__ == "__main__":
    main()
