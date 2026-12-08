from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

with open(ROOT / "outputs" / "current_run" / "key_metrics.json", encoding="utf-8") as f:
    metrics = json.load(f)

# 01 — architecture
fig, ax = plt.subplots(figsize=(12, 7))
ax.set_axis_off()
views = [
    (0.08, 0.72, "Konfiguracja graniczna\n14 kanałów"),
    (0.08, 0.52, "Odpowiedź energetyczna\n8 kanałów"),
    (0.08, 0.32, "Geometria i faza\n8 kanałów"),
    (0.08, 0.12, "Termika i utlenienie\n16 kanałów"),
]
for x, y, label in views:
    box = FancyBboxPatch((x, y), 0.25, 0.11, boxstyle="round,pad=0.02", linewidth=1.5, fill=False)
    ax.add_patch(box)
    ax.text(x + 0.125, y + 0.055, label, ha="center", va="center", fontsize=10)

center = FancyBboxPatch((0.43, 0.35), 0.25, 0.30, boxstyle="round,pad=0.03", linewidth=2.0, fill=False)
ax.add_patch(center)
ax.text(0.555, 0.55, "Wzajemne decodery\nbez etykiet pierwiastków", ha="center", va="center", fontsize=12)
ax.text(0.555, 0.45, "zamknięta droga\n→ residual holonomii", ha="center", va="center", fontsize=11)
for x, y, _ in views:
    ax.add_patch(FancyArrowPatch((x + 0.25, y + 0.055), (0.43, 0.5), arrowstyle="->", mutation_scale=14))
    ax.add_patch(FancyArrowPatch((0.43, 0.5), (x + 0.25, y + 0.055), arrowstyle="->", mutation_scale=14, connectionstyle="arc3,rad=0.12"))

out = FancyBboxPatch((0.77, 0.35), 0.18, 0.30, boxstyle="round,pad=0.03", linewidth=2.0, fill=False)
ax.add_patch(out)
ax.text(0.86, 0.56, "Klasa zgodności\njednego atomu", ha="center", va="center", fontsize=12)
ax.text(0.86, 0.44, "6 pętli parowych\n3 pełne cykle", ha="center", va="center", fontsize=10)
ax.add_patch(FancyArrowPatch((0.68, 0.5), (0.77, 0.5), arrowstyle="->", mutation_scale=16))
ax.set_title("v0.26D — fizyczny atom jako zgodność wielu perspektyw", fontsize=15)
fig.tight_layout()
fig.savefig(FIG / "01_physical_atomic_multiperspective_architecture.png", dpi=180)
plt.close(fig)

# 02 — validation hyperparameter surface
sel = pd.read_csv(ROOT / "outputs" / "stage_a" / "hyperparameter_selection.csv")
pivot = sel.pivot(index="alpha", columns="gamma", values="mean_accuracy")
fig, ax = plt.subplots(figsize=(8, 6))
im = ax.imshow(pivot.to_numpy(), aspect="auto", origin="lower")
ax.set_xticks(range(len(pivot.columns)), [f"{v:g}" for v in pivot.columns])
ax.set_yticks(range(len(pivot.index)), [f"{v:g}" for v in pivot.index])
ax.set_xlabel("gamma")
ax.set_ylabel("alpha")
ax.set_title("Wybór decodera wyłącznie na zbiorze walidacyjnym")
for i in range(len(pivot.index)):
    for j in range(len(pivot.columns)):
        ax.text(j, i, f"{pivot.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)
fig.colorbar(im, ax=ax, label="średnia trafność wzajemnego dopasowania")
fig.tight_layout()
fig.savefig(FIG / "02_validation_decoder_selection.png", dpi=180)
plt.close(fig)

# 03 — final holdout identity
pair = pd.read_csv(ROOT / "outputs" / "stage_b" / "holdout_pairwise_identity.csv")
x = np.arange(len(pair))
width = 0.34
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.bar(x - width / 2, pair["forward_accuracy"], width, label="jednokierunkowy")
ax.bar(x + width / 2, pair["reciprocal_accuracy"], width, label="wzajemny")
ax.axhline(1 / pair["holdout_size"].iloc[0], linestyle="--", linewidth=1.2, label="szansa")
ax.set_xticks(x, [name.replace("_", "\n") for name in pair["target_view"]])
ax.set_ylim(0, 1.05)
ax.set_ylabel("trafność dopasowania")
ax.set_title("Ślepy holdout: ten sam atom rozpoznany w innej reprezentacji")
ax.legend()
fig.tight_layout()
fig.savefig(FIG / "03_blind_holdout_cross_view_identity.png", dpi=180)
plt.close(fig)

# 04 — reciprocal cost matrix (configuration -> geometry)
costs = np.load(ROOT / "outputs" / "stage_b" / "holdout_cost_matrices.npz")
orders = pd.read_csv(ROOT / "outputs" / "stage_b" / "holdout_view_orders.csv")
post = pd.read_csv(ROOT / "outputs" / "posthoc_element_mapping.csv")
map_symbol = dict(zip(post["anonymous_id"], post["Symbol"]))
source_ids = orders[orders["view_index"] == 0].sort_values("position")["anonymous_id"].tolist()
target_ids = orders[orders["view_index"] == 2].sort_values("position")["anonymous_id"].tolist()
C = costs["reciprocal_02"]
# Reorder both axes by anonymous identity for visual audit only.
all_ids = sorted(source_ids)
rorder = [source_ids.index(v) for v in all_ids]
corder = [target_ids.index(v) for v in all_ids]
Cr = C[np.ix_(rorder, corder)]
labels = [map_symbol[v] for v in all_ids]
fig, ax = plt.subplots(figsize=(9, 8))
im = ax.imshow(Cr, aspect="auto")
ax.set_xticks(range(len(labels)), labels, rotation=90)
ax.set_yticks(range(len(labels)), labels)
ax.set_xlabel("kandydat w perspektywie geometrycznej")
ax.set_ylabel("atom w perspektywie konfiguracji")
ax.set_title("Koszt zamkniętej drogi: konfiguracja ↔ geometria")
fig.colorbar(im, ax=ax, label="wzajemny koszt")
fig.tight_layout()
fig.savefig(FIG / "04_reciprocal_closed_path_cost_matrix.png", dpi=180)
plt.close(fig)

# 05 — anchor shuffle null
null = pd.read_csv(ROOT / "outputs" / "stage_b" / "anchor_correspondence_shuffle_null.csv")
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.hist(null["mean_accuracy"], bins=18)
ax.axvline(metrics["mean_reciprocal_accuracy"], linewidth=2, label="prawdziwa korespondencja")
ax.axvline(null["mean_accuracy"].mean(), linestyle="--", linewidth=1.5, label="średnia null")
ax.set_xlabel("średnia trafność trzech dopasowań")
ax.set_ylabel("liczba permutacji")
ax.set_title("Kontrola: zerwanie korespondencji anchorów")
ax.legend()
fig.tight_layout()
fig.savefig(FIG / "05_anchor_correspondence_shuffle_null.png", dpi=180)
plt.close(fig)

# 06 — shell boundary closed-path signal
full = pd.read_csv(ROOT / "outputs" / "current_run" / "shell_boundary_scores_posthoc.csv")
no_cfg = pd.read_csv(ROOT / "outputs" / "current_run" / "shell_boundary_scores_no_configuration_posthoc.csv")
fig, ax = plt.subplots(figsize=(11, 5.5))
ax.plot(full["boundary_Z"], full["jump"], label="pełne 4 perspektywy")
ax.plot(no_cfg["boundary_Z"], no_cfg["jump"], label="bez konfiguracji elektronowej")
for z in [2, 10, 18, 36, 54, 86]:
    ax.axvline(z, linestyle="--", linewidth=0.9)
ax.set_xlabel("Z po lewej stronie granicy")
ax.set_ylabel("skok podpisu zamkniętej drogi")
ax.set_title("Czy granice powłok pozostają widoczne w podpisie holonomii?")
ax.legend()
fig.tight_layout()
fig.savefig(FIG / "06_shell_boundary_closed_path_signal.png", dpi=180)
plt.close(fig)

# 07 — closure percentiles
closure_full = pd.read_csv(ROOT / "outputs" / "current_run" / "shell_closure_audit_posthoc.csv")
closure_no = pd.read_csv(ROOT / "outputs" / "current_run" / "shell_closure_audit_no_configuration_posthoc.csv")
x = np.arange(len(closure_full))
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.bar(x - width / 2, closure_full["percentile"], width, label="pełny podpis")
ax.bar(x + width / 2, closure_no["percentile"], width, label="bez konfiguracji")
ax.axhline(0.9, linestyle="--", linewidth=1)
ax.set_xticks(x, closure_full["closure_Z"].astype(str))
ax.set_ylim(0, 1.05)
ax.set_xlabel("domknięcie powłoki Z")
ax.set_ylabel("percentyl skoku wśród wszystkich granic")
ax.set_title("Pozycja znanych domknięć w rozkładzie skoków")
ax.legend()
fig.tight_layout()
fig.savefig(FIG / "07_shell_closure_percentiles.png", dpi=180)
plt.close(fig)

# 08 — gate matrix
criteria = metrics["criteria"]
names = list(criteria)
values = np.array([[1 if criteria[name] else 0] for name in names])
fig, ax = plt.subplots(figsize=(8, 7))
ax.imshow(values, aspect="auto", vmin=0, vmax=1)
ax.set_xticks([0], ["PASS"])
ax.set_yticks(range(len(names)), [name.replace("PASS_", "") for name in names], fontsize=8)
for i, name in enumerate(names):
    ax.text(0, i, "✓" if criteria[name] else "×", ha="center", va="center", fontsize=12)
ax.set_title(f"Macierz bramki: {metrics['structural_checks_passed']}/{metrics['structural_checks_total']}")
fig.tight_layout()
fig.savefig(FIG / "08_gate_decision_matrix.png", dpi=180)
plt.close(fig)
