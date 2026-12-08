#!/usr/bin/env python3
"""Audit the inherited v0.25K local decoder cover without running every ancestor.

Uses the unchanged v0.25L source snapshot. The v0.25K mrk_core is identical.
The small algebraic counterexamples are new audit illustrations, not new research
results and not replacements for the original experiment.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
import time


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).parent / "source/v025l")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "runs/audit_local_global.json")
    args = parser.parse_args()
    sys.path.insert(0, str(args.source.resolve()))
    from mrk_core.sheaf_experiment import run_controls, run_main_campaign

    start = time.perf_counter()
    config = json.loads((args.source / "config/frozen_protocol.json").read_text(encoding="utf-8"))
    main_result = run_main_campaign(config)
    controls = run_controls(config, main_result)
    forward = main_result["forward_negotiation"]["sheaf"]
    reverse = main_result["reverse_negotiation"]["sheaf"]
    checks = {
        "twenty_events_covered_both_ways": all(len(sheaf["covered_event_ids"]) == 20 for sheaf in (forward, reverse)),
        "three_sections_both_ways": all(sheaf["section_count"] == 3 for sheaf in (forward, reverse)),
        "two_adjacent_overlaps_each_size_two": all([len(section["overlap_with_previous"]) for section in sheaf["sections"][1:]] == [2, 2] for sheaf in (forward, reverse)),
        "overlap_compatibility": all(sheaf["overlap_compatible"] for sheaf in (forward, reverse)),
        "all_training_and_validation_points_fit": all(section["training_exact"] and section["holdout_exact"] for sheaf in (forward, reverse) for section in sheaf["sections"]),
        "eventwise_roundtrip_exact": main_result["eventwise_sheaf_roundtrip_exact"],
        "reciprocal_correspondence_exact": main_result["reciprocal_correspondence_exact"],
        "ambiguous_correspondence_refused": controls["ambiguous_structural_correspondence"]["ambiguity_refused"],
        "missing_event_refused": controls["missing_event_total_correspondence"]["total_correspondence_refused"],
        "overlap_perturbation_refused": controls["overlap_incompatibility"]["overlap_seal_refused"],
        "validation_perturbation_refused": controls["holdout_failure"]["training_interpolation_not_enough"],
        "out_of_cover_refused": controls["uncovered_event"]["uncovered_event_not_extrapolated"],
        "prefix_preserved_after_last_modifier_update": controls["modifier_version_reopen"]["lower_compiler_prefixes_preserved"],
    }

    # Two restrictions of (x,y,z): (x,y) and (y,z). A raw sum of the
    # zero-padded restrictions duplicates y; a multiplicity correction recovers W.
    global_vector = [2, 3, 5]
    views = [[2, 3], [3, 5]]
    raw_sum = [views[0][0], views[0][1] + views[1][0], views[1][1]]
    corrected = [raw_sum[0], raw_sum[1] // 2, raw_sum[2]]
    missing_mode_examples = [[2, 3, 5], [2, 3, 17]]
    # Exact agreement at a finite overlap is not equality on a continuous chart.
    f = lambda x: x
    g = lambda x: x + x * (x - 1)
    illustrative_checks = {
        "raw_sum_double_counts_overlap": raw_sum != global_vector,
        "multiplicity_corrected_assembly_recovers_state": corrected == global_vector,
        "one_view_does_not_identify_unobserved_coordinate": missing_mode_examples[0][:2] == missing_mode_examples[1][:2] and missing_mode_examples[0] != missing_mode_examples[1],
        "finite_overlap_agreement_does_not_certify_continuum": all(f(x) == g(x) for x in (0, 1)) and f(2) != g(2),
    }
    report = {
        "date": "2026-11-16",
        "python": platform.python_version(),
        "status": "passed" if all(checks.values()) and all(illustrative_checks.values()) else "partial",
        "benchmark_checks": checks,
        "algebraic_illustration_checks": illustrative_checks,
        "benchmark_summary": {
            "events": 20,
            "sections": 3,
            "overlap_sizes": [2, 2],
            "forward_signature": main_result["forward_deepest_operation_signature"],
            "reverse_signature": main_result["reverse_deepest_operation_signature"],
            "forward_coefficients": main_result["forward_discovered_shear_coefficients"],
            "reverse_coefficients": main_result["reverse_discovered_shear_coefficients"],
            "global_polynomial_exists_by_degree": main_result["global_polynomial_exists_by_degree"],
            "out_of_cover_decision": main_result["out_of_cover_event_decision"],
            "overlap_failure_reason": controls["overlap_incompatibility"].get("refusal_reason"),
            "validation_failure_reason": controls["holdout_failure"].get("refusal_reason"),
        },
        "illustrations": {
            "global_vector": global_vector,
            "local_views": views,
            "unweighted_sum": raw_sum,
            "multiplicity_corrected_assembly": corrected,
            "same_first_view_different_globals": missing_mode_examples,
            "finite_overlap_example": {"f": "x", "g": "x+x*(x-1)", "overlap": [0, 1], "outside_overlap_x": 2, "outside_values": [f(2), g(2)]},
        },
        "limits": [
            "The benchmark has a finite discrete cover and a restricted affine/quadratic-shear grammar.",
            "Overlap points are generated where added modifiers act as the identity; arbitrary overlap geometry is not tested.",
            "The points called holdout participate in correspondence/compiler certification. They are validation inputs, not an additional untouched final test set.",
            "No polynomial of total degree 1-4 fits all benchmark pairs; this is not nonexistence of every possible global function or higher-degree interpolant.",
            "An exact roundtrip establishes internal consistency on the tested events; it does not establish external physical or semantic correctness.",
        ],
        "source_sha256": {str(path.relative_to(args.source)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted((args.source / "mrk_core").glob("*.py"))},
        "runtime_seconds": time.perf_counter() - start,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "benchmark_checks_passed": sum(bool(v) for v in checks.values()), "benchmark_checks_total": len(checks), "illustrations_passed": sum(bool(v) for v in illustrative_checks.values()), "runtime_seconds": report["runtime_seconds"]}, ensure_ascii=False))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
