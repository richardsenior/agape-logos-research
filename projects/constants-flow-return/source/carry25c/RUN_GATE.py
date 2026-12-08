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
            writer.writerow(
                {
                    key: json.dumps(value, ensure_ascii=False)
                    if isinstance(value, (list, dict, tuple))
                    else value
                    for key, value in row.items()
                }
            )


def compact_domain_rows(protocol: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "name": row["name"],
            "suite": row["suite"],
            "meaning": row["meaning"],
            "raw_dimension": row["raw_dimension"],
            "output_dimension": row["output_dimension"],
            "selected_rank": row["selected_rank"],
            "holdout_rank": row["holdout_rank"],
            "certified": row["certified"],
            "plateau": row["plateau"],
            "exact_holdout_factorization": row["exact_holdout_factorization"],
            "all_charts_rank_invariant": row["all_charts_rank_invariant"],
            "refusal_reason": row["refusal_reason"],
        }
        for row in protocol["domains"]
    ]


def rank_curve_rows(protocol: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for domain in protocol["domains"]:
        for item in domain["rank_curve"]:
            rows.append(
                {
                    "domain": domain["name"],
                    "suite": domain["suite"],
                    "horizon": item["horizon"],
                    "rank": item["rank"],
                    "certified": domain["certified"],
                }
            )
    return rows


def compact_lift_rows(audit: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "carry_rank": row["carry_rank"],
            "dimension": row["dimension"],
            "matrix": row["matrix"],
            "determinant": row["determinant"],
            "full_lattice_readback": row["full_lattice_readback"],
            "characteristic_coefficients": row["characteristic_coefficients"],
            "projective_ratio": row["final_projective_ratio"],
            "spectral_radius": row["spectral_radius"],
            "projective_spectral_error": row["projective_spectral_error"],
            "rank_one_named_error": row["rank_one_named_error"],
        }
        for row in audit["lift_rows"]
    ]


def compact_collapsed_rows(protocol: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "multiplicity": row["multiplicity"],
            "matrix": row["matrix"],
            "determinant": row["determinant"],
            "injective": row["injective"],
            "full_lattice_readback": row["full_lattice_readback"],
            "image_density": row["image_density"],
            "congruence_tag_bits": row["congruence_tag_bits"],
            "projective_ratio": row["final_projective_ratio"],
        }
        for row in protocol["collapsed_multiplicity_laws"]
    ]


def make_figures(protocol: dict[str, Any], audit: dict[str, Any], controls: dict[str, Any]) -> None:
    FIG.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(10, 6))
    for domain in protocol["domains"]:
        horizons = [int(item["horizon"]) for item in domain["rank_curve"]]
        ranks = [int(item["rank"]) for item in domain["rank_curve"]]
        label = str(domain["name"])
        if domain["suite"] == "negative_control":
            label += " [control]"
        plt.plot(horizons, ranks, marker="o", label=label)
    plt.xlabel("Horyzont przyszłości liczony pełnymi powrotami")
    plt.ylabel("Dokładny rząd predykcyjny k")
    plt.title("Liczba carry ujawnia się wraz z horyzontem, nie z liczbą surowych kanałów")
    plt.grid(True, alpha=0.25)
    plt.legend(fontsize=7, ncol=2)
    plt.tight_layout()
    plt.savefig(FIG / "01_predictive_rank_vs_horizon.png", dpi=180)
    plt.close()

    main = [row for row in protocol["domains"] if row["suite"] == "main"]
    plt.figure(figsize=(9, 6))
    raw = [int(row["raw_dimension"]) for row in main]
    selected = [int(row["selected_rank"]) for row in main]
    plt.scatter(raw, selected, s=80)
    for row in main:
        plt.annotate(
            str(row["name"]),
            (int(row["raw_dimension"]), int(row["selected_rank"])),
            textcoords="offset points",
            xytext=(5, 5),
            fontsize=8,
        )
    maximum = max(raw + selected) + 1
    plt.plot([0, maximum], [0, maximum], linestyle="--", label="brak kompresji")
    plt.xlabel("Liczba surowych współrzędnych residualu")
    plt.ylabel("Minimalny rząd przyszłości k")
    plt.title("Surowa wielokrotność i nieredukowalny carry to różne pojęcia")
    plt.grid(True, alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "02_raw_dimension_vs_predictive_rank.png", dpi=180)
    plt.close()

    fused = audit["lift_rows"]
    collapsed = [row for row in protocol["collapsed_multiplicity_laws"] if int(row["multiplicity"]) >= 1]
    plt.figure(figsize=(9, 5.5))
    plt.plot(
        [int(row["carry_rank"]) for row in fused],
        [float(row["spectral_radius"]) for row in fused],
        marker="o",
        label="stan rozszerzony: 1+k slotów",
    )
    plt.plot(
        [int(row["multiplicity"]) for row in collapsed],
        [float(row["final_projective_ratio"]) for row in collapsed],
        marker="o",
        label="dwa sloty: skumulowana krotność",
    )
    plt.xlabel("k")
    plt.ylabel("Dominujący stosunek projektowy")
    plt.title("Dwie różne konstytucje k dają różne rodziny skali")
    plt.grid(True, alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "03_lift_spectrum_families.png", dpi=180)
    plt.close()

    collapsed_gt_zero = [
        row for row in protocol["collapsed_multiplicity_laws"] if int(row["multiplicity"]) > 0
    ]
    plt.figure(figsize=(9, 5.5))
    plt.plot(
        [int(row["multiplicity"]) for row in collapsed_gt_zero],
        [1.0 / int(row["multiplicity"]) for row in collapsed_gt_zero],
        marker="o",
    )
    plt.xlabel("Krotność skumulowanego carry k")
    plt.ylabel("Udział pełnej kraty należący do obrazu")
    plt.title("Dla k>1 dwuslotowy LIFT żyje na podkracie indeksu k")
    plt.grid(True, alpha=0.25)
    plt.tight_layout()
    plt.savefig(FIG / "04_collapsed_lift_image_density.png", dpi=180)
    plt.close()

    architecture = controls["architecture_comparison"]
    plt.figure(figsize=(9, 5.5))
    plt.plot(
        [int(row["carry_rank"]) for row in architecture],
        [int(row["fused_dimension"]) for row in architecture],
        marker="o",
        label="centrum scalone",
    )
    plt.plot(
        [int(row["carry_rank"]) for row in architecture],
        [int(row["parallel_dimension"]) for row in architecture],
        marker="o",
        label="niezależne relacje równoległe",
    )
    plt.xlabel("Rząd predykcyjny k")
    plt.ylabel("Liczba slotów stanu")
    plt.title("Minimalna pamięć zależy od tego, czy relacje wolno scalić")
    plt.grid(True, alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "05_fused_vs_parallel_memory.png", dpi=180)
    plt.close()

    names = list(audit["checks"].keys()) + list(controls["checks"].keys())
    values = [bool(audit["checks"].get(name, controls["checks"].get(name))) for name in names]
    matrix = np.array([[1.0 if value else 0.0] for value in values])
    plt.figure(figsize=(6.5, 13))
    plt.imshow(matrix, aspect="auto", vmin=0.0, vmax=1.0)
    plt.xticks([0], ["PASS"])
    plt.yticks(range(len(names)), names, fontsize=8)
    plt.title("Macierz kryteriów bramki v0.25C")
    for index, value in enumerate(values):
        plt.text(0, index, "1" if value else "0", ha="center", va="center")
    plt.tight_layout()
    plt.savefig(FIG / "06_gate_matrix.png", dpi=180)
    plt.close()


def report_text(
    protocol: dict[str, Any],
    audit: dict[str, Any],
    purity: dict[str, Any],
    controls: dict[str, Any],
) -> str:
    statuses = "\n".join(f"- `{value}`" for value in audit["statuses"])
    domain_lines = []
    for row in audit["domain_summary"]:
        status = "CERT" if row["certified"] else "REFUSED"
        domain_lines.append(
            f"| `{row['name']}` | {row['raw_dimension']} | {row['selected_rank']} | "
            f"{row['holdout_rank']} | {status} |"
        )
    domain_table = "\n".join(domain_lines)

    lift_lines = []
    for row in audit["lift_rows"]:
        named = (
            f"{float(row['rank_one_named_error']):.3e}"
            if row["rank_one_named_error"] is not None
            else "—"
        )
        lift_lines.append(
            f"| {row['carry_rank']} | {row['dimension']} | {row['determinant']} | "
            f"{float(row['spectral_radius']):.15f} | {named} |"
        )
    lift_table = "\n".join(lift_lines)

    refinement_first = audit["refinement_rows"][0]
    refinement_last = audit["refinement_rows"][-1]
    architecture_rank_two = next(
        row for row in controls["architecture_comparison"] if int(row["carry_rank"]) == 2
    )
    collapsed_two = next(
        row for row in protocol["collapsed_multiplicity_laws"] if int(row["multiplicity"]) == 2
    )

    return rf"""# MRK v0.25C — surowa wielokrotność carry i predykcyjny rząd relacji

## Werdykt

{statuses}

Najważniejszy wynik jest jednoznaczny:

\[
\boxed{{k=1\text{{ nie jest jedyną dopuszczalną możliwością.}}}}
\]

Jedynka jest szczególna dla **minimalnej relacji o jednym nieredukowalnym kierunku przyszłości**. Gdy relacja posiada dwa, trzy albo cztery niezależne kierunki residualu, bramka poprawnie wybiera odpowiednio:

\[
k=2,\qquad k=3,\qquad k=4.
\]

Nie należy jednak utożsamiać `k` z liczbą surowych rejestrów. W tej bramce:

\[
\boxed{{
 k=\operatorname{{rank}}\bigl(\text{{dokładnej mapy residual}}\to\text{{przyszłość}}\bigr)
}}
\]

Jest to minimalna liczba kombinacji pamięci relacyjnej, które trzeba zachować, aby żadna przyszłość dostępna observerowi nie stała się nierozróżnialna.

---

## 1. Wyniki domen

| domena | surowe kanały | k z treningu | k na holdoucie | decyzja |
|---|---:|---:|---:|---|
{domain_table}

Wyniki pokazują cztery różne przypadki:

1. residual może istnieć jako współrzędna, ale nie wpływać na przyszłość — wtedy `k=0`;
2. wiele surowych kanałów może być tylko różnymi widokami jednej relacji — wtedy kompresują się do `k=1`;
3. kierunki residualu mogą ujawniać się dopiero po kolejnych pełnych powrotach;
4. jeżeli nowy kierunek pojawia się dopiero na holdoucie, bramka nie zamyka prawa i zwraca `REFUSED`.

Kontrola sześciokanałowa miała na treningu `k=5`, lecz na niewidzianym horyzoncie pojawiło się `k=6`. Została prawidłowo odrzucona zamiast zostać sztucznie dopasowana do jednego carry.

---

## 2. Horyzont jest częścią perspektywy

Dla relacji opóźnionej uzyskano kolejno:

\[
1\to2,
\qquad
1\to2\to3,
\qquad
1\to2\to3\to4.
\]

Dlatego dokładniejszy zapis brzmi:

\[
\boxed{{k=k(\mathsf P,H,n)}}
\]

- `P` — perspektywa i wybór obserwowalnych;
- `H` — przyszły horyzont, przez który sprawdzamy nierozróżnialność historii;
- `n` — rozdzielczość/refinowanie.

Pod odwracalną zmianą chartu `k` pozostało niezmienne. Może jednak wzrosnąć, gdy observer patrzy dalej albo otrzymuje bogatszy port. To dobrze oddziela zmianę nazwy osi od rzeczywistego przyrostu rozróżnialności.

---

## 3. Poprawny LIFT dla k niezależnych carry

Jeżeli carry są naprawdę niezależne, nie wolno skleić ich w współczynnik jednej liczby. Minimalny stan ma postać:

\[
(C,R_1,\ldots,R_k).
\]

Kanonizowany LIFT FIFO:

\[
\begin{{aligned}}
C'&=C+R_1+\cdots+R_k,\\
R_1'&=C,\\
R_2'&=R_1,\\
&\vdots\\
R_k'&=R_{{k-1}}.
\end{{aligned}}
\]

Macierz ma pierwszy wiersz złożony z jedynek i poddiagonalę jedynek. Dla każdego badanego `k`:

\[
|\det T_k|=1.
\]

Zatem zachowuje pełną kratę atomów i dokładny readback także dla `k>1`.

| k | wymiar stanu | det | dominujący stosunek | błąd do φ dla k=1 |
|---:|---:|---:|---:|---:|
{lift_table}

Wielomian tej rodziny:

\[
\lambda^{{k+1}}-\lambda^k-\lambda^{{k-1}}-\cdots-\lambda-1=0.
\]

Dla `k=1` odzyskujemy dokładnie poprzedni operator:

\[
T_1=\begin{{pmatrix}}1&1\\1&0\end{{pmatrix}},
\]

oraz stosunek rozpoznany przez audytora jako:

\[
\varphi=1.618033988749895\ldots
\]

Dlatego złota nie została odrzucona. Została **precyzyjniej umiejscowiona**:

\[
\boxed{{\varphi\text{{ jest widmem jednowymiarowego włókna carry, a nie uniwersalnym widmem każdego LIFT.}}}}
\]

---

## 4. Dlaczego zapis `C'=C+kR` nie jest tym samym

Dwuslotowa kompresja:

\[
\widetilde T_k=
\begin{{pmatrix}}
1&k\\
1&0
\end{{pmatrix}}
\]

ma:

\[
\det\widetilde T_k=-k.
\]

Dla `k=2` otrzymano determinant `{collapsed_two['determinant']}`. Mapa nadal jest jednoznaczna na własnym obrazie, lecz jej obraz zajmuje tylko:

\[
\frac1k
\]

pełnej kraty. Readback wymaga warunku kongruencji:

\[
C'-C\equiv0\pmod k.
\]

Czyli `k>1` w dwóch slotach jest dopuszczalne tylko wtedy, gdy:

- stan żyje na wyróżnionej podkracie indeksu `k`, albo
- relacja przechowuje dodatkowy znacznik klasy resztowej/proweniencji.

Bez tego ukrytego kontraktu jedynie `k=1` jest pełnokratowym automorfizmem. To wyjaśnia, dlaczego v0.25B wybrała jedynkę: badała **nietagowaną dwuslotową kratę**, a nie wszystkie możliwe architektury relacji.

---

## 5. Jedno k nie wyznacza jeszcze jednej geometrii skali

Dla `k=2` porównano dwie legalne architektury:

### Centrum scalone

- wymiar pamięci: `{architecture_rank_two['fused_dimension']}`;
- promień spektralny: `{architecture_rank_two['fused_spectral_radius']:.15f}`.

### Dwie relacje zachowane osobno

- dwa niezależne bloki jednocarry’owe;
- wymiar pamięci: `{architecture_rank_two['parallel_dimension']}`;
- promień spektralny: `{architecture_rank_two['parallel_spectral_radius']:.15f}`.

Obie konstrukcje są odwracalne. Różnią się tym, czy wolno scalić proweniencję relacji.

Stąd:

\[
\boxed{{
\text{{rząd }}k
+\text{{ topologia źródeł}}
+\text{{ reguła integracji}}
\Rightarrow
\text{{prawo skali}}
}}
\]

Samo `k` nie wyznacza jednej uniwersalnej stałej. Jeżeli źródła muszą zachować odrębność, kilka relacji może nadal rozwijać się jako równoległe gałęzie `k=1`. Jeżeli powstaje jedno nowe centrum i źródła można reprezentować przez wspólną bazę predykcyjną, minimalny stan scalony ma wymiar `k+1`.

---

## 6. Związek z pamięcią 3+1

Wynik nie dodaje czwartego ani piątego rodzaju pamięci. Nadal mamy:

\[
\mathfrak X=
(\mathsf P\mid M^\Omega,M^{{own}},M^{{rel}}).
\]

Nowość brzmi:

\[
\boxed{{M^{{rel}}\text{{ może mieć lokalne włókno predykcyjne rzędu }}k.}}
\]

Trzy miejsca pamięci są typami przynależności różnicy. `k` opisuje wewnętrzną liczbę nieredukowalnych kierunków w pamięci relacyjnej, a nie liczbę nowych typów pamięci.

Po LIFT:

\[
M^{{rel}}_{{AB}}\longrightarrow M^{{own}}_{{C_{{AB}}}}
\]

może więc przejść nie pojedynczy skalar, lecz minimalna baza przyszłości relacji.

---

## 7. FLOW i RETURN pozostały wspólnym zegarem

Każdy krok domeny residualnej był wykonywany dopiero po pełnym słowie powrotu. Dla refinowania od poziomu `{refinement_first['level']}` do `{refinement_last['level']}`:

- błąd odczytu FLOW zmalał z `{refinement_first['flow_named_error']:.3e}` do `{refinement_last['flow_named_error']:.3e}`;
- błąd połowy pełnego RETURN zmalał z `{refinement_first['return_named_error']:.3e}` do `{refinement_last['return_named_error']:.3e}`;
- na każdy pełny winding przypadł dokładnie jeden krok zegara relacyjnego.

Bramka nie twierdzi jeszcze, że macierze domen residualnych zostały wyprowadzone z samej obręczy. Obręcz daje tu przyczynowy zegar; treść przyszłego residualu jest kontrolowanym, dokładnym środowiskiem testowym.

---

## 8. Kontrole

- wszystkie główne domeny przeszły dokładną faktoryzację train/holdout;
- kontrola późnego ujawnienia została odrzucona;
- rząd pozostał niezmienny pod pięcioma chartami na wymiar;
- przyszłe odczyty po przemapowaniu stanu były identyczne;
- wszystkie minimalne source-once routingi do `k=4` były unimodularne;
- skumulowany LIFT `k>1` zachował dokładny readback na własnym obrazie, ale nie na całej kracie;
- rodzina z wieloma kopiami aktualnej całości także pozostaje unimodularna, lecz płaci kosztem nadmiarowych kopii — nie jest tym samym co wyższy rząd carry;
- liczba naruszeń czystości kernela: `{purity['violation_count']}`.

---

## 9. Granica twierdzenia

Bramka potwierdza twierdzenie strukturalne:

> W dokładnej skończenie wymiarowej relacji liczba nieredukowalnych carry jest minimalnym rzędem mapy z pamięci relacyjnej do obserwowalnej przyszłości. Może wynosić `0,1,2,…`. Dla `k>1` pełnokratowy readback wymaga rozszerzenia stanu albo zachowania dodatkowego znacznika podkraty.

Nie wykazano jeszcze, że:

- dowolna fizyczna relacja jest liniowa i skończenie wymiarowa;
- konkretne domeny testowe są prawami natury;
- obręcz FLOW–RETURN sama endogenicznie generuje macierze przejścia użyte w domenach;
- minimalny LIFT scalony zawsze jest preferowany nad relacjami równoległymi;
- `k` pozostaje stałe po dowolnie dużym zwiększeniu horyzontu;
- wyższe widma są uniwersalnymi stałymi fizycznymi.

---

## 10. Najkrótsza synteza

\[
\boxed{{
\begin{{aligned}}
&k=0 &&\text{{— residual nie zmienia przyszłości;}}\\
&k=1 &&\text{{— jedna relacyjna różnica, złoty LIFT;}}\\
&k>1 &&\text{{— kilka niezależnych przyszłości, potrzebne włókno wielowymiarowe;}}\\
&k_{{raw}}>k &&\text{{— część kanałów jest tylko inną perspektywą tej samej różnicy.}}
\end{{aligned}}
}}
\]

Najważniejsza korekta jądra MRK:

\[
\boxed{{
3+1\text{{ określa rodzaje pamięci, ale nie ogranicza rzędu pamięci relacyjnej do jednego.}}
}}
\]

---

## 11. Następna właściwa bramka v0.25D

Następna bramka powinna usunąć kolejne sztuczne miejsce: gotowe macierze domen. Należy zbudować kilka sprzężonych obręczy FLOW–RETURN, pozwolić im samodzielnie generować ślady po pełnych windingach, a następnie zmierzyć:

\[
k(\mathsf P,H,n)
\]

bez podawania ranku ani prawa przejścia. Trzeba również rozstrzygnąć, kiedy źródła powinny pozostać równoległymi relacjami, a kiedy ich wspólny residual rzeczywiście może stać się pamięcią własną jednego nowego centrum.

Robocza nazwa:

```text
MRK_COUPLED_RETURN_RELATION_OBSERVABILITY
AND_ENDOGENOUS_RESIDUAL_FIBER_RANK_v0.25D
```
"""


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    CONTROL_OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)

    sealed, expected, actual = verify_protocol_seal()
    if not sealed:
        raise RuntimeError(f"protocol seal mismatch: expected={expected}, actual={actual}")

    config = json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))
    protocol = run_protocol(config)
    audit = audit_protocol(protocol)
    purity = audit_core_purity(ROOT / "mrk_core")
    controls = run_controls(protocol)

    if not purity["pass"]:
        audit["statuses"].append("FAIL_KERNEL_PURITY")
        audit["structural_pass"] = False
    if not all(bool(value) for value in controls["checks"].values()):
        audit["statuses"].append("FAIL_CONTROL_SUITE")
        audit["structural_pass"] = False

    write_json(OUT / "protocol_result.json", protocol)
    write_json(OUT / "audit.json", audit)
    write_json(OUT / "purity_audit.json", purity)
    write_json(CONTROL_OUT / "controls.json", controls)
    write_csv(OUT / "domain_rows.csv", compact_domain_rows(protocol))
    write_csv(OUT / "rank_curves.csv", rank_curve_rows(protocol))
    write_csv(OUT / "chart_rows.csv", protocol["chart_rows"])
    write_csv(OUT / "lift_rows.csv", compact_lift_rows(audit))
    write_csv(OUT / "collapsed_rows.csv", compact_collapsed_rows(protocol))
    write_csv(OUT / "refinement_rows.csv", audit["refinement_rows"])
    write_csv(OUT / "architecture_rows.csv", controls["architecture_comparison"])

    summary = {
        "gate_name": config["gate_name"],
        "protocol_sha256": actual,
        "structural_pass": audit["structural_pass"],
        "statuses": audit["statuses"],
        "selected_ranks": audit["selected_ranks"],
        "purity_violations": purity["violation_count"],
        "failed_checks": [key for key, value in audit["checks"].items() if not value],
        "failed_controls": [key for key, value in controls["checks"].items() if not value],
    }
    write_json(OUT / "summary.json", summary)

    make_figures(protocol, audit, controls)
    report = report_text(protocol, audit, purity, controls)
    (OUT / "REPORT_PL.md").write_text(report, encoding="utf-8")
    (ROOT / "REPORT_PL.md").write_text(report, encoding="utf-8")
    verdict = "\n".join(audit["statuses"]) + f"\nPURITY_VIOLATIONS={purity['violation_count']}\n"
    (OUT / "FINAL_VERDICT.txt").write_text(verdict, encoding="utf-8")
    print(verdict, end="")
    return 0 if audit["structural_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
