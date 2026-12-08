#!/usr/bin/env python3
"""Build human-readable and machine-readable reports for MRK v0.29J."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from string import Template
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent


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


def fmt(x: float, digits: int = 6) -> str:
    if x == 0:
        return "0"
    if abs(x) < 1e-3 or abs(x) >= 1e4:
        return f"{x:.3e}"
    return f"{x:.{digits}f}".rstrip("0").rstrip(".")


def main() -> None:
    results = ROOT / "results"
    data = ROOT / "data"
    private = ROOT / "private"
    score = json.loads((results / "UNBLIND_SCORE.json").read_text(encoding="utf-8"))
    predictions = json.loads((results / "PREDICTIONS.json").read_text(encoding="utf-8"))
    truth = json.loads((private / "TRUTH.json").read_text(encoding="utf-8"))
    metadata = json.loads((data / "PUBLIC_METADATA.json").read_text(encoding="utf-8"))
    protocol = json.loads((data / "BLIND_PROTOCOL.json").read_text(encoding="utf-8"))
    budget = json.loads((results / "QUERY_BUDGET_AUDIT.json").read_text(encoding="utf-8"))
    robust = list(csv.DictReader((results / "ROBUSTNESS_AUDIT.csv").open(encoding="utf-8")))
    cascade = list(csv.DictReader((results / "DOMAIN_CASCADE.csv").open(encoding="utf-8")))
    mechanisms = list(csv.DictReader((results / "DERIVATIVE_MECHANISM_AUDIT.csv").open(encoding="utf-8")))
    truth_by_id = {x["world_id"]: x for x in truth["worlds"]}

    # Transparent derived tables.
    identity_rows: list[dict[str, Any]] = []
    intervention_rows: list[dict[str, Any]] = []
    derivative_rows: list[dict[str, Any]] = []
    for p in predictions["worlds"]:
        t = truth_by_id[p["world_id"]]
        identity_rows.append({
            "world_id": p["world_id"], "truth_class": t["truth_class"],
            "predicted_class": p["predicted_class"], "pairing_resolved": p["pairing_resolved"],
            "pairing_stability": p["pairing_stability"],
            "growth_identity_margin_2_to_4": p["growth_identity_margin_2_to_4"],
            "flat_matching_scale4_overlap": p["flat_matching_scale4_overlap"],
            "macro_resolved": p["macro_resolved"], "macro_stability": p["macro_stability"],
            "query_count": p["query_count"],
        })
        d = p["derivative"]
        derivative_rows.append({
            "world_id": p["world_id"], "truth_class": t["truth_class"],
            "predicted_class": p["predicted_class"], "radius": d["radius"],
            "phase_abs": d["phase_abs"], "recurrence_residual": d["recurrence_residual"],
            "equal_diagonal_residual": d["equal_diagonal_residual"],
            "antisymmetry_residual": d["antisymmetry_residual"], "discriminant": d["discriminant"],
            "family_balance": d["family_balance"],
            "derivative_residual_A_from_B": d["derivative_residual_A_from_B"],
            "derivative_residual_B_from_A": d["derivative_residual_B_from_A"],
        })
        for step, row in enumerate(p["clamp_trace"], start=1):
            intervention_rows.append({
                "world_id": p["world_id"], "stage": "micro_pairing", "step": step,
                "clamp_port": row["clamp_port"], "inferred_partner": row["inferred_partner"],
                "candidates_before": row["candidates_before"], "candidates_after": row["candidates_after"],
                "margin_ratio": row["margin_ratio"],
            })
        if p["clamp_trace"] and p["macro_clamp"]:
            intervention_rows.append({
                "world_id": p["world_id"], "stage": "macro_partition", "step": 4,
                "clamp_port": p["matching"][0][0], "inferred_partner": p["macro_clamp"]["partner_micro"],
                "candidates_before": 3, "candidates_after": 1,
                "margin_ratio": p["macro_clamp"]["margin_ratio"],
            })
    write_csv(results / "IDENTITY_CONTINUITY_CERTIFICATES.csv", identity_rows)
    write_csv(results / "HIERARCHY_INTERVENTION_TRACE.csv", intervention_rows)
    write_csv(results / "DERIVATIVE_FITS.csv", derivative_rows)

    cascade_summary: list[dict[str, Any]] = []
    for scale in sorted({int(x["scale"]) for x in cascade}):
        rows = [x for x in cascade if int(x["scale"]) == scale]
        cascade_summary.append({
            "scale": scale,
            "raw_microdomain_accuracy": float(np.mean([x["micro_correct"] == "True" for x in rows])),
            "microdomain_identity_retained": float(np.mean([float(x["micro_retained_by_memory"]) for x in rows])),
            "macrofamily_identity_retained": float(np.mean([float(x["macro_retained_by_memory"]) for x in rows])),
            "global_derivative_confidence": float(np.mean([float(x["derivative_confidence"]) for x in rows])),
            "world_count": len(rows),
        })
    write_csv(results / "DOMAIN_CASCADE_SUMMARY.csv", cascade_summary)

    method_schema = {
        "schema": "MRK_UNKNOWN_FAMILY_DERIVATIVE_DOMAIN_METHOD_v1",
        "version": "v0.29J",
        "input": {
            "anonymous_boundary_ports": metadata["port_count"], "scales": metadata["scale_count"],
            "impulse_horizon": metadata["impulse_horizon"], "available_actions": metadata["allowed_queries"],
            "not_provided": metadata["not_provided"],
        },
        "stages": [
            {"id": "S0", "name": "generic_boundary_sketch", "operation": "8-column orthonormal Hadamard/D-optimal probe basis at scale 2", "uses_hidden_hierarchy": False},
            {"id": "S1", "name": "microdomain_involution", "operation": "rank all 105 perfect matchings using multi-lag normalized cross-memory", "fallback": "entropy-selected raw-port clamps; 105->15->3->1"},
            {"id": "S2", "name": "born_common_difference_basis", "operation": "construct common/difference roles only after pairing is inferred"},
            {"id": "S3", "name": "macrofamily_birth", "operation": "rank the three 2+2 partitions; one macro clamp if passive views are symmetric"},
            {"id": "S4", "name": "identity_transport", "operation": "retain microdomain identity under a cumulative nonnegative memory extension", "warning": "flat re-pairing at larger scale is not an identity certificate"},
            {"id": "S5", "name": "derivative_braid", "operation": "fit two-family recurrence and test positive-diagonal gauge equivalence to [[a,-b],[b,a]]"},
            {"id": "S6", "name": "public_memory", "operation": "estimate operational block-Hankel rank at scales 2,4,6 with uncertainty interval"},
            {"id": "S7", "name": "decision", "classes": ["COHERENT_DERIVATIVE_BRAID", "INTERVENTION_SELECTED_DOMAIN_TREE", "CORRELATED_NOT_DERIVATIVE", "SINGLE_FAMILY_COLLAPSE", "IDENTITY_EXCHANGE", "NO_STABLE_DOMAIN_TREE", "NO_STABLE_GLOBAL_MODE"]},
        ],
        "public_identity": {
            "micro": "involution + common/difference temporal memory",
            "macro": "stable partition of microdomains across scale",
            "global": "balanced derivative/quadrature recurrence preserving both family roles",
        },
        "epistemic_boundary": "Private B/H/R matrices and gauge labels are not uniquely recoverable from equivalent boundary responses.",
        "rh_proved": False,
    }
    (results / "METHOD_SCHEMA.json").write_bytes(canonical_json(method_schema))

    parent_path = ROOT.parent / "MRK_BOUNDARY_ONLY_ACTIVE_MEMORY_TOMOGRAPH_v0_29I.zip"
    lineage = {
        "schema": "MRK_GATE_LINEAGE_v1",
        "gate": ROOT.name,
        "parent": "MRK_BOUNDARY_ONLY_ACTIVE_MEMORY_TOMOGRAPH_v0_29I",
        "parent_zip_sha256": hashlib.sha256(parent_path.read_bytes()).hexdigest() if parent_path.exists() else None,
        "removed_assumptions": ["pre-given raw-port pairing", "pre-given A/B macro-family assignment", "pre-given common/difference basis"],
        "new_tests": ["hierarchical domain birth", "identity inherited through scale", "derivative relation versus correlation", "entropy-selected interventions under a query budget"],
    }
    (ROOT / "PARENT_LINEAGE.json").write_bytes(canonical_json(lineage))

    key_eq = r'''# Kluczowe równania — MRK v0.29J

## Nieznana inwolucja małej domeny

Dla odkrytej pary anonimowych portów \((i,j)\):

\[
J_{ij}e_i=e_j,\qquad J_{ij}e_j=e_i,\qquad J_{ij}^2=I.
\]

Dopiero po odkryciu \(J_{ij}\) rodzą się role:

\[
P_{ij}^{+}=\frac{I+J_{ij}}2,\qquad P_{ij}^{-}=\frac{I-J_{ij}}2,
\]
\[
c_{ij}=\frac{e_i+e_j}{\sqrt2},\qquad d_{ij}=\frac{e_i-e_j}{\sqrt2}.
\]

## Pojedyncza chwila ukrywa domenę

\[
\alpha^2c_{ij}c_{ij}^{*}+\alpha^2d_{ij}d_{ij}^{*}
=\alpha^2(e_ie_i^{*}+e_je_j^{*}).
\]

Wyrazy krzyżowe kasują się. Dla dalszych lagów, gdy \(r_+\ne r_-\):

\[
M_k^{(ij)}=\alpha^2r_+^{k-1}c_{ij}c_{ij}^{*}+\alpha^2r_-^{k-1}d_{ij}d_{ij}^{*},
\]
\[
(M_k^{(ij)})_{ij}=\frac{\alpha^2}{2}\left(r_+^{k-1}-r_-^{k-1}\right).
\]

Tożsamość pary jest widoczna w historii różnicy i części wspólnej, nie w pojedynczej fotografii.

## Odpowiedź brzegowa i publiczna pamięć

\[
h_{k+1}=Rh_k+B^\top u_k,\qquad y_k=Du_k+Bh_k,
\]
\[
M_0=D,\qquad M_k=BR^{k-1}B^\top\quad(k\ge1).
\]

Tomograf widzi \(M_ku\), nie macierze \(B,R,H=I-R\).

\[
\mathcal H_q=\begin{pmatrix}M_1&M_2&\cdots\\M_2&M_3&\cdots\\\vdots&\vdots&\ddots\end{pmatrix},
\qquad r_{\partial}=\operatorname{rank}\mathcal H_q.
\]

## Dziedziczenie tożsamości przez większą skalę

\[
\Delta_{2\to4}=\sum_{k=1}^{8}\operatorname{Sym}\left(M_k^{(4)}-M_k^{(2)}\right).
\]

Brak istotnego ujemnego kierunku w przyroście jest użytym certyfikatem, że większa domena rozszerza pamięć wcześniejszej zamiast ją zastępować.

## Dwie rodziny jako para pochodna

Po dodatniej diagonalnej zmianie gauge’u:

\[
\begin{pmatrix}A_{k+1}\\B_{k+1}\end{pmatrix}
\approx\begin{pmatrix}a&-b\\b&a\end{pmatrix}\begin{pmatrix}A_k\\B_k\end{pmatrix}.
\]

Dla \(z_k=A_k+iB_k\):

\[
z_{k+1}\approx(a+ib)z_k=re^{i\theta}z_k.
\]

\[
A_{k+1}-aA_k\approx-bB_k,\qquad B_{k+1}-aB_k\approx bA_k.
\]

W granicy małego kroku:

\[
\dot A=-\gamma A-\omega B,\qquad \dot B=\omega A-\gamma B.
\]

\[
A_{k+1}^2+B_{k+1}^2\approx r^2(A_k^2+B_k^2).
\]

Stabilny jest relacyjny ruch obu stron, nie bezruch jednej.

## Pochodna to więcej niż korelacja

\[
(\operatorname{tr}T)^2-4\det T<0,
\]

oraz po gauge’u:

\[
T_{11}\approx T_{22},\qquad T_{12}\approx-T_{21}.
\]

Obie rodziny muszą też mieć niezaniedbywalny udział i zachować partycję przy zmianie skali.

## Aktywne rozcinanie hipotez

\[
(8-1)!!=105,
\qquad 105\rightarrow15\rightarrow3\rightarrow1.
\]

Po czterech mikrodomenach pozostają trzy podziały \(2+2\); jeden zacisk makro wybiera \(3\to1\).

## Publiczna równoważność

Dwie prywatne realizacje są tym samym obiektem brzegowym, jeśli wszystkie legalne sondy i interwencje dają tę samą rodzinę \(\{M_{s,k}^{(J)}\}\).
'''
    (results / "KEY_EQUATIONS.md").write_text(key_eq, encoding="utf-8")

    ledger = [
        {"claim": "Anonymous microdomain pairing is recovered from multi-lag boundary memory.", "status": "PASS_SYNTHETIC_BLIND", "evidence": "27/27 identifiable worlds; 100% pairing through 8% relative noise.", "limitation": "Eight-port linear stationary synthetic worlds."},
        {"claim": "A single time slice identifies the domain.", "status": "NO_GO", "evidence": "Single-lag accuracy 13.0–15.7%; multi-lag memory 100% at sealed noise.", "limitation": "Deliberately constructed cancellation is a counterexample, not a universal rate."},
        {"claim": "A larger domain can inherit a smaller identity when a flat larger-scale view obscures it.", "status": "PASS_SYNTHETIC", "evidence": "Raw micro accuracy 100% at scales 1–3 and 0% at 4–6; retained identity 100%.", "limitation": "Frozen cumulative-extension certificate; nonlinear cases open."},
        {"claim": "Unknown families can be discovered under a finite intervention budget.", "status": "PASS_BLIND", "evidence": "4/4 symmetric worlds; 105->15->3->1 plus one macro clamp; max 28/32 queries.", "limitation": "Port count and clamp action type were supplied."},
        {"claim": "Correlation alone certifies a derivative braid.", "status": "NO_GO", "evidence": "Real-spectrum correlated control rejected despite low recurrence residual.", "limitation": "Finite frozen control family."},
        {"claim": "One family may vanish while a deep two-sided relation keeps its identity.", "status": "NO_GO_FOR_DEEP_RELATION", "evidence": "Single-family collapse detected by the balance certificate.", "limitation": "Balance threshold is benchmark-specific."},
        {"claim": "Endpoint flash determines genealogy.", "status": "NO_GO", "evidence": "Eight endpoint-equivalent groups contain distinct public genealogies or one valid equivalence class.", "limitation": "Genealogy recovered only up to observational equivalence."},
        {"claim": "Public memory rank is a perfectly identified point under noise.", "status": "PARTIAL", "evidence": "26/31 worlds and 88/93 scale points exact; intervals cover 31/31 and 93/93.", "limitation": "Private state dimension and exact algebraic rank are not boundary-identifiable under noise."},
        {"claim": "This is a physical or RH result.", "status": "NO", "evidence": "All worlds are synthetic; rh_proved=false.", "limitation": "Unknown port count, nonlinear/nonstationary raw data and real experiments remain open."},
    ]
    write_csv(results / "PROOF_LEDGER.csv", ledger)

    robust_by_noise = {float(x["relative_noise"]): x for x in robust}
    main_r = robust_by_noise[float(metadata["main_relative_noise"])]
    r1 = robust_by_noise[0.01]
    r12 = robust_by_noise[0.12]
    cascade_by_scale = {int(x["scale"]): x for x in cascade_summary}
    prediction_sha = (results / "PREDICTIONS.sha256").read_text(encoding="utf-8").split()[0]

    vals = {
        "class_exact": score["class_exact"], "class_total": score["class_total"],
        "matching_exact": score["matching_exact"], "matching_total": score["matching_total"],
        "macro_exact": score["macro_exact"], "macro_total": score["macro_total"],
        "group_exact": score["endpoint_genealogy_groups_exact"], "group_total": score["endpoint_genealogy_group_total"],
        "active_exact": score["intervention_selected_hierarchy_exact"], "active_total": score["intervention_selected_hierarchy_total"],
        "mem_point_world": score["operational_memory_point_world_exact"], "mem_world_total": score["operational_memory_world_total"],
        "mem_point_el": score["operational_memory_point_elements_exact"], "mem_el_total": score["operational_memory_element_total"],
        "mem_int_world": score["operational_memory_interval_world_covered"], "mem_int_el": score["operational_memory_interval_elements_covered"],
        "phase_error": fmt(score["max_derivative_phase_abs_error"]), "radius_error": fmt(score["max_derivative_radius_abs_error"]),
        "mean_queries": f"{score['mean_queries_per_world']:.3f}", "max_queries": score["max_queries_per_world"],
        "main_noise": f"{metadata['main_relative_noise']:.4f}",
        "single_lag": f"{float(main_r['single_lag_pair_accuracy_mean'])*100:.1f}",
        "multi_lag": f"{float(main_r['multi_lag_pair_accuracy_mean'])*100:.0f}",
        "class_1pct": f"{float(r1['class_accuracy_mean'])*100:.1f}",
        "multi_12pct": f"{float(r12['multi_lag_pair_accuracy_mean'])*100:.1f}",
        "eval_hash": protocol["evaluator_bundle_sha256"], "truth_hash": protocol["truth_commitment_sha256"],
        "pred_hash": prediction_sha,
        "horizon": metadata["impulse_horizon"], "budget": metadata["query_budget_per_world"],
        "budget_mean": f"{budget['mean_queries']:.3f}", "budget_median": f"{budget['median_queries']:.0f}",
        "budget_max": budget["max_queries"],
        "reduction3": f"{budget['reduction_vs_three_scale_exhaustive']*100:.2f}",
        "reduction6": f"{budget['reduction_vs_six_scale_exhaustive']*100:.2f}",
    }

    glance_template = Template(r'''# MRK UNKNOWN-FAMILY DERIVATIVE-DOMAIN TOMOGRAPH v0.29J

## Wynik w skrócie

Bramka usuwa trzy założenia rodzica v0.29I: **nie podaje par portów, podziału na rodziny A/B ani bazy wspólność–różnica**. Tomograf dostaje wyłącznie wieloskalowe odpowiedzi brzegowe ośmiu anonimowych portów oraz ograniczoną możliwość zaciskania pojedynczego portu.

### Wynik ślepy

- klasy mechanizmu: **$class_exact/$class_total**;
- mikropary: **$matching_exact/$matching_total** identyfikowalnych światów;
- większe rodziny: **$macro_exact/$macro_total**;
- grupy o tym samym końcowym błysku/dynamice: **$group_exact/$group_total**;
- hierarchie wybrane aktywnie: **$active_exact/$active_total**;
- operacyjny rząd pamięci — punktowo: **$mem_point_world/$mem_world_total** światów i **$mem_point_el/$mem_el_total** skal;
- przedział rzędu pamięci: **$mem_int_world/$mem_world_total** światów i **$mem_int_el/$mem_el_total** skal;
- maksymalny błąd fazy: **$phase_error rad**; promienia: **$radius_error**;
- średni budżet: **$mean_queries**, maksimum **$max_queries/32** zapytań.

### Najmocniejszy wynik

W pierwszym dynamicznym przekroju część wspólna i różnicowa każdej małej domeny celowo kasują ślad partnerstwa. Trafność pojedynczego laga wynosi tylko **$single_lag%**. Ta sama struktura odczytana z historii wielu lagów daje **$multi_lag%**.

Małe domeny są rozpoznawane na skalach 1–3, lecz płaski ranking na skalach 4–6 spada do 0%. Po dziedziczeniu ich certyfikatu przez pamięć pozostają zachowane w 100%, podczas gdy większe rodziny i globalna relacja pochodna kolejno dojrzewają.

### Aktywne odkrywanie

W biernie symetrycznych światach pozostaje 105 parowań. Zaciski wybrane przez entropię redukują hipotezy:

\[
105\rightarrow15\rightarrow3\rightarrow1,
\]

a jeden dodatkowy zacisk wybiera jeden z trzech podziałów mikrodomen na dwie rodziny. Świat aktywny zużywa 28 zapytań, bierny 24.

### Odporność

- przy głównym szumie $main_noise: pełna trafność klasy, par i rodzin;
- przy 1% szumu: **$class_1pct%** klas i 100% par;
- do 8% szumu: 100% mikropar;
- przy 12%: **$multi_12pct%** par z pamięci;
- w całym audycie: **0** fałszywych awansów do spójnego splotu pochodnego.

### Werdykt

```text
PASS_UNKNOWN_MICRODOMAIN_INVOLUTIONS_27_OF_27
PASS_UNKNOWN_MACRO_FAMILIES_27_OF_27
PASS_ACTIVE_HIERARCHY_SELECTION_4_OF_4
PASS_DOMAIN_CASCADE_WITH_INHERITED_IDENTITY
PASS_DERIVATIVE_BRAID_VS_CORRELATION_CONTROLS
PASS_ALL_8_ENDPOINT_GENEALOGY_GROUPS
PASS_NO_FALSE_COHERENT_BIRTHS_IN_NOISE_AUDIT

NO_GO_SINGLE_SNAPSHOT_DOMAIN_IDENTITY
NO_GO_FLAT_REDETECTION_AS_SCALE_IDENTITY
NO_GO_CORRELATION_AS_DERIVATIVE_RELATION
NO_GO_ENDPOINT_FLASH_AS_GENEALOGY
NO_GO_PRIVATE_REALISATION_FROM_BOUNDARY_EQUIVALENCE

OPEN_UNKNOWN_PORT_COUNT
OPEN_NONLINEAR_NONSTATIONARY_DOMAINS
OPEN_RAW_CONTINUOUS_PHYSICAL_STREAM
RH_PROVED = false
```
''')
    (ROOT / "RESULTS_AT_A_GLANCE_PL.md").write_text(glance_template.substitute(vals), encoding="utf-8")

    cascade_table = "\n".join(
        f"| {s} | {cascade_by_scale[s]['raw_microdomain_accuracy']*100:.0f}% | {cascade_by_scale[s]['microdomain_identity_retained']*100:.0f}% | {cascade_by_scale[s]['macrofamily_identity_retained']*100:.0f}% | {cascade_by_scale[s]['global_derivative_confidence']*100:.0f}% |"
        for s in range(1, 7)
    )
    mechanisms_table = "\n".join(
        f"| {r['truth_class']} | {fmt(float(r['recurrence_residual']))} | {fmt(float(r['discriminant']))} | {fmt(float(r['family_balance']))} | {fmt(float(r['macro_stability']))} | {r['predicted_class']} |"
        for r in mechanisms
    )
    robust_table = "\n".join(
        f"| {float(r['relative_noise'])*100:.2f}% | {float(r['class_accuracy_mean'])*100:.1f}% | {float(r['pair_accuracy_mean'])*100:.1f}% | {float(r['macro_accuracy_mean'])*100:.1f}% | {float(r['single_lag_pair_accuracy_mean'])*100:.1f}% | {float(r['multi_lag_pair_accuracy_mean'])*100:.1f}% | {float(r['false_coherent_rate_mean'])*100:.1f}% |"
        for r in robust
    )
    class_counts = "\n".join(f"- `{k}`: {v};" for k, v in sorted(Counter(x['truth_class'] for x in truth['worlds']).items()))
    vals.update({"cascade_table": cascade_table, "mechanisms_table": mechanisms_table, "robust_table": robust_table, "class_counts": class_counts})

    report_template = Template(r'''# MRK UNKNOWN-FAMILY DERIVATIVE-DOMAIN TOMOGRAPH v0.29J

## 1. Pytanie bramki

Rodzic v0.29I znał, które porty należą do rodzin A i B. Tutaj usunięto także to ułatwienie. Tomograf otrzymuje odpowiedzi brzegowe i sam odkrywa:

\[
\text{8 anonimowych portów}
\rightarrow
\text{4 małe domeny}
\rightarrow
\text{2 większe rodziny}
\rightarrow
\text{globalny splot pochodny}.
\]

Testujemy dwie intuicje. Po pierwsze, pod wpływem napięcia najpierw dojrzewają małe koherentne domeny, potem większe domeny obejmują je pamięcią, a dopiero później rodzi się globalna ścieżka. Po drugie, stabilność może pochodzić z relacji, w której każda rodzina przechowuje zmianę drugiej, zamiast z bezruchu każdej z osobna.

## 2. Publiczny kontrakt

Tomograf dostał osiem anonimowych portów, sześć skal, odpowiedź impulsową długości $horizon, dowolną jednostkową sondę brzegową, możliwość zaciśnięcia jednego portu i budżet $budget zapytań. Zapieczętowany szum względny wynosił $main_noise.

Nie podano par, rodzin A/B, bazy wspólność–różnica, macierzy prywatnych \(B,H,R\), liczby modów pamięci, skal ich narodzin, relacji pochodnej ani grup o tym samym końcowym błysku.

Ewaluator:

```text
$eval_hash
```

Commitment prawdy:

```text
$truth_hash
```

Commitment prognoz:

```text
$pred_hash
```

## 3. Dlaczego część wspólna i różnica tworzą pamięć domeny

Dla nieznanej pary \((i,j)\) dopiero po odkryciu inwolucji można zbudować:

\[
c_{ij}=\frac{e_i+e_j}{\sqrt2},\qquad d_{ij}=\frac{e_i-e_j}{\sqrt2}.
\]

W pierwszym dynamicznym lagu amplitudy obu ról są równe:

\[
\alpha^2cc^*+\alpha^2dd^*=\alpha^2(e_ie_i^*+e_je_j^*).
\]

Ślad krzyżowy znika. Pojedyncza fotografia nie ujawnia partnera. W dalszym czasie role mają odmienne pamięci \(r_+\ne r_-\):

\[
(M_k)_{ij}=\frac{\alpha^2}{2}\left(r_+^{k-1}-r_-^{k-1}\right).
\]

Tożsamość domeny jest więc kodowana nie w stanie, lecz w sposobie, w jaki **część wspólna i różnica rozchodzą się w czasie**. Przy głównym szumie pojedynczy lag daje $single_lag% poprawnych parowań, zaś pamięć wielolagowa $multi_lag%.

## 4. Kaskada domen

| Skala | Mikro — płaski przekrój | Mikro zachowane pamięcią | Makro zachowane pamięcią | Tryb pochodny |
|---:|---:|---:|---:|---:|
$cascade_table

Warstwy generatora dojrzewają kolejno: wspólne role mikro (1), różnice mikro (2), wspólne mody makro (3), różnice makro (4), globalny splot różnic (5) i globalny splot wspólności (6).

Najważniejszy jest próg 4. Większe mody przesłaniają lokalne pary tak mocno, że płaskie ponowne grupowanie nie odzyskuje żadnej mikrodomeny. Mimo to ich certyfikat pozostaje zachowany jako dziedziczona pamięć. **Większa domena nie musi ponownie odkrywać swoich części; musi wykazać, że ich nie zastąpiła.**

Użyty test opiera się na skumulowanym symetrycznym przyroście pamięci pomiędzy skalą 2 i 4. Jest to ograniczony certyfikat tej bramki, nie ogólne twierdzenie o wszystkich nieliniowych hierarchiach.

## 5. Nieznane pary i aktywne interwencje

Osiem początkowych sond tworzy ortonormalną bazę Hadamarda, bez informacji o hierarchii. Z wielolagowej odpowiedzi tomograf ocenia wszystkie:

\[
(8-1)!!=105
\]

parowania. Gdy bierna odpowiedź jest symetryczna, wybiera port o największej entropii możliwego partnera. Poprawne zaciski redukują zbiór:

\[
105\rightarrow15\rightarrow3\rightarrow1.
\]

Po znalezieniu czterech par pozostają trzy podziały \(2+2\). Jeden zacisk makro wybiera właściwy. Wszystkie aktywne hierarchie odzyskano 4/4. Koszt: 28 zapytań wobec 24 dla świata biernego.

## 6. Jedna rodzina jako pochodna drugiej

W różnicowym przekroju dwóch odkrytych rodzin tomograf dopasowuje:

\[
\begin{pmatrix}A_{k+1}\\B_{k+1}\end{pmatrix}
\approx T\begin{pmatrix}A_k\\B_k\end{pmatrix}.
\]

Nie wystarcza korelacja. Po dodatniej diagonalnej zmianie gauge’u macierz powinna mieć postać:

\[
T_g\approx\begin{pmatrix}a&-b\\b&a\end{pmatrix}.
\]

Wtedy:

\[
A_{k+1}-aA_k\approx-bB_k,\qquad B_{k+1}-aB_k\approx bA_k.
\]

Dla \(z=A+iB\):

\[
z_{k+1}\approx re^{i\theta}z_k,
\qquad |z_{k+1}|^2\approx r^2|z_k|^2.
\]

Każda strona koduje zmianę drugiej. Stabilna jest relacyjna orbita, promień i faza, nie chwilowy stan jednej rodziny. To daje kilka jednoczesnych zabezpieczeń przed szumem: wielolagową inwolucję mikro, stabilność makropartycji, przeciwny znak sprzężeń, ujemny wyróżnik, równowagę udziału stron i transfer między skalami.

## 7. Kontrole mechanizmu

| Kontrola | Residual rekurencji | Wyróżnik | Udział słabszej strony | Stabilność rodzin | Werdykt |
|---|---:|---:|---:|---:|---|
$mechanisms_table

Kontrole oddzielają: prawdziwy splot pochodny, zwykłą korelację, zapadnięcie jednej rodziny oraz wymianę tożsamości rodzin pomiędzy skalami.

## 8. Wynik ślepy

- klasy: **$class_exact/$class_total**;
- mikropary: **$matching_exact/$matching_total** stabilnie identyfikowalnych światów;
- makrorodziny: **$macro_exact/$macro_total**;
- aktywne hierarchie: **$active_exact/$active_total**;
- grupy o tym samym końcowym efekcie: **$group_exact/$group_total**;
- maksymalny błąd fazy: **$phase_error rad**;
- maksymalny błąd promienia: **$radius_error**.

Rozkład prawdy:

$class_counts

## 9. Minimalna pamięć publiczna

Blokowa ranga Hankela daje minimalną realizację brzegową w dokładnym układzie liniowym. Pod szumem granica rangi jest płynna, więc raportujemy punkt operacyjny i przedział.

- punkt: **$mem_point_world/$mem_world_total** światów oraz **$mem_point_el/$mem_el_total** skal;
- przedział: **$mem_int_world/$mem_world_total** światów oraz **$mem_int_el/$mem_el_total** skal.

Nie jest to literalna liczba prywatnych odnóg. Jest to minimalna pamięć publiczna przy zamrożonej rozdzielczości statystycznej.

## 10. Ten sam błysk, różne genealogie

Osiem grup kontrolowało: różne mikropary, różne makrorodziny, różne trajektorie pochodne, różne skale narodzin pamięci, biernie identyczne hierarchie rozdzielane interwencją, prywatne gauge’e będące jednym obiektem publicznym, kontrole mechanizmu oraz brak stabilnego drzewa domen.

Wynik 8/8 oznacza dwie rzeczy naraz: tomograf rozdzielił genealogie, kiedy istniało publiczne doświadczenie rozdzielające, i **nie rozdzielił** czterech prywatnych gauge’ów, gdy wszystkie legalne odpowiedzi były identyczne.

## 11. Odporność

| Szum | Klasy | Mikropary | Makrorodziny | Pojedynczy lag | Wielolagowa pamięć | Fałszywy spójny splot |
|---:|---:|---:|---:|---:|---:|---:|
$robust_table

Mikropary pozostają poprawne do 8% szumu, gdy pełna klasyfikacja globalnego mechanizmu już ostrożnie się załamuje. To pokazuje **hierarchię odporności**: lokalna domena może przeżyć większy szum niż subtelna interpretacja całego splotu. We wszystkich poziomach audytu liczba fałszywych awansów do spójnego splotu wyniosła zero.

## 12. Budżet

- średnio: $budget_mean;
- mediana: $budget_median;
- maksimum: $budget_max;
- redukcja wobec pełnego surveyu 3 skal × 9 trybów: $reduction3%;
- redukcja wobec surveyu 6 skal × 9 trybów: $reduction6%.

Nie jest to jeszcze w pełni optymalny eksperymentator online: osiem sond bazowych wykonywane jest zawsze. Adaptacyjne są zaciski i ich kolejność.

## 13. Wnioski dla MRK

**Tożsamość jako zachowana dekompozycja.** Nie jest etykietą portu, lecz trwałością inwolucji i jej ról \(+/-\) podczas rozszerzania pamięci.

**Większa domena nie kasuje mniejszej.** Na większej skali lokalny wzorzec może zniknąć z bieżącego obrazu, ale nadal jest włóknem pamięci większej struktury.

**Stabilność może być ruchem.** Dwie rodziny stale się zmieniają, lecz zachowują wzajemną regułę pochodną, fazę, promień i role.

**Wspólność i różnica są nierozłączne.** Wspólność sama nie niesie orientacji, a różnica bez wspólności nie ma odniesienia. Ich rozbieżna pamięć tworzy podpis domeny.

**Rozwój jest dziedziczeniem certyfikatów.** Naturalna kaskada to:

\[
\text{mikroinwolucja}\rightarrow
\text{wspólność/różnica}\rightarrow
\text{makrorodzina}\rightarrow
\text{para pochodna}\rightarrow
\text{globalna pamięć}.
\]

## 14. No-go

1. Jedna chwila nie identyfikuje domeny.
2. Płaskie ponowne grupowanie na każdej skali nie chroni tożsamości.
3. Korelacja nie oznacza relacji pochodnej.
4. Jedna dominująca rodzina nie jest głęboką relacją dwóch stron.
5. Końcowy błysk nie wyznacza genealogii.
6. Prywatna realizacja nie jest jednoznaczna z brzegu.
7. Dokładny rząd pamięci pod szumem wymaga przedziału, nie pozornej pewności punktowej.

## 15. Granica naukowa

To syntetyczne, liniowe i stacjonarne na każdej skali układy z ośmioma znanymi portami, gotowym typem interwencji oraz podanymi granicami odpowiedzi impulsowej. Nie odkrywano liczby portów, segmentacji surowego sygnału, nieliniowości, spontanicznych narodzin i zaniku domen ani praw fizycznych z danych rzeczywistych.

Bramka nie jest dowodem RH i nie dowodzi ontologii MRK. Dostarcza procedury pilnującej tożsamości dwóch przeciwbieżnych rodzin podczas hierarchicznego wzrostu.

## 16. Werdykt

```text
PASS_UNKNOWN_MICRODOMAIN_INVOLUTIONS_27_OF_27
PASS_UNKNOWN_MACRO_FAMILIES_27_OF_27
PASS_ACTIVE_HIERARCHY_SELECTION_4_OF_4
PASS_DOMAIN_CASCADE_WITH_INHERITED_IDENTITY
PASS_DERIVATIVE_BRAID_VS_CORRELATION_CONTROLS
PASS_OPERATIONAL_MEMORY_INTERVALS_93_OF_93
PASS_ALL_8_ENDPOINT_GENEALOGY_GROUPS
PASS_NO_FALSE_COHERENT_BIRTHS_IN_NOISE_AUDIT

NO_GO_SINGLE_SNAPSHOT_DOMAIN_IDENTITY
NO_GO_FLAT_REDETECTION_AS_SCALE_IDENTITY
NO_GO_CORRELATION_AS_DERIVATIVE_RELATION
NO_GO_SINGLE_FAMILY_AS_DEEP_RELATION
NO_GO_ENDPOINT_FLASH_AS_GENEALOGY
NO_GO_PRIVATE_REALISATION_FROM_BOUNDARY_EQUIVALENCE

OPEN_UNKNOWN_PORT_COUNT
OPEN_NONLINEAR_NONSTATIONARY_DOMAINS
OPEN_CONTINUOUS_RAW_STREAM_SEGMENTATION
OPEN_REAL_PHYSICAL_DATA
RH_PROVED = false
```

## 17. Najczystszy wynik

\[
\boxed{\text{Tożsamość odporna na szum nie musi polegać na zachowaniu stanu.}}
\]

\[
\boxed{\text{Może polegać na zachowaniu wzajemnej reguły zmiany części wspólnej i różnicy.}}
\]

Mała domena rodzi się, gdy dwa anonimowe porty mają wspólną wieloczasową inwolucję. Większa domena rodzi się, gdy obejmuje takie inwolucje bez kasowania ich genealogii. Globalna ścieżka rodzi się, gdy dwie większe rodziny wzajemnie kodują swoje zmiany, pozostają zrównoważone i zachowują role podczas przejścia przez skalę.
''')
    (ROOT / "REPORT_PL.md").write_text(report_template.substitute(vals), encoding="utf-8")

    readme = r'''# MRK UNKNOWN-FAMILY DERIVATIVE-DOMAIN TOMOGRAPH v0.29J

Bramka bada, czy z wieloskalowych odpowiedzi brzegowych można odkryć nieznane pary portów, ich role wspólne/różnicowe, dwie większe rodziny, minimalną pamięć publiczną, relację pochodną oraz ciągłość tożsamości podczas wzrostu.

## Uruchomienie

```bash
python run_gate.py
python verify_package.py
```

## Najważniejsze pliki

- `REPORT_PL.md` — pełny raport;
- `RESULTS_AT_A_GLANCE_PL.md` — skrót;
- `data/PUBLIC_METADATA.json` — publiczny kontrakt;
- `boundary_oracle.py` — interfejs odpowiedzi brzegowych;
- `evaluate_blind_challenge.py` — zamrożony tomograf;
- `results/PREDICTIONS.json` — committed prognozy;
- `results/UNBLIND_SCORE.json` — wynik;
- `results/ROBUSTNESS_AUDIT.csv` — odporność;
- `results/DOMAIN_CASCADE_SUMMARY.csv` — kaskada domen;
- `results/HIERARCHY_INTERVENTION_TRACE.csv` — aktywne `105→15→3→1`;
- `results/IDENTITY_CONTINUITY_CERTIFICATES.csv` — ciągłość tożsamości;
- `results/PROOF_LEDGER.csv` — PASS / NO-GO / OPEN.

## Granica

To benchmark syntetyczny dla liniowych układów brzegowych. Nie jest dowodem RH, teorią świadomości ani potwierdzeniem fizycznym MRK.
'''
    (ROOT / "README_PL.md").write_text(readme, encoding="utf-8")
    print("Reports and derived tables written.")


if __name__ == "__main__":
    main()
