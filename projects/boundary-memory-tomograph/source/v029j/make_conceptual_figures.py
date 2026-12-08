#!/usr/bin/env python3
"""Additional explanatory SVGs for MRK v0.29J."""
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)


def active_search() -> None:
    fig, ax = plt.subplots(figsize=(10.8, 4.2))
    ax.axis("off")
    xs = [0.07, 0.23, 0.39, 0.55, 0.73, 0.90]
    labels = [
        "105\nparowań", "15", "3", "1\nparowanie", "3\npodziały 2+2", "1\nhierarchia"
    ]
    for x, label in zip(xs, labels):
        ax.text(x, 0.57, label, ha="center", va="center", transform=ax.transAxes,
                bbox=dict(boxstyle="round,pad=0.48", fc="white"))
    arrow_labels = ["zacisk 1", "zacisk 2", "zacisk 3", "narodziny mikrodomem", "zacisk makro"]
    for i in range(len(xs) - 1):
        ax.annotate("", xy=(xs[i+1]-0.055, 0.57), xytext=(xs[i]+0.055, 0.57),
                    xycoords="axes fraction", arrowprops=dict(arrowstyle="->"))
        ax.text((xs[i]+xs[i+1])/2, 0.72 if i % 2 == 0 else 0.40, arrow_labels[i],
                ha="center", va="center", fontsize=9, transform=ax.transAxes)
    ax.text(0.5, 0.12, "Interwencja nie zgaduje całego drzewa — zadaje pytanie, które maksymalnie rozcina pozostałe hipotezy.",
            ha="center", transform=ax.transAxes)
    ax.set_title("Aktywne odkrywanie nieznanych rodzin portów")
    fig.tight_layout()
    fig.savefig(FIG / "06_ACTIVE_HIERARCHY_SEARCH.svg")
    plt.close(fig)


def derivative_braid() -> None:
    fig, ax = plt.subplots(figsize=(10.8, 5.0))
    ax.axis("off")
    boxes = {
        "Ac": (0.14, 0.76, "A: część wspólna"),
        "Ad": (0.14, 0.28, "A: różnica"),
        "Bc": (0.86, 0.76, "B: część wspólna"),
        "Bd": (0.86, 0.28, "B: różnica"),
        "M": (0.50, 0.54, "pamięć skali\n+ wspólny tryb"),
    }
    for _, (x, y, label) in boxes.items():
        ax.text(x, y, label, ha="center", va="center", transform=ax.transAxes,
                bbox=dict(boxstyle="round,pad=0.5", fc="white"))
    # Four roles feed one inherited public memory.
    for source in ("Ac", "Ad", "Bc", "Bd"):
        x1, y1, _ = boxes[source]
        x2, y2, _ = boxes["M"]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="->", linewidth=1.1))
    ax.text(0.34, 0.68, "wspólność A", ha="center", fontsize=9, transform=ax.transAxes)
    ax.text(0.66, 0.68, "wspólność B", ha="center", fontsize=9, transform=ax.transAxes)
    ax.text(0.34, 0.38, "orientacja A", ha="center", fontsize=9, transform=ax.transAxes)
    ax.text(0.66, 0.38, "orientacja B", ha="center", fontsize=9, transform=ax.transAxes)
    # The difference channels predict one another's change.
    xa, ya, _ = boxes["Ad"]
    xb, yb, _ = boxes["Bd"]
    ax.annotate("", xy=(xb-0.02, yb+0.01), xytext=(xa+0.02, ya+0.01), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0.24", linewidth=1.2))
    ax.annotate("", xy=(xa+0.02, ya-0.01), xytext=(xb-0.02, yb-0.01), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0.24", linewidth=1.2))
    ax.text(0.50, 0.30, "ΔB ≈ +ωA", ha="center", fontsize=10, transform=ax.transAxes)
    ax.text(0.50, 0.17, "ΔA ≈ −ωB", ha="center", fontsize=10, transform=ax.transAxes)
    ax.text(0.5, 0.055, "Tożsamość nie jest bezruchem: przeżywa jako niezmiennik wzajemnej zmiany obu rodzin.",
            ha="center", transform=ax.transAxes)
    ax.set_title("Część wspólna, różnica i pochodny splot dwóch rodzin")
    fig.tight_layout()
    fig.savefig(FIG / "07_COMMON_DIFFERENCE_DERIVATIVE_BRAID.svg")
    plt.close(fig)


if __name__ == "__main__":
    active_search()
    derivative_braid()
    print("Additional figures written.")
