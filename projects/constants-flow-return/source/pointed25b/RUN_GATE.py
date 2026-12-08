from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np

from audit.control_suite import run_controls
from audit.named_invariants import audit_protocol
from audit.purity import audit_core_purity
from mrk_core.experiment import run_protocol
from mrk_core.scale import enumerate_two_slot_laws


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "current_run"
CONTROL_OUT = ROOT / "outputs" / "controls"
FIG = ROOT / "figures"



def verify_protocol_seal() -> tuple[bool, str, str]:
    protocol_path = ROOT / "config" / "frozen_protocol.json"
    seal_path = ROOT / "config" / "frozen_protocol.json.sha256"
    expected = seal_path.read_text(encoding="utf-8").split()[0]
    actual = hashlib.sha256(protocol_path.read_bytes()).hexdigest()
    return actual == expected, expected, actual

def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    columns: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for key in row:
            if key not in seen:
                columns.append(key)
                seen.add(key)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            encoded = {
                key: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict, tuple)) else value
                for key, value in row.items()
            }
            writer.writerow(encoded)


def make_figures(protocol: dict[str, Any], audit: dict[str, Any]) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    rows = audit["resolution_rows"]
    levels = [int(row["level"]) for row in rows]

    plt.figure(figsize=(9, 5.5))
    plt.semilogy(levels, [row["flow_named_error"] for row in rows], marker="o", label="FLOW → e")
    plt.semilogy(levels, [row["return_named_error"] for row in rows], marker="o", label="RETURN/2 → π")
    plt.semilogy(levels, [row["scale_named_error"] for row in rows], marker="o", label="LIFT → φ")
    plt.xlabel("Poziom wspólnego refinowania r, n=2^r")
    plt.ylabel("Błąd bezwzględny audytora")
    plt.title("Trzy odczyty jednego budżetu refinowania")
    plt.grid(True, which="both", alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "01_common_refinement_named_errors.png", dpi=180)
    plt.close()

    scale_rows = protocol["scale_rows"]
    depths = [int(row["level"]) for row in scale_rows if row["ratio"] is not None]
    ratios = [float(row["ratio"]) for row in scale_rows if row["ratio"] is not None]
    target = float(audit["references"]["phi"])
    plt.figure(figsize=(9, 5.5))
    plt.plot(depths, ratios, marker="o", label="stosunek projektowy")
    plt.axhline(target, linestyle="--", label="nazwa audytora")
    plt.xlabel("Głębokość LIFT")
    plt.ylabel("s_L / s_{L-1}")
    plt.title("Zbieżność niezmiennika operatora dwuslotowego")
    plt.grid(True, alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "02_lift_projective_ratio.png", dpi=180)
    plt.close()

    preserved = [float(row["preserved_fraction"]) for row in scale_rows[1:]]
    residual = [float(row["residual_fraction"]) for row in scale_rows[1:]]
    split_depths = [int(row["level"]) for row in scale_rows[1:]]
    plt.figure(figsize=(9, 5.5))
    plt.plot(split_depths, preserved, marker="o", label="część zachowana")
    plt.plot(split_depths, residual, marker="o", label="residual")
    plt.axhline(float(audit["references"]["phi_inverse"]), linestyle="--", label="φ⁻¹ (audyt)")
    plt.axhline(float(audit["references"]["phi_inverse_square"]), linestyle=":", label="φ⁻² (audyt)")
    plt.xlabel("Głębokość LIFT")
    plt.ylabel("Udział w nowej całości")
    plt.title("Komplementarny podział preserved / residual")
    plt.grid(True, alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "03_preserved_residual_split.png", dpi=180)
    plt.close()

    candidates = [item.to_dict() for item in enumerate_two_slot_laws(8)]
    legal = [row for row in candidates if row["legal_base"]]
    plt.figure(figsize=(9, 5.5))
    x = [int(row["a"]) for row in legal]
    y = [int(row["synthesis_mass"]) for row in legal]
    sizes = [110 if row["a"] == 1 and row["b"] == 1 else 45 for row in legal]
    plt.scatter(x, y, s=sizes)
    for row in legal:
        plt.annotate(
            f"({row['a']},{row['b']})",
            (int(row["a"]), int(row["synthesis_mass"])),
            textcoords="offset points",
            xytext=(4, 4),
            fontsize=8,
        )
    plt.xlabel("Współczynnik zachowanej całości a")
    plt.ylabel("Masa syntezy a+b")
    plt.title("Krajobraz legalnych operatorów: minimum jest unikalne")
    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIG / "04_candidate_landscape.png", dpi=180)
    plt.close()

    check_names = list(audit["checks"].keys())
    check_values = np.array([[1.0 if audit["checks"][name] else 0.0] for name in check_names])
    plt.figure(figsize=(5.5, 8.5))
    plt.imshow(check_values, aspect="auto", vmin=0.0, vmax=1.0)
    plt.xticks([0], ["PASS"])
    plt.yticks(range(len(check_names)), check_names)
    plt.title("Macierz kryteriów bramki")
    for index, value in enumerate(check_values[:, 0]):
        plt.text(0, index, "1" if value else "0", ha="center", va="center")
    plt.tight_layout()
    plt.savefig(FIG / "05_gate_matrix.png", dpi=180)
    plt.close()


def report_text(
    protocol: dict[str, Any],
    audit: dict[str, Any],
    purity: dict[str, Any],
    controls: dict[str, Any],
) -> str:
    first = audit["resolution_rows"][0]
    last = audit["resolution_rows"][-1]
    selected = protocol["selected_law"]
    generic = controls["generic_integer_matrices"]
    seeds = controls["random_seed_holdout"]
    premature = controls["premature_lift"]
    statuses = "\n".join(f"- `{item}`" for item in audit["statuses"])
    return rf"""# MRK v0.25B — Pointed 3+1 Flow–Return–Minimal LIFT

## Wynik główny

{statuses}

Bramka wybrała bez dostępu kernela do nazwanych stałych operator:

\\[
T=\\begin{{pmatrix}}{selected['a']}&{selected['b']}\\\\1&0\\end{{pmatrix}}
=\\begin{{pmatrix}}1&1\\\\1&0\\end{{pmatrix}}.
\\]

Audytor dopiero po zamrożeniu kernela rozpoznał dominujący stosunek projektowy:

\\[
\\widehat\\lambda={audit['dominant_ratio']:.15f},
\\qquad
|\\widehat\\lambda-\\varphi|={audit['dominant_ratio_error']['absolute']:.3e}.
\\]

Podział nowej całości:

\\[
H/C={audit['preserved_fraction']:.15f},
\\qquad
R/C={audit['residual_fraction']:.15f},
\\qquad
H/C+R/C={audit['fraction_sum']:.15f}.
\\]

## 1. Co dokładnie zostało wyprowadzone

Przeszukiwano prawa:

\\[
T_{{a,b}}=\\begin{{pmatrix}}a&b\\\\1&0\\end{{pmatrix}},
\\qquad a,b\\in\\mathbb N_0.
\\]

Kryteria były zamrożone przed audytem liczbowym:

1. nowa całość musi zawierać aktualną całość i poprzedni residual/carry, więc `a>=1`, `b>=1`;
2. readback ma być dokładny na atomach całkowitych, więc `|det T|=1`;
3. ponieważ `det T=-b`, exact readback wymusza `b=1`;
4. zakaz nadmiarowego kopiowania wybiera najmniejszą masę syntezy `a+b`, więc `a=1`.

To nie jest dopasowanie do wartości `φ`. Jest to ogólne rozumowanie dla całej rodziny, a enumeracja pełni rolę audytu implementacji. W zakresie treningowym `0…8` oraz odłożonym `0…64` zwycięzca był pojedynczy. W szerszej kontroli wszystkich nieujemnych macierzy 2×2 o elementach `0…{generic['max_entry']}` wyliczono {generic['enumerated']} macierzy; legalnych było {generic['legal']}, a minimalny zwycięzca ponownie był jeden.

Wielomian charakterystyczny wybranego operatora:

\\[
\\lambda^2-\\lambda-1=0.
\\]

Nazwa „złota proporcja” pojawia się wyłącznie w audytorze jako etykieta dodatniego pierwiastka.

## 2. Połączenie FLOW, RETURN i LIFT

Kernel używa jednego lokalnego mechanizmu składania:

- sektor skalarny: `(1+1/n)^n`;
- sektor zwarty: krok Cayleya w algebrze `J²=-I`, bez funkcji trygonometrycznych;
- pełny powrót: rozpoznany przez słowo zdarzeń `A_down, B_down, A_up, B_up`;
- dopiero pełny powrót emituje jeden carry;
- carry wraz z zachowaną całością zasila dwuslotowy LIFT.

Dla poziomu refinowania `{first['level']}`:

- `FLOW = {first['flow_value']:.12f}`;
- `RETURN/2 = {0.5*first['closure_position']:.12f}`;
- `LIFT ratio = {first['scale_ratio']:.12f}`.

Dla odłożonego poziomu `{last['level']}`:

- `FLOW = {last['flow_value']:.12f}`, błąd audytora `{last['flow_named_error']:.3e}`;
- `RETURN/2 = {0.5*last['closure_position']:.12f}`, błąd audytora `{last['return_named_error']:.3e}`;
- `LIFT ratio = {last['scale_ratio']:.12f}`, błąd audytora `{last['scale_named_error']:.3e}`.

Każdy kanał ma inny rząd zbieżności. Wspólny indeks nie oznacza równej liczby cyfr, lecz jeden budżet refinowania, jeden port powrotu i jedną decyzję o LIFT.

## 3. Pamięć 3+1

W runtime pozostają trzy miejsca pamięci względem jednej perspektywy:

\\[
\\mathfrak X=(\\mathsf P\mid M^\\Omega,M^{{own}},M^{{rel}}).
\\]

Bramka sprawdziła routing `OWN / REL / SHARED / UNKNOWN` oraz zmianę roli:

\\[
M^{{rel}}_{{AB}}\\xrightarrow{{LIFT}}M^{{own}}_{{C_{{AB}}}}.
\\]

Oznacza to, że ślad należący do relacji dwóch centrów może stać się pamięcią własną nowego centrum relacji. Nie jest dodawany czwarty magazyn.

## 4. Refinowanie i readback

Dla bloków o szerokościach `2,3,5,8,13` sprawdzono dokładny diagram:

\\[
P\\,T_{{fine}}=T_{{coarse}}\\,P.
\\]

Residual wszystkich mostów był równy zero. Lokalny sektor przepływu ma natomiast jawny, malejący residual między kolejnymi rozdzielczościami; nie jest on ukrywany przez przepisanie historii.

## 5. Kontrole i ablacje

- **Bez poprzedniego slotu** dwa stany `(5,2)` i `(5,3)` stają się nierozróżnialne dla prawa pamięciowego zerowego rzędu, lecz wybrany LIFT daje różne przyszłości.
- **Bez minimalności** pozostaje cała rodzina `T_(a,1)`; złota nie jest wtedy wybrana.
- **Duplikacja aktualnej całości** przez `(2,1)` lub `(4,1)` zachowuje readback, ale zwiększa masę syntezy.
- **Duplikacja carry** przez `(1,2)` niszczy unimodularny readback.
- **Współczynniki ciągłe** mogą tworzyć dowolne stosunki, lecz nie zachowują dokładnego rachunku atomów.
- **Pamięć trzeciego rzędu** nie pokonała kosztu dwuslotowego; albo używa dodatkowego slotu, albo staje się osobliwa.
- **LIFT na każdym przecięciu zera** wyprodukowałby {premature['overproduction_factor']:.1f} razy za dużo carry. Pełny winding jest konieczną bramką.
- **Zmiana chartu** przez zamianę obu slotów daje operator sprzężony, który po powrocie do pierwotnego chartu odtwarza dokładnie ten sam LIFT.
- **Losowe dodatnie nasiona**: {seeds['count']} odłożonych par, głębokość {seeds['depth']}; maksymalny błąd stosunku projektowego `{seeds['max_error']:.3e}`.

## 6. Audyt czystości

Przeskanowano {purity['file_count']} plików kernela. Liczba naruszeń:

```text
{purity['violation_count']}
```

W `mrk_core` nie występują nazwane stałe, docelowe wartości liczbowe, funkcje trygonometryczne, funkcja wykładnicza, pierwiastek konstruujący wynik, nazwane ciągi rekurencyjne ani strumienie cyfr. Nazwy i wartości referencyjne występują dopiero w `audit/`.

## 7. Co oznacza PASS, a czego nie oznacza

Bramka potwierdza twierdzenie warunkowe:

> Jeżeli domknięty winding przekazuje dokładnie jedną zachowaną całość i dokładnie jeden nieredukowalny carry, a LIFT ma dwuslotową pamięć, nie gubi atomów, pozwala na dokładny readback i nie kopiuje źródeł nadmiarowo, wtedy minimalny operator jest jednoznaczny, a jego dominujący niezmiennik audytor rozpoznaje jako `φ`.

Bramka **nie wykazała jeszcze**, że każda domena fizyczna musi spełniać te aksjomaty ani że surowa dynamika sama zawsze wybiera dokładnie jeden carry. To pozostaje najważniejszym otwartym miejscem.

## 8. Najważniejszy nowy obraz

\\[
\\boxed{{
\\text{{FLOW składa lokalną zmianę}}
\\;\\to\\;
\\text{{RETURN zamyka winding}}
\\;\\to\\;
\\text{{jeden carry zachowuje niedomkniętą różnicę}}
\\;\\to\\;
\\text{{minimalny LIFT rodzi złoty stosunek skali}}
}}
\\]

Dlatego `e`, `π` i `φ` nie są trzema wpisanymi parametrami. Są trzema odczytami jednego cyklu konstytucyjnego:

\\[
\\mathrm{{FLOW}}\\to\\mathrm{{RETURN}}\\to\\mathrm{{LIFT}}.
\\]

## 9. Następna właściwa bramka

`v0.25C` powinna usunąć ostatnie istotne założenie: nie podawać kernelowi, że carry ma krotność jeden. Należy pozwolić surowej relacji FLOW–RETURN wytwarzać `0,1,2,…` kandydackich residuali i sprawdzić, czy minimalna pamięć predykcyjna, exact readback oraz stabilność na odłożonych chartach same wybiorą jedną nieredukowalną różnicę.

Dopiero taki wynik pokazałby, że złoty LIFT nie tylko jest jedyną minimalną konsekwencją jednego carry, lecz że sama dynamika MRK wybiera jego krotność.
"""


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    CONTROL_OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)

    seal_ok, seal_expected, seal_actual = verify_protocol_seal()
    if not seal_ok:
        raise RuntimeError(f"frozen protocol seal mismatch: {seal_expected} != {seal_actual}")
    config = json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))
    protocol = run_protocol(config)
    audit = audit_protocol(protocol)
    purity = audit_core_purity(ROOT / "mrk_core")
    controls = run_controls()

    write_json(OUT / "protocol_result.json", protocol)
    write_json(OUT / "audit.json", audit)
    write_json(OUT / "purity_audit.json", purity)
    write_json(CONTROL_OUT / "controls.json", controls)
    write_json(OUT / "summary.json", {
        "statuses": audit["statuses"],
        "selected_matrix": audit["selected_matrix"],
        "dominant_ratio": audit["dominant_ratio"],
        "purity_pass": purity["pass"],
        "checks": {**audit["checks"], "protocol_seal": seal_ok},
        "protocol_sha256": seal_actual,
    })

    write_csv(OUT / "resolution_rows.csv", audit["resolution_rows"])
    write_csv(OUT / "scale_rows.csv", protocol["scale_rows"])
    write_csv(OUT / "candidate_rows.csv", [item.to_dict() for item in enumerate_two_slot_laws(8)])
    write_csv(OUT / "control_laws.csv", protocol["controls"])
    write_csv(OUT / "local_bridge_rows.csv", protocol["local_bridge_rows"])
    write_csv(OUT / "exact_refinement_bridges.csv", protocol["exact_refinement_bridges"])
    write_csv(
        OUT / "gate_matrix.csv",
        [{"criterion": key, "pass": bool(value)} for key, value in audit["checks"].items()],
    )

    make_figures(protocol, audit)
    report = report_text(protocol, audit, purity, controls)
    (OUT / "REPORT_PL.md").write_text(report, encoding="utf-8")
    (ROOT / "REPORT_PL.md").write_text(report, encoding="utf-8")

    result_lines = [*audit["statuses"], f"PURITY_VIOLATIONS={purity['violation_count']}"]
    (OUT / "FINAL_VERDICT.txt").write_text("\n".join(result_lines) + "\n", encoding="utf-8")
    print("\n".join(result_lines))
    return 0 if purity["pass"] and "PASS_ENDOGENOUS_GOLDEN_LIFT" in audit["statuses"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
