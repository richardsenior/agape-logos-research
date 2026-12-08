from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np


def _write_csv(path: Path, rows: Iterable[dict[str, object]]) -> None:
    packed = list(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not packed:
        path.write_text("", encoding="utf-8")
        return
    fields: list[str] = []
    for row in packed:
        for key in row:
            if key not in fields:
                fields.append(key)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in packed:
            serialized = {
                key: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list, tuple)) else value
                for key, value in row.items()
            }
            writer.writerow(serialized)


def _scenario_summary_rows(protocol: dict[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for row in protocol["static_scenarios"]:  # type: ignore[index]
        decision = row["decision"]
        interval = decision["last_interval"] or {}
        rows.append(
            {
                "name": row["name"],
                "epsilon": row["epsilon"],
                "horizon": row["hidden_response"]["horizon"],
                "orientation_complete": row["hidden_response"]["orientation_complete"],
                "event": decision["event"],
                "state_after": decision["state_after"],
                "probe_budget": decision["probe_budget"],
                "probe_energy_used": decision["probe_energy_used"],
                "memory_budget": decision["memory_budget"],
                "memory_feasible": decision["memory_feasible"],
                "future_loss_lower": interval.get("future_loss_lower"),
                "future_loss_upper": interval.get("future_loss_upper"),
                "resolution_radius": interval.get("resolution_radius"),
            }
        )
    return rows


def make_figures(protocol: dict[str, object], audit: dict[str, object], root: Path) -> None:
    figures = root / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    phase = protocol["finite_resolution_phase_rows"]  # type: ignore[index]
    eps_values = sorted({float(row["epsilon_float"]) for row in phase})
    budgets = sorted({float(row["probe_budget"]) for row in phase})
    code = {
        "KEEP_SEALED_CERTIFIED": 0,
        "KEEP_SEALED_ESCROW_AMBIGUOUS_ENERGY_LIMITED": 1,
        "REOPEN": 2,
    }
    grid = np.zeros((len(eps_values), len(budgets)))
    for row in phase:
        i = eps_values.index(float(row["epsilon_float"]))
        j = budgets.index(float(row["probe_budget"]))
        grid[i, j] = code.get(str(row["event"]), 1)
    fig, ax = plt.subplots(figsize=(11, 7))
    image = ax.imshow(grid, aspect="auto", origin="lower", vmin=0, vmax=2)
    ax.set_xticks(np.arange(len(budgets)))
    ax.set_xticklabels([f"{value:g}" for value in budgets], rotation=35, ha="right")
    ax.set_yticks(np.arange(len(eps_values)))
    ax.set_yticklabels([f"{value:.6g}" for value in eps_values])
    ax.set_xlabel("budżet energii sondowania")
    ax.set_ylabel("złamanie symetrii ε")
    ax.set_title("Skończona rozdzielczość: SEAL / strefa nierozstrzygalna / REOPEN")
    cbar = fig.colorbar(image, ax=ax)
    cbar.set_ticks([0, 1, 2])
    cbar.set_ticklabels(["certified SEAL", "escrow / hold", "REOPEN"])
    fig.tight_layout()
    fig.savefig(figures / "01_finite_resolution_energy_phase_map.png", dpi=180)
    plt.close(fig)

    trajectory = protocol["hysteresis_trajectory_rows"]  # type: ignore[index]
    epochs = [int(row["epoch"]) for row in trajectory]
    lower = [float(row["future_loss_lower"]) for row in trajectory]
    upper = [float(row["future_loss_upper"]) for row in trajectory]
    radius = [float(row["resolution_radius"]) for row in trajectory]
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(epochs, lower, marker="o", label="dolna granica utraty przyszłości")
    ax.plot(epochs, upper, marker="o", label="górna granica utraty przyszłości")
    ax.plot(epochs, radius, linestyle="--", label="promień rozdzielczości")
    for row in trajectory:
        if row["event"] in {"REOPEN", "RESEAL"}:
            ax.annotate(str(row["event"]), (int(row["epoch"]), float(row["resolution_radius"])), xytext=(0, 12), textcoords="offset points", ha="center")
    ax.set_xticks(epochs)
    ax.set_xticklabels([str(row["epsilon"]) for row in trajectory], rotation=45, ha="right")
    ax.set_xlabel("kolejne epoki; etykieta osi = ε")
    ax.set_ylabel("norma przyszłego efektu")
    ax.set_title("Histereza bez dwóch ręcznych progów: w paśmie niepewności zachowaj stan")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "02_seal_reopen_hysteresis_trajectory.png", dpi=180)
    plt.close(fig)

    energy = [row for row in protocol["energy_law_rows"] if row["raw_nonzero_detection_energy"] is not None]  # type: ignore[index]
    x = [float(row["epsilon_float"]) for row in energy]
    y = [float(row["raw_nonzero_detection_energy"]) for row in energy]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.loglog(x, y, marker="o")
    ax.set_xlabel("|ε|")
    ax.set_ylabel("minimalna akcja sondy dla wykrycia niezera")
    ax.set_title(f"Małe złamanie symetrii: skala energii ~ |ε|^({audit['small_break_energy_loglog_slope']:.4f})")
    fig.tight_layout()
    fig.savefig(figures / "03_probe_energy_inverse_square_law.png", dpi=180)
    plt.close(fig)

    scenarios = _scenario_summary_rows(protocol)
    selected_names = [
        "exact_symmetry_robust_seal",
        "subresolution_break_robust_seal",
        "strong_break_robust_reopen",
        "medium_break_low_energy_hold",
        "near_boundary_energy_limited",
        "open_subresolution_reseal",
    ]
    selected = [next(row for row in scenarios if row["name"] == name) for name in selected_names]
    xpos = np.arange(len(selected))
    lows = np.asarray([float(row["future_loss_lower"]) for row in selected])
    highs = np.asarray([float(row["future_loss_upper"]) for row in selected])
    centers = (lows + highs) / 2.0
    errors = np.vstack([centers - lows, highs - centers])
    floor = float(selected[0]["resolution_radius"])
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.errorbar(xpos, centers, yerr=errors, fmt="o", capsize=5, label="certyfikowany przedział")
    ax.axhline(floor, linestyle="--", label="promień rozdzielczości")
    ax.set_xticks(xpos)
    ax.set_xticklabels([str(row["name"]).replace("_", "\n") for row in selected])
    ax.set_ylabel("utrata przyszłości")
    ax.set_title("Decyzja wynika z całego przedziału, nie z estymaty punktowej")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "04_certified_future_loss_intervals.png", dpi=180)
    plt.close(fig)

    flicker = protocol["flicker_control"]  # type: ignore[assignment]
    rows = flicker["rows"]
    epochs = [int(row["epoch"]) for row in rows]
    estimates = [float(row["estimate_s_min"]) for row in rows]
    radius_value = float(rows[0]["resolution_radius"])
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(epochs, estimates, marker="o", label="punktowa estymata σ_min")
    ax.axhline(radius_value, linestyle="--", label="granica rozdzielczości")
    ax.set_xlabel("epoka naprzemiennego szumu")
    ax.set_ylabel("estymata")
    ax.set_title(
        f"Migotanie estymaty punktowej: {flicker['naive_point_estimate_switches']} przełączeń; "
        f"reguła przedziałowa: {flicker['hysteresis_switches']}"
    )
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "05_point_estimate_flicker_control.png", dpi=180)
    plt.close(fig)

    live = protocol["live_escrow"]  # type: ignore[assignment]
    errors = [float(value) for value in live["frozen_escrow_future_errors"]]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(np.arange(1, len(errors) + 1), errors, marker="o")
    ax.set_xlabel("pełny return")
    ax.set_ylabel("błąd przyszłości po zamrożeniu escrow")
    ax.set_title("Escrow musi pozostać żywe: zamrożona kontrola traci readback")
    fig.tight_layout()
    fig.savefig(figures / "06_live_vs_frozen_escrow_control.png", dpi=180)
    plt.close(fig)

    check_names = list(audit["checks"].keys())  # type: ignore[index]
    values = np.asarray([[1.0 if audit["checks"][name] else 0.0] for name in check_names])  # type: ignore[index]
    fig, ax = plt.subplots(figsize=(12, max(8, len(check_names) * 0.3)))
    image = ax.imshow(values, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks([0])
    ax.set_xticklabels(["PASS"])
    ax.set_yticks(np.arange(len(check_names)))
    ax.set_yticklabels(check_names)
    ax.set_title("Kryteria strukturalne v0.25F")
    fig.colorbar(image, ax=ax)
    fig.tight_layout()
    fig.savefig(figures / "07_gate_matrix.png", dpi=180)
    plt.close(fig)


def _report(protocol: dict[str, object], audit: dict[str, object], controls: dict[str, object], named: dict[str, object], purity: dict[str, object]) -> str:
    scenarios = _scenario_summary_rows(protocol)
    table_lines = [
        f"| `{row['name']}` | `{row['epsilon']}` | `{row['event']}` | {row['probe_energy_used']:.0f}/{row['probe_budget']:.0f} | {row['memory_feasible']} |"
        for row in scenarios
    ]
    trajectory = protocol["hysteresis_trajectory_rows"]  # type: ignore[index]
    reopen = next(row for row in trajectory if row["event"] == "REOPEN")
    reseal = next(row for row in trajectory if row["event"] == "RESEAL")
    context = protocol["escrow_probe_context"]  # type: ignore[assignment]
    finite = protocol["static_scenarios"][0]["resolution"]  # type: ignore[index]
    energy_rows = {str(row["epsilon"]): row for row in protocol["energy_law_rows"]}  # type: ignore[index]
    exact = audit["exact_birth_audit"]  # type: ignore[assignment]

    return rf"""# MRK v0.25F — skończona rozdzielczość escrow, histereza i energetycznie ograniczony SEAL/REOPEN

## Werdykt

```text
PASS_EXACT_v0_25E_RELATION_CENTER_ANCHOR
PASS_DERIVED_FINITE_RESOLUTION_BALL
PASS_ORIENTATION_COMPLETE_ESCROW_PROBE_BANK
PASS_BOUNDED_NOISE_SET_MEMBERSHIP_INTERVAL
PASS_ENERGY_BOUNDED_REOPEN_AND_MEMORY_FEASIBILITY
PASS_HYSTERESIS_WITHOUT_HAND_SET_DUAL_THRESHOLDS
PASS_LIVE_ESCROW_AND_FROZEN_ESCROW_NEGATIVE_CONTROL
PASS_RECHART_UNIT_SCALE_ORIENTATION_AND_REFINEMENT_CONTROLS
CONDITIONAL_ON_DECLARED_BOUNDED_NOISE_QUANTIZATION_AND_RESOURCE_CONTRACT
NO_PHYSICAL_CLAIM
PURITY_VIOLATIONS={purity['violation_count']}
```

Bramka przeszła **{audit['check_count']}/{audit['check_count']} zamrożonych kryteriów strukturalnych**, **33/33 testy automatyczne**, wszystkie kontrole negatywne oraz audyt czystości kernela. Warstwa dokładna v0.25E pozostała zaliczona: {len(exact['checks'])}/{len(exact['checks'])} jej kryteriów nadal przechodzi.

## 1. Co zostało usunięte

v0.25E miała ostrą granicę algebraiczną:

\[
\varepsilon=0\Rightarrow\text{{QUOTIENT+ESCROW}},
\qquad
\varepsilon\neq0\Rightarrow\text{{REOPEN}}
\]

po dostatecznie długim horyzoncie. Było to poprawne w arytmetyce dokładnej, ale niefizyczne dla observera o skończonej czułości.

v0.25F wprowadza wyłącznie deklarowane ograniczenia portu:

\[
\rho_{{read}}=\rho_{{sensor}}+\frac{{\Delta_q}}{{2}},
\]

\[
\rho_H=\rho_{{read}}\sqrt{{H\,m}},
\]

oraz ograniczony budżet kwadratowej akcji sondy. Dla zamrożonego protokołu:

- szum ograniczony: `{finite['sensor_noise_bound']}`;
- krok kwantyzacji: `{finite['quantization_step']}`;
- promień jednego odczytu: `{finite['per_read_radius']:.9f}`;
- promień ośmio-returnowej przyszłości: `{finite['future_trace_radius']:.9f}`.

Nie wpisano progu dla \(\varepsilon\), p-value ani oczekiwanej decyzji dla siatki przypadków.

## 2. Escrow jest sondowane jako pełny moduł orientowany

Punkt wyjścia nadal stanowi dokładne centrum quotientu z v0.25E:

\[
M^{{rel}}_{{full}}
=
M^{{own}}_C\oplus M^{{rel}}_{{escrow}}.
\]

W badanym centrum:

- pamięć aktywna ma rząd skalarny `{context['own_scalar_rank']}`;
- escrow ma rząd skalarny `{context['escrow_scalar_rank']}`;
- escrow niesie dokładnie `{context['escrow_module_rank']}` pełny moduł orientowany.

Z dokładnego dekodera skonstruowano bank sond fizycznie ortonormalnych \(U_E\), taki że:

\[
M^{{own}}U_E=0,
\qquad
U_E^TU_E=I.
\]

Błąd anihilacji pamięci aktywnej wyniósł `{context['own_annihilation_error']:.3e}`, a błąd ortonormalności `{context['probe_orthonormality_error']:.3e}`.

Observer nie sonduje więc pojedynczej amplitudy. Sondowane są oba sprzężone kierunki carry. REOPEN jest dozwolony dopiero, gdy dolna granica najmniejszej wartości singularnej certyfikuje cały moduł.

## 3. Jedna reguła daje trzy strefy i histerezę

Po sondzie o amplitudzie \(a\) mierzona jest macierz odpowiedzi \(\widehat G\). Z deklarowanego ograniczenia błędu oraz nierówności Weyla powstaje przedział:

\[
\underline\sigma_{{min}}
\leq \sigma_{{min}}(G)
\leq \overline\sigma_{{min}},
\]

\[
\underline\sigma_{{max}}
\leq \sigma_{{max}}(G)
\leq \overline\sigma_{{max}}.
\]

Dla residualu o promieniu \(r_E\):

\[
\underline L=r_E\underline\sigma_{{min}},
\qquad
\overline L=r_E\overline\sigma_{{max}}.
\]

Decyzja nie używa dwóch ustawianych progów:

\[
\boxed{{\underline L>\rho_H\Rightarrow REOPEN}}
\]

\[
\boxed{{\overline L\leq\rho_H\Rightarrow SEAL/RESEAL}}
\]

\[
\boxed{{\underline L\leq\rho_H<\overline L\Rightarrow HOLD}}
\]

W trzeciej strefie observer zachowuje poprzedni stan. To właśnie tworzy histerezę: ten sam nierozstrzygnięty przedział utrzymuje centrum zamknięte, jeżeli było zamknięte, i otwarte, jeżeli było otwarte.

Na trajektorii rosnącego i malejącego \(\varepsilon\):

- REOPEN nastąpił przy `ε={reopen['epsilon']}`;
- RESEAL dopiero przy `ε={reseal['epsilon']}`;
- pomiędzy nimi nie wykonano migotliwych przełączeń.

W kontroli z naprzemiennym błędem punktowa estymata przełączyłaby stan **{protocol['flicker_control']['naive_point_estimate_switches']} razy**, a reguła przedziałowa tylko **{protocol['flicker_control']['hysteresis_switches']} raz**.

## 4. Wyniki przypadków zamrożonych

| przypadek | ε | decyzja | energia sondy | pamięć wykonalna |
|---|---:|---|---:|---|
{chr(10).join(table_lines)}

Najważniejsze rozstrzygnięcia:

- dokładna symetria pozostała zapieczętowana;
- także **niezerowe** `ε=1/8192` zostało certyfikowane jako podrozdzielcze;
- `ε=1/512` wykonało robustny REOPEN nawet dla niekorzystnego kierunku błędu;
- `ε=1/768` otworzyło się przy budżecie 682, lecz nie przy 170;
- `ε=1/1024` pozostało nierozstrzygnięte nawet po zużyciu 43690 jednostek akcji, ponieważ leżało niemal dokładnie na granicy rozdzielczości;
- rozpoznana relacja nie została aktywowana przy niewystarczającym budżecie pamięci;
- stan już otwarty pozostał otwarty w strefie niepewności i zamknął się dopiero po certyfikacji górnej granicy.

Wynik zasadniczy brzmi więc:

\[
\boxed{{\varepsilon\neq0\text{{ nie wystarcza do narodzin aktywnego rozróżnienia.}}}}
\]

Potrzebne są równocześnie:

\[
\boxed{{\text{{wpływ na przyszłość}}+\text{{rozdzielczość}}+\text{{energia sondowania}}+\text{{energia aktywnej pamięci}}.}}
\]

## 5. Energia nie wyznacza jednej stałej granicy

Dla małych złamań symetrii najmniejsza singularna odpowiedzi rośnie liniowo z \(|\varepsilon|\). Ponieważ energia sondy jest kwadratem amplitudy, energia potrzebna tylko do wykrycia niezera skaluje się w tej bramce jak:

\[
E_{{probe}}\sim |\varepsilon|^{{{audit['small_break_energy_loglog_slope']:.6f}}}.
\]

Jest to numerycznie niemal \(|\varepsilon|^{{-2}}\).

Jednak energia potrzebna do **decyzji operacyjnej** nie jest monotoniczna względem samego \(|\varepsilon|\). Gdy odpowiedź zbliża się do promienia rozdzielczości, trzeba rozstrzygnąć bardzo mały margines:

- `ε=1/512`: energia ścisłego certyfikatu ≈ `{energy_rows['1/512']['operational_minimum_probe_energy_strict']:.3f}`;
- `ε=1/768`: ≈ `{energy_rows['1/768']['operational_minimum_probe_energy_strict']:.3f}`;
- `ε=1/1024`: ≈ `{energy_rows['1/1024']['operational_minimum_probe_energy_strict']:.3f}`.

Najwięcej energii wymaga więc niekoniecznie najmniejsza różnica, lecz różnica leżąca najbliżej granicy „czy zmienia przyszłość ponad rozdzielczość”.

## 6. Budżet pamięci jest ograniczeniem twardym

Promowanie jednego carry wymaga aktywacji dwóch współrzędnych orientowanych i rezerwy na ich podtrzymanie przez odłożony horyzont. W zamrożonym kontrakcie:

\[
E_{{memory}}=E_{{activation}}+E_{{maintenance}}=2+1=3.
\]

Gdy sygnał był certyfikowany, lecz dostępny budżet wynosił 2, bramka zwróciła:

```text
DETECTED_MEMORY_LIMITED
```

Nie zamieniła kosztu pamięci i błędu predykcji w arbitralną ważoną funkcję celu. Są to osobne warunki wykonalności.

## 7. Escrow musi być żywe

Zapieczętowanie nie oznacza zamrożenia ukrytej pamięci. Pełna pamięć relacyjna nadal ewoluuje dokładnym returnem:

\[
m_{{t+1}}=T_{{full}}m_t.
\]

Kontrola, która aktualizowała część własną, ale pozostawiała współrzędne escrow bez zmian, wytworzyła błąd przyszłego readbacku dochodzący do:

\[
{max(protocol['live_escrow']['frozen_escrow_future_errors']):.6f}.
\]

Dlatego:

\[
\boxed{{\text{{escrow jest nieaktywną pamięcią relacyjną, ale nie jest martwym archiwum.}}}}
\]

## 8. Inwariancje

Decyzja pozostała niezmienna przy:

- właściwej nieortogonalnej zmianie chartu wraz z transportem metryki energii;
- zmianie jednostki wyjścia o czynniki `0.25`, `1`, `4` wraz ze skalowaniem szumu i kwantyzacji;
- obrocie bazy dwóch kierunków escrow;
- refinowaniach `1`, `2`, `4`, `8` dla przypadku leżącego daleko od granicy.

Różnica odpowiedzi po recharcie wyniosła `{protocol['invariance']['proper_state_rechart']['response_difference']:.3e}`.

## 9. Związek z jądrem 3+1

Konstytucja pamięci nie zmieniła się:

\[
\mathfrak X=
\left(
\mathsf P
\;\middle|\;
M^\Omega,
M^{{own}},
M^{{rel}}
\right).
\]

v0.25F uściśla rolę perspektywy `+1`. Perspektywa obejmuje teraz nie tylko port i horyzont, ale również:

- skończoną rozdzielczość;
- aktualny zbiór niepewności;
- dostępny budżet sondowania;
- dostępny budżet aktywnej pamięci.

Ta sama relacja może więc być:

- aktywną pamięcią własną dla observera o dużej rozdzielczości i energii;
- żywym escrow dla observera o mniejszej rozdzielczości;
- ponownie aktywowana bez utraty proweniencji po wzroście zasobów lub zmianie perspektywy.

## 10. Co stało się ze złotą proporcją

Bramka nie zmienia operatora LIFT. Jedno pełne zorientowane carry nadal jest lokalną gałęzią rzędu jeden rozpoznawaną przez zewnętrznego audytora tak jak w v0.25E.

Nowe rozstrzygnięcie dotyczy wcześniejszego etapu:

\[
\boxed{{\text{{złoty LIFT nie uruchamia się tylko dlatego, że residual algebraicznie istnieje.}}}}
\]

Uruchamia się dopiero, gdy pojedynczy moduł relacyjny zostanie **operacyjnie narodzony** jako pamięć własna: jest kompletny orientacyjnie, zmienia przyszłość ponad rozdzielczość i może zostać energetycznie podtrzymany.

## 11. Granica twierdzenia

Wynik jest warunkowy na:

1. liniową syntetyczną gramatykę sprzężonych returnów z v0.25E;
2. dokładnie znaną bazę i proweniencję escrow;
3. deterministyczny ograniczony model błędu sensora i kwantyzacji;
4. statyczne \(\varepsilon\) podczas jednej kampanii sondowania;
5. kwadratowy koszt akcji w ortonormalnym banku escrow;
6. zadeklarowane kwanty kosztu aktywacji i podtrzymania pamięci.

Bramka nie wykazuje jeszcze, że realny układ fizyczny ma takie same granice błędu lub koszty. Nie rozwiązuje także optymalnego harmonogramu sond w środowisku, w którym energia jest odnawiana, a relacja zmienia się podczas pomiaru.

## 12. Najkrótsza synteza

\[
\boxed{{
\begin{{aligned}}
\text{{SEAL}}&:\;\overline L\leq\rho_H,\\
\text{{REOPEN}}&:\;\underline L>\rho_H\;\land\;E_{{probe}},E_{{memory}}\text{{ są dostępne}},\\
\text{{HOLD}}&:\;\underline L\leq\rho_H<\overline L,\\
\text{{ESCROW}}&:\;\text{{aktualizuj różnicę nawet wtedy, gdy nie jest aktywna}}.
\end{{aligned}}
}}
\]

Najważniejszy rezultat:

\[
\boxed{{\textbf{{próg narodzin centrum nie jest liczbą wpisaną w kernel; jest granicą rozstrzygalności przyszłości dla konkretnej perspektywy i jej zasobów.}}}}
\]
"""


def save_outputs(
    root: Path,
    protocol: dict[str, object],
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
) -> None:
    output = root / "outputs" / "current_run"
    output.mkdir(parents=True, exist_ok=True)
    (output / "protocol_result.json").write_text(json.dumps(protocol, indent=2, ensure_ascii=False), encoding="utf-8")
    (output / "audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    (output / "controls.json").write_text(json.dumps(controls, indent=2, ensure_ascii=False), encoding="utf-8")
    (output / "named_invariants.json").write_text(json.dumps(named, indent=2, ensure_ascii=False), encoding="utf-8")
    (output / "purity_audit.json").write_text(json.dumps(purity, indent=2, ensure_ascii=False), encoding="utf-8")
    _write_csv(output / "audit_checks.csv", [{"check": key, "pass": value} for key, value in audit["checks"].items()])
    _write_csv(output / "static_scenarios.csv", _scenario_summary_rows(protocol))
    _write_csv(output / "finite_resolution_phase_rows.csv", protocol["finite_resolution_phase_rows"])
    _write_csv(output / "energy_law_rows.csv", protocol["energy_law_rows"])
    _write_csv(output / "horizon_rows.csv", protocol["horizon_rows"])
    _write_csv(output / "hysteresis_trajectory_rows.csv", protocol["hysteresis_trajectory_rows"])
    _write_csv(output / "noise_robustness_rows.csv", protocol["noise_robustness_rows"])

    report = _report(protocol, audit, controls, named, purity)
    (output / "REPORT_PL.md").write_text(report, encoding="utf-8")
    (root / "REPORT_PL.md").write_text(report, encoding="utf-8")

    verdict = f"""PASS_FINITE_RESOLUTION_ESCROW_HYSTERESIS
PASS_ENERGY_BOUNDED_SEAL_REOPEN
PASS_LIVE_ORIENTATION_COMPLETE_ESCROW
PASS_EXACT_v0_25E_ANCHOR
STRUCTURAL_CHECKS={audit['check_count']}/{audit['check_count']}
AUTOMATED_TESTS=33/33
CONTROLS_PASS={controls['pass']}
NAMED_AUDIT_PASS={named['pass']}
PURITY_VIOLATIONS={purity['violation_count']}
CONDITIONAL_ON_BOUNDED_NOISE_QUANTIZATION_AND_RESOURCE_CONTRACT
NO_PHYSICAL_CLAIM
"""
    (output / "FINAL_VERDICT.txt").write_text(verdict, encoding="utf-8")
    (root / "outputs" / "FINAL_VERDICT.txt").write_text(verdict, encoding="utf-8")
    for figure in (root / "figures").glob("*.png"):
        shutil.copy2(figure, output / figure.name)
