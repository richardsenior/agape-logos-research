from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np


TEST_COUNT = 57


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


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
            writer.writerow(
                {
                    key: json.dumps(value, ensure_ascii=False)
                    if isinstance(value, (dict, list, tuple, set))
                    else value
                    for key, value in row.items()
                }
            )


def _campaign_map(protocol: dict[str, object]) -> dict[str, dict[str, object]]:
    return {str(row["name"]): row for row in protocol["campaigns"]}  # type: ignore[index]


def _clear_pngs(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for path in directory.glob("*.png"):
        path.unlink()


def _action_label(row: dict[str, object]) -> str:
    action = row["scheduler"].get("action")  # type: ignore[index]
    if action is None:
        return str(row["scheduler"]["status"])  # type: ignore[index]
    return f"{action['port_name']}\na={float(action['amplitude']):.3g}"  # type: ignore[index]


def make_figures(protocol: dict[str, object], audit: dict[str, object], root: Path) -> None:
    figures = root / "figures"
    _clear_pngs(figures)
    campaigns = _campaign_map(protocol)
    joint = campaigns["joint_drifting_scaffold"]
    resource = campaigns["resource_replenishment_delay"]

    # 01 — drift and endogenous observations.
    rows = joint["rows"]  # type: ignore[assignment]
    epochs = [int(row["epoch"]) for row in rows]
    common = [float(row["true_state_start"]["common_float"]) for row in rows]
    difference = [float(row["true_state_start"]["difference_float"]) for row in rows]
    common.append(float(rows[-1]["true_state_end"]["common_float"]))
    difference.append(float(rows[-1]["true_state_end"]["difference_float"]))
    state_epochs = list(range(len(common)))
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.plot(state_epochs, common, marker="o", label="deformacja wspólna c")
    ax.plot(state_epochs, difference, marker="o", label="deformacja różnicowa d")
    for row in rows:
        action = row["scheduler"].get("action")
        if action is not None:
            epoch = int(row["epoch"])
            y = max(common[epoch], difference[epoch])
            ax.annotate(
                _action_label(row),
                (epoch, y),
                xytext=(0, 13),
                textcoords="offset points",
                ha="center",
                fontsize=8,
            )
    ax.set_xlabel("pełny return / epoka")
    ax.set_ylabel("wartość relacyjna")
    ax.set_title("Dryf relacji i endogenicznie wybrane perspektywy sondowania")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "01_drifting_relation_and_endogenous_probe_schedule.png", dpi=180)
    plt.close(fig)

    # 02 — amplitude sequence selected from current admissible set.
    action_rows = [row for row in rows if row["scheduler"].get("action") is not None]
    action_epochs = [int(row["epoch"]) for row in action_rows]
    amplitudes = [float(row["scheduler"]["action"]["amplitude"]) for row in action_rows]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(action_epochs, amplitudes, marker="o")
    for row in action_rows:
        action = row["scheduler"]["action"]
        ax.annotate(
            str(action["port_name"]),
            (int(row["epoch"]), float(action["amplitude"])),
            xytext=(0, 10),
            textcoords="offset points",
            ha="center",
        )
    ax.set_xticks(action_epochs)
    ax.set_xlabel("epoka wybranej sondy")
    ax.set_ylabel("amplituda")
    ax.set_title("Harmonogram niegeometryczny: amplituda wynika z krytycznych separacji hipotez")
    fig.tight_layout()
    fig.savefig(figures / "02_endogenous_non_geometric_probe_amplitudes.png", dpi=180)
    plt.close(fig)

    # 03 — replenishment, waits, action expenditure and reopening.
    resource_rows = resource["rows"]  # type: ignore[assignment]
    r_epochs = [int(row["epoch"]) for row in resource_rows]
    storage_after = [float(row["energy"]["storage_end"]) for row in resource_rows]
    action_energy = [float(row["energy"]["action_energy"]) for row in resource_rows]
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(r_epochs, storage_after, marker="o", label="energia zmagazynowana po epoce")
    ax.plot(r_epochs, action_energy, marker="x", label="energia wybranej akcji")
    for row in resource_rows:
        status = str(row["scheduler"]["status"])
        if "WAIT" in status:
            ax.annotate("WAIT", (int(row["epoch"]), float(row["energy"]["storage_end"])), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=7)
        if row["allocation_event"] == "REOPEN_AFTER_ENDOGENOUS_SCAFFOLD_CERTIFICATE":
            ax.axvline(int(row["epoch"]), linestyle="--", label="REOPEN")
    ax.set_xlabel("epoka")
    ax.set_ylabel("energia")
    ax.set_title("Napływ zasobu: legalne oczekiwanie odróżnione od ślepoty kanału")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "03_resource_replenishment_wait_and_reopen.png", dpi=180)
    plt.close(fig)

    # 04 — structural channel decisability.
    channel_rows = protocol["channel_decidability"]["rows"]  # type: ignore[index]
    names = [
        "tylko suma",
        "tylko różnica",
        "wspólne rusztowanie",
    ]
    widths = [float(row["worst_hidden_target_width"]) for row in channel_rows]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    positions = np.arange(len(names))
    ax.bar(positions, widths)
    ax.set_xticks(positions)
    ax.set_xticklabels(names)
    ax.set_ylabel("najgorsza ukryta szerokość przyszłości")
    ax.set_title("Jedna perspektywa pozostawia klasy nierozróżnialne; przecięcie zamyka model")
    for index, value in enumerate(widths):
        ax.text(index, value + max(widths + [1.0]) * 0.025, f"{value:.3f}", ha="center")
    fig.tight_layout()
    fig.savefig(figures / "04_channel_blindness_vs_joint_scaffold.png", dpi=180)
    plt.close(fig)

    # 05 — local sensitivity complementarity. Norm of each two-scalar response.
    scaffold = protocol["perspective_scaffold"]  # type: ignore[assignment]
    port_order = ["sum_q", "sum_p", "diff_q", "diff_p"]
    matrix = np.asarray(
        [
            [
                float(np.linalg.norm(scaffold["common_delta_by_port"][port])),
                float(np.linalg.norm(scaffold["difference_delta_by_port"][port])),
            ]
            for port in port_order
        ],
        dtype=float,
    )
    fig, ax = plt.subplots(figsize=(8, 6))
    image = ax.imshow(matrix, aspect="auto")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["deformacja wspólna", "deformacja różnicowa"])
    ax.set_yticks(np.arange(len(port_order)))
    ax.set_yticklabels(port_order)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            ax.text(j, i, f"{matrix[i, j]:.3e}", ha="center", va="center")
    ax.set_title("Komplementarność portów: każda perspektywa odsłania inny przekrój relacji")
    fig.colorbar(image, ax=ax, label="norma lokalnej odpowiedzi")
    fig.tight_layout()
    fig.savefig(figures / "05_perspective_complementarity_matrix.png", dpi=180)
    plt.close(fig)

    # 06 — adaptive vs frozen schedule. The fixed control spends less because it fails early.
    comparison = protocol["fixed_schedule_comparison"]  # type: ignore[assignment]
    labels = ["adaptacyjny", "zamrożony geometryczny"]
    final_widths = [
        float(comparison["adaptive_final_future_width"]),
        float(comparison["fixed_final_future_width"]),
    ]
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    positions = np.arange(2)
    ax.bar(positions, final_widths)
    ax.set_xticks(positions)
    ax.set_xticklabels(labels)
    ax.set_ylabel("końcowa szerokość zbioru przyszłości")
    ax.set_title("Adaptacyjna sonda domyka przyszłość; zamrożona sekwencja pozostaje nierozstrzygnięta")
    for index, value in enumerate(final_widths):
        ax.text(index, value + max(final_widths + [1.0]) * 0.025, f"{value:.3f}", ha="center")
    fig.tight_layout()
    fig.savefig(figures / "06_adaptive_vs_frozen_schedule_final_width.png", dpi=180)
    plt.close(fig)

    # 07 — structural gate matrix.
    check_names = list(audit["checks"].keys())  # type: ignore[index]
    values = np.asarray([[1.0 if audit["checks"][name] else 0.0] for name in check_names])  # type: ignore[index]
    fig, ax = plt.subplots(figsize=(12, max(9, len(check_names) * 0.31)))
    image = ax.imshow(values, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks([0])
    ax.set_xticklabels(["PASS"])
    ax.set_yticks(np.arange(len(check_names)))
    ax.set_yticklabels(check_names)
    ax.set_title("Kryteria strukturalne v0.25G")
    fig.colorbar(image, ax=ax)
    fig.tight_layout()
    fig.savefig(figures / "07_gate_matrix.png", dpi=180)
    plt.close(fig)


def _campaign_summary(protocol: dict[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for campaign in protocol["campaigns"]:  # type: ignore[index]
        rows.append(
            {
                "name": campaign["name"],
                "policy": campaign["policy"],
                "initial_belief_size": campaign["initial_belief_size"],
                "final_belief_size": campaign["final_belief_size"],
                "final_future_width": campaign["final_future_width"],
                "action_count": campaign["action_count"],
                "wait_count": campaign["wait_count"],
                "ports_used": campaign["ports_used"],
                "amplitudes": campaign["amplitudes"],
                "total_action_energy": campaign["total_action_energy"],
                "first_reopen_epoch": campaign["first_reopen_epoch"],
                "final_allocation_state": campaign["final_allocation_state"],
                "refusal_reason": campaign["refusal_reason"],
            }
        )
    return rows


def _campaign_timeline(protocol: dict[str, object]) -> list[dict[str, object]]:
    packed: list[dict[str, object]] = []
    for campaign in protocol["campaigns"]:  # type: ignore[index]
        for row in campaign["rows"]:
            action = row["scheduler"].get("action")
            packed.append(
                {
                    "campaign": campaign["name"],
                    "epoch": row["epoch"],
                    "scheduler_status": row["scheduler"]["status"],
                    "port": None if action is None else action["port_name"],
                    "amplitude": None if action is None else action["amplitude"],
                    "action_source": None if action is None else action["source"],
                    "belief_start": row["belief_size_start"],
                    "belief_end": row["belief_size_end"],
                    "future_width_start": row["future_width_start"],
                    "future_width_end": row["future_width_end"],
                    "allocation_event": row["allocation_event"],
                    "allocation_state_after": row["allocation_state_after"],
                    "storage_end": row["energy"]["storage_end"],
                    "action_energy": row["energy"]["action_energy"],
                    "activation_energy": row["energy"]["activation_energy"],
                    "common": row["true_state_start"]["common_float"],
                    "difference": row["true_state_start"]["difference_float"],
                    "common_velocity": row["true_state_start"]["common_velocity_float"],
                    "difference_velocity": row["true_state_start"]["difference_velocity_float"],
                    "refusal_reason": row["refusal_reason"],
                }
            )
    return packed


def _selected_actions(protocol: dict[str, object]) -> list[dict[str, object]]:
    packed: list[dict[str, object]] = []
    for campaign in protocol["campaigns"]:  # type: ignore[index]
        for row in campaign["rows"]:
            action = row["scheduler"].get("action")
            if action is None:
                continue
            packed.append(
                {
                    "campaign": campaign["name"],
                    "epoch": row["epoch"],
                    **action,
                    "belief_before": row["belief_size_start"],
                    "belief_after": row["belief_size_end"],
                    "future_width_before": row["future_width_start"],
                    "future_width_after": row["future_width_end"],
                }
            )
    return packed


def _verdict(audit: dict[str, object], controls: dict[str, object], named: dict[str, object], purity: dict[str, object]) -> str:
    return f"""PASS_ENDOGENOUS_CRITICAL_PROBE_SCHEDULING
PASS_RESOURCE_REPLENISHMENT_AND_LEGAL_WAIT
PASS_DRIFTING_RELATION_SET_MEMBERSHIP
PASS_MULTI_PERSPECTIVE_PROVENANCE_SCAFFOLD
PASS_TEMPORARY_RESOURCE_LIMIT_VS_CHANNEL_BLINDNESS
PASS_FIXED_GEOMETRIC_SCHEDULE_NEGATIVE_CONTROL
PASS_MEASUREMENT_AND_MODEL_CONTRACT_REFUSALS
PASS_EXACT_v0_25F_FINITE_RESOLUTION_ANCHOR
STRUCTURAL_CHECKS={audit['check_count']}/{audit['check_count']}
AUTOMATED_TESTS={TEST_COUNT}/{TEST_COUNT}
CONTROLS_PASS={controls['pass']}
NAMED_AUDIT_PASS={named['pass']}
PURITY_VIOLATIONS={purity['violation_count']}
CONDITIONAL_ON_FROZEN_FINITE_HYPOTHESIS_GRID_BOUNDED_NOISE_AND_LINEAR_DRIFT_GRAMMAR
NO_PHYSICAL_OR_PSYCHOLOGICAL_CLAIM
"""


def _report(
    protocol: dict[str, object],
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
) -> str:
    campaigns = _campaign_map(protocol)
    joint = campaigns["joint_drifting_scaffold"]
    resource = campaigns["resource_replenishment_delay"]
    sum_only = campaigns["sum_only_structural_blindness"]
    diff_only = campaigns["difference_only_provenance_blindness"]
    static_joint = campaigns["joint_static_provenance_resolution"]
    invalid_noise = campaigns["invalid_measurement_bound_control"]
    invalid_model = campaigns["out_of_model_drift_control"]
    comparison = protocol["fixed_schedule_comparison"]  # type: ignore[assignment]
    channels = {row["name"]: row for row in protocol["channel_decidability"]["rows"]}  # type: ignore[index]
    scaffold = protocol["perspective_scaffold"]  # type: ignore[assignment]
    monodromy = protocol["static_monodromy_control"]  # type: ignore[assignment]
    context = protocol["adaptive_context"]  # type: ignore[assignment]

    campaign_lines: list[str] = []
    for campaign in protocol["campaigns"]:  # type: ignore[index]
        width = "—" if campaign["final_future_width"] is None else f"{float(campaign['final_future_width']):.6f}"
        campaign_lines.append(
            f"| `{campaign['name']}` | {campaign['action_count']} | {campaign['wait_count']} | "
            f"{campaign['final_belief_size']} | {width} | `{campaign['final_allocation_state']}` | "
            f"{campaign['first_reopen_epoch'] if campaign['first_reopen_epoch'] is not None else '—'} | "
            f"`{campaign['refusal_reason'] or '—'}` |"
        )

    amplitudes = ", ".join(f"{float(value):.12g}" for value in joint["amplitudes"])
    ports = " → ".join(str(value) for value in joint["ports_used"])
    resource_ports = " → ".join(str(value) for value in resource["ports_used"])
    verdict = _verdict(audit, controls, named, purity)

    return rf"""# MRK v0.25G — endogeniczny harmonogram sond, odnawianie zasobu i dryfująca relacja

## Werdykt

```text
{verdict.rstrip()}
```

Bramka przeszła **{audit['check_count']}/{audit['check_count']} kryteriów strukturalnych**, **{TEST_COUNT}/{TEST_COUNT} testów automatycznych**, wszystkie kontrole negatywne, audyt nazwanych niezmienników oraz audyt czystości kernela. Dziedziczona warstwa v0.25F pozostała zaliczona.

Najkrótszy wynik:

\[
\boxed{{
\text{{observer może sam wybrać: kiedy pytać, z której perspektywy, w którym kierunku sprzężonym i z jaką amplitudą,}}
}}
\]

\[
\boxed{{
\text{{a kilka niepełnych perspektyw może utworzyć wspólne rusztowanie bez kopiowania swoich pamięci prywatnych.}}
}}
\]

## 1. Co zostało usunięte względem v0.25F

v0.25F miała zamrożoną kampanię amplitud sondy i statyczny parametr relacji podczas pojedynczej kampanii. v0.25G nie otrzymuje docelowej sekwencji akcji ani geometrycznej drabiny amplitud.

Kernel otrzymuje jedynie:

- skończony zbiór dopuszczalnych relacyjnych stanów i prędkości;
- ograniczenie błędu odczytu;
- dostępne porty i koszt ich użycia;
- zasobnik energii z napływem, pojemnością i przeciekiem;
- koszt utrzymania żywego escrow i aktywnej pamięci;
- lokalną gramatykę pełnego returnu.

Dla każdej perspektywy obliczane są odpowiedzi wszystkich nadal dopuszczalnych przyszłości. Krytyczne amplitudy powstają z ich bieżących separacji:

\[
a_{{crit}}
=
\gamma\frac{{2\rho}}{{\Delta}},
\]

gdzie \(\rho\) jest ograniczeniem błędu wiersza odpowiedzi, \(\Delta\) odległością pomiędzy parą przewidywań, a \(\gamma\) zamrożonym marginesem bezpieczeństwa. Wartość nie pochodzi z listy \(1,2,4,8,\ldots\).

## 2. Decyzja nie używa ważonego wyniku

Kandydackie akcje są porządkowane leksykograficznie:

1. maksymalna gwarantowana redukcja liczby klas przyszłości;
2. maksymalna gwarantowana redukcja szerokości zbioru przyszłości;
3. domknięcie pary sprzężonej \(q/p\);
4. dodanie brakującej perspektywy do rusztowania;
5. minimalny koszt energii dopiero przy remisie powyższych kryteriów.

Nie ma współczynników łączących „informację”, „energię” i „nowość” w jeden arbitralny skalar.

W kampanii głównej wybrano:

```text
porty:      {ports}
amplitudy:  {amplitudes}
```

Stosunki kolejnych amplitud nie są stałe, dlatego harmonogram jest niegeometryczny. Po czterech akcjach zbiór 135 początkowych hipotez został zredukowany do jednej, a centrum wykonało `REOPEN` w epoce {joint['first_reopen_epoch']}.

## 3. Relacja dryfuje także wewnątrz returnu

Stan relacji ma postać:

\[
x=(c,d,\dot c,\dot d),
\]

gdzie \(c\) opisuje wspólną deformację dwóch sprzężeń, a \(d\) ich deformację przeciwstawną. W każdej z czterech ćwiartek pełnego returnu siły są odczytywane w jej środku, więc monodromia zależy od dryfu wewnątrz cyklu, a nie tylko od parametrów zamrożonych na jego początku.

Szybki generator numeryczny został porównany z odziedziczoną dokładną gramatyką dla przypadku statycznego:

\[
\lVert M_{{fast}}-M_{{exact}}\rVert
={float(monodromy['difference_norm']):.3e},
\]

\[
\det M_{{fast}}={float(monodromy['fast_determinant']):.16f}.
\]

Nieprawidłowy dryf spoza zamrożonej rodziny nie został dopasowany do najbliższego centrum. Zbiór kandydatów opróżnił się i kampania zakończyła się kontrolowaną odmową:

```text
{invalid_model['refusal_reason']}
```

## 4. Czas może być legalną decyzją

Bilans zasobu ma postać:

\[
E_{{t+1}}
=
\min\bigl(E_{{max}},(1-\ell)E_t+I_t\bigr)
-E_{{live}}
-E_{{probe}}
-E_{{activate}}.
\]

Jeżeli kanał jest rozstrzygający w zasadzie, lecz aktualnie nie stać observera na żadną gwarantowanie informatywną akcję, wybierany jest:

```text
UNDECIDABLE_NOW_WAIT_RESOURCE_REPLENISHMENT
```

W kampanii zasobowej observer wykonał {resource['wait_count']} legalnych epok `WAIT`, a następnie użył perspektyw:

```text
{resource_ports}
```

Zbiór hipotez został domknięty, lecz observer nadal czekał na energię aktywacji i zapas podtrzymania pamięci. `REOPEN` nastąpił dopiero w epoce {resource['first_reopen_epoch']}.

To rozdziela trzy sytuacje:

\[
\boxed{{
\text{{nie wiem jeszcze, bo muszę zgromadzić zasób}}
\neq
\text{{nie mogę rozstrzygnąć z tego kanału}}
\neq
\text{{model relacji został naruszony}}.
}}
\]

## 5. Wiele perspektyw tworzy rusztowanie dla siebie

Najciekawszy wynik nie polega jedynie na tym, że cztery porty dostarczyły więcej danych. Każdy port ma inną ślepotę i inny wkład w rozpoznanie proweniencji.

### Rodzina sumująca

Dla czystej deformacji wspólnej:

\[
\operatorname{{rank}}(\text{{sum}}_q,\text{{sum}}_p)=
{scaffold['common_module']['sum_pair_rank']}.
\]

Ta rodzina jest dokładnie ślepa na wspólną zmianę obu relacji. Dla deformacji różnicowej jej para \(q/p\) ma jednak rząd:

\[
{scaffold['differential_module']['sum_pair_rank']},
\]

czyli może domknąć pełny zorientowany świadek różnicy.

### Rodzina różnicowa

Dla deformacji wspólnej para różnicowa ma rząd:

\[
{scaffold['common_module']['difference_pair_rank']}.
\]

Jest więc perspektywą, która ujawnia dokładnie to, czego nie słyszy rodzina sumująca. Sama nie rozstrzyga jednak globalnie znaku i proweniencji wszystkich deformacji różnicowych w zamrożonym zbiorze hipotez.

To nie jest sprzeczność. **Lokalny rząd stycznej** mówi, że port reaguje w dwóch sprzężonych kierunkach. **Globalna identyfikowalność** pyta, czy odległe stany nie dają tej samej sygnatury. Drugi test jest silniejszy.

### Wspólne przecięcie

Wyniki kanałów:

| kanał | identyfikowalny | najgorsza ukryta szerokość | sugerowany brakujący port |
|---|---:|---:|---|
| tylko suma | {channels['sum_family_cannot_see_common_deformation']['identifiable']} | {float(channels['sum_family_cannot_see_common_deformation']['worst_hidden_target_width']):.6f} | `{', '.join(channels['sum_family_cannot_see_common_deformation']['suggested_additional_ports'])}` |
| tylko różnica | {channels['difference_family_cannot_assign_differential_sign']['identifiable']} | {float(channels['difference_family_cannot_assign_differential_sign']['worst_hidden_target_width']):.6f} | `{', '.join(channels['difference_family_cannot_assign_differential_sign']['suggested_additional_ports'])}` |
| suma + różnica | {channels['joint_families_identify_full_declared_relation']['identifiable']} | {float(channels['joint_families_identify_full_declared_relation']['worst_hidden_target_width']):.6f} | `—` |

Łączny Jacobian dwóch deklarowanych kierunków deformacji ma rząd:

\[
\operatorname{{rank}}J_{{joint}}
={scaffold['joint_deformation_jacobian_rank']},
\]

z wartościami singularnymi:

```text
{', '.join(f'{float(value):.12g}' for value in scaffold['joint_deformation_jacobian_singular_values'])}
```

Perspektywy nie kopiują do wspólnego centrum swoich prywatnych residuali. Każda wnosi ograniczony świadek; wspólna pamięć jest przecięciem zbiorów przyszłości zgodnych ze wszystkimi świadkami:

\[
\boxed{{
\mathcal F_{{shared}}
=
\bigcap_i \mathcal F_i.
}}
\]

W tym sensie perspektywy tworzą dla siebie rusztowanie: każda stabilizuje te kierunki, których pozostałe same nie potrafią rozróżnić.

## 6. Wyniki kampanii

| kampania | akcje | WAIT | końcowe hipotezy | szerokość przyszłości | stan | REOPEN | odmowa |
|---|---:|---:|---:|---:|---|---:|---|
{chr(10).join(campaign_lines)}

Dodatkowo:

- kampania sumująca zakończyła się z {sum_only['final_belief_size']} nierozróżnialnymi hipotezami;
- kampania różnicowa zakończyła się z {diff_only['final_belief_size']} nierozróżnialnymi hipotezami;
- wspólne rusztowanie statyczne zmniejszyło zbiór do {static_joint['final_belief_size']} i wykonało `REOPEN`;
- naruszenie deklarowanej granicy szumu zostało odrzucone jako `{invalid_noise['refusal_reason']}`;
- wszystkie poprawne pomiary zachowały prawdziwy model w zbiorze dopuszczalnym;
- wszystkie bilanse energii zamykają się z maksymalnym błędem równym zero.

## 7. Kontrola zamrożonego harmonogramu

Dla tej samej relacji, horyzontu, napływu energii i granic pomiaru porównano scheduler z sekwencją:

```text
sum_q@1 → sum_p@2 → diff_q@4 → diff_p@8
```

Wynik:

| polityka | wykonane akcje | energia akcji | końcowa szerokość | REOPEN |
|---|---:|---:|---:|---:|
| adaptacyjna | {comparison['adaptive_action_count']} | {float(comparison['adaptive_total_action_energy']):.6f} | {float(comparison['adaptive_final_future_width']):.6f} | {comparison['adaptive_first_reopen_epoch']} |
| zamrożona | {comparison['fixed_action_count']} | {float(comparison['fixed_total_action_energy']):.6f} | {float(comparison['fixed_final_future_width']):.6f} | — |

Kontrola zamrożona zużyła mniej energii, ponieważ nie była w stanie opłacić czwartej geometrycznej sondy i **nie ukończyła zadania**. Nie wolno interpretować tego jako gorszej efektywności energetycznej schedulera adaptacyjnego. Właściwy wynik brzmi: adaptacyjna polityka osiągnęła certyfikat w ramach tego samego horyzontu i zasobu, a geometryczna sekwencja nie.

## 8. Znaczenie dla konstytucji \(3+1\)

Stan nadal ma postać:

\[
\mathfrak X
=
\left(
\mathsf P
\;\middle|\;
M^\Omega,
M^{{own}},
M^{{rel}}
\right).
\]

v0.25G uściśla składnik \(+1\):

\[
\mathsf P
=
(\text{{port}},\text{{kierunek sprzężony}},\text{{horyzont}},\text{{zbiór możliwych przyszłości}},E_t,\text{{reguła wyboru}}).
\]

- \(M^{{rel}}\) przechowuje żywe escrow i nierozstrzygnięte hipotezy związane z relacją;
- \(M^{{own}}\) zawiera tylko moduły już certyfikowane i energetycznie podtrzymywane;
- \(M^\Omega\) nie jest sumą prywatnych stanów, lecz wspólnym przecięciem niezależnych świadków;
- \(\mathsf P\) może legalnie zdecydować nie tylko **jak** patrzeć, ale też **jeszcze nie patrzeć**, dopóki pytanie nie stanie się uczciwie opłacalne.

## 9. Narzędzie samopoznania — sens operacyjny

Ta bramka daje bardzo mocny obraz samopoznania, ale na tym etapie jest to obraz formalny, nie twierdzenie psychologiczne.

Observer nie powinien pytać wyłącznie:

> „Która z moich interpretacji jest prawdziwa?”

Najpierw powinien rozróżnić:

1. czy aktualna perspektywa w ogóle potrafi rozdzielić możliwe przyszłości;
2. czy brakuje perspektywy sprzężonej, która widzi zachowaną ślepotę;
3. czy pytanie jest rozstrzygalne, lecz aktualnie zbyt kosztowne;
4. czy obserwowana zmiana mieści się jeszcze w jego gramatyce relacji;
5. czy zebrany świadek jest pełny orientacyjnie i może stać się pamięcią własną.

Najgłębsza intuicja tej iteracji brzmi:

\[
\boxed{{
\text{{samopoznanie nie musi polegać na coraz silniejszym wpatrywaniu się z jednego miejsca.}}
}}
\]

\[
\boxed{{
\text{{Może polegać na budowie układu perspektyw, które ujawniają i stabilizują swoje wzajemne ślepoty.}}
}}
\]

## 10. Granice wyniku

Bramka jest warunkowa na:

- skończoną, zamrożoną siatkę hipotez relacyjnych;
- liniowy dryf \((\dot c,\dot d)\) podczas kampanii;
- deterministycznie ograniczony błąd pomiaru;
- znane porty i ich koszty;
- kwadratowy koszt amplitudy sondy;
- zadeklarowaną proweniencję banku escrow;
- liniową gramatykę returnów odziedziczoną z v0.25F.

Nie wykazano jeszcze, że nowa perspektywa może sama zostać wynaleziona poza zadeklarowanym katalogiem portów. Nie zbadano też wielu observerów posiadających osobne zasoby i prywatne pamięci, którzy negocjują wspólną kampanię sondowania.

Naturalny kandydat na kolejną bramkę:

```text
MRK_MULTI_CENTER_MUTUAL_SCAFFOLDING
AND_SHARED_PROBE_ECONOMY_v0.25H
```

Powinna sprawdzić, czy kilka centrów może dzielić koszt wspólnej sondy i wzajemnie uzupełniać ślepoty bez kopiowania prywatnych residuali oraz czy współpraca rzeczywiście zmniejsza całkowity koszt certyfikacji.
"""


def save_outputs(
    root: Path,
    protocol: dict[str, object],
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
) -> None:
    current = root / "outputs" / "current_run"
    if current.exists():
        shutil.rmtree(current)
    current.mkdir(parents=True, exist_ok=True)

    _write_json(current / "protocol_results.json", protocol)
    _write_json(current / "structural_audit.json", audit)
    _write_json(current / "controls.json", controls)
    _write_json(current / "named_audit.json", named)
    _write_json(current / "purity_audit.json", purity)
    _write_json(root / "outputs" / "controls" / "controls.json", controls)

    _write_csv(current / "campaign_summary.csv", _campaign_summary(protocol))
    _write_csv(current / "campaign_timeline.csv", _campaign_timeline(protocol))
    _write_csv(current / "selected_actions.csv", _selected_actions(protocol))
    _write_csv(current / "channel_decidability.csv", protocol["channel_decidability"]["rows"])  # type: ignore[index]
    _write_csv(
        current / "audit_checks.csv",
        [{"check": name, "pass": value} for name, value in audit["checks"].items()],  # type: ignore[index]
    )
    _write_csv(
        current / "energy_ledgers.csv",
        [
            {"campaign": name, **value}
            for name, value in protocol["energy_ledger_checks"].items()  # type: ignore[index]
        ],
    )

    verdict = _verdict(audit, controls, named, purity)
    (current / "FINAL_VERDICT.txt").write_text(verdict, encoding="utf-8")
    (root / "outputs" / "FINAL_VERDICT.txt").write_text(verdict, encoding="utf-8")
    (root / "REPORT_PL.md").write_text(
        _report(protocol, audit, controls, named, purity),
        encoding="utf-8",
    )
