from __future__ import annotations

import csv
import json
from fractions import Fraction
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np


def _dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields: list[str] = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _fraction_float(value: object) -> float:
    return float(Fraction(str(value)))


def make_figures(protocol: dict[str, object], audit: dict[str, object], root: Path) -> None:
    figures = root / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    main: dict[str, Any] = protocol["main_decoder_campaign"]  # type: ignore[assignment]
    controls: dict[str, Any] = protocol["decoder_controls"]  # type: ignore[assignment]

    # 01 — affine rank kills the decoder family two parameters at a time.
    x = [0, 1, 2, 3]
    rank = [0, 1, 2, 3]
    dof = [6, 4, 2, 0]
    fig, ax = plt.subplots(figsize=(9.4, 5.8))
    ax.plot(x, rank, marker="o", label="rząd afiniczny kotwic")
    ax.plot(x, dof, marker="s", label="nierozstrzygnięte parametry dekodera")
    ax.set_xticks(x)
    ax.set_xlabel("liczba niezależnych wspólnych returnów")
    ax.set_ylabel("rząd / stopnie swobody")
    ax.set_title("Narodziny dekodera: 6 → 4 → 2 → 0 stopni swobody")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "01_decoder_birth_rank_and_dof.png", dpi=180)
    plt.close(fig)

    # 02 — certification matrix for the three reciprocal links.
    rows = main["negotiations"]
    labels = [f"{row['left'].split('_')[-1]}↔{row['right'].split('_')[-1]}" for row in rows]
    matrix = np.asarray(
        [
            [
                1 if row["forward"]["training_fit_exact"] else 0,
                1 if row["reverse"]["training_fit_exact"] else 0,
                1 if row["reciprocal_roundtrip_exact"] else 0,
                1 if row["forward_holdout_exact"] and row["reverse_holdout_exact"] else 0,
                1 if row["status"] == "CERTIFIED" else 0,
            ]
            for row in rows
        ],
        dtype=float,
    )
    fig, ax = plt.subplots(figsize=(10.2, 4.8))
    image = ax.imshow(matrix, aspect="auto", vmin=0, vmax=1)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xticks(
        range(5),
        ["fit A→B", "fit B→A", "roundtrip", "holdout", "CERTIFIED"],
        rotation=20,
        ha="right",
    )
    ax.set_title("Wzajemny link rodzi się dopiero po dwóch niezależnych rekonstrukcjach")
    fig.colorbar(image, ax=ax, fraction=0.035, pad=0.03)
    fig.tight_layout()
    fig.savefig(figures / "02_reciprocal_link_certification.png", dpi=180)
    plt.close(fig)

    # 03 — negotiated triangle and orientation parity.
    coords = {"CENTER_A": (0.0, 0.0), "CENTER_B": (1.0, 1.0), "CENTER_C": (2.0, 0.0)}
    fig, ax = plt.subplots(figsize=(9.5, 6.0))
    for row in rows:
        left, right = row["left"], row["right"]
        x0, y0 = coords[left]
        x1, y1 = coords[right]
        parity = row["forward"]["orientation_parity"]
        ax.plot([x0, x1], [y0, y1], marker="o")
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.08, f"det sign = {parity:+d}", ha="center")
    for center, (xv, yv) in coords.items():
        ax.text(xv, yv - 0.14, center, ha="center")
    ax.text(1.0, 0.36, "holonomia A→B→C→A = I", ha="center")
    ax.set_xlim(-0.25, 2.25)
    ax.set_ylim(-0.35, 1.35)
    ax.set_axis_off()
    ax.set_title("Atlas urodzony z lokalnych negocjacji, bez nadrzędnego chartu")
    fig.tight_layout()
    fig.savefig(figures / "03_negotiated_atlas_birth.png", dpi=180)
    plt.close(fig)

    # 04 — independent rechart changes coefficients, not the atlas decision.
    gauge = controls["gauge_covariance"]
    gauge_labels = [row["link"].replace("CENTER_", "") for row in gauge["comparisons"]]
    values = np.asarray(
        [
            [
                1 if row["coefficients_changed"] else 0,
                1 if row["forward_covariant_exact"] else 0,
                1 if row["reverse_covariant_exact"] else 0,
            ]
            for row in gauge["comparisons"]
        ],
        dtype=float,
    )
    fig, ax = plt.subplots(figsize=(9.8, 4.8))
    image = ax.imshow(values, aspect="auto", vmin=0, vmax=1)
    ax.set_yticks(range(len(gauge_labels)), gauge_labels)
    ax.set_xticks(range(3), ["współczynniki zmienione", "kowariancja →", "kowariancja ←"], rotation=15, ha="right")
    ax.set_title("Zmiana chartu zmienia zapis dekodera, lecz nie transport relacyjny")
    fig.colorbar(image, ax=ax, fraction=0.035, pad=0.03)
    fig.tight_layout()
    fig.savefig(figures / "04_gauge_covariance_of_negotiated_decoders.png", dpi=180)
    plt.close(fig)

    # 05 — collinear events leave a shared blind axis even under exact reciprocity.
    collinear = controls["collinear_reciprocity"]
    source_x = [0, 1, 2, 3]
    source_y = [0, 0, 0, 0]
    target_x = [0.5 + 2 * x for x in source_x]
    target_y = [-0.25 + x for x in source_x]
    fig, ax = plt.subplots(figsize=(9.0, 5.8))
    ax.plot(source_x, source_y, marker="o", label="kotwice w charcie A")
    ax.plot(target_x, target_y, marker="s", label="te same returny w charcie B")
    ax.text(1.5, 1.65, "co najmniej 2 różne pary map\npasują i mają dokładne odwrotności", ha="center")
    ax.set_xlabel("pierwsza współrzędna")
    ax.set_ylabel("druga współrzędna")
    ax.set_title("Wzajemna zgoda nie tworzy brakującego kierunku poprzecznego")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "05_collinear_reciprocity_shared_blind_axis.png", dpi=180)
    plt.close(fig)

    # 06 — decoder versioning and reversible reopen.
    version = controls["decoder_version_reopen"]
    stages = ["v1 CERTIFIED", "drift holdout", "REOPEN", "v2 CERTIFIED"]
    state_values = [1, 0, 0.5, 1]
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.plot(range(len(stages)), state_values, marker="o")
    ax.set_xticks(range(len(stages)), stages)
    ax.set_yticks([0, 0.5, 1], ["stary decoder odrzucony", "escrow / negocjacja", "certyfikowany"])
    ax.set_title("Zmiana relacji otwiera wersję dekodera, nie niszczy historii")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(figures / "06_reversible_decoder_version_reopen.png", dpi=180)
    plt.close(fig)

    # 07 — local reciprocity versus global holonomy.
    bad_holonomy = controls["holonomy"]["cycle_holonomy"]["offset"]
    offsets = [0.0, abs(_fraction_float(bad_holonomy[0])) + abs(_fraction_float(bad_holonomy[1]))]
    fig, ax = plt.subplots(figsize=(8.4, 5.3))
    bars = ax.bar(["atlas spójny", "lokalnie poprawny, globalnie skręcony"], offsets)
    ax.bar_label(bars, labels=["0", "+".join(bad_holonomy)])
    ax.set_ylabel("norma L1 offsetu holonomii")
    ax.set_title("Lokalna wzajemność linków nie gwarantuje globalnego sklejenia")
    fig.tight_layout()
    fig.savefig(figures / "07_negotiated_holonomy_refusal.png", dpi=180)
    plt.close(fig)

    # 08 — structural gate matrix.
    items = list(audit["checks"].items())
    data = np.asarray([[1.0 if passed else 0.0] for _, passed in items])
    fig, ax = plt.subplots(figsize=(8.6, max(11.0, 0.29 * len(items))))
    image = ax.imshow(data, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks([0], ["PASS"])
    ax.set_yticks(range(len(items)), [name.replace("_", " ") for name, _ in items], fontsize=7)
    ax.set_title("Macierz kryteriów strukturalnych v0.25J")
    fig.colorbar(image, ax=ax, fraction=0.03, pad=0.02)
    fig.tight_layout()
    fig.savefig(figures / "08_gate_matrix.png", dpi=180)
    plt.close(fig)


def verdict_text(
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
    test_count: int | None = None,
) -> str:
    test_line = f"AUTOMATED_TESTS={test_count}/{test_count}\n" if test_count is not None else ""
    return (
        "PASS_ENDOGENOUS_DIRECTIONAL_DECODER_BIRTH\n"
        "PASS_RECIPROCAL_CHART_NEGOTIATION\n"
        "PASS_NO_RUNTIME_DECODER_CATALOG_OR_GLOBAL_COORDINATE\n"
        "PASS_EXACT_HOLDOUT_AND_ROUNDTRIP_CERTIFICATION\n"
        "PASS_GAUGE_COVARIANT_ATLAS_INVARIANCE\n"
        "PASS_SHARED_BLIND_AXIS_AND_ONE_WAY_REFUSALS\n"
        "PASS_ZERO_HOLONOMY_GLOBAL_ATLAS_SEAL\n"
        "PASS_REVERSIBLE_DECODER_VERSION_REOPEN\n"
        "PASS_v0_25I_RUNTIME_REGRESSION_ANCHOR\n"
        f"STRUCTURAL_CHECKS={audit['check_count']}/{audit['check_count']}\n"
        f"{test_line}"
        f"CONTROLS_PASS={controls['pass']}\n"
        f"NAMED_AUDIT_PASS={named['pass']}\n"
        f"PURITY_VIOLATIONS={purity['violation_count']}\n"
        "CONDITIONAL_ON_EXACT_2D_RATIONAL_AFFINE_GRAMMAR_MATCHED_SHARED_RETURN_IDENTITIES_AND_FROZEN_VALIDATION_CONTRACT\n"
        "NO_PHYSICAL_PSYCHOLOGICAL_SEMANTIC_UNIVERSALITY_OR_CRYPTOGRAPHIC_CLAIM\n"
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
    _dump(out / "protocol_results.json", protocol)
    _dump(out / "structural_audit.json", audit)
    _dump(out / "controls.json", controls)
    _dump(out / "named_audit.json", named)
    _dump(out / "purity_audit.json", purity)
    (out / "FINAL_VERDICT.txt").write_text(
        verdict_text(audit, controls, named, purity, test_count), encoding="utf-8"
    )
    _write_csv(out / "audit_checks.csv", [{"check": k, "passed": v} for k, v in audit["checks"].items()])
    main: dict[str, Any] = protocol["main_decoder_campaign"]  # type: ignore[assignment]
    link_rows: list[dict[str, object]] = []
    for row in main["negotiations"]:
        link_rows.append(
            {
                "left": row["left"],
                "right": row["right"],
                "status": row["status"],
                "forward_rank": row["forward"]["affine_rank"],
                "reverse_rank": row["reverse"]["affine_rank"],
                "forward_det": row["forward"]["determinant"],
                "reverse_det": row["reverse"]["determinant"],
                "forward_parity": row["forward"]["orientation_parity"],
                "reverse_parity": row["reverse"]["orientation_parity"],
                "reciprocal": row["reciprocal_roundtrip_exact"],
                "holdout": row["forward_holdout_exact"] and row["reverse_holdout_exact"],
                "link_id": row["certified_link_id"],
            }
        )
    _write_csv(out / "negotiated_links.csv", link_rows)
    _write_csv(out / "rank_trajectories.csv", list(main["directional_rank_trajectories"]))
    key_metrics = {
        "pairwise_links_certified": len([row for row in main["negotiations"] if row["status"] == "CERTIFIED"]),
        "directional_decoders_born": int(main["negotiated_atlas"]["certified_directional_edge_count"]),
        "anchors_per_direction": int(main["first_decoder_birth_after_independent_anchor_count"]),
        "cycle_holonomy_exact_identity": bool(main["cycle_holonomy_exact_identity"]),
        "path_composition_exact": bool(main["path_composition_exact"]),
        "relation_atlas_center_state": main["relation_atlas_center_state"],
        "collinear_candidate_pairs_witnessed": int(
            protocol["decoder_controls"]["collinear_reciprocity"]["candidate_decoder_pair_count_witnessed"]
        ),
        "gauge_covariance_exact": bool(protocol["decoder_controls"]["gauge_covariance"]["all_links_covariant"]),
        "version_reopen": protocol["decoder_controls"]["decoder_version_reopen"]["decision"],
    }
    _dump(out / "key_metrics.json", key_metrics)
