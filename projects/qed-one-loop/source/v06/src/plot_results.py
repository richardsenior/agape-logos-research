from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def save_figure(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=180)
    plt.close()


def plot_all(root: Path) -> None:
    results = root / "results"

    gauge = read_csv(results / "gauge_parameter_scan.csv")
    x = np.asarray([float(row["gauge_xi"]) for row in gauge])
    plt.figure(figsize=(9, 5.5))
    for index in range(1, 9):
        plt.plot(x, [float(row[f"tau{index}_abs"]) for row in gauge], marker="o", label=f"|τ{index}|")
    plt.yscale("log")
    plt.xlabel("parametr cechowania ξ")
    plt.ylabel("wartość bezwzględna współczynnika")
    plt.title("Osiem współczynników poprzecznego vertexu")
    plt.legend(ncol=4, fontsize=8)
    plt.grid(alpha=0.25)
    save_figure(results / "one_loop_transverse_coefficients_vs_gauge.png")

    pv = read_csv(results / "pauli_villars_convergence.csv")
    xpv = np.asarray([float(row["pauli_villars_mass"]) for row in pv])
    plt.figure(figsize=(9, 5.5))
    for index in range(1, 9):
        plt.plot(xpv, [float(row[f"tau{index}_abs"]) for row in pv], marker="o", label=f"|τ{index}|")
    plt.xlabel("masa Pauli–Villarsa")
    plt.ylabel("wartość bezwzględna współczynnika")
    plt.title("Stabilizacja współczynników przy odsuwaniu regulatora UV")
    plt.legend(ncol=4, fontsize=8)
    plt.grid(alpha=0.25)
    save_figure(results / "pauli_villars_transverse_convergence.png")

    quad = read_csv(results / "quadrature_convergence.csv")
    points = np.asarray([int(row["points"]) for row in quad])
    plt.figure(figsize=(8, 5))
    plt.loglog(points, [float(row["ward_residual"]) for row in quad], marker="o", label="Ward")
    plt.loglog(points, [float(row["transverse_residual"]) for row in quad], marker="o", label="poprzeczność")
    plt.loglog(points, [float(row["reconstruction_relative"]) for row in quad], marker="o", label="rekonstrukcja 8 tensorów")
    plt.xlabel("liczba punktów kwadratury 4D")
    plt.ylabel("residual")
    plt.title("Zbieżność wykonania jednopętlowego")
    plt.legend()
    plt.grid(alpha=0.25)
    save_figure(results / "one_loop_quadrature_convergence.png")

    bridge = json.loads((results / "transverse_hodge_bridge_certificate.json").read_text(encoding="utf-8"))
    labels = ["pełny tensor", "transfer 12", "residual Hodge", "diag+transfer"]
    values = [
        bridge["full_lorentz_spinor_rank"],
        bridge["directed_anchor_transfer_rank"],
        bridge["hodge_residual_transfer_rank"],
        bridge["combined_diagonal_and_transfer_rank"],
    ]
    plt.figure(figsize=(8, 5))
    plt.bar(labels, values)
    plt.ylim(0, 9)
    plt.ylabel("ranga")
    plt.title("Osiem tensorów: 1 tryb łoża + 7 trybów transferu")
    plt.xticks(rotation=18)
    for index, value in enumerate(values):
        plt.text(index, value + 0.15, str(value), ha="center")
    save_figure(results / "eight_tensor_to_hodge_rank_bridge.png")

    metrics = read_csv(results / "external_zeta_holdout_family_metrics.csv")
    names = [row["family"] for row in metrics]
    errors = [float(row["median_relative_trace_error"]) for row in metrics]
    plt.figure(figsize=(10, 5.5))
    plt.bar(np.arange(len(names)), errors)
    plt.yscale("log")
    plt.xticks(np.arange(len(names)), names, rotation=35, ha="right", fontsize=8)
    plt.ylabel("mediana względnego błędu śladu 12D")
    plt.title("Zewnętrzny holdout: bloki zer ζ wobec równych kontroli")
    save_figure(results / "external_zeta_holdout_family_comparison.png")

    evaluation = json.loads((results / "external_zeta_layer_holdout_evaluation.json").read_text(encoding="utf-8"))
    permutation = np.asarray(evaluation["canonical_block_permutation_audit"]["control_scores"], dtype=float)
    canonical = float(evaluation["canonical_block_permutation_audit"]["canonical_median_error"])
    plt.figure(figsize=(8, 5))
    plt.hist(permutation, bins=35, alpha=0.8)
    plt.axvline(canonical, linestyle="--", linewidth=2, label=f"kolejność kanoniczna = {canonical:.3f}")
    plt.xlabel("mediana błędu holdoutu")
    plt.ylabel("liczba permutacji")
    plt.title("Czy kolejność bloków zer wybiera warstwy?")
    plt.legend()
    save_figure(results / "external_zeta_layer_order_permutation_control.png")

    redundancy = evaluation["cumulative_noise_redundancy"]["median_errors_by_block_depth"]
    plt.figure(figsize=(8, 5))
    plt.plot(np.arange(1, len(redundancy) + 1), redundancy, marker="o")
    plt.yscale("log")
    plt.xlabel("liczba skumulowanych bloków zer")
    plt.ylabel("mediana błędu rekonstrukcji przy szumie")
    plt.title("Pozytywny wynik: kolejne bloki dodają redundancję readbacku")
    plt.grid(alpha=0.25)
    save_figure(results / "external_zeta_cumulative_redundancy.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    arguments = parser.parse_args()
    plot_all(Path(arguments.root).resolve())
