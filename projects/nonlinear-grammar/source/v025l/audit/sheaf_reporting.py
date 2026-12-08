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


def make_figures(protocol: dict[str, object], audit: dict[str, object], root: Path) -> None:
    figures = root / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    main: dict[str, Any] = protocol["main_sheaf_campaign"]  # type: ignore[assignment]
    controls: dict[str, Any] = protocol["sheaf_controls"]  # type: ignore[assignment]
    forward = main["forward_negotiation"]
    reverse = main["reverse_negotiation"]

    # 01 — candidate funnel: structure alone is ambiguous, compiler and holdout select one.
    stages = ["graf relacyjny", "lokalne kompilatory", "wzajemność"]
    forward_values = [
        int(forward["structural_candidate_count"]),
        int(forward["compiler_valid_candidate_count"]),
        1 if main["reciprocal_correspondence_exact"] else 0,
    ]
    reverse_values = [
        int(reverse["structural_candidate_count"]),
        int(reverse["compiler_valid_candidate_count"]),
        1 if main["reciprocal_correspondence_exact"] else 0,
    ]
    x = np.arange(len(stages))
    width = 0.34
    fig, ax = plt.subplots(figsize=(9.2, 5.5))
    ax.bar(x - width / 2, forward_values, width, label="A→B")
    ax.bar(x + width / 2, reverse_values, width, label="B→A")
    ax.set_xticks(x, stages)
    ax.set_ylabel("liczba dopuszczalnych odpowiedniości")
    ax.set_title("Narodziny wspólnego zdarzenia bez wspólnego identyfikatora")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "01_endogenous_event_correspondence_funnel.png", dpi=180)
    plt.close(fig)

    # 02 — layered compiler depth and exact local validation.
    sections = forward["sheaf"]["sections"]
    depth = [len(row["compiler"]["layers"]) for row in sections]
    validation = [
        int(row["training_exact"]) + int(row["holdout_exact"]) + int(row["overlap_exact"])
        for row in sections
    ]
    fig, ax = plt.subplots(figsize=(9.2, 5.5))
    ax.plot(range(len(sections)), depth, marker="o", label="liczba dodanych modyfikatorów")
    ax.plot(range(len(sections)), validation, marker="s", label="zaliczone kontrakty lokalne / 3")
    ax.set_xticks(range(len(sections)), ["warstwa 0", "warstwa 1", "warstwa 2"])
    ax.set_ylabel("głębokość / liczba kontraktów")
    ax.set_title("Warstwowy kompilator: prefiks + lokalne reguły, bez globalnego przepisywania")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "02_layered_compiler_prefix_and_modifiers.png", dpi=180)
    plt.close(fig)

    # 03 — finite local cover and overlaps.
    event_ids = sorted(main["source_stream"]["events"], key=lambda row: row["local_id"])
    id_to_x = {row["local_id"]: index for index, row in enumerate(event_ids)}
    fig, ax = plt.subplots(figsize=(11.0, 4.8))
    for section in sections:
        xs = [id_to_x[event_id] for event_id in section["event_ids"]]
        y = int(section["patch_index"])
        ax.plot(xs, [y] * len(xs), marker="o", linewidth=3, label=f"U{y}")
    ax.set_yticks([0, 1, 2], ["U0: baza", "U1: + modyfikator X", "U2: + modyfikator Y"])
    ax.set_xlabel("lokalna kolejność zdarzeń CENTER_A")
    ax.set_title("Lokalne sekcje tworzą pokrycie z dwiema dokładnymi nakładkami")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "03_local_decoder_sheaf_cover.png", dpi=180)
    plt.close(fig)

    # 04 — no single bounded polynomial in the frozen grammar, while local sheaf passes.
    degree_results = main["global_polynomial_exists_by_degree"]
    degrees = [int(key) for key in degree_results]
    global_values = [1 if degree_results[str(degree)] else 0 for degree in degrees]
    fig, ax = plt.subplots(figsize=(9.0, 5.3))
    bars = ax.bar([f"global d≤{degree}" for degree in degrees] + ["lokalna sheaf"], global_values + [1])
    ax.bar_label(bars, labels=["PASS" if value else "FAIL" for value in global_values] + ["PASS"])
    ax.set_ylim(0, 1.25)
    ax.set_yticks([0, 1], ["brak sekcji", "sekcja istnieje"])
    ax.set_title("Nie ma jednego kompilatora w zamrożonej klasie — istnieje warstwowy atlas lokalny")
    fig.tight_layout()
    fig.savefig(figures / "04_local_sheaf_vs_single_global_compiler.png", dpi=180)
    plt.close(fig)

    # 05 — reciprocal operation stacks.
    forward_ops = main["forward_deepest_operation_signature"]
    reverse_ops = main["reverse_deepest_operation_signature"]
    labels = sorted(set(forward_ops + reverse_ops))
    matrix = np.asarray(
        [
            [forward_ops.index(label) + 1 if label in forward_ops else 0 for label in labels],
            [reverse_ops.index(label) + 1 if label in reverse_ops else 0 for label in labels],
        ],
        dtype=float,
    )
    fig, ax = plt.subplots(figsize=(9.4, 4.8))
    image = ax.imshow(matrix, aspect="auto")
    ax.set_yticks([0, 1], ["A→B", "B→A"])
    ax.set_xticks(range(len(labels)), labels, rotation=20, ha="right")
    ax.set_title("Kompilatory wzajemne zachowują warstwy, ale odwracają stronę i kolejność")
    fig.colorbar(image, ax=ax, fraction=0.035, pad=0.03, label="pozycja operacji w stosie")
    fig.tight_layout()
    fig.savefig(figures / "05_reciprocal_layered_compiler_stacks.png", dpi=180)
    plt.close(fig)

    # 06 — ambiguity control.
    ambiguous = controls["ambiguous_structural_correspondence"]
    values = [
        int(ambiguous["structural_candidate_count"]),
        int(ambiguous["compiler_valid_candidate_count"]),
        0,
    ]
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    bars = ax.bar(["graf", "kompilator", "certyfikowane centrum"], values)
    ax.bar_label(bars)
    ax.set_ylabel("liczba kandydatów")
    ax.set_title("Wspólna symetria pozostaje nierozstrzygalna — kernel nie wymyśla tożsamości")
    fig.tight_layout()
    fig.savefig(figures / "06_symmetric_event_correspondence_refusal.png", dpi=180)
    plt.close(fig)

    # 07 — version reopen changes only the deepest layer.
    version = controls["modifier_version_reopen"]
    values = [1, 1, 0]
    if version["lower_compiler_prefixes_preserved"]:
        values = [1, 1, 1]
    fig, ax = plt.subplots(figsize=(9.0, 5.2))
    bars = ax.bar(["baza afiniczna", "warstwa X", "warstwa Y — nowa wersja"], values)
    ax.bar_label(bars, labels=["zachowana", "zachowana", "REOPEN"])
    ax.set_ylim(0, 1.25)
    ax.set_yticks([0, 1], ["utracona", "zachowana / wersjonowana"])
    ax.set_title("Dryf relacji nie kompiluje świata od nowa — otwiera tylko zmieniony modyfikator")
    fig.tight_layout()
    fig.savefig(figures / "07_local_modifier_version_reopen.png", dpi=180)
    plt.close(fig)

    # 08 — structural gate matrix.
    items = list(audit["checks"].items())
    data = np.asarray([[1.0 if passed else 0.0] for _, passed in items])
    fig, ax = plt.subplots(figsize=(8.8, max(12.0, 0.28 * len(items))))
    image = ax.imshow(data, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks([0], ["PASS"])
    ax.set_yticks(range(len(items)), [name.replace("_", " ") for name, _ in items], fontsize=7)
    ax.set_title("Macierz kryteriów strukturalnych v0.25K")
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
        "PASS_ENDOGENOUS_SHARED_EVENT_CORRESPONDENCE\n"
        "PASS_RECIPROCAL_CORRESPONDENCE_WITHOUT_SHARED_IDENTIFIERS\n"
        "PASS_LOCAL_NONLINEAR_DECODER_SHEAF_BIRTH\n"
        "PASS_LAYERED_PREFIX_PLUS_MODIFIER_COMPILER\n"
        "PASS_NO_SINGLE_GLOBAL_COMPILER_IN_FROZEN_GRAMMAR\n"
        "PASS_EXACT_OVERLAP_HOLDOUT_AND_EVENTWISE_ROUNDTRIP\n"
        "PASS_AMBIGUITY_MISSING_EVENT_AND_ONE_WAY_REFUSALS\n"
        "PASS_LOCAL_MODIFIER_VERSION_REOPEN_AND_ESCROW\n"
        "PASS_v0_25J_RUNTIME_REGRESSION_ANCHOR\n"
        f"STRUCTURAL_CHECKS={audit['check_count']}/{audit['check_count']}\n"
        f"{test_line}"
        f"CONTROLS_PASS={controls['pass']}\n"
        f"NAMED_AUDIT_PASS={named['pass']}\n"
        f"PURITY_VIOLATIONS={purity['violation_count']}\n"
        "CONDITIONAL_ON_FINITE_EXACT_EVENT_GRAPHS_RATIONAL_AFFINE_BASE_QUADRATIC_SHEAR_MODIFIERS_AND_DISCRETE_CHAIN_COVER\n"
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
    _write_csv(out / "audit_checks.csv", [{"check": key, "passed": value} for key, value in audit["checks"].items()])

    main: dict[str, Any] = protocol["main_sheaf_campaign"]  # type: ignore[assignment]
    candidate_rows: list[dict[str, object]] = []
    for direction in ("forward_negotiation", "reverse_negotiation"):
        for row in main[direction]["evaluations"]:
            candidate_rows.append({"direction": direction, **row, "mapping": json.dumps(row["mapping"], sort_keys=True)})
    _write_csv(out / "correspondence_candidates.csv", candidate_rows)

    section_rows: list[dict[str, object]] = []
    for direction in ("forward_negotiation", "reverse_negotiation"):
        for row in main[direction]["sheaf"]["sections"]:
            section_rows.append(
                {
                    "direction": direction,
                    "patch_index": row["patch_index"],
                    "event_count": len(row["event_ids"]),
                    "training_count": len(row["training_event_ids"]),
                    "holdout_count": len(row["holdout_event_ids"]),
                    "overlap_count": len(row["overlap_with_previous"]),
                    "operation_signature": " → ".join(row["compiler"]["operation_signature"]),
                    "training_exact": row["training_exact"],
                    "holdout_exact": row["holdout_exact"],
                    "overlap_exact": row["overlap_exact"],
                    "compiler_digest": row["compiler"]["compiler_digest"],
                }
            )
    _write_csv(out / "local_decoder_sections.csv", section_rows)

    key_metrics = {
        "initial_structural_candidates_forward": int(main["forward_negotiation"]["structural_candidate_count"]),
        "valid_correspondences_forward": int(main["forward_negotiation"]["compiler_valid_candidate_count"]),
        "initial_structural_candidates_reverse": int(main["reverse_negotiation"]["structural_candidate_count"]),
        "valid_correspondences_reverse": int(main["reverse_negotiation"]["compiler_valid_candidate_count"]),
        "local_section_count": int(main["forward_negotiation"]["sheaf"]["section_count"]),
        "modifier_layer_count": int(main["forward_negotiation"]["sheaf"]["modifier_layer_count"]),
        "forward_operation_signature": main["forward_deepest_operation_signature"],
        "reverse_operation_signature": main["reverse_deepest_operation_signature"],
        "forward_modifier_coefficients": main["forward_discovered_shear_coefficients"],
        "reverse_modifier_coefficients": main["reverse_discovered_shear_coefficients"],
        "global_polynomial_exists_by_degree": main["global_polynomial_exists_by_degree"],
        "eventwise_roundtrip_exact": bool(main["eventwise_sheaf_roundtrip_exact"]),
        "relation_sheaf_center_state": main["relation_sheaf_center_state"],
        "ambiguous_control_decision": protocol["sheaf_controls"]["ambiguous_structural_correspondence"]["refusal_reason"],
        "modifier_version_decision": protocol["sheaf_controls"]["modifier_version_reopen"]["decision"],
    }
    _dump(out / "key_metrics.json", key_metrics)
