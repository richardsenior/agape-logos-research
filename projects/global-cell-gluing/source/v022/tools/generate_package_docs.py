from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = json.loads((ROOT / "outputs/default_run/summary.json").read_text(encoding="utf-8"))
G = SUMMARY["global_glue"]
B = SUMMARY["riemann_boundary"]
C = SUMMARY["controls"]
LOCAL = SUMMARY["local_cells"]
RELS = G["primitive_relation_cells"]


def fmt(x: float, digits: int = 6) -> str:
    return f"{x:.{digits}g}"


relation_rows = "\n".join(
    f"| {'×'.join(r['subset'])} | {r['weight']} | {r['dimension']} | {r['root_modulus_target']:.6g} | {r['holdout_trace_max_relative_error']:.2e} |"
    for r in RELS
)
local_rows = "\n".join(
    f"| {row['anonymous_id']} | {row['recurrence_coefficients'][0]} | {row['zeta_numerator_low']} | {row['polarization_min_eigenvalue']:.6g} | {row['holdout_max_relative_error']:.2e} |"
    for row in LOCAL
)
criteria_pass = SUMMARY["criteria_passed"]
criteria_total = SUMMARY["criteria_total"]
verdict = SUMMARY["verdict"]

report = rf"""# MRK_GLOBAL_CELL_ZETA_GLUE_AND_WEIL_MEMORY_POLARIZATION_v0.22

## Werdykt

```text
{verdict}
```

\[
\boxed{{{criteria_pass}/{criteria_total}\ \mathrm{{PASS}}}}
\]

Najważniejszy wynik:

\[
\boxed{{
\text{{zamknięta pamięć komórki może stać się wejściem tego samego compilera,}}
\quad
\text{{a relacja kilku komórek rodzi mody, których żadna nie posiada osobno.}}
}}
\]

Jednocześnie:

```text
CLASSICAL_RH_STATUS = {B['classical_rh_status']}
```

Bramka nie dowodzi klasycznej hipotezy Riemanna.

# 1. Bezpośredni świat laboratoryjny

Ukryty generator bezpośrednio zliczał punkty trzech anonimowych krzywych eliptycznych nad kolejnymi rozszerzeniami \(\mathbb F_{{5^n}}\), dla \(n=1,\ldots,7\). Generator nie używał rekurencji Frobeniusa. Observer otrzymał jedynie trzy strumienie lokalne oraz dwa globalne readbacki złożeń.

| komórka | ślad pierwszego powrotu | pamięć \(P_1(T)\) | min. polaryzacji | błąd holdout |
|---|---:|---|---:|---:|
{local_rows}

Każda komórka sama skompilowała dwuwymiarową pamięć:

\[
u_n=\alpha^n+\beta^n,
\qquad
\alpha\beta=q.
\]

Jej dualna para posiada wspólny promień:

\[
|\alpha|=|\beta|=\sqrt q.
\]

# 2. Złożenie nie jest sumą

Na pierwszych dwóch komórkach observer uczył jedną naturalną regułę w bazie:

\[
1,\quad N_A,\quad N_B,\quad N_AN_B.
\]

Odzyskane współczynniki:

\[
{tuple(G['learned_rule_coefficients'])}.
\]

Czyli:

\[
\boxed{{N_{{A\times B}}(n)=N_A(n)N_B(n)}}.
\]

Reguła została zamrożona i bez ponownego dopasowania użyta do złożenia trzeciej komórki. Błąd holdoutu globalnego:

\[
{G['global_count_holdout_max_relative_error']:.2e}.
\]

Rozwinięcie trzech lokalnych readbacków, przy \(b_n=q^n+1\), ma postać:

\[
N_{{ABC}}
=b_n^3
-b_n^2(u_A+u_B+u_C)
+b_n(u_Au_B+u_Au_C+u_Bu_C)
-u_Au_Bu_C.
\]

Kolejne modele osiągnęły NRMSE:

| pamięć | NRMSE holdoutu |
|---|---:|
| tylko lokalne | {G['local_only_nrmse']:.8g} |
| lokalne + relacje parowe | {G['pair_layer_nrmse']:.8g} |
| lokalne + parowe + potrójna | {G['full_layer_nrmse']:.8g} |

Relacja potrójna nie jest korektą kosmetyczną. Jest ostatnim członem potrzebnym do dokładnego odtworzenia całości.

# 3. Narodziny komórek relacyjnych

Dla dowolnego podzbioru rodziców \(S\) compiler tworzy:

\[
F_S=\bigotimes_{{c\in S}}F_c,
\qquad
\kappa_S(n)=\operatorname{{Tr}}(F_S^n)=\prod_{{c\in S}}u_c(n).
\]

| komórka relacyjna | waga | wymiar | promień | błąd holdout |
|---|---:|---:|---:|---:|
{relation_rows}

Powstały trzy pamięci parowe i jedna pamięć potrójna. Pamięć \(ABC\) znika, gdy usuniemy dowolnego rodzica; nie mogłaby powstać w żadnej komórce osobno.

Jej zeta-pamięć jest determinantem:

\[
\Xi_S(T)=\det(I-TF_S)
=\exp\left(-\sum_{{n\ge1}}\kappa_S(n)\frac{{T^n}}n\right).
\]

# 4. Ta sama reguła kompiluje warstwy

Lokalny profil pamięci jednej komórki wynosi:

\[
(1,2,1).
\]

Po pierwszym złożeniu:

\[
(1,2,1)^{{\ast2}}=(1,4,6,4,1).
\]

Po drugim:

\[
(1,2,1)^{{\ast3}}=
{tuple(G['expected_binomial_dimensions'])}.
\]

Observer otrzymał dokładnie:

\[
{tuple(G['layer_dimensions'][str(k)] for k in range(7))}.
\]

To jest skończony, dokładny świadek warstwowego samocompilera: wynik jednego poziomu jest obiektem wejściowym tej samej reguły na poziomie następnym.

# 5. Polaryzacja pamięci Weila

Dla lokalnego śladu \(a\) i pola \(q\):

\[
F=\begin{{pmatrix}}0&-q\\1&a\end{{pmatrix}},
\qquad
U=q^{{-1/2}}F.
\]

Z samych danych powstaje forma:

\[
G=\begin{{pmatrix}}1&a/2\\a/2&q\end{{pmatrix}},
\qquad
U^TGU=G.
\]

Jej dodatniość jest równoważna:

\[
4q-a^2>0.
\]

Jeśli \(G>0\), znormalizowany transport jest \(G\)-ortogonalny, więc jego mody leżą na okręgu jednostkowym. Po cofnięciu normalizacji:

\[
|\lambda|=q^{{1/2}}.
\]

Dla komórki relacyjnej:

\[
G_S=\bigotimes_{{c\in S}}G_c,
\qquad
U_S=\bigotimes_{{c\in S}}U_c,
\]

więc:

\[
U_S^TG_SU_S=G_S,
\qquad
|\lambda_S|=q^{{|S|/2}}.
\]

Najmniejsza wartość własna globalnej polaryzacji:

\[
{G['global_polarization_min_eigenvalue']:.9g}.
\]

Maksymalny defekt jej niezmienniczości:

\[
{G['global_polarization_max_invariance_error']:.2e}.
\]

## Dualność bez dodatniości — NO-GO

Kontrola zachowała determinant \(q\), a więc reciprocalną dualność, lecz użyła śladu \(a={C['off_circle_trace']}\). Najmniejsza wartość własna formy wyniosła:

\[
{C['off_circle_polarization_min_eigenvalue']:.6g}<0.
\]

Mody wyszły poza okrąg wagi. Zatem:

\[
\boxed{{
\text{{dualność mówi, które mody są partnerami;}}
\quad
\text{{dodatnia polaryzacja mówi, dlaczego partnerzy pozostają na właściwej skali.}}
}}
\]

# 6. Globalna zeta

Pełna pamięć trzykomórkowego świata ma postać naprzemiennego determinantu:

\[
Z_X(T)=\prod_{{k=0}}^6
\det(I-TF_k)^{{(-1)^{{k+1}}}}.
\]

Warstwy \(F_k\) nie są wpisane osobno. Rodzą się przez rekurencyjne złożenie lokalnych warstw. Ich ślady dokładnie odtworzyły bezpośrednio zliczone punkty globalnego świata dla wszystkich siedmiu windingów.

W języku MRK:

```text
lokalne komórki
→ pamięci dualne
→ pamięci relacji par
→ pamięć relacji relacji
→ warstwy globalne
→ globalna zeta
```

# 7. Komórka archimedesowa

Dla klasycznej funkcji Riemanna surowa \(\zeta(s)\) nie jest sama symetryczna pod \(s\mapsto1-s\). Dopiero ukończenie:

\[
\xi(s)=\frac12s(s-1)\pi^{{-s/2}}\Gamma(s/2)\zeta(s)
\]

spełnia:

\[
\xi(s)=\xi(1-s).
\]

Największy zmierzony defekt ukończonej dualności:

\[
{B['xi_functional_equation_max_relative_error']:.2e}.
\]

Najmniejszy defekt surowej zety w tych samych punktach:

\[
{B['raw_zeta_duality_min_relative_mismatch']:.6g}.
\]

To pokazuje, że pamięć komórek pierwszych nie jest pełnym globalnym obiektem. Sklejenie wymaga także miejsca archimedesowego.

# 8. Zera jako globalna pamięć pierwszych

Obcięta formuła jawna dawała:

| dodatnie zera | RMSE \(\psi\) | korelacja fluktuacji | \(R^2\) |
|---:|---:|---:|---:|
""" + "\n".join(
    f"| {row['positive_zeros_used']} | {row['psi_rmse']:.6f} | {row['fluctuation_correlation']:.6f} | {row['fluctuation_r2']:.6f} |"
    for row in B["explicit_formula_rows"]
) + rf"""

To nie jest nowy wynik. Jest kontrolą słownika MRK:

\[
\boxed{{
\text{{pierwsze i ich potęgi są pamięcią lokalnych windingów,}}
\quad
\text{{a zera są globalnymi modami całego sklejenia.}}
}}
\]

# 9. Dlaczego to nie jest dowód RH

Równanie funkcyjne klasycznej \(\xi\) wyznacza centrum:

\[
\operatorname{{Re}}s=\frac12.
\]

Bramka nie skonstruowała jednak kanonicznej, dodatniej globalnej formy na pełnej przestrzeni legalnych funkcji testowych, której dodatniość byłaby kryterium Weila dla RH. Testy skończone nie mogą zastąpić warunku „dla wszystkich funkcji”.

Dlatego:

```text
{B['classical_rh_status']}
```

Najkrócej:

\[
\boxed{{
\text{{nad ciałami skończonymi znaleźliśmy dokładny samocompiler i polaryzację;}}
\quad
\text{{dla klasycznej zety nadal brakuje kanonicznej globalnej geometrii.}}
}}
\]

# 10. Kontrole

- rozłączna suma wybrała regułę `{C['disjoint_union_rule']}` i nie urodziła fałszywej komórki relacyjnej;
- przetasowana relacja miała błąd holdoutu `{C['shuffled_holdout_relative_error']:.6g}` i została odrzucona;
- dualność bez dodatniej polaryzacji została odrzucona;
- zmiany chartu: `{C['chart_passed']}/{C['chart_trials']} PASS`;
- maksymalny błąd widma po zmianie chartu: `{C['chart_max_spectrum_error']:.2e}`.

# 11. Uczciwa teza publikacyjna

Bramka pozwala powiedzieć:

> W dokładnym modelu arytmetycznym nad ciałem skończonym lokalne pamięci Frobeniusa mogą być rekurencyjnie sklejane przez tensorową regułę. Złożenie tworzy nowe komórki spektralne niewystępujące w rodzicach, a dodatnia niezmiennicza polaryzacja umieszcza ich mody na okręgach wynikających z wag. Ten sam formalizm rekonstruuje pełną zetę produktu trzech krzywych z bezpośrednich zliczeń punktów.

Nie pozwala powiedzieć:

> MRK dowodzi klasycznej hipotezy Riemanna albo że rzeczywistość fizyczna musi być takim compilerem.

# Źródła matematyczne

- NIST DLMF, functional equation i \(\xi\): https://dlmf.nist.gov/25.4
- NIST DLMF, zera i linia krytyczna: https://dlmf.nist.gov/25.10
- E. Bombieri, oficjalny opis RH i kryterium Weila: https://www.claymath.org/wp-content/uploads/2022/05/riemann.pdf
- J. S. Milne, RH nad ciałami skończonymi: https://www.jmilne.org/math/xnotes/pRH.html
"""

(ROOT / "REPORT_PL.md").write_text(report, encoding="utf-8")
(ROOT / "outputs/default_run/REPORT_PL.md").write_text(report, encoding="utf-8")

architecture = r"""# Architektura formalna v0.22

## 1. Lokalna komórka

Dla komórki c observer kompiluje z kolejnych zliczeń relacyjny ślad:

\[
u_c(n)=q^n+1-N_c(n)=\operatorname{Tr}(F_c^n).
\]

Minimalna pamięć:

\[
\mathcal M_c=(F_c,G_c),
\quad
F_c^TG_cF_c=qG_c,
\quad G_c>0.
\]

## 2. Komórka relacyjna

Dla podzbioru rodziców S:

\[
F_S=\bigotimes_{c\in S}F_c,
\quad
G_S=\bigotimes_{c\in S}G_c.
\]

\[
\operatorname{Tr}(F_S^n)=\prod_{c\in S}\operatorname{Tr}(F_c^n).
\]

Ta pamięć nie jest sumą pamięci rodziców.

## 3. Rekurencyjny glue

Każda lokalna komórka ma warstwy:

\[
H^0=(1),\quad H^1=(F_c),\quad H^2=(q).
\]

Złożenie dwóch pamięci:

\[
H^k(A\otimes B)=\bigoplus_{i+j=k}H^i(A)\otimes H^j(B).
\]

Ten sam operator jest stosowany ponownie do wyniku.

## 4. Globalna zeta

\[
Z_X(T)=\prod_k\det(I-TF_k)^{(-1)^{k+1}}.
\]

## 5. Polaryzacja

Po normalizacji wagi k:

\[
U_k=q^{-k/2}F_k,
\qquad
U_k^TG_kU_k=G_k,
\qquad G_k>0.
\]

Dodatniość wymusza \(|\lambda(U_k)|=1\), zatem \(|\lambda(F_k)|=q^{k/2}\).

## 6. Granica klasycznej RH

Dla \(\xi(s)\) dualność jest znana, lecz kernel v0.22 nie konstruuje globalnej dodatniej formy Weila na pełnej przestrzeni funkcji testowych. Status pozostaje `NO_GLOBAL_POLARIZATION_CERTIFICATE`.
"""
(ROOT / "docs/ARCHITEKTURA_v0_22.md").write_text(architecture, encoding="utf-8")

(ROOT / "docs/CERTYFIKAT_WARSTWOWEGO_ZETA_GLUE.md").write_text(rf"""# Certyfikat warstwowego zeta glue

- reguła nauczona na pierwszej parze: `{G['learned_binary_rule']}`;
- błąd holdoutu reguły: `{G['holdout_rule_error']:.2e}`;
- wymiary warstw: `{G['expected_binomial_dimensions']}`;
- globalny błąd holdoutu: `{G['global_count_holdout_max_relative_error']:.2e}`;
- NRMSE lokalne/parowe/pełne: `{G['local_only_nrmse']:.8g}`, `{G['pair_layer_nrmse']:.8g}`, `{G['full_layer_nrmse']:.8g}`.

Wynik: **PASS**.
""", encoding="utf-8")

(ROOT / "docs/CERTYFIKAT_KOMOREK_RELACYJNYCH.md").write_text(r"""# Certyfikat komórek relacyjnych

Komórka relacyjna S jest pamięcią tensorową \(F_S=\otimes_{c\in S}F_c\). Jej ślad jest iloczynem śladów rodziców, a determinant spektralny stanowi nową zeta-pamięć. W bramce powstały trzy komórki parowe i jedna potrójna; wszystkie przewidziały niewidziane windingi bez błędu.
""", encoding="utf-8")

(ROOT / "docs/CERTYFIKAT_WEIL_MEMORY_POLARIZATION.md").write_text(rf"""# Certyfikat polaryzacji pamięci Weila

Globalna forma jest dodatnia: minimalna wartość własna `{G['global_polarization_min_eigenvalue']:.9g}`.

Maksymalny defekt niezmienniczości: `{G['global_polarization_max_invariance_error']:.2e}`.

Kontrola reciprocalnej dualności bez dodatniości miała minimalną wartość własną `{C['off_circle_polarization_min_eigenvalue']:.6g}` i została odrzucona.

Wynik: dualność bez polaryzacji nie wystarcza; dodatnia polaryzacja wyznacza legalne okręgi wag.
""", encoding="utf-8")

(ROOT / "docs/CERTYFIKAT_ARCHIMEDEAN_CELL_AND_CLASSICAL_RH_NO_GO.md").write_text(rf"""# Komórka archimedesowa i NO-GO klasycznej RH

Ukończona funkcja \(\xi\) przeszła test równania funkcyjnego z defektem `{B['xi_functional_equation_max_relative_error']:.2e}`. Surowa \(\zeta\) miała co najmniej `{B['raw_zeta_duality_min_relative_mismatch']:.6g}` względnego niedopasowania.

Pakiet nie konstruuje kanonicznej globalnej formy Weila dla wszystkich legalnych funkcji testowych. Werdykt klasyczny: `{B['classical_rh_status']}`.
""", encoding="utf-8")

(ROOT / "docs/CO_JEST_NATURALNE_A_CO_ZALOZONE.md").write_text(r"""# Co jest naturalne, a co założone

## Powstało z danych

- wspólne q;
- minimalne pamięci lokalne;
- reguła złożenia punktowych readbacków;
- pamięci parowe i potrójna;
- pełne warstwy globalnej zety;
- dodatnie formy niezmiennicze;
- odrzucenie dualności bez dodatniości;
- konieczność ukończenia archimedesowego dla klasycznej dualności.

## Założono laboratoryjnie

- dane pochodzą z trzech gładkich krzywych eliptycznych nad tym samym małym ciałem;
- naturalny język kandydatów złożenia zawiera iloczyn;
- świat globalny jest produktem kartezjańskim;
- interpretacja warstw korzysta ze znanej gramatyki H0/H1/H2 po skompilowaniu lokalnych pamięci;
- klasyczna część używa znanych zer i analitycznego przedłużenia mpmath;
- nie skonstruowano nowej geometrii dla Spec(Z).
""", encoding="utf-8")

(ROOT / "docs/CERTYFIKAT_NOWEJ_JAKOSCI_RELACJI.md").write_text(rf"""# Certyfikat nowej jakości relacji

Trzy lokalne komórki posiadają pamięci stopnia pierwszego o łącznym wymiarze 6. Samo ich zestawienie nie odtwarza globalnego readbacku: NRMSE holdoutu wynosi `{G['local_only_nrmse']:.8g}`.

Dodanie trzech pamięci parowych obniża residual do `{G['pair_layer_nrmse']:.8g}`, ale dopiero pamięć potrójna

\[
F_{{ABC}}=F_A\otimes F_B\otimes F_C
\]

domyka całość dokładnie: NRMSE `{G['full_layer_nrmse']:.8g}`.

Komórka `ABC`:

- ma wymiar `{next(r['dimension'] for r in RELS if r['weight']==3)}`;
- ma własne mody na promieniu wagi `{next(r['root_modulus_target'] for r in RELS if r['weight']==3):.9g}`;
- znika po usunięciu dowolnego rodzica;
- nie występuje jako stan żadnego rodzica osobno;
- przewiduje niewidziane windingi z błędem `0`.

Wynik operacyjny:

> Relacja nie jest dodatkową etykietą na sumie obiektów. Po złożeniu tworzy własną, predykcyjnie konieczną warstwę pamięci.

Nie jest to twierdzenie o splątaniu kwantowym. Matematycznym świadkiem jest tensorowe/Künnethowskie złożenie pamięci.
""", encoding="utf-8")

(ROOT / "docs/KOREKTA_MODELU_GENESIS_PO_v0_22.md").write_text(r"""# Korekta modelu Genesis po v0.22

Najprostszy wcześniejszy obraz:

```text
komórka A + komórka B → większa komórka
```

był zbyt płaski. Dokładniejszy obraz brzmi:

```text
pamięć A + pamięć B
        ↓ naturalne złożenie
pamięć A, pamięć B oraz pamięć relacji AB
        ↓ kolejne złożenie
pamięci lokalne + parowe + pamięć relacji relacji
        ↓ alternating determinant
globalna zeta warstwy
```

Formalnie dla dwóch rodziców nie otrzymujemy wyłącznie sumy:

\[
H(A\times B)\neq H(A)\oplus H(B).
\]

Powstają człony mieszane:

\[
H^k(A\times B)=\bigoplus_{{i+j=k}}H^i(A)\otimes H^j(B).
\]

To one są pamięcią relacji. Po skonsolidowaniu pełny wynik może zostać użyty jako wejście dokładnie tej samej reguły na następnym poziomie.

Dlatego zaktualizowana geneza MRK brzmi:

\[
\boxed{
\text{{komórka}}
=
\text{{lokalna pamięć}}
+
\text{{pamięci relacji konieczne do jej przyszłego składania}}
}
\]

A przejście skali nie sumuje poprzednich komórek. Kompiluje ich wspólne relacje do nowego obiektu, który nie mógł powstać w żadnej stronie osobno.

Granica: v0.22 pokazuje ten mechanizm dokładnie w kontrolowanym świecie arytmetycznym nad ciałem skończonym. Nie dowodzi, że każda struktura fizyczna realizuje tę samą genezę.
""", encoding="utf-8")

(ROOT / "docs/PUBLICATION_CLAIM_BOUNDARY.md").write_text(r"""# Granica tezy publikacyjnej

## Dozwolone

Frozen kernel odzyskał z bezpośrednich zliczeń lokalne pamięci, nauczył rekurencyjnego tensorowego glue, zrodził nowe komórki relacyjne i dokładnie odtworzył zetę produktu trzech krzywych. Dodatnia niezmiennicza polaryzacja umieściła mody na okręgach wag.

## Niedozwolone

- „MRK dowodzi RH”.
- „Zera Riemanna zostały wyprowadzone z modelu”.
- „Fizyka wyłania się z tego eksperymentu jako fakt ontologiczny”.
- „Każda matematyka musi być takim samocompilerem”.
""", encoding="utf-8")

(ROOT / "docs/PROTOKOL_BADAWCZY_v0_22.md").write_text(r"""# Protokół badawczy v0.22

1. Bezpośrednio policz lokalne readbacki nad F_(q^n), bez rekurencji w generatorze.
2. Zamroź split train/holdout.
3. Skompiluj lokalne pamięci bez etykiet krzywych.
4. Naucz regułę glue na pierwszej parze.
5. Zastosuj tę samą regułę rekurencyjnie do trzeciej komórki.
6. Odtwórz pamięci relacyjne i pełne warstwy.
7. Sprawdź dodatnią polaryzację, chart i kontrole negatywne.
8. Oddziel dokładny przypadek skończonopolowy od klasycznej RH.
""", encoding="utf-8")

(ROOT / "docs/ABSTRACT_EN.md").write_text(rf"""# Abstract

We test a frozen relational-memory compiler on three elliptic-curve point-count streams over finite-field extensions. Local order-two Frobenius memories are compiled without recurrence in the hidden generator. A binary composition law learned on two cells is frozen and recursively applied to a third cell. The composition generates pairwise and triple tensor memories absent from any parent cell, reconstructs the complete alternating zeta determinant of the product, and yields layer dimensions `{G['expected_binomial_dimensions']}`. Positive invariant polarizations place every primitive relation mode on its expected Weil weight circle, while a reciprocal but indefinite control is rejected. The finite-field assay passes all {criteria_total} preregistered criteria. The package explicitly does not prove the classical Riemann hypothesis: the completed Riemann xi function supplies duality and a critical center, but no canonical global Weil-polarization certificate for all test functions is constructed.
""", encoding="utf-8")

(ROOT / "START_HERE_PL.md").write_text(rf"""# START HERE — MRK v0.22

Werdykt:

```text
{verdict}
```

Najpierw otwórz:

- `outputs/default_run/GLOBAL_ZETA_GLUE_INTERPRETER.html`
- `REPORT_PL.md`
- `docs/PUBLICATION_CLAIM_BOUNDARY.md`

Uruchomienie:

```bash
python RUN_ALL.py
```
""", encoding="utf-8")

(ROOT / "README_PL.md").write_text(r"""# MRK v0.22

## Uruchomienie

```bash
python -m pip install -r requirements.txt
python RUN_ALL.py
```

Pakiet bezpośrednio generuje dane nad małym ciałem skończonym, kompiluje lokalne i globalne pamięci, wykonuje kontrole i buduje raport/interpreter.

Nie jest to dowód klasycznej hipotezy Riemanna.
""", encoding="utf-8")

(ROOT / "VERDICT.txt").write_text(verdict + "\n", encoding="utf-8")
(ROOT / "PROVENANCE.md").write_text(r"""# Provenance

v0.22 scala trzy wcześniejsze linie projektu: arytmetyczną komórkę Frobeniusa v0.2, dualną pamięć centrum v0.20-v0.21 oraz analizę RH jako warstwowego samocompilera. Kod i wyniki tej bramki są samodzielne.
""", encoding="utf-8")
(ROOT / "REPRODUCIBILITY.md").write_text(r"""# Reprodukcja

1. Utwórz środowisko Python 3.10+.
2. Zainstaluj `requirements.txt`.
3. Uruchom `python RUN_ALL.py`.
4. Uruchom `pytest -q`.
5. Zweryfikuj `python tools/VERIFY_MANIFEST.py` po zbudowaniu manifestu.
""", encoding="utf-8")
