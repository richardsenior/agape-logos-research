from __future__ import annotations

from typing import Any

from .domains import RelationalDomain, deterministic_states, elementary_charts
from .exact import matvec, to_serializable
from .lift import CollapsedMultiplicityLaw, RankPreservingLift, collapsed_family
from .predictive_rank import PredictiveRankCertificate, certify_predictive_rank
from .return_clock import ReturnClock
from .ring import scalar_compound


def _certificate(domain: RelationalDomain, config: dict[str, Any]) -> PredictiveRankCertificate:
    return certify_predictive_rank(
        domain=domain,
        training_horizons=config["training_horizons"],
        holdout_horizons=config["holdout_horizons"],
        stability_window=int(config["stability_window"]),
        state_radius=int(config["state_test_radius"]),
        state_limit=int(config["state_test_limit"]),
    )


def chart_rows(
    domain: RelationalDomain,
    base_certificate: PredictiveRankCertificate,
    config: dict[str, Any],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    test_horizon = max(int(value) for value in config["holdout_horizons"])
    states = deterministic_states(
        domain.raw_dimension,
        int(config["state_test_radius"]),
        min(48, int(config["state_test_limit"])),
    )
    for chart_name, chart in elementary_charts(domain.raw_dimension):
        transformed = domain.rechart(chart, chart_name)
        certificate = _certificate(transformed, config)
        future_equal = True
        for state in states:
            transformed_state = matvec(chart, state)
            if domain.future(state, test_horizon) != transformed.future(transformed_state, test_horizon):
                future_equal = False
                break
        rows.append(
            {
                "domain": domain.name,
                "chart": chart_name,
                "chart_matrix": to_serializable(chart),
                "base_rank": base_certificate.selected_rank,
                "chart_rank": certificate.selected_rank,
                "rank_invariant": certificate.selected_rank == base_certificate.selected_rank,
                "base_certified": base_certificate.certified,
                "chart_certified": certificate.certified,
                "future_equal_for_mapped_states": future_equal,
                "holdout_rank": certificate.holdout_rank,
                "refusal_reason": certificate.refusal_reason,
            }
        )
    return rows


def lift_certificate(carry_rank: int, depth: int) -> dict[str, object]:
    law = RankPreservingLift(int(carry_rank))
    rows = law.ratio_rows(int(depth))
    final_ratio = rows[-1]["ratio"]
    seed = tuple(index + 1 for index in range(law.dimension))
    forward = law.step(seed)
    backward = law.inverse_step(forward)
    return {
        **law.to_dict(),
        "seed": list(seed),
        "forward": [int(value) if value.denominator == 1 else str(value) for value in forward],
        "backward": [int(value) if value.denominator == 1 else str(value) for value in backward],
        "exact_roundtrip": tuple(backward) == tuple(seed),
        "projective_rows": rows,
        "final_projective_ratio": final_ratio,
    }


def collapsed_certificate(max_multiplicity: int, depth: int) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for law in collapsed_family(int(max_multiplicity)):
        values = law.ratio_rows(int(depth))
        final_ratio = values[-1]["ratio"]
        sample_roundtrip = False
        if law.multiplicity > 0:
            forward = law.step(5, 3)
            sample_roundtrip = law.inverse_step(*forward) == (5, 3)
        row = law.to_dict()
        row.update(
            {
                "sample_roundtrip_on_image": sample_roundtrip,
                "final_projective_ratio": final_ratio,
                "projective_rows": values,
                "strong_contract_legal": law.full_lattice_readback(),
                "tagged_sublattice_legal": law.injective(),
            }
        )
        rows.append(row)
    return rows


def domain_record(
    domain: RelationalDomain,
    suite: str,
    config: dict[str, Any],
) -> tuple[dict[str, object], list[dict[str, object]]]:
    certificate = _certificate(domain, config)
    record = domain.to_dict()
    record.update(certificate.to_dict())
    record["suite"] = suite
    charts = chart_rows(domain, certificate, config)
    record["all_charts_rank_invariant"] = all(bool(row["rank_invariant"]) for row in charts)
    record["all_charts_future_equal"] = all(bool(row["future_equal_for_mapped_states"]) for row in charts)
    record["all_charts_certification_consistent"] = all(
        bool(row["chart_certified"]) == bool(certificate.certified) for row in charts
    )
    if certificate.certified:
        record["lift"] = lift_certificate(
            certificate.selected_rank,
            int(config["lift_iteration_depth"]),
        )
    else:
        record["lift"] = None
    return record, charts


def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    clocks: list[dict[str, object]] = []
    refinement_rows: list[dict[str, object]] = []
    for level_value in config["return_clock_levels"]:
        level = int(level_value)
        certificate = ReturnClock(level).certificate(int(config["return_clock_closures"]))
        clock_row = certificate.to_dict()
        clocks.append(clock_row)
        refinement_rows.append(
            {
                "level": level,
                "count": 2 ** level,
                "flow_value": scalar_compound(2 ** level),
                "first_full_return": certificate.positions[0],
                "half_return": 0.5 * certificate.positions[0],
                "max_closure_residual": max(certificate.residuals),
            }
        )

    domains: list[dict[str, object]] = []
    charts: list[dict[str, object]] = []
    for raw in config["main_domains"]:
        domain = RelationalDomain.from_dict(raw)
        record, chart_data = domain_record(domain, "main", config)
        domains.append(record)
        charts.extend(chart_data)
    for raw in config["negative_controls"]:
        domain = RelationalDomain.from_dict(raw)
        record, chart_data = domain_record(domain, "negative_control", config)
        domains.append(record)
        charts.extend(chart_data)

    certified_ranks = sorted(
        {
            int(record["selected_rank"])
            for record in domains
            if record["suite"] == "main" and bool(record["certified"])
        }
    )
    lifts = [lift_certificate(value, int(config["lift_iteration_depth"])) for value in certified_ranks]
    collapsed = collapsed_certificate(
        int(config["collapsed_multiplicity_max"]),
        int(config["lift_iteration_depth"]),
    )

    return {
        "return_clocks": clocks,
        "refinement_rows": refinement_rows,
        "domains": domains,
        "chart_rows": charts,
        "certified_ranks": certified_ranks,
        "rank_preserving_lifts": lifts,
        "collapsed_multiplicity_laws": collapsed,
        "memory_constitution": {
            "perspective_count": 1,
            "memory_kind_count": 3,
            "memory_kinds": ["shared", "own", "relational"],
            "relational_fiber_rank_is_variable": True,
            "extra_predictive_directions_add_fiber_rank_not_memory_kinds": True,
        },
    }
