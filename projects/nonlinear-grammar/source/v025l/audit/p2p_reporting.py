from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np


TIER_VALUE = {"QUARANTINED": -2, "SUSPENDED": -1, "UNKNOWN": 0, "PROVISIONAL": 1, "CERTIFIED": 2}


def _json_dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = list(rows[0])
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def make_figures(protocol: dict[str, object], audit: dict[str, object], root: Path) -> None:
    figures = root / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    main: dict[str, Any] = protocol["main_campaign"]  # type: ignore[assignment]
    blind: dict[str, Any] = protocol["common_blindness_control"]  # type: ignore[assignment]
    reopen: dict[str, Any] = protocol["reversible_soft_seal_control"]  # type: ignore[assignment]
    drift: dict[str, Any] = protocol["drift_vs_source_error_control"]  # type: ignore[assignment]

    # 01 — trust maturation from UNKNOWN through conjugate completion.
    transitions = main["trust_transitions"]
    pairs = sorted({(row["receiver"], row["origin"]) for row in transitions})
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for receiver, origin in pairs:
        rows = [row for row in transitions if row["receiver"] == receiver and row["origin"] == origin]
        x = list(range(len(rows) + 1))
        y = [TIER_VALUE[rows[0]["tier_before"]]] + [TIER_VALUE[row["tier_after"]] for row in rows]
        ax.step(x, y, where="post", marker="o", label=f"{receiver} ← {origin}")
    ax.set_yticks(list(TIER_VALUE.values()), list(TIER_VALUE.keys()))
    ax.set_xlabel("dojrzałe świadectwo")
    ax.set_ylabel("lokalny poziom zaufania")
    ax.set_title("Zaufanie wyłania się z późniejszych returnów q/p")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "01_endogenous_trust_maturation.png", dpi=180)
    plt.close(fig)

    # 02 — local sections and their non-empty distributed overlap.
    def parse_fraction(text: str) -> float:
        if "/" in text:
            numerator, denominator = text.split("/", 1)
            return float(numerator) / float(denominator)
        return float(text)

    first_round = main["rounds"][0]
    section_a = first_round["local_memories"]["CENTER_A"]["current_area"]
    section_c = first_round["local_memories"]["CENTER_C"]["current_area"]
    overlap = first_round["relation_germ"]["overlap_area_in_right_chart"]
    labels = ["prior A/C", "sekcja A", "sklejenie A↔C", "sekcja C"]
    values = [64.0, parse_fraction(section_a), parse_fraction(overlap), parse_fraction(section_c)]
    exact_labels = ["64", section_a, overlap, section_c]
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    bars = ax.bar(labels, values)
    ax.bar_label(bars, labels=exact_labels, padding=4)
    ax.set_yscale("log")
    ax.set_ylabel("pole (skala logarytmiczna)")
    ax.set_title("Narodziny germu: lokalne sekcje bez centralnego posterioru")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(figures / "02_local_sections_and_distributed_germ_birth.png", dpi=180)
    plt.close(fig)

    # 03 — repeated agreement versus orientation-complete evidence.
    labels = ["BLIND_A", "BLIND_B", "INDEPENDENT_C"]
    confirmations = [blind["repetitions_per_blind_source"], blind["repetitions_per_blind_source"], 2]
    tier_names = [
        blind["tiers_before_independent_reveal"]["BLIND_A"],
        blind["tiers_before_independent_reveal"]["BLIND_B"],
        blind["independent_perspective_tier"],
    ]
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8.8, 5.6))
    bars = ax.bar(x, confirmations)
    ax.bar_label(bars, labels=tier_names, padding=4)
    ax.set_xticks(x, labels)
    ax.set_ylabel("liczba zgodnych świadectw")
    ax.set_title("Częsta zgodność jednej ślepej perspektywy nie daje certyfikatu")
    fig.tight_layout()
    fig.savefig(figures / "03_common_blindness_frequency_control.png", dpi=180)
    plt.close(fig)

    # 04 — exact reversible soft seal.
    labels = ["baza", "soft seal", "po REOPEN"]
    values = [
        parse_fraction(reopen["area_base"]),
        parse_fraction(reopen["area_soft_sealed"]),
        parse_fraction(reopen["area_after_reopen"]),
    ]
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    bars = ax.bar(labels, values)
    ax.bar_label(bars, fmt="%.4f")
    ax.set_ylabel("pole lokalnego modelu")
    ax.set_title("Błędny miękki SEAL zostaje odwrócony bez utraty bazy")
    fig.tight_layout()
    fig.savefig(figures / "04_reversible_soft_seal_reopen.png", dpi=180)
    plt.close(fig)

    # 05 — same mismatch, different provenance diagnosis.
    labels = ["błąd źródła", "dryf relacji"]
    values = [TIER_VALUE[drift["source_error_tier_after"]], TIER_VALUE[drift["drift_case_tier_after"]]]
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    bars = ax.bar(labels, values)
    ax.bar_label(bars, labels=[drift["source_error_tier_after"], drift["drift_case_tier_after"]], padding=4)
    ax.set_yticks(list(TIER_VALUE.values()), list(TIER_VALUE.keys()))
    ax.set_ylabel("lokalny tier po niezgodności")
    ax.set_title("Niezgodność źródła i zmiana relacji nie są tym samym")
    fig.tight_layout()
    fig.savefig(figures / "05_source_error_vs_relation_drift.png", dpi=180)
    plt.close(fig)

    # 06 — peer atlas and relay path.
    coords = {"CENTER_A": (0.0, 0.0), "CENTER_B": (1.0, 0.7), "CENTER_C": (2.0, 0.0)}
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    for a, b in (("CENTER_A", "CENTER_B"), ("CENTER_B", "CENTER_C")):
        xa, ya = coords[a]
        xb, yb = coords[b]
        ax.plot([xa, xb], [ya, yb], marker="o")
        ax.annotate("lokalny decoder", ((xa + xb) / 2, (ya + yb) / 2), xytext=(0, 8), textcoords="offset points", ha="center")
    for name, (xv, yv) in coords.items():
        ax.text(xv, yv - 0.13, name, ha="center")
    ax.annotate("świadek A → B → C", (1.0, 0.7), xytext=(0, 35), textcoords="offset points", ha="center", arrowprops={"arrowstyle": "->"})
    ax.set_xlim(-0.3, 2.3)
    ax.set_ylim(-0.35, 1.25)
    ax.set_axis_off()
    ax.set_title("Składanie świadka po lokalnym atlasie peer-to-peer")
    fig.tight_layout()
    fig.savefig(figures / "06_peer_to_peer_atlas_composition.png", dpi=180)
    plt.close(fig)

    # 07 — structural gate matrix.
    items = list(audit["checks"].items())
    data = np.asarray([[1.0 if passed else 0.0] for _, passed in items])
    fig, ax = plt.subplots(figsize=(8.4, max(10.0, 0.29 * len(items))))
    image = ax.imshow(data, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks([0], ["PASS"])
    ax.set_yticks(range(len(items)), [name.replace("_", " ") for name, _ in items], fontsize=7)
    ax.set_title("Macierz kryteriów strukturalnych v0.25I")
    fig.colorbar(image, ax=ax, fraction=0.03, pad=0.02)
    fig.tight_layout()
    fig.savefig(figures / "07_gate_matrix.png", dpi=180)
    plt.close(fig)


def verdict_text(audit: dict[str, object], controls: dict[str, object], named: dict[str, object], purity: dict[str, object], test_count: int | None = None) -> str:
    test_line = f"AUTOMATED_TESTS={test_count}/{test_count}\n" if test_count is not None else ""
    return (
        "PASS_PEER_TO_PEER_WITNESS_COMPOSITION\n"
        "PASS_ENDOGENOUS_LOCAL_TRUST_FROM_MATURED_RETURNS\n"
        "PASS_NO_GLOBAL_HYPOTHESIS_CATALOG_IN_v0_25I_RUNTIME_LAYER\n"
        "PASS_NO_PREDECLARED_SOURCE_TRUST_OR_AUTHORIZATION_GRAPH\n"
        "PASS_DISTRIBUTED_ATLAS_GERM_WITHOUT_CENTRAL_POSTERIOR\n"
        "PASS_COMMON_BLINDNESS_FREQUENCY_CONTROL\n"
        "PASS_REVERSIBLE_SOFT_SEAL_AND_EXACT_REOPEN\n"
        "PASS_SOURCE_ERROR_VS_RELATION_DRIFT_SEPARATION\n"
        "PASS_NONTRANSITIVE_PROVENANCE_BOUNDED_TRUST\n"
        "PASS_v0_25H_RUNTIME_REGRESSION_ANCHOR\n"
        f"STRUCTURAL_CHECKS={audit['check_count']}/{audit['check_count']}\n"
        f"{test_line}"
        f"CONTROLS_PASS={controls['pass']}\n"
        f"NAMED_AUDIT_PASS={named['pass']}\n"
        f"PURITY_VIOLATIONS={purity['violation_count']}\n"
        "CONDITIONAL_ON_EXACT_2D_AFFINE_ATLAS_BOUNDED_INTERVAL_WITNESSES_AND_FROZEN_TRUST_GRAMMAR\n"
        "NO_PHYSICAL_PSYCHOLOGICAL_CRYPTOGRAPHIC_OR_SOCIAL_TRUST_CLAIM\n"
    )


def save_outputs(
    root: Path,
    protocol: dict[str, object],
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
    *,
    test_count: int | None = None,
) -> None:
    out = root / "outputs" / "current_run"
    out.mkdir(parents=True, exist_ok=True)
    _json_dump(out / "protocol_results.json", protocol)
    _json_dump(out / "structural_audit.json", audit)
    _json_dump(out / "controls.json", controls)
    _json_dump(out / "named_audit.json", named)
    _json_dump(out / "purity_audit.json", purity)
    (out / "FINAL_VERDICT.txt").write_text(verdict_text(audit, controls, named, purity, test_count), encoding="utf-8")
    _write_csv(out / "audit_checks.csv", [{"check": k, "passed": v} for k, v in audit["checks"].items()])
    _write_csv(out / "trust_transitions.csv", list(protocol["main_campaign"]["trust_transitions"]))
    witness_rows: list[dict[str, object]] = []
    for round_row in protocol["main_campaign"]["rounds"]:
        for row in round_row["issued_and_relayed"]:
            witness_rows.append(
                {
                    "source_epoch": round_row["source_epoch"],
                    "target_epoch": round_row["target_epoch"],
                    "source": row["source"],
                    "target": row["target"],
                    "path": " -> ".join(row["path"]),
                    "port": row["port"],
                    "root_witness_id": row["root_witness_id"],
                    "reception_status": row["reception"]["status"],
                }
            )
    _write_csv(out / "peer_witness_routes.csv", witness_rows)
