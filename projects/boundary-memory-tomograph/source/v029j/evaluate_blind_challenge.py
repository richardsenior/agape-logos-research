#!/usr/bin/env python3
"""Frozen online evaluator for MRK v0.29J.

The evaluator sees anonymous ports and noisy boundary impulse responses only.
It designs a staged experiment under a per-world budget:

1. generic D-optimal sketches at scale 2,
2. active raw-port clamps only when pairing remains underdetermined,
3. common/difference probes synthesized from the discovered microdomains,
4. the same discovered basis at scales 4 and 6,
5. multiscale memory, identity and derivative/quadrature certification.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.linalg import hadamard

from boundary_oracle import BoundaryOracle
from tomograph_core import (
    Thresholds,
    canonical_macro_groups,
    canonical_matching,
    choose_entropy_port,
    derivative_pass,
    estimate_memory_order,
    fit_derivative_braid,
    infer_partner_from_clamp,
    macro_partitions,
    matching_overlap,
    pair_basis,
    pair_role_matrix,
    perfect_matchings,
    project_markov,
    rank_macro_partitions,
    rank_matchings,
    reconstruct_markov,
)


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(key)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def query(
    oracle: BoundaryOracle,
    log: list[dict[str, Any]],
    world_id: str,
    scale: int,
    probe: np.ndarray,
    stage: str,
    clamp_port: int | None = None,
) -> np.ndarray:
    response = oracle.impulse(world_id, scale, probe, clamp_port=clamp_port)
    log.append(
        {
            "query_index_global": oracle.query_count,
            "query_index_world": oracle.per_world_count[world_id],
            "world_id": world_id,
            "stage": stage,
            "scale": scale,
            "clamp_port": "" if clamp_port is None else clamp_port,
            "probe": json.dumps(np.round(probe, 8).tolist(), separators=(",", ":")),
        }
    )
    return response


def macro_partner_from_clamp(
    baseline_markov: np.ndarray,
    response: np.ndarray,
    probe: np.ndarray,
    matching: tuple[tuple[int, int], ...],
    source_micro: int,
) -> dict[str, Any]:
    common, difference = pair_basis(matching, baseline_markov.shape[1])
    baseline = np.einsum("tij,j->ti", baseline_markov, probe)
    delta = response - baseline
    scores = np.zeros(4, dtype=float)
    for q in range(4):
        if q == source_micro:
            scores[q] = -np.inf
            continue
        c_trace = np.array([float(common[q] @ row) for row in delta[1:]])
        d_trace = np.array([float(difference[q] @ row) for row in delta[1:]])
        scores[q] = float(np.sqrt(np.dot(c_trace, c_trace) + np.dot(d_trace, d_trace)))
    order = np.argsort(scores)[::-1]
    partner = int(order[0])
    margin = float(scores[partner] / max(float(scores[order[1]]), 1.0e-15))
    return {"partner_micro": partner, "scores": [None if not np.isfinite(x) else float(x) for x in scores], "margin_ratio": margin}


def partition_from_partner(source: int, partner: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    first = tuple(sorted((int(source), int(partner))))
    second = tuple(sorted(set(range(4)) - set(first)))
    return (first, second) if first[0] == 0 else (second, first)


def rank_derivative_candidates(
    markov4: np.ndarray,
    markov6: np.ndarray,
    matching: tuple[tuple[int, int], ...],
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for partition in macro_partitions(4):
        from tomograph_core import macro_role_matrix

        basis = macro_role_matrix(matching, partition)
        delta = project_markov(markov6 - markov4, basis)
        fit = fit_derivative_braid(delta)
        finite_anti = fit["antisymmetry_residual"] if np.isfinite(fit["antisymmetry_residual"]) else 10.0
        objective = (
            fit["recurrence_residual"]
            + fit["equal_diagonal_residual"]
            + finite_anti
            + max(fit["discriminant"], 0.0)
            + max(0.0, 0.25 - fit["family_balance"])
        )
        out.append(
            {
                "partition": partition,
                "macro_groups": canonical_macro_groups(matching, partition),
                "fit": fit,
                "objective": float(objective),
                "pass": derivative_pass(fit),
            }
        )
    out.sort(key=lambda x: (x["objective"], x["macro_groups"]))
    return out


def evaluate_world(
    oracle: BoundaryOracle,
    world_id: str,
    thresholds: Thresholds,
    query_log: list[dict[str, Any]],
) -> dict[str, Any]:
    p = oracle.port_count
    # The columns are a generic, hierarchy-free D-optimal design.
    generic = hadamard(p).astype(float) / np.sqrt(float(p))
    responses2: list[np.ndarray] = []
    matching_trace: list[dict[str, Any]] = []
    for q in range(p):
        responses2.append(query(oracle, query_log, world_id, 2, generic[:, q], "GENERIC_DOMAIN_SKETCH"))
        if q + 1 >= 4:
            partial = reconstruct_markov(responses2, generic[:, : q + 1])
            ranked = rank_matchings(partial)
            matching_trace.append(
                {
                    "probe_count": q + 1,
                    "best_matching": [list(x) for x in ranked[0]["matching"]],
                    "score": ranked[0]["score"],
                    "relative_margin": ranked[0].get("relative_margin", 0.0),
                }
            )
    markov2 = reconstruct_markov(responses2, generic)
    pair_rank = rank_matchings(markov2)
    passive_matching = pair_rank[0]["matching"]
    passive_pair_margin = float(pair_rank[0].get("relative_margin", 0.0))
    passive_pair_score = float(pair_rank[0]["score"])
    passive_ambiguous = bool(passive_pair_margin < thresholds.matching_margin or passive_pair_score < 0.12)

    clamp_trace: list[dict[str, Any]] = []
    candidate_matchings = perfect_matchings(range(p)) if passive_ambiguous else [passive_matching]
    resolved_ports: set[int] = set()
    pair_clamp_count = 0
    if passive_ambiguous:
        while len(candidate_matchings) > 1 and pair_clamp_count < thresholds.max_pair_clamps:
            port = choose_entropy_port(candidate_matchings, resolved_ports)
            probe = np.eye(p)[:, port]
            response = query(oracle, query_log, world_id, 2, probe, "ACTIVE_PAIR_CLAMP", clamp_port=port)
            inferred = infer_partner_from_clamp(markov2, response, probe, port)
            partner = int(inferred["partner"])
            pair = tuple(sorted((port, partner)))
            filtered = [m for m in candidate_matchings if pair in canonical_matching(m)]
            clamp_trace.append(
                {
                    "clamp_port": port,
                    "inferred_partner": partner,
                    "margin_ratio": inferred["margin_ratio"],
                    "candidates_before": len(candidate_matchings),
                    "candidates_after": len(filtered),
                }
            )
            if inferred["margin_ratio"] < thresholds.clamp_partner_margin or not filtered:
                break
            candidate_matchings = filtered
            resolved_ports.update(pair)
            pair_clamp_count += 1
    if len(candidate_matchings) == 1:
        matching = canonical_matching(candidate_matchings[0])
        pairing_resolved = True
    elif not passive_ambiguous:
        matching = canonical_matching(passive_matching)
        pairing_resolved = True
    else:
        matching = canonical_matching(passive_matching)
        pairing_resolved = False

    # The second probe basis is born from the inferred microdomains.  It exposes
    # all common roles first, then all difference roles, without pre-given A/B.
    role_basis = pair_role_matrix(matching, common_first=True)
    responses4 = [
        query(oracle, query_log, world_id, 4, role_basis[:, q], "DISCOVERED_COMMON_DIFFERENCE_SCALE4")
        for q in range(p)
    ]
    markov4 = reconstruct_markov(responses4, role_basis)
    pair_rank4 = rank_matchings(markov4)
    matching4 = canonical_matching(pair_rank4[0]["matching"])
    # A larger domain is allowed to obscure the flat pair ranking.  Identity is
    # preserved when the scale-4 response is a positive memory extension of
    # scale 2, rather than a replacement of it.
    increments = []
    for lag in range(1, min(9, len(markov2), len(markov4))):
        increment = 0.5 * ((markov4[lag] - markov2[lag]) + (markov4[lag] - markov2[lag]).T)
        increments.append(increment)
    aggregate_increment = np.sum(increments, axis=0) if increments else -np.eye(p)
    growth_identity_margin = float(
        np.linalg.eigvalsh(aggregate_increment).min() / max(np.linalg.norm(aggregate_increment), 1.0e-15)
    )
    pairing_stability = 1.0 if growth_identity_margin >= -0.02 else 0.0

    macro_rank4 = rank_macro_partitions(markov4, matching)
    partition4 = macro_rank4[0]["partition"]
    passive_macro_margin = float(macro_rank4[0].get("relative_margin", 0.0))
    passive_macro_score = float(macro_rank4[0]["score"])
    macro_ambiguous = bool(passive_macro_margin < thresholds.macro_margin or passive_macro_score < 0.025)
    macro_clamp = None
    if macro_ambiguous and pair_clamp_count > 0 and pairing_resolved:
        source_micro = 0
        clamp_port = matching[source_micro][0]
        common, _ = pair_basis(matching, p)
        response = query(
            oracle,
            query_log,
            world_id,
            4,
            common[source_micro],
            "ACTIVE_MACRO_CLAMP",
            clamp_port=clamp_port,
        )
        macro_clamp = macro_partner_from_clamp(markov4, response, common[source_micro], matching, source_micro)
        partition4 = partition_from_partner(source_micro, int(macro_clamp["partner_micro"]))
        macro_resolved = bool(macro_clamp["margin_ratio"] >= thresholds.clamp_partner_margin)
    else:
        macro_resolved = not macro_ambiguous

    # Final scale, still in the domain-derived basis.  This supplies the full
    # boundary memory needed for an honest Hankel-rank certificate.
    responses6 = [
        query(oracle, query_log, world_id, 6, role_basis[:, q], "DISCOVERED_COMMON_DIFFERENCE_SCALE6")
        for q in range(p)
    ]
    markov6 = reconstruct_markov(responses6, role_basis)
    macro_rank6 = rank_macro_partitions(markov6, matching)
    partition6 = macro_rank6[0]["partition"]
    macro_stability = 1.0 if canonical_macro_groups(matching, partition4) == canonical_macro_groups(matching, partition6) else 0.0

    derivative_candidates = rank_derivative_candidates(markov4, markov6, matching)
    selected_lower = next(
        x for x in derivative_candidates if x["macro_groups"] == canonical_macro_groups(matching, partition4)
    )
    best_derivative = derivative_candidates[0]
    fit = selected_lower["fit"]

    memory_estimates = [
        estimate_memory_order(markov2, thresholds),
        estimate_memory_order(markov4, thresholds),
        estimate_memory_order(markov6, thresholds),
    ]
    memory_profile = [int(x["order"]) for x in memory_estimates]
    memory_interval = [[int(x["lower_order"]), int(x["upper_order"])] for x in memory_estimates]

    intervention_selected = bool(passive_ambiguous and pair_clamp_count > 0 and pairing_resolved and macro_resolved)
    if intervention_selected:
        predicted_class = "INTERVENTION_SELECTED_DOMAIN_TREE"
    elif not pairing_resolved or pairing_stability < thresholds.hierarchy_stability:
        predicted_class = "NO_STABLE_DOMAIN_TREE"
    elif macro_stability < 1.0 and best_derivative["pass"]:
        predicted_class = "IDENTITY_EXCHANGE"
    elif fit["family_balance"] < thresholds.family_balance and fit["recurrence_residual"] <= 0.15 and fit["discriminant"] < 0.0:
        predicted_class = "SINGLE_FAMILY_COLLAPSE"
    elif selected_lower["pass"]:
        predicted_class = "COHERENT_DERIVATIVE_BRAID"
    elif fit["recurrence_residual"] <= thresholds.derivative_recurrence and (
        fit["discriminant"] >= thresholds.derivative_discriminant
        or not np.isfinite(fit["antisymmetry_residual"])
        or fit["antisymmetry_residual"] > thresholds.derivative_antisymmetry
    ):
        predicted_class = "CORRELATED_NOT_DERIVATIVE"
    elif best_derivative["pass"] and best_derivative["macro_groups"] != canonical_macro_groups(matching, partition4):
        predicted_class = "IDENTITY_EXCHANGE"
    else:
        predicted_class = "NO_STABLE_GLOBAL_MODE"

    return {
        "world_id": world_id,
        "predicted_class": predicted_class,
        "matching": [list(x) for x in matching],
        "matching_scale4": [list(x) for x in matching4],
        "pairing_resolved": pairing_resolved,
        "pairing_stability": pairing_stability,
        "growth_identity_margin_2_to_4": growth_identity_margin,
        "flat_matching_scale4_overlap": matching_overlap(matching, matching4),
        "passive_pair_score": passive_pair_score,
        "passive_pair_margin": passive_pair_margin,
        "matching_trace": matching_trace,
        "pair_clamp_count": pair_clamp_count,
        "clamp_trace": clamp_trace,
        "macro_groups": [list(x) for x in canonical_macro_groups(matching, partition4)],
        "macro_groups_scale6": [list(x) for x in canonical_macro_groups(matching, partition6)],
        "macro_resolved": macro_resolved,
        "macro_stability": macro_stability,
        "passive_macro_score": passive_macro_score,
        "passive_macro_margin": passive_macro_margin,
        "macro_clamp": macro_clamp,
        "derivative": fit,
        "best_derivative_candidate": best_derivative,
        "memory_order_profile_246": memory_profile,
        "memory_order_interval_246": memory_interval,
        "query_count": oracle.per_world_count[world_id],
        "budget": oracle.query_budget,
        "budget_ok": oracle.per_world_count[world_id] <= oracle.query_budget,
    }


def evaluate(root: Path, relative_noise: float | None = None, write_outputs: bool = True, noise_seed_offset: int = 0) -> dict[str, Any]:
    metadata = json.loads((root / "data" / "PUBLIC_METADATA.json").read_text(encoding="utf-8"))
    oracle = BoundaryOracle(root, relative_noise=relative_noise, noise_seed_offset=noise_seed_offset)
    thresholds = Thresholds()
    query_log: list[dict[str, Any]] = []
    predictions: list[dict[str, Any]] = []
    for world_id in metadata["world_ids"]:
        predictions.append(evaluate_world(oracle, world_id, thresholds, query_log))
    result = {
        "schema": "MRK_UNKNOWN_FAMILY_DERIVATIVE_DOMAIN_PREDICTIONS_v1",
        "relative_noise": oracle.relative_noise,
        "thresholds": thresholds.__dict__,
        "worlds": predictions,
        "total_query_count": oracle.query_count,
        "mean_queries_per_world": float(np.mean([x["query_count"] for x in predictions])),
        "max_queries_per_world": int(max(x["query_count"] for x in predictions)),
        "all_within_budget": bool(all(x["budget_ok"] for x in predictions)),
        "generic_probe_design": {
            "type": "Sylvester-Hadamard D-optimal orthonormal basis",
            "dimension": oracle.port_count,
            "condition_number": 1.0,
            "hierarchy_information_used": False,
        },
        "adaptive_probe_design": {
            "scale4_and_scale6_basis": "common/difference basis synthesized from inferred microdomain involution",
            "raw_clamps": "chosen online by maximum partner entropy only when passive pairing remains ambiguous",
        },
    }
    if write_outputs:
        results = root / "results"
        results.mkdir(exist_ok=True)
        (results / "PREDICTIONS.json").write_bytes(canonical_json(result))
        digest = hashlib.sha256(canonical_json(result)).hexdigest()
        (results / "PREDICTIONS.sha256").write_text(digest + "  PREDICTIONS.json\n", encoding="utf-8")
        write_csv(results / "QUERY_LOG.csv", query_log)
        flat_rows: list[dict[str, Any]] = []
        domain_rows: list[dict[str, Any]] = []
        for x in predictions:
            flat_rows.append(
                {
                    "world_id": x["world_id"],
                    "predicted_class": x["predicted_class"],
                    "matching": json.dumps(x["matching"], separators=(",", ":")),
                    "macro_groups": json.dumps(x["macro_groups"], separators=(",", ":")),
                    "memory_order_profile_246": json.dumps(x["memory_order_profile_246"]),
                    "memory_order_interval_246": json.dumps(x["memory_order_interval_246"]),
                    "derivative_radius": x["derivative"]["radius"],
                    "derivative_phase_abs": x["derivative"]["phase_abs"],
                    "derivative_recurrence": x["derivative"]["recurrence_residual"],
                    "family_balance": x["derivative"]["family_balance"],
                    "pair_clamp_count": x["pair_clamp_count"],
                    "query_count": x["query_count"],
                }
            )
            domain_rows.extend(
                [
                    {"world_id": x["world_id"], "level": "micro", "scale": 2, "score": x["passive_pair_score"], "margin": x["passive_pair_margin"]},
                    {"world_id": x["world_id"], "level": "macro", "scale": 4, "score": x["passive_macro_score"], "margin": x["passive_macro_margin"]},
                    {"world_id": x["world_id"], "level": "global_derivative", "scale": 6, "score": 1.0 - x["derivative"]["recurrence_residual"], "margin": x["derivative"]["family_balance"]},
                ]
            )
        write_csv(results / "WORLD_PREDICTIONS.csv", flat_rows)
        write_csv(results / "DOMAIN_TOMOGRAM.csv", domain_rows)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--noise", type=float, default=None)
    args = parser.parse_args()
    result = evaluate(Path(args.root), relative_noise=args.noise, write_outputs=True)
    print(json.dumps({k: result[k] for k in ("relative_noise", "total_query_count", "mean_queries_per_world", "max_queries_per_world", "all_within_budget")}, indent=2))


if __name__ == "__main__":
    main()
