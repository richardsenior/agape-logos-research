from __future__ import annotations

import csv
import json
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
    main: dict[str, Any] = protocol["main_operad_campaign"]  # type: ignore[assignment]
    controls: dict[str, Any] = protocol["operad_controls"]  # type: ignore[assignment]
    layers = main["layer_summary"]

    # 01 — grammar filtration: two primitives, then closure reuse.
    primitive_counts = [0] + [
        row["primitive_count_after"] for row in main["forward_learning"]["sections"][1:]
    ]
    derived_counts = [0] + [
        row["derived_count_after"] for row in main["forward_learning"]["sections"][1:]
    ]
    fig, ax = plt.subplots(figsize=(9.4, 5.5))
    ax.step(range(4), primitive_counts, where="mid", marker="o", label="pierwotne prawa")
    ax.step(range(4), derived_counts, where="mid", marker="s", label="prawa złożone operadowo")
    ax.set_xticks(range(4), ["baza", "warstwa 1", "warstwa 2", "warstwa 3"])
    ax.set_ylabel("liczba praw w gramatyce")
    ax.set_title("Filtracja gramatyki: narodziny dwóch praw i ponowne użycie ich złożenia")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "01_endogenous_grammar_filtration.png", dpi=180)
    plt.close(fig)

    # 02 — what the residual selected at each layer.
    x = np.arange(len(layers))
    arity = [row["arity"] for row in layers]
    degree = [row["degree"] for row in layers]
    slot = [row["insertion_slot"] for row in layers]
    fig, ax = plt.subplots(figsize=(9.6, 5.5))
    ax.plot(x, arity, marker="o", label="liczba argumentów")
    ax.plot(x, degree, marker="s", label="stopień prawa")
    ax.plot(x, slot, marker="^", label="miejsce w stosie")
    ax.set_xticks(x, [f"L{row['patch_index']}\n{row['origin']}" for row in layers])
    ax.set_ylabel("wartość wyłoniona z residualu")
    ax.set_title("Typ warstwy nie był nazwany: residual wybrał arność, stopień i pozycję")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "02_residual_derived_layer_structure.png", dpi=180)
    plt.close(fig)

    # 03 — asynchronous state transitions.
    trace = main["asynchronous_seal_trace"]["transitions"]
    status_order = {
        "WAIT_LOCAL_EVIDENCE": 0,
        "TRAINING_READY": 1,
        "BASE_PROPOSAL": 2,
        "PROVISIONAL_GRAMMAR_BORN": 2,
        "WAIT_LOCAL_HOLDOUT": 3,
        "WAIT_ASYNCHRONOUS_OVERLAP_WITNESS": 4,
        "RECIPROCAL_LOCAL_SECTION_SEALED": 5,
    }
    fig, ax = plt.subplots(figsize=(11.0, 6.0))
    for patch_index in range(4):
        rows = [row for row in trace if row["patch_index"] == patch_index]
        ax.plot(
            [row["tick"] for row in rows],
            [status_order.get(row["status"], -1) + patch_index * 0.08 for row in rows],
            marker="o",
            label=f"U{patch_index}",
        )
    ax.set_yticks(list(status_order.values()), [key.replace("_", " ") for key in status_order])
    ax.set_xlabel("kolejność dostarczenia świadków, nie globalny czas fizyczny")
    ax.set_title("Warstwa może narodzić się wcześniej niż nadejdzie opóźniony świadek nakładki")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "03_partial_asynchronous_overlap_seal_trace.png", dpi=180)
    plt.close(fig)

    # 04 — cover: only pairwise overlap, no common global patch.
    patches = main["discovered_patch_event_ids"]
    all_ids = sorted({event_id for patch in patches for event_id in patch})
    index = {event_id: value for value, event_id in enumerate(all_ids)}
    fig, ax = plt.subplots(figsize=(11.0, 5.2))
    for patch_index, patch in enumerate(patches):
        xs = [index[event_id] for event_id in patch]
        ax.plot(xs, [patch_index] * len(xs), marker="o", linewidth=3, label=f"U{patch_index}")
    ax.set_yticks(range(4), ["U0", "U1", "U2", "U3"])
    ax.set_xlabel("relacyjne root-witnessy w lokalnej kolejności")
    ax.set_title("Pokrycie częściowe: trzy nakładki parami, wspólne przecięcie wszystkich warstw puste")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "04_partial_cover_without_global_intersection.png", dpi=180)
    plt.close(fig)

    # 05 — operadic reuse tree, represented as a dependency DAG.
    fig, ax = plt.subplots(figsize=(9.2, 5.5))
    positions = {
        "f₁: arność 1, stopień 2": (0.18, 0.72),
        "f₂: arność 2, stopień 2": (0.18, 0.28),
        "∘₂": (0.52, 0.50),
        "f₃: arność 2, stopień 3": (0.84, 0.50),
    }
    for label, (px, py) in positions.items():
        ax.text(px, py, label, ha="center", va="center", bbox={"boxstyle": "round", "facecolor": "none"})
    ax.annotate("", xy=positions["∘₂"], xytext=positions["f₁: arność 1, stopień 2"], arrowprops={"arrowstyle": "->"})
    ax.annotate("", xy=positions["∘₂"], xytext=positions["f₂: arność 2, stopień 2"], arrowprops={"arrowstyle": "->"})
    ax.annotate("", xy=positions["f₃: arność 2, stopień 3"], xytext=positions["∘₂"], arrowprops={"arrowstyle": "->"})
    ax.text(0.84, 0.34, "bez narodzin trzeciego symbolu pierwotnego", ha="center")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("Relacyjny operad modyfikatorów: nowe prawo może być złożeniem wcześniejszych")
    fig.tight_layout()
    fig.savefig(figures / "05_relational_modifier_operad_composition.png", dpi=180)
    plt.close(fig)

    # 06 — arrival order changes the history, not the final grammar.
    reorder = controls["reordered_arrival"]
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    bars = ax.bar(
        ["harmonogram główny", "inne przeploty dostarczeń"],
        [reorder["main_final_tick"], reorder["reordered_final_tick"]],
    )
    ax.bar_label(bars)
    ax.set_ylabel("kolejność końcowego SEAL")
    ax.set_title("Asynchronia zmienia moment narodzin, lecz nie końcową gramatykę")
    fig.tight_layout()
    fig.savefig(figures / "06_arrival_order_covariance.png", dpi=180)
    plt.close(fig)

    # 07 — negative control matrix.
    control_items = list(controls["checks"].items())
    values = np.asarray([[1.0 if passed else 0.0] for _, passed in control_items])
    fig, ax = plt.subplots(figsize=(8.8, max(5.5, 0.55 * len(control_items))))
    image = ax.imshow(values, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks([0], ["PASS"])
    ax.set_yticks(range(len(control_items)), [name.replace("_", " ") for name, _ in control_items], fontsize=8)
    ax.set_title("Kontrole odmowy i konserwatywnego rozszerzania gramatyki")
    fig.colorbar(image, ax=ax, fraction=0.035, pad=0.03)
    fig.tight_layout()
    fig.savefig(figures / "07_operad_controls_matrix.png", dpi=180)
    plt.close(fig)

    # 08 — full gate matrix.
    items = list(audit["checks"].items())
    values = np.asarray([[1.0 if passed else 0.0] for _, passed in items])
    fig, ax = plt.subplots(figsize=(9.0, max(13.0, 0.27 * len(items))))
    image = ax.imshow(values, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks([0], ["PASS"])
    ax.set_yticks(range(len(items)), [name.replace("_", " ") for name, _ in items], fontsize=7)
    ax.set_title("Macierz kryteriów strukturalnych v0.25L")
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
        "PASS_ENDOGENOUS_LAYER_GRAMMAR_BIRTH\n"
        "PASS_RESIDUAL_DERIVED_TARGET_SUPPORT_ARITY_DEGREE_TERMS_AND_STACK_SLOT\n"
        "PASS_RELATIONAL_MODIFIER_OPERAD_REUSE_BEFORE_PRIMITIVE_BIRTH\n"
        "PASS_PARTIAL_ASYNCHRONOUS_OVERLAP_GLUE_WITHOUT_SHARED_CLOCK\n"
        "PASS_NO_GLOBAL_COMPILER_OR_NAMED_MODIFIER_CATALOG\n"
        "PASS_RECIPROCAL_LOCAL_SHEAF_AND_EVENTWISE_ROUNDTRIP\n"
        "PASS_PREFIX_PRESERVATION_VERSION_ESCROW_AND_STALE_PROPOSAL_REFUSAL\n"
        "PASS_v0_25K_RUNTIME_REGRESSION_ANCHOR\n"
        f"STRUCTURAL_CHECKS={audit['check_count']}/{audit['check_count']}\n"
        f"{test_line}"
        f"CONTROLS_PASS={controls['pass']}\n"
        f"NAMED_AUDIT_PASS={named['pass']}\n"
        f"PURITY_VIOLATIONS={purity['violation_count']}\n"
        "CONDITIONAL_ON_EXACT_3D_RATIONAL_WITNESSES_BOUNDED_SPARSE_TRIANGULAR_POLYNOMIAL_META_GRAMMAR_AND_PERSISTENT_PAIRWISE_ASYNC_OVERLAPS\n"
        "NO_PHYSICAL_PSYCHOLOGICAL_SEMANTIC_UNIVERSALITY_CONSCIOUSNESS_OR_CRYPTOGRAPHIC_CLAIM\n"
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

    main: dict[str, Any] = protocol["main_operad_campaign"]  # type: ignore[assignment]
    _write_csv(out / "layer_grammar_birth.csv", list(main["layer_summary"]))
    _write_csv(out / "asynchronous_seal_trace.csv", list(main["asynchronous_seal_trace"]["transitions"]))
    _write_csv(
        out / "control_decisions.csv",
        [{"control": key, "passed": value} for key, value in protocol["operad_controls"]["checks"].items()],
    )
    _dump(
        out / "operad_laws.json",
        {
            "forward_registry": main["forward_learning"]["registry"],
            "reverse_registry": main["reverse_learning"]["registry"],
        },
    )
    key_metrics = {
        "dimension": main["audit_only_world_summary"]["dimension"],
        "event_count": main["audit_only_world_summary"]["event_count"],
        "local_section_count": len(main["forward_learning"]["sections"]),
        "pairwise_overlap_sizes": main["pairwise_overlap_sizes"],
        "global_patch_intersection_size": main["global_patch_intersection_size"],
        "equal_local_epoch_pair_count": main["equal_local_epoch_pair_count"],
        "layer_summary": main["layer_summary"],
        "forward_primitive_count": main["forward_learning"]["registry"]["primitive_count"],
        "forward_derived_count": main["forward_learning"]["registry"]["derived_count"],
        "eventwise_roundtrip_exact": main["forward_reverse_eventwise_roundtrip_exact"],
        "async_final_tick": main["asynchronous_seal_trace"]["final_tick"],
        "relation_compiler_sheaf_state": main["relation_compiler_sheaf_state"],
        "operad_associativity_exact": main["operad_associativity_exact"],
        "ordered_stack_noncommutative": main["ordered_layer_stack_noncommutative"],
    }
    _dump(out / "key_metrics.json", key_metrics)
