from __future__ import annotations

from pathlib import Path
import json

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

empirical = json.loads((ROOT / "results/empirical_transfer.json").read_text(encoding="utf-8"))
formal = json.loads((ROOT / "results/formal_blind_audit.json").read_text(encoding="utf-8"))
runtime = json.loads((ROOT / "results/runtime_conformance.json").read_text(encoding="utf-8"))
ladder = json.loads((ROOT / "results/conformance_ladder.json").read_text(encoding="utf-8"))
gate = json.loads((ROOT / "results/gate_summary.json").read_text(encoding="utf-8"))


def save(name: str) -> None:
    plt.tight_layout()
    plt.savefig(FIG / f"{name}.png", dpi=180, bbox_inches="tight")
    plt.savefig(FIG / f"{name}.svg", bbox_inches="tight")
    plt.close()


def box(ax, x, y, text, width=2.1, height=0.75):
    patch = FancyBboxPatch((x - width / 2, y - height / 2), width, height, boxstyle="round,pad=0.03", fill=False, linewidth=1.5)
    ax.add_patch(patch)
    ax.text(x, y, text, ha="center", va="center", fontsize=10)


# 01 compiler pipeline
plt.figure(figsize=(11, 3.2))
ax = plt.gca()
labels = ["Specyfikacja\nfilaru", "Walidacja\nschematu", "Kalibracja\nbez etykiet", "Adapter\nMRK‑RIL", "Test runtime\ni seal"]
xs = np.linspace(1, 10, len(labels))
for x, label in zip(xs, labels):
    box(ax, x, 1.5, label)
for left, right in zip(xs[:-1], xs[1:]):
    ax.add_patch(FancyArrowPatch((left + 1.05, 1.5), (right - 1.05, 1.5), arrowstyle="->", mutation_scale=14))
ax.text(5.5, 0.45, "ROUTE · WRITE · RECHART; EXTEND pozostaje zablokowane", ha="center", va="center", fontsize=10)
ax.set_xlim(0, 11)
ax.set_ylim(0, 2.7)
ax.axis("off")
plt.title("v0.24B — zamrożony kompilator adapterów")
save("01_adapter_compiler_pipeline")

# 02 blind protocol
plt.figure(figsize=(10, 4.4))
ax = plt.gca()
box(ax, 1.6, 2.7, "Referencja D4", 2.2)
box(ax, 5.0, 2.7, "Nieprzezroczysty\nholdout", 2.5)
box(ax, 8.4, 2.7, "Ewaluator\nbez mapy", 2.2)
box(ax, 5.0, 0.9, "Unblind dopiero\npo werdykcie", 2.5)
for a, b in [((2.7,2.7),(3.7,2.7)), ((6.25,2.7),(7.3,2.7)), ((8.4,2.25),(5.8,1.25))]:
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="->", mutation_scale=14))
ax.text(5, 3.8, "Dokładne przemapowanie: ACCEPT · jedna uszkodzona krawędź: REJECT", ha="center", fontsize=11)
ax.set_xlim(0,10)
ax.set_ylim(0,4.3)
ax.axis("off")
plt.title("Formalnie zaślepiona bisymulacja")
save("02_formal_blind_protocol")

# 03 formal outcomes
plt.figure(figsize=(8.5, 4.8))
labels = ["Opaque exact", "Near miss\n1 krawędź"]
values = [1 if formal["pre_unblind"]["exact"]["pass"] else 0, 1 if formal["pre_unblind"]["near_miss"]["pass"] else 0]
plt.bar(labels, values)
plt.ylim(-0.05, 1.15)
plt.yticks([0,1], ["odrzucono", "zaakceptowano"])
for index, value in enumerate(values):
    plt.text(index, value + 0.04, "PASS" if (index == 0 and value == 1) or (index == 1 and value == 0) else "FAIL", ha="center")
plt.title("Wynik formalnej próby bisymulacji")
plt.ylabel("Decyzja ewaluatora")
save("03_formal_blind_outcomes")

# 04 JSD vs threshold
results = empirical["results"]
names = ["EEG dev", "EEG holdout", "Białka", "Woda"]
keys = ["eeg_development_positive_control", "eeg_chronological_holdout", "protein_group_holdout", "water_R_OO_extrapolation_holdout"]
js = [results[key]["target"]["source_to_holdout_distance"]["mean_row_js"] for key in keys]
threshold = results[keys[0]]["thresholds"]["frozen_js_threshold"]
plt.figure(figsize=(9.5, 5.0))
plt.bar(names, js)
plt.axhline(threshold, linestyle="--", label=f"zamrożony próg {threshold:.4f}")
plt.ylabel("Średnia JSD wierszy")
plt.title("Odległość zamrożonego operatora EEG od holdoutów")
plt.legend()
for i, value in enumerate(js):
    plt.text(i, value + 0.004, f"{value:.4f}", ha="center")
save("04_operator_js_distance")

# 05 gain over persistence with CI
means = [results[key]["losses"]["source_gain_over_persistence_bits"] for key in keys]
lower = [results[key]["losses"]["gain_bootstrap_ci"]["lower"] for key in keys]
upper = [results[key]["losses"]["gain_bootstrap_ci"]["upper"] for key in keys]
yerr = np.vstack([np.array(means)-np.array(lower), np.array(upper)-np.array(means)])
plt.figure(figsize=(9.5, 5.0))
plt.errorbar(names, means, yerr=yerr, fmt="o", capsize=5)
plt.axhline(0.0, linestyle="--")
plt.ylabel("Zysk nad nullem bezwładności [bit/przejście]")
plt.title("Kontrola specyficzności: operator vs sama bezwładność")
for i, value in enumerate(means):
    plt.text(i, value + (0.02 if value >= 0 else -0.04), f"{value:+.3f}", ha="center")
save("05_gain_over_persistence_null")

# 06 losses
source_losses = [results[key]["losses"]["frozen_source"]["mean_bits"] for key in keys]
null_losses = [results[key]["losses"]["frozen_persistence_null"]["mean_bits"] for key in keys]
oracle_losses = [results[key]["losses"]["target_calibration_oracle"]["mean_bits"] for key in keys]
x = np.arange(len(names)); width=0.25
plt.figure(figsize=(10,5.2))
plt.bar(x-width, source_losses, width, label="zamrożony EEG")
plt.bar(x, null_losses, width, label="null bezwładności")
plt.bar(x+width, oracle_losses, width, label="kalibracja celu")
plt.xticks(x, names)
plt.ylabel("Log-loss [bit/przejście]")
plt.title("Trzy konkurencyjne modele predykcyjne")
plt.legend()
save("06_predictive_logloss_comparison")

# 07 stability vs mismatch
cross = [results[key]["target"]["source_to_holdout_distance"]["mean_row_js"] for key in keys[1:]]
internal = [results[key]["target"]["internal_calibration_to_holdout_distance"]["mean_row_js"] for key in keys[1:]]
labels = names[1:]
plt.figure(figsize=(7.5,5.5))
plt.scatter(internal, cross)
for xvalue, yvalue, label in zip(internal, cross, labels):
    plt.annotate(label, (xvalue, yvalue), xytext=(5,5), textcoords="offset points")
limit=max(cross+internal)*1.08
plt.plot([0,limit],[0,limit], linestyle="--", label="zgodność wewnętrzna = zgodność z EEG")
plt.xlim(0,limit); plt.ylim(0,limit)
plt.xlabel("JSD celu: kalibracja → holdout")
plt.ylabel("JSD: EEG → holdout celu")
plt.title("Stabilny cel może mieć inne prawo")
plt.legend()
save("07_internal_stability_vs_cross_mismatch")

# 08 runtime counts
adapter_names = ["formal D4", "EEG", "białka", "woda"]
adapter_keys = ["formal_reference_d4", "eeg_source", "protein_target", "water_target"]
routes=[runtime["adapters"][key]["route_cases"] for key in adapter_keys]
recharts=[runtime["adapters"][key]["rechart_cases"] for key in adapter_keys]
plt.figure(figsize=(9.5,5.0))
x=np.arange(len(adapter_names)); width=.35
plt.bar(x-width/2,routes,width,label="ROUTE")
plt.bar(x+width/2,recharts,width,label="RECHART")
plt.xticks(x,adapter_names)
plt.yscale("log")
plt.ylabel("Liczba przypadków (skala log)")
plt.title("Audyt runtime wspólnego interpretera")
plt.legend()
save("08_runtime_conformance_counts")

# 09 conformance ladder
plt.figure(figsize=(10,4.8))
levels=[row["level"] for row in ladder]
status_value={"PASS":1.0,"NOT_CERTIFIED":0.45,"FAIL":0.0}
values=[status_value[row["status"]] for row in ladder]
plt.bar(levels,values)
plt.ylim(0,1.15)
plt.yticks([0,.45,1],["FAIL","NOT CERTIFIED","PASS"])
for i,row in enumerate(ladder):
    plt.text(i, values[i]+.04, row["status"], ha="center", fontsize=9)
plt.title("Drabina konformancji v0.24B")
plt.ylabel("Status")
save("09_conformance_ladder")

# 10 final verdict
plt.figure(figsize=(11,4.0))
ax=plt.gca()
box(ax,1.6,2.0,"Kompilator\nPASS",2.2)
box(ax,4.3,2.0,"Formalna\nbisymulacja PASS",2.4)
box(ax,7.1,2.0,"S4_SCHEMA\nPASS",2.2)
box(ax,9.7,2.0,"S4_MECHANISM\nNOT CERTIFIED",2.5)
for a,b in [((2.7,2),(3.1,2)),((5.5,2),(6.0,2)),((8.2,2),(8.45,2))]:
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle="->",mutation_scale=14))
ax.text(5.65,.65,f"Bramka metodologiczna: {gate['passed']}/{gate['total']} PASS",ha="center",fontsize=11)
ax.set_xlim(0,11.3); ax.set_ylim(0,3.3); ax.axis("off")
plt.title("Werdykt v0.24B: infrastruktura działa, wspólny operator nie został wykazany")
save("10_final_decision")

manifest=[]
for path in sorted(FIG.glob("*")):
    manifest.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size})
(ROOT / "results/figure_manifest.json").write_text(json.dumps({"figure_files": len(manifest), "files": manifest}, ensure_ascii=False, sort_keys=True, indent=2)+"\n",encoding="utf-8")
print(f"figure_files={len(manifest)}")
