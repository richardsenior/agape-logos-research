#!/usr/bin/env python3
"""Verify MRK Boundary-Only Active Memory Tomograph v0.29I."""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import py_compile
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(data: object) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def evaluator_bundle_hash(root: Path) -> str:
    payload = (
        (root / "tomograph_core.py").read_bytes()
        + (root / "evaluate_blind_challenge.py").read_bytes()
        + (root / "boundary_oracle.py").read_bytes()
    )
    return hashlib.sha256(payload).hexdigest()


def main() -> None:
    root = Path(__file__).resolve().parent
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        checks.append((name, bool(condition), detail))

    # 1. Python syntax.
    scripts = [
        "tomograph_core.py",
        "boundary_oracle.py",
        "generate_blind_challenge.py",
        "evaluate_blind_challenge.py",
        "unblind_score.py",
        "run_additional_audits.py",
        "run_gate.py",
        "seal_package.py",
        "verify_package.py",
    ]
    with tempfile.TemporaryDirectory() as td:
        for name in scripts:
            try:
                py_compile.compile(str(root / name), cfile=str(Path(td) / (name + "c")), doraise=True)
                check(f"syntax:{name}", True)
            except Exception as exc:  # pragma: no cover - verification path
                check(f"syntax:{name}", False, str(exc))

    # 2. Frozen protocol and commitments.
    protocol = json.loads((root / "data" / "BLIND_PROTOCOL.json").read_text(encoding="utf-8"))
    stored_bundle = (root / "data" / "EVALUATOR_BUNDLE.sha256").read_text(encoding="utf-8").strip()
    bundle_hash = evaluator_bundle_hash(root)
    check("frozen evaluator bundle hash", bundle_hash == protocol["evaluator_bundle_hash"], bundle_hash)
    check("stored evaluator bundle hash", stored_bundle == bundle_hash, stored_bundle)
    seed_material = f"MRK-v0.29I:{bundle_hash}:BOUNDARY-ONLY".encode()
    check(
        "challenge seed commitment",
        hashlib.sha256(seed_material).hexdigest() == protocol["challenge_seed_commitment"],
    )
    truth_bytes = (root / "private" / "TRUTH.json").read_bytes()
    oracle_bytes = (root / "private" / "HIDDEN_ORACLE.npz").read_bytes()
    pred_bytes = (root / "results" / "PREDICTIONS.json").read_bytes()
    score = json.loads((root / "results" / "UNBLIND_SCORE.json").read_text(encoding="utf-8"))
    check("truth commitment", hashlib.sha256(truth_bytes).hexdigest() == protocol["truth_commitment"])
    check("oracle payload commitment", hashlib.sha256(oracle_bytes).hexdigest() == protocol["oracle_payload_commitment"])
    check("prediction commitment", hashlib.sha256(pred_bytes).hexdigest() == score["prediction_commitment"])
    pred_sha_line = (root / "results" / "PREDICTIONS.sha256").read_text(encoding="utf-8").split()[0]
    check("prediction sidecar hash", pred_sha_line == hashlib.sha256(pred_bytes).hexdigest())

    # The evaluator may call the oracle but may not load truth/private payload directly.
    evaluator_source = (root / "evaluate_blind_challenge.py").read_text(encoding="utf-8")
    evaluator_ast = ast.parse(evaluator_source)
    literal_strings = [n.value for n in ast.walk(evaluator_ast) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    forbidden_literals = [x for x in literal_strings if "HIDDEN_ORACLE" in x or "TRUTH.json" in x]
    check("evaluator has no direct hidden payload literal", not forbidden_literals, repr(forbidden_literals))
    check("evaluator routes observations through BoundaryOracle", "BoundaryOracle" in evaluator_source)

    # 3. Blind score and challenge structure.
    truth = json.loads(truth_bytes)
    predictions = json.loads(pred_bytes)
    check("28 blind worlds", score["world_count"] == protocol["world_count"] == 28)
    check("7 endpoint groups", score["endpoint_group_count"] == protocol["endpoint_group_count"] == 7)
    check("memory order 28/28", score["memory_order_correct"] == 28 and score["memory_order_accuracy"] == 1.0)
    check("memory profile 28/28", score["memory_profile_correct"] == 28 and score["memory_profile_accuracy"] == 1.0)
    check("group class 7/7", score["group_class_correct"] == 7 and score["group_class_accuracy"] == 1.0)
    check(
        "minimal intervention sets 7/7",
        score["minimal_intervention_sets_correct"] == 7 and score["minimal_intervention_sets_accuracy"] == 1.0,
    )
    check("identity-aware probe set exact", score["identity_aware_probe_set_exact"] is True)
    check("all blind targets exact", score["all_blind_targets_exact"] is True)
    check("truth commitment verified on unblind", score["truth_commitment_verified"] is True)
    check("truth has 28 unique world IDs", len({x["world_id"] for x in truth["worlds"]}) == 28)
    check("truth groups have four worlds each", all(len(x["world_ids"]) == 4 for x in truth["groups"]))
    check("predictions have 28 unique world IDs", len({x["world_id"] for x in predictions["worlds"]}) == 28)
    check("predictions contain 7 groups", len(predictions["groups"]) == 7)

    expected_classes = {
        "FINAL_DYNAMIC_MEMORY_RESOLVED",
        "MULTISCALE_HISTORY_RESOLVED",
        "DIFFERENCE_MEMORY_REQUIRED",
        "COMMON_MEMORY_REQUIRED",
        "ONE_INTERVENTION_REQUIRED",
        "TWO_DIFFERENCE_INTERVENTIONS_REQUIRED",
        "OBSERVATIONAL_EQUIVALENCE",
    }
    predicted_by_class = {x["predicted_class"]: x for x in predictions["groups"]}
    check("all seven mechanism classes present", set(predicted_by_class) == expected_classes)

    # 4. Probe design.
    probe = json.loads((root / "results" / "PROBE_DESIGN_AUDIT.json").read_text(encoding="utf-8"))
    selected = set(probe["selected_probe_ids"])
    check("probe quartet is common/difference basis", selected == {"P_CA", "P_CB", "P_DA", "P_DB"})
    check("1001 probe quartets audited", probe["candidate_quartet_count"] == 1001)
    check("probe design global rank 1", probe["global_rank"] == 1)
    check("probe design reaches global maximum", abs(probe["selected_objective"] - probe["global_maximum"]) < 1e-12)
    check("probe matrix condition number one", abs(probe["condition_number"] - 1.0) < 1e-12)
    exposure = np.asarray(probe["role_exposure"], dtype=float)
    check("all four roles equally exposed", float(np.ptp(exposure)) < 1e-12)

    # 5. Identifiability ladder and summary.
    summary = json.loads((root / "results" / "SUMMARY.json").read_text(encoding="utf-8"))
    check("endpoint aliases 42", summary["endpoint_alias_pairs"] == 42)
    check("final dynamics resolves 18", summary["pairs_resolved_by_final_dynamics"] == 18)
    check("multiscale baseline resolves 24", summary["pairs_resolved_by_multiscale_baseline"] == 24)
    check("interventions resolve 36", summary["pairs_resolved_after_interventions"] == 36)
    check("irreducible equivalence leaves 6", summary["irreducible_equivalence_pairs"] == 6)
    check("blind evaluator made 4816 oracle calls", summary["oracle_queries_in_blind_evaluation"] == 4816)
    check("greedy query count optimal in all distinguishable groups", summary["all_distinguishable_groups_greedy_query_count_optimal"] is True)
    check("RH not claimed", summary["RH_proved"] is False)
    ladder = read_csv(root / "results" / "IDENTIFIABILITY_LADDER.csv")
    ladder_counts = {x["stage"]: int(x["separable_pairs"]) for x in ladder}
    check("ladder endpoint count", ladder_counts.get("ENDPOINT_FLASH") == 0)
    check("ladder final dynamic count", ladder_counts.get("FINAL_DYNAMIC_RESPONSE") == 18)
    check("ladder multiscale count", ladder_counts.get("MULTISCALE_BASELINE") == 24)
    check("ladder intervention count", ladder_counts.get("ALL_ADMISSIBLE_INTERVENTIONS") == 36)

    # 6. Specific mechanism certificates.
    g = predicted_by_class["FINAL_DYNAMIC_MEMORY_RESOLVED"]
    final_orders = sorted(
        x["final_memory_order"] for x in predictions["worlds"] if x["world_id"] in set(g["world_ids"])
    )
    check("same flash hides orders 4,5,6,7", final_orders == [4, 5, 6, 7], repr(final_orders))
    check("final dynamic group resolves all pairs", g["final_dynamic_separable_pairs"] == 6)

    g = predicted_by_class["MULTISCALE_HISTORY_RESOLVED"]
    profiles = {
        tuple(x["memory_order_profile"])
        for x in predictions["worlds"]
        if x["world_id"] in set(g["world_ids"])
    }
    final_orders = {
        x["final_memory_order"] for x in predictions["worlds"] if x["world_id"] in set(g["world_ids"])
    }
    check("multiscale group has one final order", final_orders == {6})
    check("multiscale group has four rank histories", len(profiles) == 4)
    check("final dynamics cannot separate multiscale group", g["final_dynamic_separable_pairs"] == 0)
    check("multiscale baseline separates all histories", g["baseline_multiscale_separable_pairs"] == 6)
    check(
        "multiscale passive certificate needs two experiments",
        all(len(x) == 2 for x in g["exact_minimal_baseline_experiment_sets"]),
    )

    g = predicted_by_class["DIFFERENCE_MEMORY_REQUIRED"]
    check("difference group invisible to common-only", g["view_separable_pairs"]["COMMON_ONLY"] == 0)
    check("difference group visible to difference-only", g["view_separable_pairs"]["DIFFERENCE_ONLY"] == 6)
    check("difference group has a one-probe passive certificate", any(s == ["NONE|S2|P_DA"] for s in g["exact_minimal_baseline_experiment_sets"]))

    g = predicted_by_class["COMMON_MEMORY_REQUIRED"]
    check("common group invisible to difference-only", g["view_separable_pairs"]["DIFFERENCE_ONLY"] == 0)
    check("common group visible to common-only", g["view_separable_pairs"]["COMMON_ONLY"] == 6)
    check("common group has a one-probe passive certificate", any(s == ["NONE|S1|P_CA"] for s in g["exact_minimal_baseline_experiment_sets"]))

    g = predicted_by_class["ONE_INTERVENTION_REQUIRED"]
    check("one-intervention group passive responses coincide", g["baseline_multiscale_separable_pairs"] == 0)
    check("one-intervention group minimal set exact", g["minimal_intervention_sets"] == [["J0_LOCAL_MEMORY_PULSE"]])
    check("one-intervention group fully separated after pulse", g["all_interventions_separable_pairs"] == 6)

    g = predicted_by_class["TWO_DIFFERENCE_INTERVENTIONS_REQUIRED"]
    expected_two = {"J1_A_DIFFERENCE_PULSE", "J2_B_DIFFERENCE_PULSE"}
    check("two-bit group passive responses coincide", g["baseline_multiscale_separable_pairs"] == 0)
    check("two-bit minimal set exact", len(g["minimal_intervention_sets"]) == 1 and set(g["minimal_intervention_sets"][0]) == expected_two)
    check("both difference interventions essential", set(g["essential_interventions"]) == expected_two)
    check("two-bit group separated after both interventions", g["all_interventions_separable_pairs"] == 6)

    g = predicted_by_class["OBSERVATIONAL_EQUIVALENCE"]
    check("equivalence group has no false intervention set", g["minimal_intervention_sets"] == [])
    check("equivalence group leaves all six pairs unresolved", g["unresolved_pairs_after_all"] == 6)
    equivalence = json.loads((root / "results" / "OBSERVATIONAL_EQUIVALENCE_CERTIFICATE.json").read_text(encoding="utf-8"))
    check("equivalence certificate baseline zero", equivalence["baseline_separable_pairs"] == 0)
    check("equivalence certificate interventions zero", equivalence["all_interventions_separable_pairs"] == 0)
    check("equivalence certificate unresolved six", equivalence["unresolved_pairs"] == 6)

    # 7. Common/difference memory audit.
    role_rows = read_csv(root / "results" / "ROLE_MEMORY_ABLATION.csv")
    role = {(x["protocol"], x["view"]): int(x["separable_pairs"]) for x in role_rows}
    check("baseline full C+D resolves 24", role[("BASELINE", "FULL_COMMON_AND_DIFFERENCE")] == 24)
    check("baseline common-only resolves 18", role[("BASELINE", "COMMON_ONLY")] == 18)
    check("baseline difference-only resolves 18", role[("BASELINE", "DIFFERENCE_ONLY")] == 18)
    check("interventional full C+D resolves 36", role[("WITH_INTERVENTIONS", "FULL_COMMON_AND_DIFFERENCE")] == 36)
    check("interventional common-only resolves 24", role[("WITH_INTERVENTIONS", "COMMON_ONLY")] == 24)
    check("interventional difference-only resolves 30", role[("WITH_INTERVENTIONS", "DIFFERENCE_ONLY")] == 30)

    order_rows = read_csv(root / "results" / "MEMORY_ORDER_BY_VIEW.csv")
    order = {x["view"]: float(x["mean_order"]) for x in order_rows}
    check("mean full public memory order", abs(order["FULL_COMMON_AND_DIFFERENCE"] - 5.928571428571429) < 1e-12)
    check("mean common-only memory order", abs(order["COMMON_ONLY"] - 4.642857142857143) < 1e-12)
    check("mean difference-only memory order", abs(order["DIFFERENCE_ONLY"] - 4.642857142857143) < 1e-12)
    check("full view has greater mean memory than common-only", order["FULL_COMMON_AND_DIFFERENCE"] > order["COMMON_ONLY"])
    check("full view has greater mean memory than difference-only", order["FULL_COMMON_AND_DIFFERENCE"] > order["DIFFERENCE_ONLY"])

    # 8. Robustness.
    robust = json.loads((root / "results" / "ROBUSTNESS_AUDIT.json").read_text(encoding="utf-8"))["rows"]
    check("eight noise levels audited", len(robust) == 8)
    check("zero false splits of gauge-equivalent group", all(x["false_splits_of_equivalence_class"] == 0 for x in robust))
    low = [x for x in robust if float(x["relative_noise"]) <= 1e-4]
    check("orders exact through noise 1e-4", all(x["mean_memory_order_accuracy"] == 1.0 for x in low))
    check("classes exact through noise 1e-3", all(x["mean_group_class_accuracy"] == 1.0 for x in robust if float(x["relative_noise"]) <= 1e-3))
    high = next(x for x in robust if abs(float(x["relative_noise"]) - 0.003) < 1e-15)
    check("high-noise class accuracy remains conservative", abs(high["mean_group_class_accuracy"] - 5 / 7) < 1e-12)

    # 9. Basic mathematical invariants of the public role basis and Hankel logic.
    from tomograph_core import CD_TO_RAW, block_hankel, minimal_cover_subsets, reconstruct_markov

    check("common/difference transform orthogonal", np.linalg.norm(CD_TO_RAW.T @ CD_TO_RAW - np.eye(4)) < 1e-12)
    probe_matrix = CD_TO_RAW[:, [0, 2, 1, 3]]
    rng = np.random.default_rng(291)
    synthetic_markov = rng.normal(size=(12, 4, 4))
    responses = [np.einsum("tij,j->ti", synthetic_markov, probe_matrix[:, j]) for j in range(4)]
    reconstructed = reconstruct_markov(responses, probe_matrix)
    check("Markov reconstruction from selected probes exact", np.linalg.norm(reconstructed - synthetic_markov) < 1e-12)
    # One-mode scalar Markov sequence embedded in one public role gives Hankel rank one.
    one_mode = np.zeros((12, 1, 1))
    one_mode[1:, 0, 0] = 0.7 ** np.arange(11)
    check("block Hankel detects one memory mode", np.linalg.matrix_rank(block_hankel(one_mode, 5), tol=1e-10) == 1)
    covers = minimal_cover_subsets(0b1111, {"A": 0b0011, "B": 0b1100, "C": 0b0101})
    check("exact set-cover core returns A+B", covers == [("A", "B")])

    # 10. Required artifacts, SVG parseability and parent lineage.
    required = [
        "README_PL.md",
        "REPORT_PL.md",
        "RESULTS_AT_A_GLANCE_PL.md",
        "PARENT_LINEAGE.json",
        "data/BLIND_PROTOCOL.json",
        "data/PUBLIC_METADATA.json",
        "data/PROBE_LIBRARY.json",
        "private/HIDDEN_ORACLE.npz",
        "private/TRUTH.json",
        "results/PREDICTIONS.json",
        "results/UNBLIND_SCORE.json",
        "results/INTERVENTION_CERTIFICATES.json",
        "results/OBSERVATIONAL_EQUIVALENCE_CERTIFICATE.json",
        "results/KEY_EQUATIONS.md",
        "results/PROOF_LEDGER.csv",
        "results/METHOD_SCHEMA.json",
    ]
    for name in required:
        check(f"required:{name}", (root / name).is_file())
    svg_paths = sorted((root / "figures").glob("*.svg"))
    check("eight SVG figures", len(svg_paths) == 8)
    for path in svg_paths:
        try:
            ET.parse(path)
            check(f"svg:{path.name}", True)
        except Exception as exc:  # pragma: no cover - verification path
            check(f"svg:{path.name}", False, str(exc))

    lineage = json.loads((root / "PARENT_LINEAGE.json").read_text(encoding="utf-8"))
    check("lineage parent is v0.29H", lineage["parent_gate"] == "MRK_GLOBAL_BRAID_MODE_TOMOGRAPH_v0_29H")
    check("lineage child is v0.29I", lineage["child_gate"] == "MRK_BOUNDARY_ONLY_ACTIVE_MEMORY_TOMOGRAPH_v0_29I")
    check("lineage parent hash matches archive", lineage["parent_zip_sha256"] == "0fc103cb12a4fe0d2d52edb086b2e4fbd4a0251530e31360e1336e59943eddde")
    check("lineage does not claim RH", lineage["RH_proved"] is False)

    # 11. Manifest integrity. The manifest and verification file are excluded from the manifest itself.
    manifest_path = root / "MANIFEST_SHA256.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest_ok = True
        for item in manifest["files"]:
            path = root / item["path"]
            manifest_ok = manifest_ok and path.is_file() and path.stat().st_size == item["bytes"] and sha(path) == item["sha256"]
        check("manifest file count", manifest["file_count"] == len(manifest["files"]))
        check("manifest hashes", manifest_ok)
        check("manifest excludes itself", all(x["path"] != "MANIFEST_SHA256.json" for x in manifest["files"]))
        check("manifest excludes verification report", all(x["path"] != "WERYFIKACJA_PAKIETU.txt" for x in manifest["files"]))
    else:
        check("manifest exists", False)

    failures = [x for x in checks if not x[1]]
    passed = len(checks) - len(failures)
    lines = [
        "MRK BOUNDARY-ONLY ACTIVE MEMORY TOMOGRAPH v0.29I — WERYFIKACJA",
        "=" * 76,
        f"Wynik: {passed}/{len(checks)} PASS",
        "",
    ]
    for name, ok, detail in checks:
        lines.append(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    if failures:
        lines += ["", "PAKIET NIEZAPIECZĘTOWANY"]
    else:
        lines += ["", "PAKIET ZAPIECZĘTOWANY", "RH_PROVED = false"]
    (root / "WERYFIKACJA_PAKIETU.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:4]))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
