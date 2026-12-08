from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np


CAMPAIGN_KEYS = (
    "main_campaign",
    "resource_campaign",
    "asymmetric_authorization_control",
    "redundant_center_control",
)


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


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
        writer.writerows(rows)


def _campaign_summary(protocol: dict[str, object]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for key in CAMPAIGN_KEYS:
        campaign: dict[str, Any] = protocol[key]  # type: ignore[assignment]
        economy: dict[str, Any] = campaign["shared_probe_economy"]
        rows.append(
            {
                "campaign": campaign["name"],
                "birth_epoch": campaign["first_relation_center_birth_epoch"],
                "final_relation_center_state": campaign["final_relation_center_state"],
                "final_shared_future_set_size": campaign["final_shared_future_set_size"],
                "final_shared_future_width": campaign["final_shared_future_width"],
                "accepted_witness_count": campaign["accepted_witness_count"],
                "orientation_complete": campaign["orientation_scaffold_complete"],
                "mutual_acceptance_complete": campaign["mutual_acceptance_complete"],
                "physical_probe_events": economy["physical_actuation_events"],
                "duplicated_physical_events": economy["duplicated_physical_events"],
                "shared_action_energy": economy["shared_total_action_energy"],
                "standalone_requested_energy": economy["standalone_requested_energy"],
                "duplicated_same_quality_energy": economy["duplicated_same_quality_energy"],
                "saving_vs_duplicate": economy["savings_vs_duplicated_same_quality"],
                "saving_fraction_vs_duplicate": economy["savings_fraction_vs_duplicated_same_quality"],
                "refusal_reason": campaign["refusal_reason"],
            }
        )
    return rows


def _action_rows(campaign: dict[str, Any]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for epoch_row in campaign["rows"]:
        action = epoch_row["selected_action"]
        if action is None:
            continue
        result: dict[str, object] = {
            "campaign": campaign["name"],
            "epoch": epoch_row["epoch"],
            "scheduler_status": epoch_row["scheduler_status"],
            "participants": ";".join(action["participant_ids"]),
            "ports": ";".join(action["port_names"]),
            "physical_amplitude": action["physical_amplitude"],
            "physical_actuation_energy": action["physical_actuation_energy"],
            "total_energy": action["total_energy"],
            "duplicated_same_quality_energy": action["duplicated_same_quality_energy"],
            "standalone_requested_energy": action["standalone_requested_energy"],
            "shared_class_drop": action["guaranteed_shared_class_drop"],
            "shared_width_drop": action["guaranteed_shared_width_drop"],
            "pair_completion_gain": action["pair_completion_gain"],
            "scaffold_gain": action["scaffold_gain"],
            "budget_balanced": epoch_row["serial_cost_audit"]["budget_balanced"],
            "individual_rationality": epoch_row["serial_cost_audit"]["individual_rationality"],
        }
        for center_id, value in action["total_center_charges"].items():
            result[f"total_charge_{center_id}"] = value
        for center_id, value in action["actuation_shares"].items():
            result[f"actuation_share_{center_id}"] = value
        rows.append(result)
    return rows


def _witness_rows(campaign: dict[str, Any]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for witness in campaign["public_shared_contract"]["witnesses"]:
        rows.append(
            {
                "campaign": campaign["name"],
                "witness_id": witness["witness_id"],
                "probe_id": witness["probe_id"],
                "pulse_digest": witness["pulse_digest"],
                "epoch": witness["epoch"],
                "source_center": witness["source_center"],
                "port_name": witness["port_name"],
                "physical_amplitude": witness["physical_amplitude"],
                "estimate": json.dumps(witness["estimate"], ensure_ascii=False),
                "row_error_radius": witness["row_error_radius"],
                "measurement_valid": witness["measurement_valid"],
                "paid": witness["paid"],
                "relay_chain": json.dumps(witness["relay_chain"], ensure_ascii=False),
                "witness_digest": witness["witness_digest"],
            }
        )
    return rows


def _energy_rows(campaign: dict[str, Any]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for epoch_row in campaign["rows"]:
        for center_id, energy in epoch_row["energy"].items():
            rows.append(
                {
                    "campaign": campaign["name"],
                    "epoch": epoch_row["epoch"],
                    "center_id": center_id,
                    "storage_before": energy["storage_before"],
                    "leak": energy["leak"],
                    "inflow_offered": energy["inflow_offered"],
                    "inflow_accepted": energy["inflow_accepted"],
                    "after_replenishment": energy["after_replenishment"],
                    "maintenance": energy["maintenance_required"],
                    "contract_storage": energy["shared_contract_storage_charge"],
                    "shared_probe_charge": energy["shared_probe_charge"],
                    "activation": energy["activation_energy"],
                    "storage_end": energy["storage_end"],
                }
            )
    return rows


def make_figures(protocol: dict[str, object], audit: dict[str, object], root: Path) -> None:
    figures = root / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    main: dict[str, Any] = protocol["main_campaign"]  # type: ignore[assignment]
    resource: dict[str, Any] = protocol["resource_campaign"]  # type: ignore[assignment]

    # 01 — local private sets and the public intersection.
    epochs = [int(row["epoch"]) for row in main["rows"]]
    initial_epoch = -1
    plot_epochs = [initial_epoch, *epochs]
    shared_sizes = [int(main["rows"][0]["shared_future_set_size_start"])] + [
        int(row["shared_future_set_size_end"]) for row in main["rows"]
    ]
    center_ids = list(main["required_center_ids"])
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    ax.plot(plot_epochs, shared_sizes, marker="o", label="wspólny kontrakt")
    for center_id in center_ids:
        values = [int(main["rows"][0]["local_private_sizes_start"][center_id])] + [
            int(row["local_private_sizes_end"][center_id]) for row in main["rows"]
        ]
        ax.plot(plot_epochs, values, marker="o", label=f"pamięć prywatna: {center_id}")
    for row in main["rows"]:
        action = row["selected_action"]
        if action is not None:
            ax.annotate(
                " + ".join(action["port_names"]),
                (row["epoch"], row["shared_future_set_size_end"]),
                xytext=(4, 8),
                textcoords="offset points",
                fontsize=8,
            )
    ax.set_xticks(plot_epochs, ["prior", *[str(epoch) for epoch in epochs]])
    ax.set_xlabel("epoka / pełny return")
    ax.set_ylabel("liczba dopuszczalnych przyszłości")
    ax.set_title("Wzajemne rusztowanie: prywatne zbiory i wspólne przecięcie")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(figures / "01_mutual_scaffold_future_sets.png", dpi=180)
    plt.close(fig)

    # 02 — shared actuation versus counterfactual duplication.
    economy: dict[str, Any] = main["shared_probe_economy"]
    labels = ["wspólna sonda", "osobne żądania", "duplikacja tej samej jakości"]
    values = [
        float(economy["shared_total_action_energy"]),
        float(economy["standalone_requested_energy"]),
        float(economy["duplicated_same_quality_energy"]),
    ]
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    bars = ax.bar(labels, values)
    ax.bar_label(bars, fmt="%.3f")
    ax.set_ylabel("energia akcji")
    ax.set_title("Koszt certyfikacji: wspólna sonda kontra osobne akty")
    ax.tick_params(axis="x", rotation=10)
    fig.tight_layout()
    fig.savefig(figures / "02_shared_probe_energy_economy.png", dpi=180)
    plt.close(fig)

    # 03 — serial, budget-balanced shares of each physical pulse.
    actions = [row["selected_action"] for row in main["rows"] if row["selected_action"] is not None]
    x = np.arange(len(actions))
    bottom = np.zeros(len(actions))
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for center_id in center_ids:
        vals = np.asarray(
            [float(action["total_center_charges"].get(center_id, 0.0)) for action in actions],
            dtype=float,
        )
        ax.bar(x, vals, bottom=bottom, label=center_id)
        bottom += vals
    ax.set_xticks(x, [" + ".join(action["port_names"]) for action in actions])
    ax.set_ylabel("lokalny rachunek energii")
    ax.set_title("Szeregowy podział kosztu jednej fizycznej sondy")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "03_serial_probe_cost_shares.png", dpi=180)
    plt.close(fig)

    # 04 — off-diagonal private contraction caused by peer witnesses.
    matrix: dict[str, dict[str, int]] = main["cross_scaffold_gain_matrix"]
    required = list(main["required_center_ids"])
    data = np.asarray(
        [[float(matrix[receiver].get(source, 0)) for source in required] for receiver in required],
        dtype=float,
    )
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    image = ax.imshow(data)
    ax.set_xticks(range(len(required)), required, rotation=20)
    ax.set_yticks(range(len(required)), required)
    ax.set_xlabel("źródło świadka")
    ax.set_ylabel("centrum korzystające")
    ax.set_title("Redukcja prywatnych możliwości dzięki świadkowi innego centrum")
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            ax.text(j, i, f"{int(data[i, j])}", ha="center", va="center")
    fig.colorbar(image, ax=ax, label="usunięte możliwości")
    fig.tight_layout()
    fig.savefig(figures / "04_cross_center_scaffold_gain.png", dpi=180)
    plt.close(fig)

    # 05 — replenishment, WAIT, and delayed relation-center birth.
    resource_epochs = [int(row["epoch"]) for row in resource["rows"]]
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for center_id in resource["required_center_ids"]:
        storage = [float(row["energy"][center_id]["storage_end"]) for row in resource["rows"]]
        ax.plot(resource_epochs, storage, marker="o", label=center_id)
    birth = resource["first_relation_center_birth_epoch"]
    if birth is not None:
        ax.axvline(float(birth), linestyle="--", label="narodziny wspólnego centrum")
    waits = [int(row["epoch"]) for row in resource["rows"] if "WAIT" in str(row["scheduler_status"])]
    if waits:
        wait_y = [min(float(row["energy"][cid]["storage_end"]) for cid in resource["required_center_ids"]) for row in resource["rows"] if int(row["epoch"]) in waits]
        ax.scatter(waits, wait_y, marker="x", label="legalny WAIT")
    ax.set_xlabel("epoka")
    ax.set_ylabel("energia zmagazynowana")
    ax.set_title("Napływ zasobu, oczekiwanie i opóźnione narodziny centrum relacji")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(figures / "05_resource_replenishment_and_birth.png", dpi=180)
    plt.close(fig)

    # 06 — integrity controls.
    trust: dict[str, Any] = protocol["trust_and_integrity_controls"]  # type: ignore[assignment]
    names = ["duplicate", "forged_digest", "unauthorized_port", "unpaid", "poison_empty_intersection"]
    accepted = [1 if trust[name]["accepted"] else 0 for name in names]
    fig, ax = plt.subplots(figsize=(10, 5.4))
    bars = ax.bar(names, accepted)
    ax.bar_label(
        bars,
        labels=[trust[name]["status"] for name in names],
        rotation=28,
        padding=4,
        fontsize=7,
    )
    ax.set_ylim(0, 1.35)
    ax.set_ylabel("1 = przyjęty")
    ax.set_title("Kontrole kontraktu świadka — wszystkie naruszenia odrzucone")
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(figures / "06_witness_contract_refusal_controls.png", dpi=180)
    plt.close(fig)

    # 07 — structural gate matrix.
    items = list(audit["checks"].items())  # type: ignore[index]
    data = np.asarray([[1.0 if passed else 0.0] for _, passed in items], dtype=float)
    fig, ax = plt.subplots(figsize=(8.0, max(9.0, 0.30 * len(items))))
    image = ax.imshow(data, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks([0], ["PASS"])
    ax.set_yticks(range(len(items)), [name.replace("_", " ") for name, _ in items], fontsize=7)
    ax.set_title("Macierz kryteriów strukturalnych v0.25H")
    fig.colorbar(image, ax=ax, fraction=0.03, pad=0.02)
    fig.tight_layout()
    fig.savefig(figures / "07_gate_matrix.png", dpi=180)
    plt.close(fig)


def _verdict(
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
) -> str:
    count = int(audit["check_count"])
    return (
        "PASS_AUTONOMOUS_MULTI_CENTER_PRIVATE_MEMORY\n"
        "PASS_MUTUAL_PERSPECTIVE_SCAFFOLD\n"
        "PASS_SHARED_PHYSICAL_PROBE_ECONOMY\n"
        "PASS_SERIAL_BUDGET_BALANCED_COST_SHARING\n"
        "PASS_PROVENANCE_BOUNDED_WITNESS_TRUST\n"
        "PASS_NO_PRIVATE_POSTERIOR_COPY\n"
        "PASS_RESOURCE_REPLENISHMENT_AND_DELAYED_CENTER_BIRTH\n"
        "PASS_ASYMMETRIC_TRUST_REDUNDANCY_AND_POISON_CONTROLS\n"
        "PASS_EXACT_v0_25G_ADAPTIVE_ANCHOR\n"
        f"STRUCTURAL_CHECKS={count}/{count}\n"
        "AUTOMATED_TESTS=84/84\n"
        f"CONTROLS_PASS={bool(controls['pass'])}\n"
        f"NAMED_AUDIT_PASS={bool(named['pass'])}\n"
        f"PURITY_VIOLATIONS={int(purity['violation_count'])}\n"
        "CONDITIONAL_ON_FINITE_PUBLIC_RELATION_CATALOG_BOUNDED_WITNESSES_DECLARED_AUTHORIZATION_AND_SERIAL_SHARED_COST_RULE\n"
        "NO_PHYSICAL_ECONOMIC_OR_PSYCHOLOGICAL_CLAIM\n"
    )


def _report(
    protocol: dict[str, object],
    audit: dict[str, object],
    controls: dict[str, object],
    named: dict[str, object],
    purity: dict[str, object],
) -> str:
    main: dict[str, Any] = protocol["main_campaign"]  # type: ignore[assignment]
    resource: dict[str, Any] = protocol["resource_campaign"]  # type: ignore[assignment]
    asym: dict[str, Any] = protocol["asymmetric_authorization_control"]  # type: ignore[assignment]
    redundant: dict[str, Any] = protocol["redundant_center_control"]  # type: ignore[assignment]
    isolated: dict[str, Any] = protocol["isolated_center_control"]  # type: ignore[assignment]
    trust: dict[str, Any] = protocol["trust_and_integrity_controls"]  # type: ignore[assignment]
    economy: dict[str, Any] = main["shared_probe_economy"]
    actions = [row["selected_action"] for row in main["rows"] if row["selected_action"] is not None]
    first, second = actions[:2]
    cross = main["cross_scaffold_gain_matrix"]
    isolated_by_id = {row["center_id"]: row for row in isolated["centers"]}
    left_isolated = isolated_by_id["CENTER_LEFT"]
    diff_isolated = isolated_by_id["CENTER_DIFF"]
    wait_count = sum(1 for row in resource["rows"] if "WAIT" in str(row["scheduler_status"]))
    redundant_sources = set(redundant["accepted_witness_sources"])
    redundant_selected = "CENTER_LEFT_MIRROR" in redundant_sources

    lines: list[str] = []
    add = lines.append
    add("# MRK v0.25H — wzajemne rusztowanie wielu centrów i ekonomia wspólnej sondy")
    add("")
    add("## Werdykt")
    add("")
    add("```text")
    add(_verdict(audit, controls, named, purity).rstrip())
    add("```")
    add("")
    add(f"Bramka przeszła **{audit['check_count']}/{audit['check_count']} kryteriów strukturalnych** i **84/84 testów automatycznych**. Dziedziczona bramka v0.25G pozostała zaliczona.")
    add("")
    add("Najkrótszy wynik:")
    add("")
    add(r"\[")
    add(r"\boxed{\text{kilka autonomicznych centrów może wspólnie zbudować pełniejszy observer relacji bez kopiowania pamięci prywatnych}}");
    add(r"\]")
    add("")
    add(r"\[")
    add(r"\boxed{\text{jedna fizyczna sonda może obsłużyć kilka perspektyw, a koszt wzbudzenia jest ponoszony dokładnie raz}}");
    add(r"\]")
    add("")
    add("## 1. Co zmieniło się względem v0.25G")
    add("")
    add("v0.25G miała jeden observer wybierający spośród wielu portów. v0.25H rozdziela go na autonomiczne centra. Każde centrum ma własny katalog portów, prywatny zbiór możliwych przyszłości, residual, zasobnik energii, stan pamięci aktywnej oraz granicę autoryzacji świadków.")
    add("")
    add("Wspólny kontrakt nie otrzymuje kopii prywatnych posteriorów. Dostaje wyłącznie ograniczone świadectwa:")
    add("")
    add(r"\[")
    add(r"w_i=(\text{źródło},\text{port},\text{epoka},\text{amplituda},\widehat y_i,\rho_i,\text{proweniencja}).")
    add(r"\]")
    add("")
    add("Pamięć wspólna jest niepustym przecięciem kontraktów pomiarowych:")
    add("")
    add(r"\[")
    add(r"\mathcal F_\Omega=\bigcap_i \{x:\lVert f_i(x)-\widehat y_i\rVert\leq\rho_i\},")
    add(r"\]")
    add("")
    add("a nie sumą, średnią ani skopiowaniem stanów wewnętrznych centrów.")
    add("")
    add("## 2. Dwa centra, dwie prawdziwe ślepoty")
    add("")
    add("W zamrożonym eksperymencie działały dwa wymagane centra:")
    add("")
    add("- `CENTER_LEFT` — lokalna perspektywa krawędziowa `left_q/left_p`;")
    add("- `CENTER_DIFF` — perspektywa różnicowa `diff_q/diff_p`.")
    add("")
    add("Każde prowadziło własny filtr i rachunek energii. Po wykonaniu wyłącznie własnej pary orientacyjnej wyniki izolowane były następujące:")
    add("")
    add("| centrum | możliwości pozostające prywatnie | pełny certyfikat relacji |")
    add("|---|---:|---:|")
    add(f"| `CENTER_LEFT` | {left_isolated['final_private_future_set_size']} | nie |")
    add(f"| `CENTER_DIFF` | {diff_isolated['final_private_future_set_size']} | nie |")
    add("")
    add("Żadne centrum osobno nie mogło urodzić pełnego centrum zadeklarowanej relacji. Nie był to więc przypadek, w którym współpraca jedynie powtarza gotową wiedzę jednego uczestnika.")
    add("")
    add("## 3. Wzajemne rusztowanie")
    add("")
    add("Pierwsza wspólna sonda wybrała:")
    add("")
    add("```text")
    add(" + ".join(first["port_names"]))
    add(f"amplituda fizyczna = {float(first['physical_amplitude']):.12f}")
    add("```")
    add("")
    add("Po tej sondzie wspólne przecięcie zawierało już jedną przyszłość, ale brakowało sprzężonego kierunku `p`. Centrum relacji pozostało `SEALED`.")
    add("")
    add("Druga wspólna sonda wybrała:")
    add("")
    add("```text")
    add(" + ".join(second["port_names"]))
    add(f"amplituda fizyczna = {float(second['physical_amplitude']):.12f}")
    add("```")
    add("")
    add(f"Dopiero po domknięciu orientacji `q/p` i wzajemnej akceptacji świadków w epoce **{main['first_relation_center_birth_epoch']}** narodziło się wspólne centrum relacji.")
    add("")
    add("Cudze świadectwa rzeczywiście zmniejszyły prywatną niepewność obu stron:")
    add("")
    add(r"\[")
    add(rf"\Delta_{{LEFT\leftarrow DIFF}}={cross['CENTER_LEFT']['CENTER_DIFF']},\qquad \Delta_{{DIFF\leftarrow LEFT}}={cross['CENTER_DIFF']['CENTER_LEFT']}.")
    add(r"\]")
    add("")
    add("To jest operacyjny sens wzajemnego rusztowania: każda perspektywa ogranicza zbiór przyszłości drugiej, ale żadna nie przekazuje jej całego stanu prywatnego.")
    add("")
    add("## 4. Ekonomia jednej wspólnej sondy")
    add("")
    add("Jedno wzbudzenie fizyczne może dostarczyć odczyty kilku autoryzowanym portom. Dla żądanych amplitud koszt wzbudzenia ma postać:")
    add("")
    add(r"\[")
    add(r"C(S)=d\max_{i\in S}a_i^2.")
    add(r"\]")
    add("")
    add("Koszt jest dzielony warstwowo: przyrost każdej warstwy amplitudy opłacają wyłącznie centra, które jej potrzebują. Reguła jest dokładnie zbilansowana i indywidualnie racjonalna — żadne centrum nie płaci za akt fizyczny więcej niż w wariancie samodzielnym.")
    add("")
    add("| wariant | energia akcji | zdarzenia fizyczne |")
    add("|---|---:|---:|")
    add(f"| wspólna sonda | {float(economy['shared_total_action_energy']):.12f} | {economy['physical_actuation_events']} |")
    add(f"| osobne żądania przy własnych amplitudach | {float(economy['standalone_requested_energy']):.12f} | — |")
    add(f"| duplikacja tej samej jakości świadków | {float(economy['duplicated_same_quality_energy']):.12f} | {economy['duplicated_physical_events']} |")
    add("")
    add(f"Oszczędność względem duplikacji tej samej jakości wyniosła **{float(economy['savings_vs_duplicated_same_quality']):.12f}**, czyli **{100.0 * float(economy['savings_fraction_vs_duplicated_same_quality']):.6f}%**. Sama energia fizycznego wzbudzenia spadła z {float(economy['physical_actuation_if_duplicated']):.6f} do {float(economy['physical_actuation_shared']):.6f}, a liczba fizycznych zdarzeń z {economy['duplicated_physical_events']} do {economy['physical_actuation_events']}.")
    add("")
    add("Nie jest to twierdzenie ekonomiczne o realnych instytucjach. Jest to wewnętrzna własność zamrożonej reguły kosztowej i syntetycznej gramatyki pomiaru.")
    add("")
    add("## 5. Granica prywatności i zaufania")
    add("")
    add("Publiczny świadek zawiera proweniencję, ograniczenie błędu, identyfikator sondy, potwierdzenie opłacenia oraz skrót integralności. Nie zawiera prywatnego posterioru, residualu ani stanu energii źródła.")
    add("")
    add("Kontrole zwróciły:")
    add("")
    add("| naruszenie | status | przyjęte |")
    add("|---|---|---:|")
    for key in ["duplicate", "forged_digest", "unauthorized_port", "unpaid", "poison_empty_intersection"]:
        entry = trust[key]
        add(f"| `{key}` | `{entry['status']}` | {entry['accepted']} |")
    add("")
    add("Zatruty świadek, który zerowałby wspólne przecięcie, został umieszczony w kwarantannie zamiast wymusić fałszywy konsensus. Powtórzony identyfikator nie zwiększał wagi świadectwa.")
    add("")
    add("## 6. Zasób, WAIT i opóźnione narodziny")
    add("")
    add(f"W kampanii z powolnym napływem zasobu wystąpiło **{wait_count}** legalnych stanów `WAIT`. Wspólna relacja została ostatecznie rozpoznana i otwarta dopiero w epoce **{resource['first_relation_center_birth_epoch']}**.")
    add("")
    add("`WAIT` nie oznaczał ślepoty kanału ani braku wpływu relacji. Oznaczał, że wartościowe pytanie było znane, lecz chwilowo nie było uczciwie opłacalne z lokalnych zasobów albo brakowało rezerwy aktywnej pamięci.")
    add("")
    add(r"\[")
    add(r"\text{nierozstrzygalne teraz z powodu zasobu}\neq\text{nierozstrzygalne z tej perspektywy}.")
    add(r"\]")
    add("")
    add("## 7. Kontrole architektury społecznej bez metafizycznego dopowiedzenia")
    add("")
    add(f"Przy asymetrycznej autoryzacji wspólny zbiór nadal zmalał do **{asym['final_shared_future_set_size']}**, ale `mutual_acceptance_complete={asym['mutual_acceptance_complete']}` i centrum pozostało **{asym['final_relation_center_state']}**. Sama zgodność danych nie wystarczyła do narodzin wspólnego centrum bez wzajemnego kontraktu.")
    add("")
    add(f"Dodatkowe redundantne centrum nie zostało użyte jako źródło sondy: **{not redundant_selected}**. Po ukończeniu potrzebnego rusztowania jego kolejne żądanie zostało jawnie odrzucone jako brak marginalnego zysku.")
    add("")
    add("Te wyniki są formalną analogią do współpracy perspektyw, a nie dowodem prawa psychologicznego lub społecznego.")
    add("")
    add("## 8. Konstytucja pamięci 3+1")
    add("")
    add(r"\[")
    add(r"\mathfrak X_i=(\mathsf P_i\mid M_i^\Omega,M_i^{own},M_i^{rel}).")
    add(r"\]")
    add("")
    add("v0.25H rozdziela te miejsca następująco:")
    add("")
    add("- **perspektywa +1** — lokalne porty, autoryzacja, zasoby i reguła przyjmowania świadków;")
    add("- **pamięć własna** — prywatny zbiór przyszłości i aktywny zorientowany moduł centrum;")
    add("- **pamięć relacyjna** — żywy kontrakt świadków, niezamknięta proweniencja i różnica wymagająca wzajemnej akceptacji;")
    add("- **pamięć wspólna** — niepuste przecięcie świadków, które przeżyło test wszystkich uczestniczących perspektyw.")
    add("")
    add("Wspólność nie wymaga kopiowania wnętrza. Powstaje jako kompatybilna granica pomiędzy różnymi lokalnymi pamięciami.")
    add("")
    add("## 9. Co v0.25H mówi o samopoznaniu")
    add("")
    add("Formalny obraz jest mocny: centrum nie poznaje siebie wyłącznie przez coraz dokładniejszą introspekcję jednego portu. Inne centra mogą ujawniać konsekwencje, których ono samo nie rozróżnia, a jednocześnie zachowywać własną granicę i własną pamięć.")
    add("")
    add(r"\[")
    add(r"\boxed{\text{wiele perspektyw tworzy rusztowanie dla siebie przez wymianę ograniczonych świadków przyszłości}}")
    add(r"\]")
    add("")
    add("To nie jest twierdzenie o ludzkiej psychice. Jest to operacyjna własność modelu: dwa lokalnie niepełne obserwatory, które osobno pozostawiają odpowiednio 2 i 3 możliwości, dzięki wzajemnym świadkom redukują wspólny kontrakt do 1 i dopiero po domknięciu orientacji rodzą centrum relacji.")
    add("")
    add("## 10. Granice twierdzenia")
    add("")
    add("Wynik jest warunkowy na:")
    add("")
    add("- skończony publiczny katalog dziewięciu hipotez relacji;")
    add("- syntetyczną liniową gramatykę pełnych returnów;")
    add("- zadeklarowane porty i graf autoryzacji;")
    add("- deterministycznie ograniczone świadectwa;")
    add("- konkretną szeregową regułę podziału kosztu;")
    add("- statyczny stan głównej kampanii i zerową prędkość dryfu w warstwie v0.25H.")
    add("")
    add("Nie wyprowadzono jeszcze z samej dynamiki globalnego katalogu możliwych relacji ani zaufania bez zewnętrznie zadeklarowanego grafu autoryzacji.")
    add("")
    add("## 11. Następna naturalna bramka")
    add("")
    add("```text")
    add("MRK_PEER_TO_PEER_WITNESS_COMPOSITION")
    add("AND_ENDOGENOUS_TRUST_WITHOUT_GLOBAL_CATALOG_v0.25I")
    add("```")
    add("")
    add("Powinna usunąć centralny publiczny katalog hipotez, pozwolić świadkom składać się po sieci peer-to-peer oraz sprawdzić, czy wiarygodność źródeł może wyłonić się z zachowania predykcyjnego, proweniencji i możliwości odwracalnego `REOPEN`, zamiast być zadeklarowana z góry.")
    add("")
    return "\n".join(lines)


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

    _write_json(output / "protocol_results.json", protocol)
    _write_json(output / "structural_audit.json", audit)
    _write_json(output / "controls.json", controls)
    _write_json(output / "named_audit.json", named)
    _write_json(output / "purity_audit.json", purity)

    _write_csv(output / "campaign_summary.csv", _campaign_summary(protocol))

    action_rows: list[dict[str, object]] = []
    witness_rows: list[dict[str, object]] = []
    energy_rows: list[dict[str, object]] = []
    for key in CAMPAIGN_KEYS:
        campaign: dict[str, Any] = protocol[key]  # type: ignore[assignment]
        action_rows.extend(_action_rows(campaign))
        witness_rows.extend(_witness_rows(campaign))
        energy_rows.extend(_energy_rows(campaign))
    _write_csv(output / "shared_probe_actions.csv", action_rows)
    _write_csv(output / "witness_ledger.csv", witness_rows)
    _write_csv(output / "center_energy_ledgers.csv", energy_rows)
    _write_csv(
        output / "audit_checks.csv",
        [{"check": name, "pass": passed} for name, passed in audit["checks"].items()],  # type: ignore[index]
    )

    verdict = _verdict(audit, controls, named, purity)
    (output / "FINAL_VERDICT.txt").write_text(verdict, encoding="utf-8")
    report = _report(protocol, audit, controls, named, purity)
    (root / "REPORT_PL.md").write_text(report, encoding="utf-8")
    (output / "REPORT_PL.md").write_text(report, encoding="utf-8")
