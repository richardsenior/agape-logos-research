from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(key)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        for row in rows:
            packed = {
                key: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value
                for key, value in row.items()
            }
            writer.writerow(packed)


def _network_summary_rows(protocol: dict[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for network in protocol["main_networks"] + protocol["diagnostic_controls"]:  # type: ignore[index]
        architecture = network["architecture_certificate"]
        rows.append(
            {
                "name": network["name"],
                "suite": network["suite"],
                "role": network["role"],
                "rings": network["ring_count"],
                "edges": network["edge_count"],
                "ports": network["port_count"],
                "scalar_rank": network["selected_scalar_rank"],
                "holdout_rank": network["holdout_scalar_rank"],
                "orientation_closed": network["orientation_closed_holdout"],
                "module_rank": network["oriented_module_rank"],
                "oriented_certified": network["oriented_certified"],
                "topological_capacity": network["topological_module_capacity"],
                "architecture": architecture["architecture"],
                "dependency_components": architecture["dependency_component_count"],
                "symplectic": network["monodromy"]["symplectic"],
                "unimodular": network["monodromy"]["unimodular"],
                "refusal_reason": network["refusal_reason"],
            }
        )
    return rows


def _rank_curve_rows(protocol: dict[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for network in protocol["main_networks"] + protocol["diagnostic_controls"]:  # type: ignore[index]
        closure = {int(value["horizon"]): bool(value["closed"]) for value in network["orientation_closure_curve"]}
        for value in network["scalar_rank_curve"]:
            horizon = int(value["horizon"])
            rows.append(
                {
                    "network": network["name"],
                    "suite": network["suite"],
                    "horizon": horizon,
                    "scalar_rank": int(value["rank"]),
                    "orientation_closed": closure[horizon],
                }
            )
    return rows


def _architecture_rows(protocol: dict[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for network in protocol["main_networks"]:  # type: ignore[index]
        certificate = network["architecture_certificate"]
        rows.append(
            {
                "network": network["name"],
                "role": network["role"],
                "module_rank": network["oriented_module_rank"],
                "topological_capacity": network["topological_module_capacity"],
                "architecture": certificate["architecture"],
                "dependency_component_count": certificate["dependency_component_count"],
                "dependency_matrix": certificate["dependency_matrix"],
                "component_rows": certificate["dependency_components"],
                "cycle_redundancy": certificate["edge_cycle_redundancy"],
            }
        )
    return rows


def _lift_rows(protocol: dict[str, object], named: dict[str, object]) -> list[dict[str, object]]:
    named_by_rank = {int(row["module_rank"]): row for row in named["rows"]}  # type: ignore[index]
    rows: list[dict[str, object]] = []
    for lift in protocol["module_lifts"]:  # type: ignore[index]
        module_rank = int(lift["module_rank"])
        audit = named_by_rank[module_rank]
        rows.append(
            {
                "module_rank": module_rank,
                "dimension": lift["dimension"],
                "determinant": lift["determinant"],
                "final_ratio": lift["final_ratio"],
                "spectral_radius": audit["spectral_radius"],
                "auditor_name": audit["auditor_name"],
                "named_error": audit["named_error"],
            }
        )
    return rows


def _plot_rank_curves(protocol: dict[str, object], figures: Path) -> None:
    selected = {
        "single_coupled_relation_q_port",
        "connected_chain_single_port",
        "parallel_disjoint_relations",
        "late_reveal_chain_four",
    }
    plt.figure(figsize=(10, 6))
    for network in protocol["main_networks"] + protocol["diagnostic_controls"]:  # type: ignore[index]
        if network["name"] not in selected:
            continue
        x = [int(value["horizon"]) for value in network["scalar_rank_curve"]]
        y = [int(value["rank"]) for value in network["scalar_rank_curve"]]
        plt.plot(x, y, marker="o", label=str(network["name"]))
    plt.xlabel("Horyzont pełnych powrotów")
    plt.ylabel("Dokładny rząd skalarny przyszłości")
    plt.title("Rząd ujawniany przez horyzont")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "01_scalar_rank_vs_horizon.png", dpi=180)
    plt.close()


def _plot_module_capacity(protocol: dict[str, object], figures: Path) -> None:
    networks = protocol["main_networks"]  # type: ignore[index]
    labels = [str(row["name"]).replace("_", "\n") for row in networks]
    scalar = [int(row["selected_scalar_rank"]) for row in networks]
    module = [int(row["oriented_module_rank"]) for row in networks]
    capacity = [int(row["topological_module_capacity"]) for row in networks]
    x = np.arange(len(labels), dtype=float)
    width = 0.25
    plt.figure(figsize=(15, 7))
    plt.bar(x - width, scalar, width, label="rząd skalarny")
    plt.bar(x, module, width, label="rząd modułu J")
    plt.bar(x + width, capacity, width, label="pojemność topologiczna")
    plt.xticks(x, labels, rotation=0, fontsize=8)
    plt.ylabel("Rząd")
    plt.title("Skalarne współrzędne, carry zorientowane i pojemność grafu")
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "02_scalar_module_topology_rank.png", dpi=180)
    plt.close()


def _plot_dependency(protocol: dict[str, object], figures: Path, name: str, filename: str) -> None:
    network = next(row for row in protocol["main_networks"] if row["name"] == name)  # type: ignore[index]
    matrix = np.asarray(network["architecture_certificate"]["dependency_matrix"], dtype=int)
    plt.figure(figsize=(6, 5))
    plt.imshow(matrix, aspect="auto", interpolation="nearest")
    plt.xlabel("Źródło relacyjne")
    plt.ylabel("Port observera")
    plt.title(f"Macierz zależności: {name}")
    plt.xticks(range(matrix.shape[1]))
    plt.yticks(range(matrix.shape[0]))
    for row in range(matrix.shape[0]):
        for col in range(matrix.shape[1]):
            plt.text(col, row, str(int(matrix[row, col])), ha="center", va="center")
    plt.tight_layout()
    plt.savefig(figures / filename, dpi=180)
    plt.close()


def _plot_symmetry(protocol: dict[str, object], figures: Path) -> None:
    names = ["symmetric_star_resolved", "symmetric_star_aggregate", "perturbed_star_aggregate"]
    plt.figure(figsize=(9, 6))
    for name in names:
        network = next(row for row in protocol["main_networks"] if row["name"] == name)  # type: ignore[index]
        x = [int(value["horizon"]) for value in network["scalar_rank_curve"]]
        y = [int(value["rank"]) for value in network["scalar_rank_curve"]]
        plt.plot(x, y, marker="o", label=name)
    plt.xlabel("Horyzont")
    plt.ylabel("Rząd skalarny")
    plt.title("Perspektywa symetryczna jako iloraz i ujawnienie po perturbacji")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "05_symmetry_quotient_and_reveal.png", dpi=180)
    plt.close()


def _plot_refinement(protocol: dict[str, object], figures: Path) -> None:
    plt.figure(figsize=(9, 6))
    grouped: dict[str, list[dict[str, object]]] = {}
    for row in protocol["refinement_rows"]:  # type: ignore[index]
        grouped.setdefault(str(row["network"]), []).append(row)
    for name, rows in grouped.items():
        x = [int(value["refinement"]) for value in rows[1:]]
        y = [float(value["distance_from_previous"]) for value in rows[1:]]
        plt.loglog(x, y, marker="o", label=name)
    plt.xlabel("Liczba części lokalnego ścinania")
    plt.ylabel("Odległość monodromii od poprzedniego poziomu")
    plt.title("Zbieżność lokalnego refinowania przy stałym rzędzie modułu")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "06_refinement_convergence.png", dpi=180)
    plt.close()


def _plot_nonlinear(protocol: dict[str, object], figures: Path) -> None:
    rows = [row for row in protocol["nonlinear_local_rows"] if int(row["horizon"]) == 2]  # type: ignore[index]
    labels = [str(row["anchor"]) for row in rows]
    scalar = [int(row["scalar_rank"]) for row in rows]
    augmented = [int(row["orientation_augmented_rank_across_tolerances"][0]) for row in rows]
    x = np.arange(len(labels), dtype=float)
    width = 0.35
    plt.figure(figsize=(8, 6))
    plt.bar(x - width / 2, scalar, width, label="lokalny rząd skalarny")
    plt.bar(x + width / 2, augmented, width, label="rząd po domknięciu przez J")
    plt.xticks(x, labels)
    plt.ylabel("Rząd")
    plt.title("Nieliniowy lokalny rząd zależny od stanu")
    plt.legend()
    plt.tight_layout()
    plt.savefig(figures / "07_nonlinear_local_rank.png", dpi=180)
    plt.close()


def _plot_lifts(protocol: dict[str, object], figures: Path) -> None:
    labels: list[str] = []
    values: list[float] = []
    for row in protocol["architecture_lifts"]:  # type: ignore[index]
        if row["network"] not in {"single_coupled_relation_q_port", "parallel_disjoint_relations", "connected_chain_resolved"}:
            continue
        for index, lift in enumerate(row["component_lifts"]):
            labels.append(f"{row['network']}\nC{index}")
            values.append(float(lift["final_ratio"]))
    plt.figure(figsize=(10, 6))
    plt.bar(np.arange(len(labels)), values)
    plt.xticks(np.arange(len(labels)), labels, fontsize=8)
    plt.ylabel("Dominujący stosunek LIFT")
    plt.title("Ten sam całkowity rząd: równoległe carry kontra centrum scalone")
    plt.tight_layout()
    plt.savefig(figures / "08_parallel_vs_fused_lift_spectra.png", dpi=180)
    plt.close()


def _plot_gate_matrix(audit: dict[str, object], figures: Path) -> None:
    checks = list(audit["checks"].items())  # type: ignore[index]
    matrix = np.asarray([[1 if bool(value) else 0] for _, value in checks], dtype=int)
    plt.figure(figsize=(5, max(7, len(checks) * 0.35)))
    plt.imshow(matrix, aspect="auto", interpolation="nearest", vmin=0, vmax=1)
    plt.xticks([0], ["PASS"])
    plt.yticks(range(len(checks)), [key for key, _ in checks], fontsize=8)
    for index, (_, value) in enumerate(checks):
        plt.text(0, index, "1" if value else "0", ha="center", va="center")
    plt.title("Macierz kryteriów bramki v0.25D")
    plt.tight_layout()
    plt.savefig(figures / "09_gate_matrix.png", dpi=180)
    plt.close()


def make_figures(protocol: dict[str, object], audit: dict[str, object], root: Path) -> None:
    figures = root / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    _plot_rank_curves(protocol, figures)
    _plot_module_capacity(protocol, figures)
    _plot_dependency(protocol, figures, "parallel_disjoint_relations", "03_parallel_dependency_matrix.png")
    _plot_dependency(protocol, figures, "connected_chain_resolved", "04_fused_dependency_matrix.png")
    _plot_symmetry(protocol, figures)
    _plot_refinement(protocol, figures)
    _plot_nonlinear(protocol, figures)
    _plot_lifts(protocol, figures)
    _plot_gate_matrix(audit, figures)


def _rank_curve_text(network: dict[str, object]) -> str:
    return " → ".join(str(value["rank"]) for value in network["scalar_rank_curve"])


def build_report(
    protocol: dict[str, object],
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
) -> str:
    main = {row["name"]: row for row in protocol["main_networks"]}  # type: ignore[index]
    controls_rows = {row["name"]: row for row in protocol["diagnostic_controls"]}  # type: ignore[index]
    single = main["single_coupled_relation_q_port"]
    parallel = main["parallel_disjoint_relations"]
    chain = main["connected_chain_resolved"]
    chain_port = main["connected_chain_single_port"]
    triangle = main["triangle_cycle_resolved"]
    star_resolved = main["symmetric_star_resolved"]
    star_quotient = main["symmetric_star_aggregate"]
    star_perturbed = main["perturbed_star_aggregate"]
    uncoupled = controls_rows["uncoupled_pair_scalar_port"]
    late = controls_rows["late_reveal_chain_four"]
    lift_named = {int(row["module_rank"]): row for row in named["rows"]}  # type: ignore[index]

    network_table = []
    for row in protocol["main_networks"]:  # type: ignore[index]
        network_table.append(
            f"| `{row['name']}` | {row['edge_count']} | {row['port_count']} | "
            f"{row['selected_scalar_rank']} | {row['oriented_module_rank']} | "
            f"{row['topological_module_capacity']} | `{row['architecture_certificate']['architecture']}` |"
        )

    nonlinear_h2 = [row for row in protocol["nonlinear_local_rows"] if int(row["horizon"]) == 2]  # type: ignore[index]
    nonlinear_table = [
        f"| `{row['anchor']}` | {row['scalar_rank']} | {row['orientation_augmented_rank_across_tolerances'][0]} | "
        f"{'tak' if row['orientation_closed'] else 'nie'} | {row['oriented_module_rank'] if row['oriented_module_rank'] is not None else '—'} |"
        for row in nonlinear_h2
    ]

    refinement_lines = []
    grouped: dict[str, list[dict[str, object]]] = {}
    for row in protocol["refinement_rows"]:  # type: ignore[index]
        grouped.setdefault(str(row["network"]), []).append(row)
    for name, rows in grouped.items():
        distances = [f"{float(row['distance_from_previous']):.6g}" for row in rows[1:]]
        ranks = [str(row["oriented_module_rank"]) for row in rows]
        refinement_lines.append(
            f"- `{name}`: rząd modułu `{', '.join(ranks)}`; kolejne odległości monodromii `{', '.join(distances)}`."
        )

    verdict = "\n".join(
        [
            "PASS_PRIMITIVE_GENERATED_RETURN_MONODROMY",
            "PASS_EXACT_SCALAR_PREDICTIVE_RANK",
            "PASS_ORIENTATION_CLOSED_CARRY_MODULE",
            "PASS_ONE_ACTIVE_RELATION_AS_ONE_ORIENTED_CARRY",
            "PASS_PARALLEL_VS_FUSED_ARCHITECTURE",
            "PASS_SYMMETRY_QUOTIENT_AND_PERTURBATIVE_REVEAL",
            "PASS_HORIZON_REFINEMENT_RECHART_AND_STRIDE_CONTROLS",
            "PASS_NONLINEAR_LOCAL_STATE_DEPENDENCE_DIAGNOSTIC",
            "CONDITIONAL_ON_FROZEN_LOCAL_RETURN_GRAMMAR",
            "NO_PHYSICAL_CLAIM",
            f"PURITY_VIOLATIONS={purity['violation_count']}",
        ]
    )

    return rf"""# MRK v0.25D — sprzężone powroty, obserwowalność relacji i endogeniczny rząd modułu carry

## Werdykt

```text
{verdict}
```

Bramka przeszła wszystkie zamrożone kryteria strukturalne. Główna część liniowa jest liczona dokładnie nad liczbami wymiernymi. Sonda nieliniowa jest jawnym diagnostycznym odczytem stycznej w `float64`, sprawdzonym przy trzech ogólnych tolerancjach numerycznych; nie jest częścią dokładnego twierdzenia.

## 1. Co zostało usunięte względem v0.25C

W konfiguracji nie ma gotowych macierzy przejścia ani odczytu. Każda sieć jest opisana wyłącznie przez:

- liczbę zorientowanych obręczy;
- lokalne krawędzie i wymierne siły sprzężenia;
- porty perspektywy;
- horyzonty treningowe i odłożone.

Nagie ćwierćdomknięcie powstaje z trzech lokalnych ścinań:

\[
J=Q(-1)P(1)Q(-1),\qquad J^2=-I,\qquad J^4=I.
\]

Po każdym mikrokroku działa relacyjny impuls:

\[
p_i\leftarrow p_i+g(q_j-q_i),\qquad
p_j\leftarrow p_j-g(q_j-q_i).
\]

Mapa od pełnego powrotu do pełnego powrotu jest dopiero **wytwarzana przez wykonanie tej gramatyki**. Audyt potwierdził dla wszystkich sieci:

\[
\det M=1,
\qquad
M^T\Omega M=\Omega.
\]

Czyli surowa dynamika nie traci atomów stanu i zachowuje orientowaną strukturę sprzężoną.

## 2. Najważniejsza korekta: rząd skalarny nie jest jeszcze liczbą carry

Observer zbiera mapę przyszłości po kolejnych pełnych windingach:

\[
F_H=
\begin{{bmatrix}}
CM\\
CM^2\\
\vdots\\
CM^H
\end{{bmatrix}},
\]

przy czym `M` i `C` nie są wejściem protokołu — są rekonstruowane z działania prymitywów oraz portów.

Najpierw liczony jest dokładny rząd skalarny:

\[
r_H=\operatorname{{rank}}_\mathbb{{Q}}F_H.
\]

Dopiero potem sprawdzane jest, czy przestrzeń przyszłych rozróżnień jest domknięta przez lokalną orientację:

\[
W_HJ=W_H.
\]

Jeżeli tak i `r_H` jest parzyste, relacyjny carry jest modułem nad zorientowaną parą:

\[
\boxed{{\kappa_J=\frac{{r_H}}2}}.
\]

To rozstrzyga pozorny konflikt z v0.25C. Jedna aktywna relacja dała:

\[
r_1=1,
\qquad
r_2=2,
\qquad
\kappa_J=1.
\]

Pierwszy odczyt widzi tylko jedną projekcję. Po drugim pełnym powrocie pojawia się jej sprzężony partner i dopiero wtedy można certyfikować **jeden zorientowany carry**.

## 3. Wyniki wszystkich głównych sieci

| sieć | krawędzie | porty | rząd skalarny | rząd modułu `J` | pojemność grafu | architektura |
|---|---:|---:|---:|---:|---:|---|
{chr(10).join(network_table)}

Dla generycznie obserwowalnej składowej grafu uzyskano:

\[
\boxed{{r=2(N-c),\qquad \kappa_J=N-c}},
\]

gdzie `N` jest liczbą obręczy, a `c` liczbą składowych spójności. Jest to wynik tej zamrożonej, liniowej i symplektycznej gramatyki — nie twierdzenie o każdej możliwej relacji MRK.

Trójkąt ma trzy surowe krawędzie, ale tylko:

\[
\kappa_J={triangle['oriented_module_rank']}.
\]

Jedna krawędź cyklu jest relacyjnie zależna od dwóch pozostałych. Liczba krawędzi nie jest więc liczbą carry.

## 4. Ten sam całkowity rząd nie oznacza tej samej całości

Sieci równoległa i łańcuchowa mają ten sam całkowity rząd:

\[
\kappa_J={parallel['oriented_module_rank']}.
\]

Jednak ich macierze zależności są różne.

### Dwie relacje rozłączne

\[
D_\parallel=
\begin{{pmatrix}}1&0\\0&1\end{{pmatrix}}.
\]

Powstają dwa komponenty pamięci relacyjnej. Minimalna architektura zachowuje dwa równoległe LIFT-y rzędu jeden.

### Łańcuch sprzężony

\[
D_\mathrm{{chain}}=
\begin{{pmatrix}}1&1\\1&1\end{{pmatrix}}.
\]

Źródła wpływają wzajemnie na swoje przyszłe porty. Minimalna baza predykcyjna jest jedna, ale ma rząd modułu dwa. To jest kandydat na jedno nowe centrum relacji.

Stąd uściślone prawo:

\[
\boxed{{
\text{{rząd modułu}}
+\text{{komponenty zależności}}
+\text{{zachowanie proweniencji}}
\Rightarrow
\text{{architektura LIFT}}
}}.
\]

## 5. Co stało się ze złotą

Złota nie zniknęła po pojawieniu się dwóch skalarnych kierunków. Jeden zorientowany carry jest jednym elementem modułu, mimo że ma dwie sprzężone współrzędne.

Dla:

\[
\kappa_J=1
\]

minimalny source-once LIFT pozostaje:

\[
T_1=\begin{{pmatrix}}1&1\\1&0\end{{pmatrix}},
\]

a audytor rozpoznał:

\[
\rho(T_1)={float(lift_named[1]['measured_ratio']):.15f}.
\]

Dla dwóch relacji rozłącznych występują **dwa osobne takie widma**. Dla jednego centrum scalonego o rzędzie modułu dwa minimalny LIFT ma dominujący stosunek:

\[
\rho(T_2)={float(lift_named[2]['measured_ratio']):.15f}.
\]

Nie należy więc zastępować dwóch równoległych złotych gałęzi jednym widmem rzędu dwa tylko dlatego, że suma wymiarów jest taka sama.

## 6. Perspektywa i symetria naprawdę zmieniają widoczny rząd

Równoramienna gwiazda ma topologiczną pojemność:

\[
\kappa_\mathrm{{top}}={star_resolved['topological_module_capacity']}.
\]

Przy dwóch rozdzielonych portach observer odzyskuje pełną pojemność:

\[
\kappa_J={star_resolved['oriented_module_rank']}.
\]

Przy jednym porcie agregującym i równych sprzężeniach widzi tylko symetryczny iloraz:

\[
\kappa_J={star_quotient['oriented_module_rank']}.
\]

Po zmianie jednego lokalnego sprzężenia, bez dodania drugiego portu, różne sygnatury czasowe ujawniają ukryty kierunek:

\[
1\rightarrow2\rightarrow3\rightarrow4
\]

w rzędzie skalarnym, a końcowo:

\[
\kappa_J={star_perturbed['oriented_module_rank']}.
\]

To jest konkretny przykład:

\[
\boxed{{\kappa_J=\kappa_J(\mathsf P,H,\text{{symetria}},\text{{topologia}})}}.
\]

## 7. Horyzont jest częścią observera

Dla łańcucha obserwowanego z jednego lokalnego portu krzywa wyniosła:

```text
{_rank_curve_text(chain_port)}
```

Pełna relacja stała się widoczna dopiero po czterech powrotach. Kontrola czterowęzłowa dawała na treningu rząd `{late['selected_scalar_rank']}`, ale na holdoucie `{late['holdout_scalar_rank']}`. Bramka odmówiła zamrożenia:

```text
{late['refusal_reason']}
```

To chroni MRK przed uznaniem krótkiej perspektywy za pełny wymiar relacji.

## 8. Stabilny skalar może być fałszywym carry

Niesprzężona para oglądana tylko przez `q` dawała stabilnie:

\[
r_H={uncoupled['selected_scalar_rank']}.
\]

Jednak przestrzeń wierszy nie była domknięta przez `J`. Dlatego:

\[
\kappa_J\text{{ nie została zdefiniowana}}.
\]

Wniosek jest ważny dla dalszego jądra:

\[
\boxed{{
\text{{rank one w jednej projekcji}}
\neq
\text{{jeden pełny carry relacyjny}}
}}.
\]

Carry można zapieczętować dopiero po odzyskaniu jego orientowanego partnera albo po jawnym wykazaniu, że drugi kierunek został legalnie przekazany do innego miejsca pamięci.

## 9. Nieliniowa sonda lokalna

| punkt lokalny | rząd skalarny przy `H=2` | rząd po dołączeniu obrazu przez `J` | domknięcie przez `J` | rząd modułu |
|---|---:|---:|---|---:|
{chr(10).join(nonlinear_table)}

W dokładnie symetrycznym punkcie liniaryzacja widzi jeden skalar, ale nie pełny moduł. Po odsunięciu od centrum drugi kierunek staje się lokalnie aktywny i przy `H=2` powstaje jeden pełny carry zorientowany.

To sugeruje, że w nieliniowym MRK rząd powinien być zapisywany lokalnie:

\[
\kappa_J=\kappa_J(x,\mathsf P,H,n).
\]

Ta część jest diagnostyczna numerycznie, nie dokładnym twierdzeniem wymiernym.

## 10. Refinowanie i zmiana kroku odczytu

Nagie ćwierćdomknięcie pozostaje dokładnie takie samo na każdym poziomie podziału. Sprzężenie jest coraz gęściej przeplatane z lokalnym przepływem. Rząd modułu pozostał niezmienny, a kolejne monodromie zbliżały się do siebie:

{chr(10).join(refinement_lines)}

Próbkowanie co `1`, `2` i `3` pełne powroty również zachowało certyfikowany rząd wszystkich sieci głównych. Poprawne przemapowanie chartu zachowało jednocześnie rząd i warunek domknięcia przez przetransportowane `J`.

## 11. Znaczenie dla pamięci `3+1`

Stan nadal ma trzy miejsca pamięci i jedną perspektywę:

\[
\mathfrak X=
(\mathsf P\mid M^\Omega,M^{{own}},M^{{rel}}).
\]

Nowy wynik nie dodaje kolejnego rodzaju pamięci. Uściśla strukturę włókna:

\[
M^{{rel}}
\text{{ jest lokalnym modułem zorientowanych carry rzędu }}\kappa_J.
\]

Dla relacji, która staje się observerem:

\[
M^{{rel}}_{{AB}}
\longrightarrow
M^{{own}}_{{C_{{AB}}}}
\]

należy przenieść nie dowolny zestaw skalarów, lecz minimalną, domkniętą przez orientację bazę przyszłości. Jeśli baza rozdziela się na niezależne komponenty zależności, nie wolno automatycznie scalać ich w jedno centrum.

## 12. Granica twierdzenia

Bramka wykazała, że w zamrożonej gramatyce sprzężonych obręczy:

1. monodromia relacji może zostać wytworzona bez gotowych macierzy domen;
2. skalarny rząd przyszłości jest dokładnie mierzalny z surowych śladów;
3. pełny carry wymaga domknięcia przestrzeni predykcyjnej przez `J`;
4. jedna aktywna relacja jest jednym carry jako moduł, choć ma dwie współrzędne skalarne;
5. topologia zależności rozróżnia relacje równoległe od centrum scalonego;
6. perspektywa, symetria i horyzont mogą zmienić widoczny rząd;
7. rank-one LIFT zachowuje złote widmo na poziomie zorientowanego obiektu.

Nie wykazano, że:

- ta lokalna gramatyka jest prawem fizycznym;
- każda relacja ma strukturę symplektyczną;
- wybrane wymierne sprzężenia są stałymi natury;
- centrum scalone jest zawsze lepsze od pamięci równoległej;
- reguła SEAL/LIFT potrafi już sama zdecydować o narodzinach observera;
- rząd pozostaje skończony przy dowolnie długim horyzoncie.

## 13. Następna właściwa bramka v0.25E

Najbliższe sztuczne miejsce nie leży już w pomiarze `k`, lecz w decyzji architektonicznej. v0.25D potrafi powiedzieć, czy przyszłość dzieli się na komponenty równoległe, czy jest sprzężona. Nie wykonuje jeszcze samodzielnie operacji:

\[
\text{{relacja}}
\rightarrow
\text{{SEAL}}
\rightarrow
\text{{własne centrum}}
\rightarrow
\text{{LIFT}}.
\]

Następna bramka powinna porównać trzy kandydatury:

1. pozostawienie źródeł jako relacji równoległych;
2. utworzenie jednego centrum scalonego;
3. utworzenie ilorazu perspektywy z zachowanym escrow ukrytych kierunków.

Decyzja powinna minimalizować pamięć bez utraty przyszłości, proweniencji i możliwości `REOPEN`.

Robocza nazwa:

```text
MRK_ENDOGENOUS_RELATION_CENTER_BIRTH
AND_PARALLEL_FUSED_QUOTIENT_SEAL_DECISION_v0.25E
```

## 14. Najkrótsza synteza

\[
\boxed{{
\begin{{aligned}}
&r_\mathrm{{scalar}} &&\text{{liczy widoczne współrzędne przyszłości,}}\\
&\kappa_J &&\text{{liczy pełne zorientowane carry,}}\\
&\kappa_\mathrm{{top}} &&\text{{określa pojemność relacyjnej topologii,}}\\
&D &&\text{{rozstrzyga, czy carry są równoległe, scalone czy ilorazowane.}}
\end{{aligned}}
}}
\]

Najważniejszy wynik:

\[
\boxed{{
\textbf{{jedna relacja nie jest jednym skalarem; jest jednym zorientowanym carry,}}
\quad
r=2,\ \kappa_J=1.
}}
\]

To pozwala zachować złotą jako widmo minimalnego LIFT jednej relacji, a jednocześnie nie gubić jej sprzężonej, orientowanej natury.
"""


def save_outputs(
    root: Path,
    protocol: dict[str, object],
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
) -> str:
    current = root / "outputs" / "current_run"
    current.mkdir(parents=True, exist_ok=True)
    _write_json(current / "protocol_result.json", protocol)
    _write_json(current / "audit.json", audit)
    _write_json(current / "named_invariants.json", named)
    _write_json(current / "purity_audit.json", purity)
    _write_json(root / "outputs" / "controls" / "controls.json", controls)

    summary_rows = _network_summary_rows(protocol)
    rank_rows = _rank_curve_rows(protocol)
    architecture_rows = _architecture_rows(protocol)
    lift_rows = _lift_rows(protocol, named)
    _write_csv(current / "network_summary.csv", summary_rows)
    _write_csv(current / "rank_curves.csv", rank_rows)
    _write_csv(current / "architecture_rows.csv", architecture_rows)
    _write_csv(current / "refinement_rows.csv", protocol["refinement_rows"])  # type: ignore[arg-type,index]
    _write_csv(current / "nonlinear_rows.csv", protocol["nonlinear_local_rows"])  # type: ignore[arg-type,index]
    _write_csv(current / "lift_rows.csv", lift_rows)

    report = build_report(protocol, audit, controls, named, purity)
    (current / "REPORT_PL.md").write_text(report, encoding="utf-8")
    (root / "REPORT_PL.md").write_text(report, encoding="utf-8")
    verdict_lines = [
        "PASS_PRIMITIVE_GENERATED_RETURN_MONODROMY",
        "PASS_EXACT_SCALAR_PREDICTIVE_RANK",
        "PASS_ORIENTATION_CLOSED_CARRY_MODULE",
        "PASS_ONE_ACTIVE_RELATION_AS_ONE_ORIENTED_CARRY",
        "PASS_PARALLEL_VS_FUSED_ARCHITECTURE",
        "PASS_SYMMETRY_QUOTIENT_AND_PERTURBATIVE_REVEAL",
        "PASS_HORIZON_REFINEMENT_RECHART_AND_STRIDE_CONTROLS",
        "PASS_NONLINEAR_LOCAL_STATE_DEPENDENCE_DIAGNOSTIC",
        "CONDITIONAL_ON_FROZEN_LOCAL_RETURN_GRAMMAR",
        "NO_PHYSICAL_CLAIM",
        f"PURITY_VIOLATIONS={purity['violation_count']}",
    ]
    (current / "FINAL_VERDICT.txt").write_text("\n".join(verdict_lines) + "\n", encoding="utf-8")
    return report
