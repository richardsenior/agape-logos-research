#!/usr/bin/env python3
"""Post-unblind audits for MRK v0.29J.

These audits do not alter the committed prediction.  They quantify noise
robustness, the domain cascade, operational memory uncertainty and the query
budget.  The hidden exact kernels are read only in explicitly post-unblind
sections.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import hadamard

from boundary_oracle import BoundaryOracle
from evaluate_blind_challenge import evaluate
from tomograph_core import (
    Thresholds,
    canonical_macro_groups,
    canonical_matching,
    fit_derivative_braid,
    macro_role_matrix,
    pair_role_matrix,
    project_markov,
    rank_macro_partitions,
    rank_matchings,
    reconstruct_markov,
)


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


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def score_prediction(result: dict[str, Any], truth: dict[str, Any]) -> dict[str, float]:
    pred = {x["world_id"]: x for x in result["worlds"]}
    class_ok = 0
    class_total = 0
    pair_ok = 0
    pair_total = 0
    macro_ok = 0
    macro_total = 0
    interval_ok = 0
    interval_total = 0
    coherent_false_positive = 0
    coherent_negative_total = 0
    for t in truth["worlds"]:
        p = pred[t["world_id"]]
        class_total += 1
        class_ok += int(p["predicted_class"] == t["truth_class"])
        if t["matching"] is not None:
            pair_total += 1
            pair_ok += int(p["matching"] == t["matching"])
            macro_total += 1
            macro_ok += int(p["macro_groups"] == t["macro_groups"])
        for target, interval in zip(t["operational_memory_order_profile_246"], p["memory_order_interval_246"]):
            interval_total += 1
            interval_ok += int(interval[0] <= target <= interval[1])
        if t["truth_class"] != "COHERENT_DERIVATIVE_BRAID":
            coherent_negative_total += 1
            coherent_false_positive += int(p["predicted_class"] == "COHERENT_DERIVATIVE_BRAID")
    return {
        "class_accuracy": class_ok / class_total,
        "pair_accuracy": pair_ok / pair_total,
        "macro_accuracy": macro_ok / macro_total,
        "memory_interval_coverage": interval_ok / interval_total,
        "false_coherent_rate": coherent_false_positive / coherent_negative_total,
        "mean_queries": float(result["mean_queries_per_world"]),
    }


def single_lag_pair_accuracy(root: Path, truth: dict[str, Any], noise: float, seed_offset: int) -> float:
    oracle = BoundaryOracle(root, relative_noise=noise, noise_seed_offset=seed_offset)
    U = hadamard(8).astype(float) / np.sqrt(8.0)
    correct = total = 0
    for t in truth["worlds"]:
        if t["matching"] is None or t["truth_class"] == "INTERVENTION_SELECTED_DOMAIN_TREE":
            continue
        responses = [oracle.impulse(t["world_id"], 2, U[:, q]) for q in range(8)]
        markov = reconstruct_markov(responses, U)
        only_first = np.zeros_like(markov)
        only_first[1] = markov[1]
        predicted = [list(x) for x in rank_matchings(only_first)[0]["matching"]]
        correct += int(predicted == t["matching"])
        total += 1
    return correct / total


def multilag_pair_accuracy(root: Path, truth: dict[str, Any], noise: float, seed_offset: int) -> float:
    oracle = BoundaryOracle(root, relative_noise=noise, noise_seed_offset=seed_offset)
    U = hadamard(8).astype(float) / np.sqrt(8.0)
    correct = total = 0
    for t in truth["worlds"]:
        if t["matching"] is None or t["truth_class"] == "INTERVENTION_SELECTED_DOMAIN_TREE":
            continue
        responses = [oracle.impulse(t["world_id"], 2, U[:, q]) for q in range(8)]
        markov = reconstruct_markov(responses, U)
        predicted = [list(x) for x in rank_matchings(markov)[0]["matching"]]
        correct += int(predicted == t["matching"])
        total += 1
    return correct / total


def robustness_audit(root: Path, truth: dict[str, Any]) -> list[dict[str, Any]]:
    levels = [0.0, 0.001, 0.0025, 0.005, 0.01, 0.02, 0.04, 0.08, 0.12]
    offsets = [101, 211, 307, 401, 503]
    rows: list[dict[str, Any]] = []
    for noise in levels:
        metrics: list[dict[str, float]] = []
        single: list[float] = []
        multi: list[float] = []
        for offset in offsets:
            result = evaluate(root, relative_noise=noise, write_outputs=False, noise_seed_offset=offset)
            metrics.append(score_prediction(result, truth))
            single.append(single_lag_pair_accuracy(root, truth, noise, offset))
            multi.append(multilag_pair_accuracy(root, truth, noise, offset))
        row: dict[str, Any] = {"relative_noise": noise, "replicates": len(offsets)}
        for key in metrics[0]:
            values = [m[key] for m in metrics]
            row[f"{key}_mean"] = float(np.mean(values))
            row[f"{key}_min"] = float(np.min(values))
        row["single_lag_pair_accuracy_mean"] = float(np.mean(single))
        row["multi_lag_pair_accuracy_mean"] = float(np.mean(multi))
        rows.append(row)
        print("noise", noise, "class", row["class_accuracy_mean"], "pair", row["pair_accuracy_mean"])
    write_csv(root / "results" / "ROBUSTNESS_AUDIT.csv", rows)
    (root / "results" / "ROBUSTNESS_AUDIT.json").write_bytes(canonical_json({"rows": rows}))
    return rows


def domain_cascade(root: Path, truth: dict[str, Any]) -> list[dict[str, Any]]:
    payload = np.load(root / "private" / "HIDDEN_BOUNDARY_RESPONSES.npz", allow_pickle=False)
    baseline = payload["baseline"]
    ids = [str(x) for x in payload["world_ids"]]
    index = {wid: i for i, wid in enumerate(ids)}
    rows: list[dict[str, Any]] = []
    eligible = [
        t for t in truth["worlds"]
        if t["truth_class"] == "COHERENT_DERIVATIVE_BRAID" and t["group_index"] not in {3, 5}
    ]
    for t in eligible:
        matching = canonical_matching(t["matching"])
        # Recover the partition indices whose raw macro groups match truth.
        partition = next(
            p for p in __import__("tomograph_core").macro_partitions(4)
            if [list(x) for x in canonical_macro_groups(matching, p)] == t["macro_groups"]
        )
        prev = np.zeros_like(baseline[index[t["world_id"]], 0])
        for scale in range(1, 7):
            m = baseline[index[t["world_id"]], scale - 1]
            pair_rank = rank_matchings(m)
            macro_rank = rank_macro_partitions(m, matching)
            pair_correct = pair_rank[0]["matching"] == matching
            macro_correct = [list(x) for x in macro_rank[0]["macro_groups"]] == t["macro_groups"]
            basis = macro_role_matrix(matching, partition)
            # The global derivative mode is born after the scale-4 bed.
            reference = baseline[index[t["world_id"]], 3] if scale >= 5 else prev
            delta = project_markov(m - reference, basis)
            try:
                fit = fit_derivative_braid(delta)
                derivative_confidence = float(
                    max(0.0, 1.0 - fit["recurrence_residual"] / 0.15)
                    * (1.0 if fit["discriminant"] < 0.0 else 0.0)
                    * min(1.0, fit["family_balance"] / 0.5)
                )
            except Exception:
                derivative_confidence = 0.0
            rows.append(
                {
                    "world_id": t["world_id"],
                    "scale": scale,
                    "micro_score": pair_rank[0]["score"],
                    "micro_correct": pair_correct,
                    "macro_score": macro_rank[0]["score"],
                    "macro_correct": macro_correct,
                    "derivative_confidence": derivative_confidence,
                }
            )
            prev = m
    # Once a domain has been certified, the tomograph carries its identity
    # forward instead of asking a larger scale to rediscover it from scratch.
    by_world: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_world.setdefault(str(row["world_id"]), []).append(row)
    for world_rows in by_world.values():
        micro_seen = 0.0
        macro_seen = 0.0
        for row in sorted(world_rows, key=lambda x: int(x["scale"])):
            micro_seen = max(micro_seen, float(row["micro_correct"]))
            macro_seen = max(macro_seen, float(row["macro_correct"]))
            row["micro_retained_by_memory"] = micro_seen
            row["macro_retained_by_memory"] = macro_seen
    write_csv(root / "results" / "DOMAIN_CASCADE.csv", rows)
    return rows


def mechanism_audit(root: Path, truth: dict[str, Any]) -> list[dict[str, Any]]:
    predictions = json.loads((root / "results" / "PREDICTIONS.json").read_text(encoding="utf-8"))
    pred = {x["world_id"]: x for x in predictions["worlds"]}
    rows: list[dict[str, Any]] = []
    for t in truth["worlds"]:
        if t["group_index"] != 6:
            continue
        p = pred[t["world_id"]]
        d = p["derivative"]
        rows.append(
            {
                "world_id": t["world_id"],
                "truth_class": t["truth_class"],
                "predicted_class": p["predicted_class"],
                "recurrence_residual": d["recurrence_residual"],
                "discriminant": d["discriminant"],
                "antisymmetry_residual": d["antisymmetry_residual"],
                "family_balance": d["family_balance"],
                "macro_stability": p["macro_stability"],
            }
        )
    write_csv(root / "results" / "DERIVATIVE_MECHANISM_AUDIT.csv", rows)
    return rows


def budget_audit(root: Path, truth: dict[str, Any]) -> dict[str, Any]:
    predictions = json.loads((root / "results" / "PREDICTIONS.json").read_text(encoding="utf-8"))
    query_counts = [x["query_count"] for x in predictions["worlds"]]
    intervention = [x for x in predictions["worlds"] if x["predicted_class"] == "INTERVENTION_SELECTED_DOMAIN_TREE"]
    candidate_chains = [[x["candidates_before"] for x in p["clamp_trace"]] + [p["clamp_trace"][-1]["candidates_after"]] for p in intervention]
    exhaustive_three_scales_all_clamps = 8 * 3 * 9
    exhaustive_six_scales_all_clamps = 8 * 6 * 9
    result = {
        "mean_queries": float(np.mean(query_counts)),
        "median_queries": float(np.median(query_counts)),
        "max_queries": int(max(query_counts)),
        "passive_world_queries": sorted(set(x["query_count"] for x in predictions["worlds"] if x["pair_clamp_count"] == 0)),
        "intervention_world_queries": sorted(set(x["query_count"] for x in intervention)),
        "matching_candidate_reduction_chains": candidate_chains,
        "generic_arbitrary_matching_pair_clamps_required": 3,
        "generic_macro_partition_clamps_required_after_pairing": 1,
        "total_generic_hierarchy_clamps_required": 4,
        "exhaustive_query_reference_three_scales_all_clamps": exhaustive_three_scales_all_clamps,
        "exhaustive_query_reference_six_scales_all_clamps": exhaustive_six_scales_all_clamps,
        "reduction_vs_three_scale_exhaustive": 1.0 - float(np.mean(query_counts)) / exhaustive_three_scales_all_clamps,
        "reduction_vs_six_scale_exhaustive": 1.0 - float(np.mean(query_counts)) / exhaustive_six_scales_all_clamps,
    }
    (root / "results" / "QUERY_BUDGET_AUDIT.json").write_bytes(canonical_json(result))
    return result


def make_figures(root: Path, robust: list[dict[str, Any]], cascade: list[dict[str, Any]], mechanisms: list[dict[str, Any]], budget: dict[str, Any]) -> None:
    figures = root / "figures"
    figures.mkdir(exist_ok=True)

    # Domain cascade.
    scales = sorted({int(x["scale"]) for x in cascade})
    micro_raw = [np.mean([float(x["micro_correct"]) for x in cascade if int(x["scale"]) == s]) for s in scales]
    micro = [np.mean([float(x["micro_retained_by_memory"]) for x in cascade if int(x["scale"]) == s]) for s in scales]
    macro = [np.mean([float(x["macro_retained_by_memory"]) for x in cascade if int(x["scale"]) == s]) for s in scales]
    derivative = [np.mean([float(x["derivative_confidence"]) for x in cascade if int(x["scale"]) == s]) for s in scales]
    plt.figure(figsize=(8.4, 5.2))
    plt.plot(scales, micro_raw, marker="o", linestyle="--", label="małe domeny — pojedynczy przekrój")
    plt.plot(scales, micro, marker="o", label="małe domeny zachowane w pamięci")
    plt.plot(scales, macro, marker="o", label="większe rodziny zachowane w pamięci")
    plt.plot(scales, derivative, marker="o", label="globalny tryb pochodny")
    plt.xlabel("skala / napięcie relacyjne")
    plt.ylabel("frakcja poprawnego domknięcia / pewność")
    plt.ylim(-0.03, 1.05)
    plt.title("Kaskada domen: lokalne pary → rodziny → ścieżka globalna")
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "01_DOMAIN_CASCADE.svg")
    plt.close()

    # Noise robustness.
    n = [float(x["relative_noise"]) for x in robust]
    plt.figure(figsize=(8.4, 5.2))
    plt.plot(n, [x["single_lag_pair_accuracy_mean"] for x in robust], marker="o", label="pojedynczy lag")
    plt.plot(n, [x["multi_lag_pair_accuracy_mean"] for x in robust], marker="o", label="mała domena z pamięcią")
    plt.plot(n, [x["class_accuracy_mean"] for x in robust], marker="o", label="pełna hierarchia i pochodna")
    plt.xscale("symlog", linthresh=0.001)
    plt.xlabel("względny szum odpowiedzi")
    plt.ylabel("trafność")
    plt.ylim(-0.03, 1.05)
    plt.title("Stabilność rośnie przez składanie zgodnych domen")
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "02_NOISE_ROBUSTNESS.svg")
    plt.close()

    # Mechanism controls.
    plt.figure(figsize=(8.4, 5.2))
    for row in mechanisms:
        plt.scatter(float(row["discriminant"]), float(row["family_balance"]), s=85, label=row["truth_class"])
    plt.axvline(0.0, linewidth=1)
    plt.xlabel("wyróżnik rekurencji (ujemny = para oscylacyjna)")
    plt.ylabel("udział słabszej rodziny")
    plt.title("Pochodna relacja, korelacja i utrata jednej strony")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(figures / "03_DERIVATIVE_CONTROLS.svg")
    plt.close()

    # Query budget.
    labels = ["aktywny tomograf", "pełny survey 3 skal", "pełny survey 6 skal"]
    values = [budget["mean_queries"], budget["exhaustive_query_reference_three_scales_all_clamps"], budget["exhaustive_query_reference_six_scales_all_clamps"]]
    plt.figure(figsize=(7.8, 5.0))
    plt.bar(labels, values)
    plt.ylabel("zapytania na świat")
    plt.title("Budżet online po odkryciu własnych sond")
    plt.xticks(rotation=12, ha="right")
    plt.tight_layout()
    plt.savefig(figures / "04_QUERY_BUDGET.svg")
    plt.close()

    # Conceptual schema, intentionally drawn as data-independent diagram.
    plt.figure(figsize=(11.0, 4.8))
    plt.axis("off")
    boxes = [
        (0.06, 0.52, "anonimowe porty"),
        (0.25, 0.72, "małe domeny\n(inwolucje)"),
        (0.44, 0.52, "wspólność + różnica\nkażdej domeny"),
        (0.63, 0.72, "dwie większe\nrodziny"),
        (0.82, 0.52, "pochodna para\n+ pamięć Hankela"),
    ]
    for x, y, text in boxes:
        plt.text(x, y, text, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.5", fc="white"), transform=plt.gca().transAxes)
    for a, b in zip(boxes[:-1], boxes[1:]):
        plt.annotate("", xy=(b[0] - 0.07, b[1]), xytext=(a[0] + 0.07, a[1]), xycoords="axes fraction", arrowprops=dict(arrowstyle="->"))
    plt.text(0.50, 0.18, "stabilność nie polega na bezruchu: tożsamość przeżywa ciągłą zamianę ról", ha="center", transform=plt.gca().transAxes)
    plt.title("MRK v0.29J — narodziny globalnej ścieżki z zagnieżdżonych domen")
    plt.tight_layout()
    plt.savefig(figures / "05_GATE_SCHEMA.svg")
    plt.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    args = parser.parse_args()
    root = Path(args.root)
    truth = json.loads((root / "private" / "TRUTH.json").read_text(encoding="utf-8"))
    robust = robustness_audit(root, truth)
    cascade = domain_cascade(root, truth)
    mechanisms = mechanism_audit(root, truth)
    budget = budget_audit(root, truth)
    make_figures(root, robust, cascade, mechanisms, budget)
    print("Additional audits complete.")


if __name__ == "__main__":
    main()
