from __future__ import annotations

import math
from typing import Any

import numpy as np


def reference_values() -> dict[str, float]:
    return {
        "e": math.e,
        "pi": math.pi,
        "phi": (1.0 + math.sqrt(5.0)) / 2.0,
    }


def _error(value: float, target: float) -> dict[str, float]:
    absolute = abs(float(value) - float(target))
    relative = absolute / abs(float(target)) if target != 0.0 else absolute
    return {"absolute": float(absolute), "relative": float(relative)}


def _spectral_radius(matrix: list[list[int | float]]) -> float:
    values = np.linalg.eigvals(np.asarray(matrix, dtype=float))
    return float(max(abs(item) for item in values))


def _rank_at(record: dict[str, Any], horizon: int) -> int:
    for row in record["rank_curve"]:
        if int(row["horizon"]) == int(horizon):
            return int(row["rank"])
    raise KeyError(horizon)


def audit_protocol(result: dict[str, Any]) -> dict[str, Any]:
    refs = reference_values()
    domains = {str(row["name"]): row for row in result["domains"]}
    main = [row for row in result["domains"] if row["suite"] == "main"]
    controls = [row for row in result["domains"] if row["suite"] == "negative_control"]

    main_certified = all(bool(row["certified"]) for row in main)
    controls_refused = bool(controls) and all(not bool(row["certified"]) for row in controls)
    selected_ranks = sorted({int(row["selected_rank"]) for row in main})
    rank_diversity = selected_ranks == [0, 1, 2, 3, 4]

    sealed_rank_zero = int(domains["sealed_single_channel"]["selected_rank"]) == 0
    single_rank_one = int(domains["single_predictive_channel"]["selected_rank"]) == 1
    duplicate_compresses = (
        int(domains["duplicated_view_of_one_relation"]["raw_dimension"]) == 2
        and int(domains["duplicated_view_of_one_relation"]["selected_rank"]) == 1
    )
    raw_three_compresses_to_two = (
        int(domains["three_raw_two_predictive"]["raw_dimension"]) == 3
        and int(domains["three_raw_two_predictive"]["selected_rank"]) == 2
    )
    delayed_dual_reveals = (
        _rank_at(domains["delayed_dual_relation"], 1) == 1
        and _rank_at(domains["delayed_dual_relation"], 2) == 2
    )
    delayed_triad_reveals = (
        _rank_at(domains["delayed_triad_relation"], 1) == 1
        and _rank_at(domains["delayed_triad_relation"], 2) == 2
        and _rank_at(domains["delayed_triad_relation"], 3) == 3
    )
    delayed_quad_reveals = (
        _rank_at(domains["delayed_quad_relation"], 1) == 1
        and _rank_at(domains["delayed_quad_relation"], 4) == 4
    )

    late_control = domains["late_reveal_six_channel_control"]
    late_control_detected = (
        int(late_control["holdout_rank"]) > int(late_control["selected_rank"])
        and not bool(late_control["certified"])
        and "new_future_direction_on_holdout" in str(late_control["refusal_reason"])
    )

    chart_rank_invariant = all(bool(row["rank_invariant"]) for row in result["chart_rows"])
    chart_future_equal = all(bool(row["future_equal_for_mapped_states"]) for row in result["chart_rows"])
    chart_certification_consistent = all(
        bool(row["chart_certified"]) == bool(row["base_certified"])
        for row in result["chart_rows"]
    )

    clock_pass = all(
        bool(row["one_tick_per_return"]) and bool(row["word_consistent"])
        for row in result["return_clocks"]
    )
    refinement_rows: list[dict[str, Any]] = []
    for row in result["refinement_rows"]:
        enriched = dict(row)
        enriched["flow_named_error"] = _error(float(row["flow_value"]), refs["e"])["absolute"]
        enriched["return_named_error"] = _error(float(row["half_return"]), refs["pi"])["absolute"]
        refinement_rows.append(enriched)
    flow_improves = refinement_rows[-1]["flow_named_error"] < refinement_rows[0]["flow_named_error"]
    return_improves = refinement_rows[-1]["return_named_error"] < refinement_rows[0]["return_named_error"]

    lift_rows: list[dict[str, Any]] = []
    for row in result["rank_preserving_lifts"]:
        enriched = dict(row)
        spectral = _spectral_radius(row["matrix"])
        projective = float(row["final_projective_ratio"])
        enriched["spectral_radius"] = spectral
        enriched["projective_spectral_error"] = abs(projective - spectral)
        enriched["rank_one_named_error"] = (
            _error(projective, refs["phi"])["absolute"] if int(row["carry_rank"]) == 1 else None
        )
        lift_rows.append(enriched)

    all_expanded_unimodular = all(
        bool(row["full_lattice_readback"])
        and bool(row["exact_roundtrip"])
        and bool(row["source_once"])
        for row in lift_rows
    )
    higher_rank_admissible = any(
        int(row["carry_rank"]) > 1 and bool(row["full_lattice_readback"])
        for row in lift_rows
    )
    rank_one_row = next(row for row in lift_rows if int(row["carry_rank"]) == 1)
    rank_one_is_previous_law = rank_one_row["matrix"] == [[1, 1], [1, 0]]
    rank_one_matches_named = float(rank_one_row["rank_one_named_error"]) < 1e-12
    projective_matches_spectrum = all(float(row["projective_spectral_error"]) < 1e-10 for row in lift_rows)

    collapsed = result["collapsed_multiplicity_laws"]
    strong_legal = [
        int(row["multiplicity"]) for row in collapsed if bool(row["strong_contract_legal"])
    ]
    collapsed_strong_only_one = strong_legal == [1]
    collapsed_higher_tagged = all(
        bool(row["tagged_sublattice_legal"])
        and int(row["congruence_tag_bits"]) > 0
        and not bool(row["strong_contract_legal"])
        for row in collapsed
        if int(row["multiplicity"]) > 1
    )
    collapsed_image_roundtrip = all(
        bool(row["sample_roundtrip_on_image"])
        for row in collapsed
        if int(row["multiplicity"]) > 0
    )

    memory_constitution = result["memory_constitution"]
    three_plus_one_preserved = (
        int(memory_constitution["perspective_count"]) == 1
        and int(memory_constitution["memory_kind_count"]) == 3
        and bool(memory_constitution["relational_fiber_rank_is_variable"])
    )

    checks = {
        "all_main_domains_certified": main_certified,
        "negative_control_refused": controls_refused,
        "ranks_0_through_4_observed": rank_diversity,
        "sealed_relation_has_rank_0": sealed_rank_zero,
        "single_relation_has_rank_1": single_rank_one,
        "duplicate_coordinates_compress_to_rank_1": duplicate_compresses,
        "three_raw_coordinates_compress_to_rank_2": raw_three_compresses_to_two,
        "future_horizon_reveals_second_direction": delayed_dual_reveals,
        "future_horizon_reveals_third_direction": delayed_triad_reveals,
        "future_horizon_reveals_fourth_direction": delayed_quad_reveals,
        "late_reveal_is_not_falsely_certified": late_control_detected,
        "rank_is_unimodular_rechart_invariant": chart_rank_invariant,
        "mapped_futures_are_chart_invariant": chart_future_equal,
        "chart_certification_is_consistent": chart_certification_consistent,
        "one_scale_tick_per_complete_return": clock_pass,
        "flow_readout_improves_with_refinement": flow_improves,
        "return_readout_improves_with_refinement": return_improves,
        "expanded_lifts_have_full_lattice_readback": all_expanded_unimodular,
        "k_greater_than_one_is_admissible_in_expanded_state": higher_rank_admissible,
        "rank_one_lift_matches_previous_matrix": rank_one_is_previous_law,
        "rank_one_spectrum_matches_named_reference": rank_one_matches_named,
        "projective_ratios_match_operator_spectra": projective_matches_spectrum,
        "collapsed_strong_contract_selects_only_k_1": collapsed_strong_only_one,
        "collapsed_k_gt_1_requires_tagged_sublattice": collapsed_higher_tagged,
        "collapsed_laws_read_back_exactly_on_their_image": collapsed_image_roundtrip,
        "three_plus_one_memory_types_survive_variable_fiber_rank": three_plus_one_preserved,
    }

    statuses: list[str] = []
    structural_pass = all(checks.values())
    if structural_pass:
        statuses.extend(
            [
                "PASS_ENDOGENOUS_PREDICTIVE_CARRY_RANK",
                "PASS_K_GREATER_THAN_ONE_ADMISSIBLE",
                "PASS_GOLDEN_AS_RANK_ONE_BRANCH",
                "PASS_COLLAPSED_K_REQUIRES_SUBLATTICE_OR_TAG",
                "PASS_FLOW_RETURN_CLOCK_COUPLING",
            ]
        )
    else:
        statuses.append("PARTIAL_CARRY_RANK_GATE")
    statuses.extend(
        [
            "NO_UNIVERSAL_K_SELECTED",
            "K_DEPENDS_ON_PERSPECTIVE_HORIZON_AND_RELATIONAL_FUTURE",
            "CONDITIONAL_ON_EXACT_FINITE_DIMENSIONAL_FUTURE_WITNESS",
            "NO_PHYSICAL_CLAIM",
        ]
    )

    return {
        "references": refs,
        "selected_ranks": selected_ranks,
        "domain_summary": [
            {
                "name": row["name"],
                "suite": row["suite"],
                "raw_dimension": row["raw_dimension"],
                "selected_rank": row["selected_rank"],
                "holdout_rank": row["holdout_rank"],
                "certified": row["certified"],
                "refusal_reason": row["refusal_reason"],
            }
            for row in result["domains"]
        ],
        "refinement_rows": refinement_rows,
        "lift_rows": lift_rows,
        "collapsed_rows": collapsed,
        "checks": checks,
        "statuses": statuses,
        "structural_pass": structural_pass,
        "interpretive_boundary": {
            "k_is": "exact rank of the future map carried by relation-local residual memory",
            "k_is_not": "the number of raw coordinates or a universal constant",
            "rank_one_branch": "the previous two-slot lift",
            "higher_rank_branch": "expanded state with one whole plus k independent carry coordinates",
            "collapsed_higher_multiplicity": "a weaker sublattice contract unless congruence provenance is stored",
        },
    }
